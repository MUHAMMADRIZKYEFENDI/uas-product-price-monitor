from pathlib import Path
import gspread
from google.oauth2.service_account import Credentials

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]
CREDENTIALS_FILE = Path("credentials.json")
SPREADSHEET_NAME = "UAS_Product_Price_Monitor"


def sync_to_google_sheets(rows: list[dict]) -> dict:
    if not CREDENTIALS_FILE.exists():
        return {
            "ok": False,
            "message": "File kredensial 'credentials.json' belum ditemukan. Tambahkan Service Account JSON untuk mengaktifkan sync online.",
        }

    try:
        creds = Credentials.from_service_account_file(
            str(CREDENTIALS_FILE), scopes=SCOPES
        )
        client = gspread.authorize(creds)

        # Buka langsung pakai nama spreadsheet
        spreadsheet = client.open(SPREADSHEET_NAME)
        ws = spreadsheet.sheet1

        header = [
            "No",
            "Nama Produk",
            "Kategori",
            "Harga (Rp)",
            "Target (Rp)",
            "Status",
            "Sumber",
            "Waktu Cek",
        ]
        values = [header]

        for idx, r in enumerate(rows, start=1):
            price = r.get("price", 0)
            target = r.get("target_price", 0)
            status = (
                "Di Bawah/Sesuai Target" if price <= target else "Di Atas Target"
            )
            values.append([
                idx,
                r.get("name", ""),
                r.get("category", ""),
                price,
                target,
                status,
                r.get("source_type", ""),
                r.get("checked_at", ""),
            ])

        ws.clear()
        ws.update(values=values, range_name="A1")
        return {
            "ok": True,
            "message": f"Berhasil sinkronisasi {len(rows)} baris ke Google Sheets!",
        }

    except Exception as e:
        return {
            "ok": False,
            "message": f"Gagal sync Google Sheets: {e}",
        }