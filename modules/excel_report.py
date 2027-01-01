from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

OUTPUT_EXCEL = Path("output/laporan.xlsx")


def generate_excel_report(rows: list[dict]) -> str:
    """Membuat laporan perbandingan harga otomatis dalam format Excel menggunakan OpenPyXL."""
    OUTPUT_EXCEL.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    ws = wb.active
    ws.title = "Perbandingan Harga"

    headers = [
        "No",
        "Nama Produk",
        "Kategori",
        "Harga Tercatat (Rp)",
        "Harga Target (Rp)",
        "Status",
        "Sumber",
        "Waktu Cek",
    ]
    ws.append(headers)

    header_fill = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)
    green_fill = PatternFill(start_color="DCFCE7", end_color="DCFCE7", fill_type="solid")
    red_fill = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")
    thin_border = Border(
        left=Side(style="thin", color="CBD5E1"),
        right=Side(style="thin", color="CBD5E1"),
        top=Side(style="thin", color="CBD5E1"),
        bottom=Side(style="thin", color="CBD5E1"),
    )

    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = thin_border

    for idx, r in enumerate(rows, start=1):
        price = float(r.get("price", 0))
        target = float(r.get("target_price", 0))
        is_below = target > 0 and price <= target
        status = "Di Bawah/Sesuai Target" if is_below else "Di Atas Target"

        row_values = [
            idx,
            r.get("name", ""),
            r.get("category", "Umum"),
            price,
            target,
            status,
            r.get("source_type", "scrape"),
            r.get("checked_at", ""),
        ]
        ws.append(row_values)

        row_num = idx + 1
        for col_idx in range(1, len(headers) + 1):
            c = ws.cell(row=row_num, column=col_idx)
            c.border = thin_border
            if col_idx in (4, 5):
                c.number_format = '#,##0'
            if col_idx == 6:
                c.fill = green_fill if is_below else red_fill
                c.alignment = Alignment(horizontal="center")

    widths = [6, 36, 20, 20, 20, 24, 12, 22]
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[chr(64 + i)].width = w

    ws.freeze_panes = "A2"
    wb.save(OUTPUT_EXCEL)
    return str(OUTPUT_EXCEL)
