import sqlite3
import shutil
import zipfile
from pathlib import Path
from datetime import datetime

DB_PATH = Path("database/project.db")
BACKUP_DIR = Path("backup")


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT DEFAULT 'Umum',
                source_url TEXT DEFAULT '',
                target_price REAL DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS price_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                price REAL NOT NULL,
                source_type TEXT DEFAULT 'scrape',
                checked_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
            )
        """)
        conn.commit()


def add_product(name: str, category: str, source_url: str, target_price: float) -> int:
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO products (name, category, source_url, target_price) VALUES (?, ?, ?, ?)",
            (name.strip(), category.strip() or "Umum", source_url.strip(), float(target_price)),
        )
        conn.commit()
        return cur.lastrowid


def find_or_create_product(name: str, category: str = "Umum", source_url: str = "", target_price: float = 0.0) -> int:
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT id FROM products WHERE LOWER(name) = LOWER(?)", (name.strip(),))
        row = cur.fetchone()
        if row:
            return row["id"]
        cur.execute(
            "INSERT INTO products (name, category, source_url, target_price) VALUES (?, ?, ?, ?)",
            (name.strip(), category, source_url, float(target_price)),
        )
        conn.commit()
        return cur.lastrowid


def add_price_history(product_id: int, price: float, source_type: str = "scrape"):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO price_history (product_id, price, source_type) VALUES (?, ?, ?)",
            (product_id, float(price), source_type),
        )
        conn.commit()


def update_product(product_id: int, name: str, category: str, target_price: float):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "UPDATE products SET name=?, category=?, target_price=? WHERE id=?",
            (name.strip(), category.strip(), float(target_price), product_id),
        )
        conn.commit()


def delete_product(product_id: int):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM price_history WHERE product_id=?", (product_id,))
        cur.execute("DELETE FROM products WHERE id=?", (product_id,))
        conn.commit()


def get_all_products():
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT * FROM products ORDER BY id DESC")
        return [dict(r) for r in cur.fetchall()]


def get_price_comparison():
    """Query JOIN antara tabel products dan price_history."""
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            SELECT
                p.id AS product_id,
                p.name,
                p.category,
                p.target_price,
                p.source_url,
                h.id AS history_id,
                h.price,
                h.source_type,
                h.checked_at
            FROM products p
            JOIN price_history h ON p.id = h.product_id
            ORDER BY h.checked_at DESC, h.id DESC
        """)
        return [dict(r) for r in cur.fetchall()]


def create_backup():
    """Membuat backup database SQLite dan arsip ZIP folder data."""
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    db_backup_path = BACKUP_DIR / "database_backup.db"
    if DB_PATH.exists():
        shutil.copy2(DB_PATH, db_backup_path)

    zip_path = BACKUP_DIR / "backup_data.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for folder in [Path("data"), Path("output")]:
            if folder.exists():
                for file in folder.rglob("*"):
                    if file.is_file():
                        zf.write(file, arcname=str(file))
        if DB_PATH.exists():
            zf.write(DB_PATH, arcname=str(DB_PATH))

    return {
        "db_backup": str(db_backup_path),
        "zip_backup": str(zip_path),
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
