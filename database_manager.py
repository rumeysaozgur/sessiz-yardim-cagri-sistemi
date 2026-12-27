
import sqlite3
from pathlib import Path

# Veritabani dosyasinin konumu
DB_PATH = Path(__file__).resolve().parent / "database" / "help_calls.db"


def initialize_database():

    # Klasor yoksa olustur
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as connection:

        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS calls (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                call_id TEXT NOT NULL UNIQUE,
                room TEXT NOT NULL,
                date TEXT NOT NULL,
                time TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Bekliyor'
            )
        """)

        connection.commit()


def save_call(call_info):

    initialize_database()

    with sqlite3.connect(DB_PATH) as connection:

        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO calls
            (call_id, room, date, time, status)
            VALUES (?, ?, ?, ?, ?)
        """, (
            call_info["call_id"],
            call_info["room"],
            call_info["date"],
            call_info["time"],
            call_info["status"]
        ))

        connection.commit()

    print("Yardim cagrisi veritabanina kaydedildi.")


def get_all_calls():

    initialize_database()

    with sqlite3.connect(DB_PATH) as connection:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT * FROM calls
            ORDER BY id DESC
        """)

        calls = cursor.fetchall()

    return calls


if __name__ == "__main__":

    initialize_database()

    print("Veritabani basariyla olusturuldu.")
    print(f"Veritabani konumu: {DB_PATH}")
