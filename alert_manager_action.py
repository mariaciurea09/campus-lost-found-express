import sqlite3

class AlertManagerAction:
    def __init__(self, db_path="campus_lf.db"):
        self.db_path = db_path

    def create_alert(self, user_id, contact, keyword="", category=""):
        keyword = keyword.strip()
        category = "" if category == "Toate" else category.strip()

        if not keyword and not category:
            raise ValueError("Completează cel puțin un cuvânt-cheie sau o categorie pentru alertă.")

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO alerts (user_id, keyword, category, contact) VALUES (?, ?, ?, ?)",
            (user_id, keyword, category, contact)
        )
        conn.commit()
        conn.close()

    def get_user_alerts(self, user_id):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, keyword, category FROM alerts WHERE user_id = ?",
            (user_id,)
        )
        rows = cursor.fetchall()
        conn.close()
        return rows

    def delete_alert(self, alert_id, user_id):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM alerts WHERE id = ? AND user_id = ?", (alert_id, user_id))
        conn.commit()
        conn.close()

    def trigger_alerts(self, title, category, location, date_time):
        """Verifică toate regulile din tabela alerts și creează notificări pentru utilizatorii vizați."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT DISTINCT a.user_id, u.username, a.contact
            FROM alerts a
            JOIN users u ON a.user_id = u.id
            WHERE (a.category != '' AND LOWER(a.category) = LOWER(?))
               OR (a.keyword != '' AND LOWER(?) LIKE '%' || LOWER(a.keyword) || '%')
        """, (category, title))

        matched_users = cursor.fetchall()
        notified_list = []

        for user_id, username, contact in matched_users:
            msg = f"Obiect nou găsit: '{title}' [{category}] la {location} ({date_time})"
            cursor.execute(
                "INSERT INTO notifications (user_id, message, created_at, is_read) VALUES (?, ?, ?, 0)",
                (user_id, msg, date_time)
            )
            notified_list.append(f"{username} ({contact})")

        conn.commit()
        conn.close()
        return notified_list

    def get_notifications(self, user_id, only_unread=False):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        if only_unread:
            cursor.execute(
                "SELECT id, message, created_at, is_read FROM notifications WHERE user_id = ? AND is_read = 0 ORDER BY id DESC",
                (user_id,)
            )
        else:
            cursor.execute(
                "SELECT id, message, created_at, is_read FROM notifications WHERE user_id = ? ORDER BY id DESC",
                (user_id,)
            )
        rows = cursor.fetchall()
        conn.close()
        return rows

    def mark_all_read(self, user_id):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("UPDATE notifications SET is_read = 1 WHERE user_id = ?", (user_id,))
        conn.commit()
        conn.close()