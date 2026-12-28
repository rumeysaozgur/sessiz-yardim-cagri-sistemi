
import sqlite3
from pathlib import Path

# Veritabani dosyasinin konumu
DB_PATH = (
    Path(__file__).resolve().parent
    / "database"
    / "help_calls.db"
)


def initialize_database():

    DB_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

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


# Cagri durumunu guncelleme
def update_call_status(call_id, new_status):

    initialize_database()

    allowed_transitions = {
        "Yanıtlandı": "Bekliyor",
        "Tamamlandı": "Yanıtlandı"
    }

    if new_status not in allowed_transitions:
        raise ValueError("Gecersiz cagri durumu.")

    expected_status = allowed_transitions[new_status]

    with sqlite3.connect(DB_PATH) as connection:

        cursor = connection.cursor()

        cursor.execute("""
            UPDATE calls
            SET status = ?
            WHERE call_id = ?
            AND status = ?
        """, (
            new_status,
            call_id,
            expected_status
        ))

        updated = cursor.rowcount > 0

        connection.commit()

    if updated:

        print(
            f"Cagri guncellendi: "
            f"{call_id} -> {new_status}"
        )

    return updated


if __name__ == "__main__":

    initialize_database()

    print("Veritabani basariyla olusturuldu.")
    print(f"Veritabani konumu: {DB_PATH}")
