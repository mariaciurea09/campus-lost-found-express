import tkinter as tk
from tkinter import ttk, messagebox

CATEGORIES = ["Electronice", "Accesorii", "Acte", "Chei", "Bagaje", "Îmbrăcăminte", "Altele"]

class CampusLostFoundGUI:
    def __init__(self, root, controller):
        self.root = root
        self.controller = controller
        self.root.title("Campus Lost & Found Express")
        self.root.geometry("880x560")
        self.root.minsize(800, 500)

        self.style = ttk.Style()
        self.style.theme_use("clam")

        self.container = ttk.Frame(self.root, padding=15)
        self.container.pack(fill=tk.BOTH, expand=True)

        self.show_login_screen()

    def clear_screen(self):
        for widget in self.container.winfo_children():
            widget.destroy()

    # =========================================================
    # ECRAN 1: LOGIN & ÎNREGISTRARE
    # =========================================================
    def show_login_screen(self):
        self.clear_screen()

        header = ttk.Label(
            self.container,
            text="Campus Lost & Found Express",
            font=("Segoe UI", 18, "bold")
        )
        header.pack(pady=(20, 5))

        sub = ttk.Label(
            self.container,
            text="Autentifică-te sau creează un cont pentru a publica și căuta obiecte",
            font=("Segoe UI", 10)
        )
        sub.pack(pady=(0, 20))

        notebook = ttk.Notebook(self.container)
        notebook.pack(pady=10, ipadx=20, ipady=15)

        # --- Tab Autentificare ---
        login_tab = ttk.Frame(notebook, padding=20)
        notebook.add(login_tab, text="Autentificare (Login)")

        ttk.Label(login_tab, text="Nume utilizator:").grid(row=0, column=0, sticky="w", pady=6)
        self.login_user_entry = ttk.Entry(login_tab, width=30)
        self.login_user_entry.grid(row=0, column=1, pady=6, padx=10)

        ttk.Label(login_tab, text="Parolă:").grid(row=1, column=0, sticky="w", pady=6)
        self.login_pass_entry = ttk.Entry(login_tab, width=30, show="*")
        self.login_pass_entry.grid(row=1, column=1, pady=6, padx=10)

        btn_login = ttk.Button(login_tab, text="Intră în cont", command=self.handle_login)
        btn_login.grid(row=2, column=0, columnspan=2, pady=(15, 0))

        # --- Tab Înregistrare ---
        reg_tab = ttk.Frame(notebook, padding=20)
        notebook.add(reg_tab, text="Cont Nou (Register)")

        ttk.Label(reg_tab, text="Nume utilizator:").grid(row=0, column=0, sticky="w", pady=6)
        self.reg_user_entry = ttk.Entry(reg_tab, width=30)
        self.reg_user_entry.grid(row=0, column=1, pady=6, padx=10)

        ttk.Label(reg_tab, text="Email (pentru alerte):").grid(row=1, column=0, sticky="w", pady=6)
        self.reg_email_entry = ttk.Entry(reg_tab, width=30)
        self.reg_email_entry.grid(row=1, column=1, pady=6, padx=10)

        ttk.Label(reg_tab, text="Parolă:").grid(row=2, column=0, sticky="w", pady=6)
        self.reg_pass_entry = ttk.Entry(reg_tab, width=30, show="*")
        self.reg_pass_entry.grid(row=2, column=1, pady=6, padx=10)

        btn_reg = ttk.Button(reg_tab, text="Creează cont", command=self.handle_register)
        btn_reg.grid(row=3, column=0, columnspan=2, pady=(15, 0))

    def handle_login(self):
        username = self.login_user_entry.get()
        password = self.login_pass_entry.get()
        try:
            user, unread_alerts = self.controller.login_user(username, password)
            self.show_dashboard(unread_alerts)
        except ValueError as e:
            messagebox.showerror("Eroare autentificare", str(e))

    def handle_register(self):
        username = self.reg_user_entry.get()
        email = self.reg_email_entry.get()
        password = self.reg_pass_entry.get()
        try:
            self.controller.register_user(username, email, password)
            messagebox.showinfo("Succes", "Contul a fost creat! Ești conectat.")
            self.show_dashboard([])
        except ValueError as e:
            messagebox.showerror("Eroare înregistrare", str(e))

    # =========================================================
    # ECRAN 2: PANOU PRINCIPAL (DUPĂ LOGIN)
    # =========================================================
    def show_dashboard(self, unread_alerts=None):
        self.clear_screen()
        user = self.controller.current_user

        # Bara de sus
        top_bar = ttk.Frame(self.container)
        top_bar.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(
            top_bar,
            text=f"Conectat ca: {user.username} ({user.email})",
            font=("Segoe UI", 11, "bold")
        ).pack(side=tk.LEFT)

        ttk.Button(
            top_bar,
            text="Deconectare",
            command=self.handle_logout
        ).pack(side=tk.RIGHT)

        # Tab-uri principale
        self.tabs = ttk.Notebook(self.container)
        self.tabs.pack(fill=tk.BOTH, expand=True)

        self.build_search_tab()
        self.build_publish_tab()
        self.build_alerts_tab()

        self.refresh_items_table()
        self.refresh_alerts_and_notifications()

        # Dacă utilizatorul are alerte necitite la conectare, afișăm imediat popup
        if unread_alerts:
            mesaje = "\n".join([f"• {row[1]}" for row in unread_alerts])
            messagebox.showinfo(
                f"Ai {len(unread_alerts)} alertă(e) nouă(i)!",
                f"Au fost publicate obiecte care corespund alertelor tale:\n\n{mesaje}"
            )

    def handle_logout(self):
        self.controller.logout_user()
        self.show_login_screen()

    # --- TAB 1: CĂUTARE & RECUPERARE ---
    def build_search_tab(self):
        tab = ttk.Frame(self.tabs, padding=10)
        self.tabs.add(tab, text="Obiecte Active (Căutare)")

        filter_frame = ttk.Frame(tab)
        filter_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(filter_frame, text="Cuvânt-cheie:").pack(side=tk.LEFT, padx=(0, 5))
        self.search_kw_entry = ttk.Entry(filter_frame, width=25)
        self.search_kw_entry.pack(side=tk.LEFT, padx=(0, 15))

        ttk.Label(filter_frame, text="Categorie:").pack(side=tk.LEFT, padx=(0, 5))
        self.search_cat_combo = ttk.Combobox(
            filter_frame, values=["Toate"] + CATEGORIES, state="readonly", width=18
        )
        self.search_cat_combo.set("Toate")
        self.search_cat_combo.pack(side=tk.LEFT, padx=(0, 15))

        ttk.Button(filter_frame, text="Caută / Reîmprospătează", command=self.refresh_items_table).pack(side=tk.LEFT)

        # Tabel rezultate
        columns = ("id", "title", "category", "location", "reported_by", "time_ago", "date_time")
        self.tree = ttk.Treeview(tab, columns=columns, show="headings", height=14)

        self.tree.heading("id", text="ID")
        self.tree.heading("title", text="Titlu")
        self.tree.heading("category", text="Categorie")
        self.tree.heading("location", text="Locație")
        self.tree.heading("reported_by", text="Publicat de")
        self.tree.heading("time_ago", text="Timp scurs")
        self.tree.heading("date_time", text="Data exactă")

        self.tree.column("id", width=40, anchor="center")
        self.tree.column("title", width=160)
        self.tree.column("category", width=100)
        self.tree.column("location", width=130)
        self.tree.column("reported_by", width=100)
        self.tree.column("time_ago", width=130)
        self.tree.column("date_time", width=135)

        self.tree.pack(fill=tk.BOTH, expand=True)

        bottom_frame = ttk.Frame(tab)
        bottom_frame.pack(fill=tk.X, pady=(10, 0))

        ttk.Button(
            bottom_frame,
            text="Marchează obiectul selectat ca „Recuperat”",
            command=self.handle_recover_selected
        ).pack(side=tk.RIGHT)

    def refresh_items_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        kw = self.search_kw_entry.get()
        cat = self.search_cat_combo.get()
        items = self.controller.search_active_items(keyword=kw, category_filter=cat)

        for obj in items:
            self.tree.insert("", tk.END, values=(
                obj.item_id, obj.title, obj.category, obj.location,
                obj.reported_by, obj.time_ago, obj.date_time
            ))

    def handle_recover_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Atenție", "Selectează mai întâi un obiect din tabel.")
            return

        item_values = self.tree.item(selected[0])["values"]
        item_id = item_values[0]
        item_title = item_values[1]

        if messagebox.askyesno("Confirmare", f"Confirmi că obiectul '{item_title}' (ID {item_id}) a fost recuperat?"):
            try:
                msg = self.controller.mark_as_recovered(item_id)
                messagebox.showinfo("Succes", msg)
                self.refresh_items_table()
            except ValueError as e:
                messagebox.showerror("Eroare", str(e))

    # --- TAB 2: PUBLICARE OBIECT NOU ---
    def build_publish_tab(self):
        tab = ttk.Frame(self.tabs, padding=25)
        self.tabs.add(tab, text="Publică Obiect Găsit")

        ttk.Label(tab, text="Adaugă un obiect găsit în campus", font=("Segoe UI", 12, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 15)
        )

        ttk.Label(tab, text="Titlu obiect (ex. Chei, Portofel):").grid(row=1, column=0, sticky="w", pady=8)
        self.pub_title_entry = ttk.Entry(tab, width=35)
        self.pub_title_entry.grid(row=1, column=1, pady=8, padx=10)

        ttk.Label(tab, text="Categorie:").grid(row=2, column=0, sticky="w", pady=8)
        self.pub_cat_combo = ttk.Combobox(tab, values=CATEGORIES, width=32)
        self.pub_cat_combo.set(CATEGORIES[0])
        self.pub_cat_combo.grid(row=2, column=1, pady=8, padx=10)

        ttk.Label(tab, text="Locație preluare (ex. Sala A101):").grid(row=3, column=0, sticky="w", pady=8)
        self.pub_loc_entry = ttk.Entry(tab, width=35)
        self.pub_loc_entry.grid(row=3, column=1, pady=8, padx=10)

        ttk.Button(tab, text="Publică Obiectul", command=self.handle_publish_item).grid(
            row=4, column=0, columnspan=2, pady=20
        )

    def handle_publish_item(self):
        title = self.pub_title_entry.get()
        category = self.pub_cat_combo.get()
        location = self.pub_loc_entry.get()

        try:
            rezultat = self.controller.add_item(title, category, location)
            msg = f"Obiectul a fost publicat cu ID-ul: {rezultat['new_id']}."
            if rezultat["alerts"]:
                msg += f"\n\nAlerte declanșate pentru utilizatorii:\n• " + "\n• ".join(rezultat["alerts"])

            messagebox.showinfo("Publicat cu succes", msg)

            self.pub_title_entry.delete(0, tk.END)
            self.pub_loc_entry.delete(0, tk.END)

            self.refresh_items_table()
            self.refresh_alerts_and_notifications()
            self.tabs.select(0)
        except ValueError as e:
            messagebox.showerror("Date invalide", str(e))

    # --- TAB 3: ALERTELE MELE & NOTIFICĂRI ---
    def build_alerts_tab(self):
        tab = ttk.Frame(self.tabs, padding=10)
        self.tabs.add(tab, text="Alertele Mele")

        # Formular creare alertă nouă
        add_frame = ttk.LabelFrame(tab, text="Creează o alertă nouă (primești notificare când apare un obiect potrivit)", padding=10)
        add_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(add_frame, text="Cuvânt-cheie:").pack(side=tk.LEFT, padx=(0, 5))
        self.alert_kw_entry = ttk.Entry(add_frame, width=20)
        self.alert_kw_entry.pack(side=tk.LEFT, padx=(0, 15))

        ttk.Label(add_frame, text="Categorie:").pack(side=tk.LEFT, padx=(0, 5))
        self.alert_cat_combo = ttk.Combobox(
            add_frame, values=["Toate"] + CATEGORIES, state="readonly", width=16
        )
        self.alert_cat_combo.set("Toate")
        self.alert_cat_combo.pack(side=tk.LEFT, padx=(0, 15))

        ttk.Button(add_frame, text="Activează Alertă", command=self.handle_add_alert).pack(side=tk.LEFT)

        # Split jos: Stânga = Alerte active | Dreapta = Notificări primite
        split = ttk.Frame(tab)
        split.pack(fill=tk.BOTH, expand=True)

        left_frame = ttk.LabelFrame(split, text="Abonamentele mele active", padding=8)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

        self.alerts_tree = ttk.Treeview(left_frame, columns=("id", "keyword", "category"), show="headings", height=10)
        self.alerts_tree.heading("id", text="ID")
        self.alerts_tree.heading("keyword", text="Cuvânt-cheie")
        self.alerts_tree.heading("category", text="Categorie")
        self.alerts_tree.column("id", width=35, anchor="center")
        self.alerts_tree.column("keyword", width=120)
        self.alerts_tree.column("category", width=110)
        self.alerts_tree.pack(fill=tk.BOTH, expand=True)

        ttk.Button(left_frame, text="Șterge alerta selectată", command=self.handle_delete_alert).pack(pady=(6, 0))

        right_frame = ttk.LabelFrame(split, text="Notificări primite", padding=8)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))

        self.notif_listbox = tk.Listbox(right_frame, height=10)
        self.notif_listbox.pack(fill=tk.BOTH, expand=True)

        ttk.Button(right_frame, text="Marchează toate ca citite", command=self.handle_mark_read).pack(pady=(6, 0))

    def handle_add_alert(self):
        kw = self.alert_kw_entry.get()
        cat = self.alert_cat_combo.get()
        try:
            self.controller.subscribe_alert(keyword=kw, category=cat)
            self.alert_kw_entry.delete(0, tk.END)
            self.alert_cat_combo.set("Toate")
            self.refresh_alerts_and_notifications()
            messagebox.showinfo("Alertă activată", "Vei primi o alertă imediat ce apare un obiect potrivit!")
        except ValueError as e:
            messagebox.showerror("Eroare", str(e))

    def handle_delete_alert(self):
        selected = self.alerts_tree.selection()
        if not selected:
            return
        alert_id = self.alerts_tree.item(selected[0])["values"][0]
        self.controller.remove_my_alert(alert_id)
        self.refresh_alerts_and_notifications()

    def handle_mark_read(self):
        self.controller.mark_notifications_as_read()
        self.refresh_alerts_and_notifications()

    def refresh_alerts_and_notifications(self):
        for row in self.alerts_tree.get_children():
            self.alerts_tree.delete(row)

        for aid, kw, cat in self.controller.get_my_alerts():
            self.alerts_tree.insert("", tk.END, values=(aid, kw or "-", cat or "Orice"))

        self.notif_listbox.delete(0, tk.END)
        notifs = self.controller.get_my_notifications()
        if not notifs:
            self.notif_listbox.insert(tk.END, "Nu ai notificări momentan.")
        else:
            for nid, msg, created_at, is_read in notifs:
                prefix = "[NOU] " if is_read == 0 else "[Citit] "
                self.notif_listbox.insert(tk.END, f"{prefix}{msg}")