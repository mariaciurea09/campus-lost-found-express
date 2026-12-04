from db_init import DatabaseInitializer
from auth_action import AuthAction
from add_item_action import AddItemAction
from search_items_action import SearchItemsAction
from update_status_action import UpdateStatusAction
from alert_manager_action import AlertManagerAction

class CampusLostFoundController:
    def __init__(self, db_path="campus_lf.db"):
        self.db_path = db_path
        self.db_init = DatabaseInitializer(db_path)
        self.auth_action = AuthAction(db_path)
        self.add_action = AddItemAction(db_path)
        self.search_action = SearchItemsAction(db_path)
        self.update_action = UpdateStatusAction(db_path)
        self.alert_action = AlertManagerAction(db_path)
        self.current_user = None

    def initialize_system(self):
        self.db_init.execute()

    # --- Autentificare ---
    def register_user(self, username, email, password):
        user = self.auth_action.register(username, email, password)
        self.current_user = user
        return user

    def login_user(self, username, password):
        user = self.auth_action.login(username, password)
        self.current_user = user
        unread = self.alert_action.get_notifications(user.user_id, only_unread=True)
        return user, unread

    def logout_user(self):
        self.current_user = None

    # --- Operații Obiecte ---
    def add_item(self, title, category, location):
        if not self.current_user:
            raise PermissionError("Trebuie să fii autentificat pentru a publica un obiect.")

        new_id, date_time = self.add_action.execute(
            title, category, location, reported_by=self.current_user.username
        )
        alerts = self.alert_action.trigger_alerts(title, category, location, date_time)
        return {"new_id": new_id, "alerts": alerts}

    def search_active_items(self, keyword="", category_filter=""):
        if not self.current_user:
            raise PermissionError("Trebuie să fii autentificat pentru a căuta obiecte.")
        return self.search_action.execute(keyword=keyword, category_filter=category_filter)

    def mark_as_recovered(self, item_id):
        if not self.current_user:
            raise PermissionError("Trebuie să fii autentificat.")
        return self.update_action.execute(item_id, "Recuperat")

    # --- Operații Alerte & Notificări ---
    def subscribe_alert(self, keyword="", category=""):
        if not self.current_user:
            raise PermissionError("Trebuie să fii autentificat.")
        self.alert_action.create_alert(
            user_id=self.current_user.user_id,
            contact=self.current_user.email,
            keyword=keyword,
            category=category
        )

    def get_my_alerts(self):
        return self.alert_action.get_user_alerts(self.current_user.user_id)

    def remove_my_alert(self, alert_id):
        self.alert_action.delete_alert(alert_id, self.current_user.user_id)

    def get_my_notifications(self, only_unread=False):
        return self.alert_action.get_notifications(self.current_user.user_id, only_unread=only_unread)

    def mark_notifications_as_read(self):
        self.alert_action.mark_all_read(self.current_user.user_id)