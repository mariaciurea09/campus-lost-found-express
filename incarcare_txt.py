import sqlite3
from db_init import DatabaseInitializer
from auth_action import AuthAction
from datetime_service import DateTimeService

DB_PATH = "campus_lf.db"

def incarca_din_txt():
    DatabaseInitializer(DB_PATH).execute()
    auth = AuthAction(DB_PATH)
    data_curenta = DateTimeService().get_current_time()

    # 1. Încărcare utilizatori din utilizatori.txt
    with open("utilizatori.txt", "r", encoding="utf-8") as f:
        for linie in f:
            linie = linie.strip()
            if not linie:
                continue
            username, email, parola = linie.split("|")
            try:
                auth.register(username, email, parola)
                print(f"[OK] Utilizator adăugat: {username}")
            except ValueError as e:
                print(f"[OMIS] {e}")

    # 2. Încărcare obiecte din obiecte.txt
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    with open("obiecte.txt", "r", encoding="utf-8") as f:
        for linie in f:
            linie = linie.strip()
            if not linie:
                continue
            titlu, categorie, locatie, autor, status = linie.split("|")

            cursor.execute("SELECT id FROM items WHERE title = ? AND location = ?", (titlu, locatie))
            if cursor.fetchone():
                print(f"[OMIS] Obiectul există deja: {titlu}")
                continue

            cursor.execute(
                """INSERT INTO items (title, category, location, date_time, status, reported_by)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (titlu, categorie, locatie, data_curenta, status, autor)
            )
            print(f"[OK] Obiect adăugat: {titlu}")

    conn.commit()
    conn.close()
    print("\nGata! Baza de date a fost populată din fișierele .txt.")

if __name__ == "__main__":
    incarca_din_txt()