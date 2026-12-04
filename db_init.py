import sqlite3

class DatabaseInitializer:
    def __init__(self, db_path="campus_lf.db"):
        self.db_path = db_path

    def execute(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 1. Tabelul pentru utilizatori
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT NOT NULL,
                password_hash TEXT NOT NULL
            )
        """)

        # 2. Tabelul pentru obiecte găsite
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                location TEXT NOT NULL,
                date_time TEXT NOT NULL,
                status TEXT NOT NULL,
                reported_by TEXT DEFAULT 'Necunoscut'
            )
        """)

        # Migrare automată dacă tabelul items exista deja fără coloana reported_by
        cursor.execute("PRAGMA table_info(items)")
        item_columns = [col[1] for col in cursor.fetchall()]
        if "reported_by" not in item_columns:
            cursor.execute("ALTER TABLE items ADD COLUMN reported_by TEXT DEFAULT 'Necunoscut'")

        # 3. Tabelul pentru regulile de alertă ale fiecărui utilizator
        cursor.execute("PRAGMA table_info(alerts)")
        alert_columns = [col[1] for col in cursor.fetchall()]
        if alert_columns and "user_id" not in alert_columns:
            cursor.execute("DROP TABLE alerts")

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                keyword TEXT,
                category TEXT,
                contact TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        # 4. Tabelul pentru notificările primite de utilizatori
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL,
                is_read INTEGER DEFAULT 0,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        conn.commit()
        conn.close()