import os
import smtplib
from email.message import EmailMessage
from pathlib import Path
from datetime import datetime

LOG_FILE = Path("output/notification_log.txt")


def write_log(message: str):
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{ts}] {message}\n")


def send_price_alert(product_name: str, price: float, target_price: float) -> dict:
    """Mengirim notifikasi email otomatis saat harga <= target_price & mencatat ke log."""
    subject = f"[ALERT HARGA] {product_name} Rp {int(price):,}".replace(",", ".")
    body = (
        f"Halo,\n\n"
        f"Produk '{product_name}' terdeteksi mencapai harga target!\n"
        f"- Harga saat ini : Rp {int(price):,}\n"
        f"- Harga target   : Rp {int(target_price):,}\n\n"
        f"Pesan otomatis dari Product Price Monitoring System (UAS Automation Systems)."
    ).replace(",", ".")

    smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_user = os.getenv("SMTP_USER", "")
    smtp_pass = os.getenv("SMTP_PASS", "")
    receiver = os.getenv("ALERT_RECEIVER", "")

    if not (smtp_user and smtp_pass and receiver):
        msg = f"SIMULASI EMAIL (SMTP belum diset di .env) -> {subject}"
        write_log(msg)
        return {"ok": True, "simulated": True, "message": msg}

    try:
        em = EmailMessage()
        em["From"] = smtp_user
        em["To"] = receiver
        em["Subject"] = subject
        em.set_content(body)

        with smtplib.SMTP(smtp_host, smtp_port, timeout=15) as server:
            server.starttls()
            server.login(smtp_user, smtp_pass)
            server.send_message(em)

        msg = f"TERKIRIM ke {receiver} -> {subject}"
        write_log(msg)
        return {"ok": True, "simulated": False, "message": msg}
    except Exception as e:
        msg = f"GAGAL kirim email ({subject}): {e}"
        write_log(msg)
        return {"ok": False, "simulated": False, "message": msg}
