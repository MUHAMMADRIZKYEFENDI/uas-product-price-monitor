import re
from pathlib import Path
from PIL import Image

OCR_OUTPUT = Path("output/hasil_ocr.txt")


def extract_text_from_image(image_path: str) -> dict:
    """Mengekstrak teks dan nominal harga dari gambar struk/brosur menggunakan Tesseract OCR."""
    OCR_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    text = ""
    try:
        import pytesseract

        # Arahkan langsung ke lokasi default instalasi Tesseract di Windows
        tesseract_path = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")
        if tesseract_path.exists():
            pytesseract.pytesseract.tesseract_cmd = str(tesseract_path)

        img = Image.open(image_path)
        text = pytesseract.image_to_string(img)
    except Exception as e:
        text = f"[OCR Warning] Tesseract belum terpasang atau gagal membaca gambar: {e}"

    with open(OCR_OUTPUT, "a", encoding="utf-8") as f:
        f.write(f"\n--- FILE: {Path(image_path).name} ---\n{text}\n")

    # Cari pola nominal harga (misal: Rp 150.000, 150.000, atau 150000)
    matches = re.findall(r"(?:Rp\s*)?(\d{1,3}(?:[.,]\d{3})+|\d{4,})", text, flags=re.IGNORECASE)
    detected_prices = []
    for m in matches:
        num_str = m.replace(".", "").replace(",", "")
        try:
            val = float(num_str)
            if val >= 1000:
                detected_prices.append(val)
        except ValueError:
            continue

    return {
        "text": text.strip(),
        "detected_prices": detected_prices,
        "output_file": str(OCR_OUTPUT),
    }