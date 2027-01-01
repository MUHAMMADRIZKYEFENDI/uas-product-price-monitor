import csv
import io
import os
from pathlib import Path
from dotenv import load_dotenv
from flask import Flask, Response, render_template, request, redirect, send_file, url_for, flash

from modules.database import (
    init_db,
    add_product,
    find_or_create_product,
    add_price_history,
    delete_product,
    get_price_comparison,
    create_backup,
)
from modules.scraper import scrape_books_demo
from modules.preprocessing import save_and_clean
from modules.excel_report import generate_excel_report
from modules.google_sheets import sync_to_google_sheets
from modules.notification import send_price_alert
from modules.ocr import extract_text_from_image

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "uas-automation-secret-key")
UPLOAD_DIR = Path("images")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

init_db()


@app.route("/")
def index():
    rows = get_price_comparison()
    return render_template("index.html", rows=rows)


@app.route("/scrape", methods=["POST"])
def scrape():
    raw_items = scrape_books_demo(limit=8)
    cleaned = save_and_clean(raw_items)
    alerts = 0
    for item in cleaned:
        pid = find_or_create_product(
            name=item["name"],
            category=item.get("category", "Umum"),
            source_url=item.get("source_url", ""),
            target_price=item.get("target_price", 0),
        )
        add_price_history(pid, item["price"], source_type="scrape")
        if item.get("target_price", 0) > 0 and item["price"] <= item["target_price"]:
            send_price_alert(item["name"], item["price"], item["target_price"])
            alerts += 1
    flash(f"Berhasil scrape & simpan {len(cleaned)} produk (CSV + SQLite). {alerts} notifikasi dipicu.")
    return redirect(url_for("index"))


@app.route("/add-product", methods=["POST"])
def add_product_route():
    name = request.form.get("name", "")
    category = request.form.get("category", "Umum")
    target_price = float(request.form.get("target_price", 0) or 0)
    current_price = float(request.form.get("current_price", 0) or 0)

    pid = add_product(name, category, "", target_price)
    add_price_history(pid, current_price, source_type="manual")
    if target_price > 0 and current_price <= target_price:
        res = send_price_alert(name, current_price, target_price)
        flash(f"Produk '{name}' disimpan! Notifikasi: {res['message']}")
    else:
        flash(f"Produk '{name}' berhasil disimpan ke SQLite.")
    return redirect(url_for("index"))


@app.route("/delete-product/<int:product_id>", methods=["POST"])
def delete_product_route(product_id):
    delete_product(product_id)
    flash("Produk dan riwayat harganya berhasil dihapus.")
    return redirect(url_for("index"))


@app.route("/ocr", methods=["POST"])
def ocr_route():
    file = request.files.get("image")
    product_name = request.form.get("product_name", "Produk OCR")
    target_price = float(request.form.get("target_price", 0) or 0)

    if not file or file.filename == "":
        flash("Pilih file gambar terlebih dahulu.")
        return redirect(url_for("index"))

    save_path = UPLOAD_DIR / file.filename
    file.save(save_path)
    result = extract_text_from_image(str(save_path))

    if result["detected_prices"]:
        detected = result["detected_prices"][-1]
        pid = find_or_create_product(product_name, "OCR", "", target_price)
        add_price_history(pid, detected, source_type="ocr")
        if target_price > 0 and detected <= target_price:
            send_price_alert(product_name, detected, target_price)
        flash(f"OCR berhasil! Harga terdeteksi Rp {int(detected):,} & disimpan ke SQLite + {result['output_file']}.".replace(",", "."))
    else:
        flash(f"Teks OCR disimpan ke {result['output_file']}, namun nominal harga tidak terdeteksi otomatis.")
    return redirect(url_for("index"))


@app.route("/export-excel", methods=["POST"])
def export_excel_route():
    rows = get_price_comparison()
    path = generate_excel_report(rows)
    flash(f"Laporan Excel berhasil dibuat di {path} menggunakan OpenPyXL.")
    return redirect(url_for("index"))


@app.route("/download/excel")
def download_excel_route():
    rows = get_price_comparison()
    path = generate_excel_report(rows)
    return send_file(path, as_attachment=True)


@app.route("/download/csv")
def download_csv_route():
    rows = get_price_comparison()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["No", "Nama Produk", "Kategori", "Harga (Rp)", "Target (Rp)", "Status", "Sumber", "Waktu Cek"])

    for idx, r in enumerate(rows, start=1):
        price = r.get("price", 0)
        target = r.get("target_price", 0)
        status = "Di Bawah/Sesuai Target" if price <= target else "Di Atas Target"
        writer.writerow([
            idx,
            r.get("name", ""),
            r.get("category", ""),
            price,
            target,
            status,
            r.get("source_type", ""),
            r.get("checked_at", ""),
        ])

    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=product_price_monitor.csv"},
    )


@app.route("/sync-sheets", methods=["POST"])
def sync_sheets_route():
    rows = get_price_comparison()
    res = sync_to_google_sheets(rows)
    flash(res["message"])
    return redirect(url_for("index"))


@app.route("/backup", methods=["POST"])
def backup_route():
    info = create_backup()
    flash(f"Backup selesai: {info['db_backup']} dan {info['zip_backup']}.")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)