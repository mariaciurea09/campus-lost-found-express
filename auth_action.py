import sqlite3
import hashlib
from user_model import UserModel

class AuthAction:
    def __init__(self, db_path="campus_lf.db"):
        self.db_path = db_path

    def _hash_password(self, password):
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def register(self, username, email, password):
        username = username.strip()
        email = email.strip()

        if not username or not email or not password:
            raise ValueError("Toate câmpurile (utilizator, email, parolă) sunt obligatorii.")
        if len(password) < 4:
            raise ValueError("Parola trebuie să aibă cel puțin 4 caractere.")

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                (username, email, self._hash_password(password))
            )
            conn.commit()
            user_id = cursor.lastrowid
            return UserModel(user_id=user_id, username=username, email=email)
        except sqlite3.IntegrityError:
            raise ValueError(f"Numele de utilizator '{username}' este deja folosit.")
        finally:
            conn.close()

    def login(self, username, password):
        username = username.strip()
        if not username or not password:
            raise ValueError("Introdu numele de utilizator și parola.")

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, username, email FROM users WHERE username = ? AND password_hash = ?",
            (username, self._hash_password(password))
        )
        row = cursor.fetchone()
        conn.close()

        if not row:
            raise ValueError("Nume de utilizator sau parolă incorectă.")

        return UserModel(user_id=row[0], username=row[1], email=row[2])