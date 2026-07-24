import sqlite3
import os
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

DATABASE_URL = os.getenv("DATABASE_URL", "fcmobile.db")


def get_connection():
    conn = sqlite3.connect(DATABASE_URL)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            telegram_id INTEGER UNIQUE NOT NULL,
            username TEXT,
            full_name TEXT,
            is_active INTEGER DEFAULT 1,
            created_at TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            telegram_id INTEGER UNIQUE NOT NULL,
            added_at TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS news (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            image_url TEXT,
            category TEXT DEFAULT 'general',
            is_published INTEGER DEFAULT 1,
            created_at TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            start_date TEXT,
            end_date TEXT,
            image_url TEXT,
            is_active INTEGER DEFAULT 1,
            created_at TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS redeem_codes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT NOT NULL UNIQUE,
            description TEXT,
            reward TEXT,
            expires_at TEXT,
            is_active INTEGER DEFAULT 1,
            created_at TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS cards (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            player TEXT,
            rating INTEGER,
            position TEXT,
            card_type TEXT,
            image_url TEXT,
            description TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS market_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            price TEXT,
            category TEXT,
            is_available INTEGER DEFAULT 1,
            created_at TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS guides (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            category TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS tournaments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            prize TEXT,
            start_date TEXT,
            end_date TEXT,
            status TEXT DEFAULT 'upcoming',
            created_at TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS broadcasts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            message TEXT NOT NULL,
            sent_count INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now'))
        );
    """)

    conn.commit()
    conn.close()
    logger.info("Database initialized successfully")


# ── User CRUD ──────────────────────────────────────────────────────────────
def save_user(telegram_id: int, username: str, full_name: str):
    conn = get_connection()
    try:
        conn.execute(
            """INSERT INTO users (telegram_id, username, full_name)
               VALUES (?, ?, ?)
               ON CONFLICT(telegram_id) DO UPDATE SET
               username=excluded.username,
               full_name=excluded.full_name,
               is_active=1""",
            (telegram_id, username, full_name),
        )
        conn.commit()
    except Exception as e:
        logger.error(f"save_user error: {e}")
    finally:
        conn.close()


def get_all_users():
    conn = get_connection()
    try:
        rows = conn.execute("SELECT * FROM users WHERE is_active=1").fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_users_count():
    conn = get_connection()
    try:
        return conn.execute("SELECT COUNT(*) FROM users WHERE is_active=1").fetchone()[0]
    finally:
        conn.close()


# ── Admin CRUD ─────────────────────────────────────────────────────────────
def is_admin(telegram_id: int) -> bool:
    admin_ids_env = os.getenv("ADMIN_IDS", "")
    env_admins = [int(x) for x in admin_ids_env.split(",") if x.strip().isdigit()]
    if telegram_id in env_admins:
        return True
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT id FROM admins WHERE telegram_id=?", (telegram_id,)
        ).fetchone()
        return row is not None
    finally:
        conn.close()


def add_admin(telegram_id: int):
    conn = get_connection()
    try:
        conn.execute(
            "INSERT OR IGNORE INTO admins (telegram_id) VALUES (?)", (telegram_id,)
        )
        conn.commit()
    finally:
        conn.close()


def remove_admin(telegram_id: int):
    conn = get_connection()
    try:
        conn.execute("DELETE FROM admins WHERE telegram_id=?", (telegram_id,))
        conn.commit()
    finally:
        conn.close()


def get_admins():
    conn = get_connection()
    try:
        rows = conn.execute("SELECT * FROM admins").fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


# ── Content CRUD ───────────────────────────────────────────────────────────
def get_news(limit: int = 10):
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM news WHERE is_published=1 ORDER BY created_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def add_news(title: str, content: str, image_url: str = None, category: str = "general"):
    conn = get_connection()
    try:
        cursor = conn.execute(
            "INSERT INTO news (title, content, image_url, category) VALUES (?, ?, ?, ?)",
            (title, content, image_url, category),
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def get_events(limit: int = 10):
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM events WHERE is_active=1 ORDER BY created_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def add_event(title, description, start_date=None, end_date=None, image_url=None):
    conn = get_connection()
    try:
        cursor = conn.execute(
            "INSERT INTO events (title, description, start_date, end_date, image_url) VALUES (?, ?, ?, ?, ?)",
            (title, description, start_date, end_date, image_url),
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def get_redeem_codes(limit: int = 20):
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM redeem_codes WHERE is_active=1 ORDER BY created_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def add_redeem_code(code, description=None, reward=None, expires_at=None):
    conn = get_connection()
    try:
        cursor = conn.execute(
            "INSERT INTO redeem_codes (code, description, reward, expires_at) VALUES (?, ?, ?, ?)",
            (code, description, reward, expires_at),
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def get_cards(limit: int = 20):
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM cards ORDER BY rating DESC LIMIT ?", (limit,)
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_market_items(limit: int = 20):
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM market_items WHERE is_available=1 ORDER BY created_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_guides(limit: int = 20):
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM guides ORDER BY created_at DESC LIMIT ?", (limit,)
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_tournaments(limit: int = 10):
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM tournaments ORDER BY created_at DESC LIMIT ?", (limit,)
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def add_broadcast(message: str, sent_count: int = 0):
    conn = get_connection()
    try:
        cursor = conn.execute(
            "INSERT INTO broadcasts (message, sent_count) VALUES (?, ?)",
            (message, sent_count),
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def seed_demo_data():
    """Insert demo data if tables are empty."""
    conn = get_connection()
    try:
        count = conn.execute("SELECT COUNT(*) FROM news").fetchone()[0]
        if count > 0:
            return

        demo_news = [
            ("FC Mobile 25.0 yangilangan!", "FC Mobile yangi versiyasi chiqdi. Ko'plab yangi funksiyalar va karta yangilanishlari kiritildi.", None, "update"),
            ("Yangi Legenda kartalar!", "Bu hafta yangi legenda kartalar qo'shildi. Ronaldo va Messi maxsus versiyalari mavjud.", None, "cards"),
            ("Weekend League boshlandi", "Bu hafta Weekend League turniri boshlandi. Eng yaxshi mukofotlarni qo'lga kiriting!", None, "tournament"),
        ]
        conn.executemany(
            "INSERT INTO news (title, content, image_url, category) VALUES (?, ?, ?, ?)",
            demo_news,
        )

        demo_events = [
            ("Champions League Event", "UEFA Champions League maxsus eventi. Yulduz o'yinchilarni yuting!", "2025-01-01", "2025-01-31", None),
            ("Ramadan Cup", "Muqaddas oy sharafiga maxsus turnir. Alohida mukofotlar kutmoqda.", "2025-03-01", "2025-04-01", None),
        ]
        conn.executemany(
            "INSERT INTO events (title, description, start_date, end_date, image_url) VALUES (?, ?, ?, ?, ?)",
            demo_events,
        )

        demo_codes = [
            ("FCMUZ2025", "Yangi yil sovg'asi", "500 FC Coins + 3 Oltin paket", "2025-12-31"),
            ("WELCOME100", "Yangi o'yinchilar uchun", "100 Olmoslar", "2025-06-30"),
            ("RAMADAN25", "Ramazon bonusi", "Maxsus karta paket", "2025-04-15"),
        ]
        conn.executemany(
            "INSERT INTO redeem_codes (code, description, reward, expires_at) VALUES (?, ?, ?, ?)",
            demo_codes,
        )

        demo_cards = [
            ("R9 Ronaldo", "Ronaldo", 99, "ST", "Legenda", None, "Braziliya legenda hujumchisi"),
            ("Prime Messi", "Messi", 98, "CAM", "Legenda", None, "Argentina legenda yarim himoyachisi"),
            ("TOTY Mbappe", "Mbappe", 97, "LW", "TOTY", None, "Yil jamoasi kartasi"),
        ]
        conn.executemany(
            "INSERT INTO cards (name, player, rating, position, card_type, image_url, description) VALUES (?, ?, ?, ?, ?, ?, ?)",
            demo_cards,
        )

        demo_guides = [
            ("Boshlang'ich qo'llanma", "FC Mobile o'yinini boshlash uchun to'liq qo'llanma. Birinchi jamoa qurish, o'yinni tushunish.", "beginner"),
            ("Eng yaxshi formation", "FC Mobile'da g'alaba qozonish uchun eng samarali formatsiyalar va taktikalar.", "tactics"),
            ("Redeem kod qanday kiritiladi?", "Redeem kodini kiritish uchun: Menyuga boring > Sozlamalar > Redeem > Kodni kiriting.", "tips"),
        ]
        conn.executemany(
            "INSERT INTO guides (title, content, category) VALUES (?, ?, ?)",
            demo_guides,
        )

        demo_tournaments = [
            ("Weekend League", "Haftalik turnir. 30 o'yin, eng yuqori reyting uchun kurashing.", "2000 Coins + Paket", "2025-01-10", "2025-01-13", "active"),
            ("Champions Cup", "Oylik chempionlik kubogi turniri.", "5000 Coins + Legenda karta", "2025-02-01", "2025-02-28", "upcoming"),
        ]
        conn.executemany(
            "INSERT INTO tournaments (title, description, prize, start_date, end_date, status) VALUES (?, ?, ?, ?, ?, ?)",
            demo_tournaments,
        )

        conn.commit()
        logger.info("Demo data seeded successfully")
    except Exception as e:
        logger.error(f"seed_demo_data error: {e}")
    finally:
        conn.close()
