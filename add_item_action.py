import sqlite3
from item_model import ItemModel
from datetime_service import DateTimeService

class AddItemAction:
    def __init__(self, db_path="campus_lf.db"):
        self.db_path = db_path
        self.time_api = DateTimeService()

    def execute(self, title, category, location, reported_by="Necunoscut"):
        if not title or title.strip() == "":
            raise ValueError("Titlul obiectului nu poate fi gol.")
        if not category or category.strip() == "":
            raise ValueError("Categoria nu poate fi goală.")
        if not location or location.strip() == "":
            raise ValueError("Locația nu poate fi goală.")

        current_date_time = self.time_api.get_current_time()
        item = ItemModel(title.strip(), category.strip(), location.strip(),
                         current_date_time, reported_by=reported_by)

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO items (title, category, location, date_time, status, reported_by)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (item.title, item.category, item.location, item.date_time, item.status, item.reported_by)
        )
        conn.commit()
        new_id = cursor.lastrowid
        conn.close()

        return new_id, current_date_time