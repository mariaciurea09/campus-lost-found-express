import tkinter as tk
from tkinter import ttk, messagebox

CATEGORIES = ["Electronice", "Accesorii", "Acte", "Chei", "Bagaje", "Îmbrăcăminte", "Altele"]

# Paletă de culori unitară
BG_COLOR = "#E6EEF8"
CARD_BG = "#FFFFFF"
PRIMARY_COLOR = "#2563EB"
PRIMARY_HOVER = "#1D4ED8"
SUCCESS_COLOR = "#16A34A"
SUCCESS_HOVER = "#15803D"
DANGER_COLOR = "#DC2626"
DANGER_HOVER = "#B91C1C"
TEXT_DARK = "#0F172A"
TEXT_MUTED = "#475569"
BORDER_COLOR = "#94A3B8"
GRID_LINE_COLOR = "#94A3B8"
HEADER_BG = "#DBEAFE"
HEADER_FG = "#1E3A8A"
ROW_EVEN = "#FFFFFF"
ROW_ODD = "#F8FAFC"


def _draw_rounded_rect(canvas, x1, y1, x2, y2, radius=14, **kwargs):
    points = [
        x1 + radius, y1,
        x1 + radius, y1,
        x2 - radius, y1,
        x2 - radius, y1,
        x2, y1,
        x2, y1 + radius,
        x2, y1 + radius,
        x2, y2 - radius,
        x2, y2 - radius,
        x2, y2,
        x2 - radius, y2,
        x2 - radius, y2,
        x1 + radius, y2,
        x1 + radius, y2,
        x1, y2,
        x1, y2 - radius,
        x1, y2 - radius,
        x1, y1 + radius,
        x1, y1 + radius,
        x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, **kwargs)


class RoundedEntry(tk.Frame):
    """Câmp de text cu colțuri rotunjite."""

    def __init__(self, parent, width=280, height=40, show="", bg_parent=CARD_BG, font=("Segoe UI", 12)):
        super().__init__(parent, bg=bg_parent)
        self.width = width
        self.height = height
        self.radius = 14

        self.canvas = tk.Canvas(
            self, width=width, height=height, bg=bg_parent, highlightthickness=0, bd=0
        )
        self.canvas.pack()

        self.rect_id = _draw_rounded_rect(
            self.canvas, 2, 2, width - 2, height - 2,
            radius=self.radius, fill="#F8FAFC", outline=BORDER_COLOR, width=1.5
        )

        self.entry = tk.Entry(
            self,
            font=font,
            bd=0,
            bg="#F8FAFC",
            fg=TEXT_DARK,
            insertbackground=TEXT_DARK,
            show=show,
            justify="center"
        )
        self.canvas.create_window(width // 2, height // 2, window=self.entry, width=width - 26)

        self.entry.bind("<FocusIn>", lambda e: self._set_border(PRIMARY_COLOR, "#FFFFFF"))
        self.entry.bind("<FocusOut>", lambda e: self._set_border(BORDER_COLOR, "#F8FAFC"))

    def _set_border(self, border_col, fill_col):
        self.canvas.itemconfig(self.rect_id, outline=border_col, fill=fill_col)
        self.entry.configure(bg=fill_col)

    def get(self):
        return self.entry.get()

    def delete(self, first, last=None):
        self.entry.delete(first, last)

    def bind_return(self, callback):
        self.entry.bind("<Return>", lambda e: callback())


class RoundedButton(tk.Canvas):
    """Buton cu colțuri rotunjite și efect hover."""

    def __init__(self, parent, text, command, width=220, height=42,
                 bg_color=PRIMARY_COLOR, hover_color=PRIMARY_HOVER,
                 fg_color="#FFFFFF", font=("Segoe UI", 12, "bold"), bg_parent=CARD_BG):
        super().__init__(
            parent, width=width, height=height, bg=bg_parent,
            highlightthickness=0, bd=0, cursor="hand2"
        )
        self.command = command
        self.bg_color = bg_color
        self.hover_color = hover_color

        self.rect_id = _draw_rounded_rect(
            self, 2, 2, width - 2, height - 2,
            radius=14, fill=bg_color, outline=""
        )
        self.text_id = self.create_text(
            width // 2, height // 2, text=text, fill=fg_color, font=font
        )

        self.bind("<Enter>", lambda e: self.itemconfig(self.rect_id, fill=self.hover_color))
        self.bind("<Leave>", lambda e: self.itemconfig(self.rect_id, fill=self.bg_color))
        self.bind("<Button-1>", lambda e: self.command())


class BorderedGridTable(tk.Frame):
    """Tabel personalizat cu linii verticale și orizontale perfect aliniate între antet și rânduri."""

    def __init__(self, parent, columns, action_header="Acțiune", action_width=150):
        super().__init__(parent, bg=GRID_LINE_COLOR, bd=1, relief="solid")
        self.columns = columns
        self.action_header = action_header
        self.action_width = action_width
        self.current_col_widths = [col["width"] for col in columns]
        self.header_labels = []
        self.body_labels = [[] for _ in columns]

        # Antet + spațiator aliniat cu lățimea scrollbar-ului
        top_row = tk.Frame(self, bg=GRID_LINE_COLOR)
        top_row.pack(fill=tk.X)

        self.header_frame = tk.Frame(top_row, bg=GRID_LINE_COLOR)
        self.header_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.header_spacer = tk.Frame(top_row, bg=HEADER_BG, width=17)
        self.header_spacer.pack(side=tk.RIGHT, fill=tk.Y)

        for idx, col in enumerate(self.columns):
            cell = tk.Frame(self.header_frame, bg=HEADER_BG)
            cell.grid(row=0, column=idx, sticky="nsew", padx=(0, 1), pady=(0, 1))
            lbl = tk.Label(
                cell,
                text=col["label"],
                bg=HEADER_BG,
                fg=HEADER_FG,
                font=("Segoe UI", 11, "bold"),
                pady=9,
                padx=6,
                anchor=col.get("anchor", "w")
            )
            lbl.pack(fill=tk.BOTH, expand=True)
            self.header_labels.append(lbl)

        action_col_idx = len(self.columns)
        act_cell = tk.Frame(self.header_frame, bg=HEADER_BG)
        act_cell.grid(row=0, column=action_col_idx, sticky="nsew", padx=(0, 1), pady=(0, 1))
        tk.Label(
            act_cell,
            text=self.action_header,
            bg=HEADER_BG,
            fg=HEADER_FG,
            font=("Segoe UI", 11, "bold"),
            pady=9,
            padx=6,
            anchor="center"
        ).pack(fill=tk.BOTH, expand=True)

        # Zonă derulabilă pentru rânduri
        body_wrapper = tk.Frame(self, bg=GRID_LINE_COLOR)
        body_wrapper.pack(fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(body_wrapper, bg=CARD_BG, highlightthickness=0, bd=0)
        self.scrollbar = ttk.Scrollbar(body_wrapper, orient="vertical", command=self.canvas.yview)
        self.rows_frame = tk.Frame(self.canvas, bg=GRID_LINE_COLOR)

        self.rows_window = self.canvas.create_window((0, 0), window=self.rows_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.rows_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.scrollbar.bind("<Configure>", self._on_scrollbar_configure)

        # Scroll cu rotița mouse-ului
        self.canvas.bind("<Enter>", self._bind_mousewheel)
        self.canvas.bind("<Leave>", self._unbind_mousewheel)

    def _on_scrollbar_configure(self, event):
        if event.width > 1:
            self.header_spacer.configure(width=event.width)

    def _on_canvas_configure(self, event):
        width = event.width
        if width <= 1:
            return
        self.canvas.itemconfig(self.rows_window, width=width)
        self._sync_column_widths(width)

    def _sync_column_widths(self, total_width):
        base_total = sum(col["width"] for col in self.columns)
        avail_for_data = max(total_width - self.action_width, base_total)
        scale = avail_for_data / base_total if base_total > 0 else 1.0

        col_widths = []
        used = 0
        for idx, col in enumerate(self.columns):
            if idx == len(self.columns) - 1:
                w = max(avail_for_data - used, 40)
            else:
                w = max(int(round(col["width"] * scale)), 40)
                used += w
            col_widths.append(w)

        self.current_col_widths = col_widths
        action_col_idx = len(self.columns)

        for idx, w in enumerate(col_widths):
            self.header_frame.grid_columnconfigure(idx, minsize=w, weight=0)
            self.rows_frame.grid_columnconfigure(idx, minsize=w, weight=0)
            wrap_w = max(w - 16, 20)
            self.header_labels[idx].configure(wraplength=wrap_w)
            for lbl in self.body_labels[idx]:
                lbl.configure(wraplength=wrap_w)

        self.header_frame.grid_columnconfigure(action_col_idx, minsize=self.action_width, weight=0)
        self.rows_frame.grid_columnconfigure(action_col_idx, minsize=self.action_width, weight=0)

    def _bind_mousewheel(self, _event):
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _unbind_mousewheel(self, _event):
        self.canvas.unbind_all("<MouseWheel>")

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def populate(self, rows_data, empty_message="Nu există înregistrări."):
        for widget in self.rows_frame.winfo_children():
            widget.destroy()
        self.body_labels = [[] for _ in self.columns]

        if not rows_data:
            self.rows_frame.configure(bg=CARD_BG)
            empty_lbl = tk.Label(
                self.rows_frame,
                text=empty_message,
                bg=CARD_BG,
                fg=TEXT_MUTED,
                font=("Segoe UI", 12, "italic"),
                pady=30
            )
            empty_lbl.grid(row=0, column=0, columnspan=len(self.columns) + 1, sticky="nsew")
        else:
            self.rows_frame.configure(bg=GRID_LINE_COLOR)
            action_col_idx = len(self.columns)

            for r_idx, row_item in enumerate(rows_data):
                row_bg = ROW_EVEN if r_idx % 2 == 0 else ROW_ODD
                values = row_item["values"]

                for c_idx, col in enumerate(self.columns):
                    cell = tk.Frame(self.rows_frame, bg=row_bg)
                    cell.grid(row=r_idx, column=c_idx, sticky="nsew", padx=(0, 1), pady=(0, 1))
                    col_w = self.current_col_widths[c_idx]
                    lbl = tk.Label(
                        cell,
                        text=str(values[c_idx]),
                        bg=row_bg,
                        fg=TEXT_DARK,
                        font=("Segoe UI", 11),
                        pady=8,
                        padx=6,
                        anchor=col.get("anchor", "w"),
                        wraplength=max(col_w - 16, 20),
                        justify="left"
                    )
                    lbl.pack(fill=tk.BOTH, expand=True)
                    self.body_labels[c_idx].append(lbl)

                # Celula cu butonul individual al rândului
                act_cell = tk.Frame(self.rows_frame, bg=row_bg)
                act_cell.grid(row=r_idx, column=action_col_idx, sticky="nsew", padx=(0, 1), pady=(0, 1))

                btn = tk.Button(
                    act_cell,
                    text=row_item["btn_text"],
                    command=row_item["btn_command"],
                    bg=row_item.get("btn_bg", SUCCESS_COLOR),
                    activebackground=row_item.get("btn_hover", SUCCESS_HOVER),
                    fg="#FFFFFF",
                    activeforeground="#FFFFFF",
                    font=("Segoe UI", 10, "bold"),
                    bd=0,
                    padx=10,
                    pady=5,
                    cursor="hand2"
                )
                btn.pack(pady=5, padx=8)

        current_w = self.canvas.winfo_width()
        if current_w > 1:
            self._sync_column_widths(current_w)


class CampusLostFoundGUI:
    def __init__(self, root, controller):
        self.root = root
        self.controller = controller
        self.root.title("Campus Lost & Found Express")
        self.root.geometry("1040x660")
        self.root.minsize(940, 580)
        self.root.configure(bg=BG_COLOR)

        self._configure_styles()

        self.container = tk.Frame(self.root, bg=BG_COLOR, padx=20, pady=15)
        self.container.pack(fill=tk.BOTH, expand=True)

        self.show_login_screen()

    def _configure_styles(self):
        self.style = ttk.Style()
        self.style.theme_use("clam")

        self.style.configure("TNotebook", background=BG_COLOR, borderwidth=0)
        self.style.configure(
            "TNotebook.Tab",
            background="#CBD5E1",
            foreground=TEXT_DARK,
            font=("Segoe UI", 11, "bold"),
            padding=(16, 8)
        )
        self.style.map(
            "TNotebook.Tab",
            background=[("selected", PRIMARY_COLOR)],
            foreground=[("selected", "#FFFFFF")]
        )
        self.style.configure("TCombobox", font=("Segoe UI", 12), padding=5)

    def clear_screen(self):
        for widget in self.container.winfo_children():
            widget.destroy()

    # =========================================================
    # ECRAN 1: LOGIN & ÎNREGISTRARE
    # =========================================================
    def show_login_screen(self):
        self.clear_screen()

        center_wrapper = tk.Frame(self.container, bg=BG_COLOR)
        center_wrapper.place(relx=0.5, rely=0.5, anchor="center")

        title_box = tk.Frame(center_wrapper, bg=BG_COLOR)
        title_box.pack(pady=(0, 18))

        badge = tk.Label(
            title_box,
            text="✦ BIROUL DE OBIECTE PIERDUTE AL CAMPUSULUI ✦",
            bg=BG_COLOR,
            fg=PRIMARY_COLOR,
            font=("Segoe UI", 10, "bold")
        )
        badge.pack()

        header = tk.Label(
            title_box,
            text="🎓 Campus Lost & Found Express",
            bg=BG_COLOR,
            fg="#0F172A",
            font=("Segoe UI", 24, "bold")
        )
        header.pack(pady=(4, 4))

        accent_line = tk.Frame(title_box, bg=PRIMARY_COLOR, width=140, height=4)
        accent_line.pack(pady=(2, 8))

        sub = tk.Label(
            title_box,
            text="Conectează-te sau creează un cont nou pentru a publica și recupera obiecte",
            bg=BG_COLOR,
            fg=TEXT_MUTED,
            font=("Segoe UI", 12)
        )
        sub.pack()

        card_border = tk.Frame(center_wrapper, bg=BORDER_COLOR, bd=1, relief="solid")
        card_border.pack(pady=5)

        notebook = ttk.Notebook(card_border)
        notebook.pack()

        # --- Tab 1: Autentificare (Login) ---
        login_tab = tk.Frame(notebook, bg=CARD_BG, padx=55, pady=28)
        notebook.add(login_tab, text="  Autentificare (Login)  ")

        tk.Label(
            login_tab, text="Nume utilizator", bg=CARD_BG, fg=TEXT_DARK, font=("Segoe UI", 12, "bold")
        ).pack(pady=(4, 6))
        self.login_user_entry = RoundedEntry(login_tab, width=300, height=42, bg_parent=CARD_BG)
        self.login_user_entry.pack(pady=(0, 14))

        tk.Label(
            login_tab, text="Parolă", bg=CARD_BG, fg=TEXT_DARK, font=("Segoe UI", 12, "bold")
        ).pack(pady=(4, 6))
        self.login_pass_entry = RoundedEntry(login_tab, width=300, height=42, show="●", bg_parent=CARD_BG)
        self.login_pass_entry.pack(pady=(0, 22))
        self.login_pass_entry.bind_return(self.handle_login)

        RoundedButton(
            login_tab,
            text="Intră în cont",
            command=self.handle_login,
            width=240,
            height=44,
            bg_parent=CARD_BG
        ).pack(pady=(4, 6))

        # --- Tab 2: Cont Nou (Register) ---
        reg_tab = tk.Frame(notebook, bg=CARD_BG, padx=55, pady=24)
        notebook.add(reg_tab, text="  Cont Nou (Register)  ")

        tk.Label(
            reg_tab, text="Nume utilizator", bg=CARD_BG, fg=TEXT_DARK, font=("Segoe UI", 12, "bold")
        ).pack(pady=(2, 5))
        self.reg_user_entry = RoundedEntry(reg_tab, width=300, height=40, bg_parent=CARD_BG)
        self.reg_user_entry.pack(pady=(0, 10))

        tk.Label(
            reg_tab, text="Email (pentru notificări)", bg=CARD_BG, fg=TEXT_DARK, font=("Segoe UI", 12, "bold")
        ).pack(pady=(2, 5))
        self.reg_email_entry = RoundedEntry(reg_tab, width=300, height=40, bg_parent=CARD_BG)
        self.reg_email_entry.pack(pady=(0, 10))

        tk.Label(
            reg_tab, text="Parolă", bg=CARD_BG, fg=TEXT_DARK, font=("Segoe UI", 12, "bold")
        ).pack(pady=(2, 5))
        self.reg_pass_entry = RoundedEntry(reg_tab, width=300, height=40, show="●", bg_parent=CARD_BG)
        self.reg_pass_entry.pack(pady=(0, 18))
        self.reg_pass_entry.bind_return(self.handle_register)

        RoundedButton(
            reg_tab,
            text="Creează cont",
            command=self.handle_register,
            width=240,
            height=44,
            bg_color=SUCCESS_COLOR,
            hover_color=SUCCESS_HOVER,
            bg_parent=CARD_BG
        ).pack(pady=(2, 4))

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

        top_bar = tk.Frame(self.container, bg=BG_COLOR)
        top_bar.pack(fill=tk.X, pady=(0, 12))

        tk.Label(
            top_bar,
            text=f"Bună: {user.username}",
            bg=BG_COLOR,
            fg=TEXT_DARK,
            font=("Segoe UI", 16, "bold")
        ).pack(side=tk.LEFT)

        RoundedButton(
            top_bar,
            text="Deconectare",
            command=self.handle_logout,
            width=145,
            height=38,
            bg_color=DANGER_COLOR,
            hover_color=DANGER_HOVER,
            font=("Segoe UI", 11, "bold"),
            bg_parent=BG_COLOR
        ).pack(side=tk.RIGHT)

        self.tabs = ttk.Notebook(self.container)
        self.tabs.pack(fill=tk.BOTH, expand=True)

        self.build_search_tab()
        self.build_publish_tab()
        self.build_alerts_tab()

        self.refresh_items_table()
        self.refresh_alerts_and_notifications()

        if unread_alerts:
            mesaje = "\n".join([f"• {row[1]}" for row in unread_alerts])
            messagebox.showinfo(
                f"Ai {len(unread_alerts)} alertă(e) nouă(i)!",
                f"Au fost publicate obiecte care corespund alertelor tale:\n\n{mesaje}"
            )

    def handle_logout(self):
        self.controller.logout_user()
        self.show_login_screen()

    # --- TAB 1: OBIECTE ACTIVE (CĂUTARE + BIFĂ INDIVIDUALĂ RECUPERAT) ---
    def build_search_tab(self):
        tab = tk.Frame(self.tabs, bg=BG_COLOR, padx=14, pady=14)
        self.tabs.add(tab, text="  Obiecte Active (Căutare)  ")

        filter_frame = tk.Frame(tab, bg=CARD_BG, padx=14, pady=12, highlightbackground=BORDER_COLOR, highlightthickness=1)
        filter_frame.pack(fill=tk.X, pady=(0, 12))

        tk.Label(
            filter_frame, text="Cuvânt-cheie:", bg=CARD_BG, fg=TEXT_DARK, font=("Segoe UI", 12, "bold")
        ).pack(side=tk.LEFT, padx=(0, 8))

        self.search_kw_entry = tk.Entry(filter_frame, width=22, font=("Segoe UI", 12), relief="solid", bd=1)
        self.search_kw_entry.pack(side=tk.LEFT, padx=(0, 18), ipady=4)
        self.search_kw_entry.bind("<Return>", lambda e: self.refresh_items_table())

        tk.Label(
            filter_frame, text="Categorie:", bg=CARD_BG, fg=TEXT_DARK, font=("Segoe UI", 12, "bold")
        ).pack(side=tk.LEFT, padx=(0, 8))

        self.search_cat_combo = ttk.Combobox(
            filter_frame, values=["Toate"] + CATEGORIES, state="readonly", width=16, font=("Segoe UI", 12)
        )
        self.search_cat_combo.set("Toate")
        self.search_cat_combo.pack(side=tk.LEFT, padx=(0, 18))

        RoundedButton(
            filter_frame,
            text="🔍 Caută / Actualizează",
            command=self.refresh_items_table,
            width=205,
            height=38,
            font=("Segoe UI", 11, "bold"),
            bg_parent=CARD_BG
        ).pack(side=tk.LEFT)

        columns = [
            {"key": "id", "label": "ID", "width": 55, "anchor": "center"},
            {"key": "title", "label": "Titlu Obiect", "width": 180, "anchor": "w"},
            {"key": "category", "label": "Categorie", "width": 120, "anchor": "w"},
            {"key": "location", "label": "Locație", "width": 145, "anchor": "w"},
            {"key": "reported_by", "label": "Publicat de", "width": 115, "anchor": "w"},
            {"key": "time_ago", "label": "Timp scurs", "width": 145, "anchor": "w"},
            {"key": "date_time", "label": "Data exactă", "width": 155, "anchor": "center"},
        ]
        self.items_table = BorderedGridTable(
            tab, columns=columns, action_header="Status Recuperare", action_width=155
        )
        self.items_table.pack(fill=tk.BOTH, expand=True)

    def refresh_items_table(self):
        kw = self.search_kw_entry.get()
        cat = self.search_cat_combo.get()
        items = self.controller.search_active_items(keyword=kw, category_filter=cat)

        rows_data = []
        for obj in items:
            rows_data.append({
                "values": (
                    obj.item_id,
                    obj.title,
                    obj.category,
                    obj.location,
                    obj.reported_by,
                    obj.time_ago,
                    obj.date_time,
                ),
                "btn_text": "☑ Recuperat",
                "btn_bg": SUCCESS_COLOR,
                "btn_hover": SUCCESS_HOVER,
                "btn_command": lambda iid=obj.item_id, ititle=obj.title: self.handle_recover_item(iid, ititle),
            })

        self.items_table.populate(
            rows_data,
            empty_message="Nu s-au găsit obiecte active pentru criteriile selectate."
        )

    def handle_recover_item(self, item_id, item_title):
        if messagebox.askyesno(
            "Confirmare recuperare",
            f"Bifezi obiectul '{item_title}' (ID {item_id}) ca fiind recuperat?"
        ):
            try:
                msg = self.controller.mark_as_recovered(item_id)
                messagebox.showinfo("Succes", msg)
                self.refresh_items_table()
            except ValueError as e:
                messagebox.showerror("Eroare", str(e))

    # --- TAB 2: PUBLICĂ OBIECT GĂSIT ---
    def build_publish_tab(self):
        tab = tk.Frame(self.tabs, bg=BG_COLOR)
        self.tabs.add(tab, text="  Publică Obiect Găsit  ")

        center_card = tk.Frame(
            tab, bg=CARD_BG, padx=55, pady=35,
            highlightbackground=BORDER_COLOR, highlightthickness=1
        )
        center_card.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            center_card,
            text="📢 Adaugă un obiect găsit în campus",
            bg=CARD_BG,
            fg=PRIMARY_COLOR,
            font=("Segoe UI", 17, "bold")
        ).pack(pady=(0, 6))

        tk.Label(
            center_card,
            text="Completează detaliile de mai jos pentru a ajuta proprietarul să îl găsească",
            bg=CARD_BG,
            fg=TEXT_MUTED,
            font=("Segoe UI", 11)
        ).pack(pady=(0, 22))

        tk.Label(
            center_card,
            text="Titlu obiect (ex. Chei, Portofel, Legitimație):",
            bg=CARD_BG,
            fg=TEXT_DARK,
            font=("Segoe UI", 13, "bold")
        ).pack(pady=(4, 6))
        self.pub_title_entry = RoundedEntry(
            center_card, width=360, height=44, bg_parent=CARD_BG, font=("Segoe UI", 13)
        )
        self.pub_title_entry.pack(pady=(0, 16))

        tk.Label(
            center_card,
            text="Categorie:",
            bg=CARD_BG,
            fg=TEXT_DARK,
            font=("Segoe UI", 13, "bold")
        ).pack(pady=(4, 6))
        self.pub_cat_combo = ttk.Combobox(
            center_card, values=CATEGORIES, width=30, font=("Segoe UI", 13), justify="center"
        )
        self.pub_cat_combo.set(CATEGORIES[0])
        self.pub_cat_combo.pack(pady=(0, 16), ipady=4)

        tk.Label(
            center_card,
            text="Locație preluare (ex. Sala A101, Cantină):",
            bg=CARD_BG,
            fg=TEXT_DARK,
            font=("Segoe UI", 13, "bold")
        ).pack(pady=(4, 6))
        self.pub_loc_entry = RoundedEntry(
            center_card, width=360, height=44, bg_parent=CARD_BG, font=("Segoe UI", 13)
        )
        self.pub_loc_entry.pack(pady=(0, 24))
        self.pub_loc_entry.bind_return(self.handle_publish_item)

        RoundedButton(
            center_card,
            text="Publică Obiectul",
            command=self.handle_publish_item,
            width=260,
            height=46,
            font=("Segoe UI", 13, "bold"),
            bg_parent=CARD_BG
        ).pack()

    def handle_publish_item(self):
        title = self.pub_title_entry.get()
        category = self.pub_cat_combo.get()
        location = self.pub_loc_entry.get()

        try:
            rezultat = self.controller.add_item(title, category, location)
            msg = f"Obiectul a fost publicat cu ID-ul: {rezultat['new_id']}."
            if rezultat["alerts"]:
                msg += "\n\nAlerte declanșate pentru utilizatorii:\n• " + "\n• ".join(rezultat["alerts"])

            messagebox.showinfo("Publicat cu succes", msg)

            self.pub_title_entry.delete(0, tk.END)
            self.pub_loc_entry.delete(0, tk.END)

            self.refresh_items_table()
            self.refresh_alerts_and_notifications()
            self.tabs.select(0)
        except ValueError as e:
            messagebox.showerror("Date invalide", str(e))

    # --- TAB 3: ALERTELE MELE ---
    def build_alerts_tab(self):
        tab = tk.Frame(self.tabs, bg=BG_COLOR, padx=14, pady=14)
        self.tabs.add(tab, text="  Alertele Mele  ")

        add_frame = tk.Frame(tab, bg=CARD_BG, padx=14, pady=12, highlightbackground=BORDER_COLOR, highlightthickness=1)
        add_frame.pack(fill=tk.X, pady=(0, 12))

        tk.Label(
            add_frame,
            text="Creează alertă:",
            bg=CARD_BG,
            fg=PRIMARY_COLOR,
            font=("Segoe UI", 12, "bold")
        ).pack(side=tk.LEFT, padx=(0, 12))

        tk.Label(
            add_frame, text="Cuvânt-cheie:", bg=CARD_BG, fg=TEXT_DARK, font=("Segoe UI", 12)
        ).pack(side=tk.LEFT, padx=(0, 6))
        self.alert_kw_entry = tk.Entry(add_frame, width=20, font=("Segoe UI", 12), relief="solid", bd=1)
        self.alert_kw_entry.pack(side=tk.LEFT, padx=(0, 16), ipady=4)

        tk.Label(
            add_frame, text="Categorie:", bg=CARD_BG, fg=TEXT_DARK, font=("Segoe UI", 12)
        ).pack(side=tk.LEFT, padx=(0, 6))
        self.alert_cat_combo = ttk.Combobox(
            add_frame, values=["Toate"] + CATEGORIES, state="readonly", width=15, font=("Segoe UI", 12)
        )
        self.alert_cat_combo.set("Toate")
        self.alert_cat_combo.pack(side=tk.LEFT, padx=(0, 18))

        RoundedButton(
            add_frame,
            text="🔔 Activează Alertă",
            command=self.handle_add_alert,
            width=215,
            height=40,
            bg_color=PRIMARY_COLOR,
            hover_color=PRIMARY_HOVER,
            font=("Segoe UI", 11, "bold"),
            bg_parent=CARD_BG
        ).pack(side=tk.LEFT)

        split = tk.Frame(tab, bg=BG_COLOR)
        split.pack(fill=tk.BOTH, expand=True)

        # Stânga: Alerte active
        left_frame = tk.Frame(split, bg=CARD_BG, padx=10, pady=10, highlightbackground=BORDER_COLOR, highlightthickness=1)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 7))

        tk.Label(
            left_frame,
            text="Alerte active",
            bg=CARD_BG,
            fg=TEXT_DARK,
            font=("Segoe UI", 13, "bold")
        ).pack(anchor="w", pady=(0, 8))

        alert_columns = [
            {"key": "id", "label": "ID", "width": 50, "anchor": "center"},
            {"key": "keyword", "label": "Cuvânt-cheie", "width": 140, "anchor": "w"},
            {"key": "category", "label": "Categorie", "width": 125, "anchor": "w"},
        ]
        self.alerts_table = BorderedGridTable(
            left_frame, columns=alert_columns, action_header="Ștergere", action_width=115
        )
        self.alerts_table.pack(fill=tk.BOTH, expand=True)

        # Dreapta: Notificări primite
        right_frame = tk.Frame(split, bg=CARD_BG, padx=10, pady=10, highlightbackground=BORDER_COLOR, highlightthickness=1)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(7, 0))

        notif_header = tk.Frame(right_frame, bg=CARD_BG)
        notif_header.pack(fill=tk.X, pady=(0, 8))

        tk.Label(
            notif_header,
            text="Notificări primite",
            bg=CARD_BG,
            fg=TEXT_DARK,
            font=("Segoe UI", 13, "bold")
        ).pack(side=tk.LEFT)

        tk.Button(
            notif_header,
            text="✔ Marchează toate ca citite",
            command=self.handle_mark_read,
            bg="#E2E8F0",
            fg=TEXT_DARK,
            font=("Segoe UI", 10, "bold"),
            bd=0,
            padx=10,
            pady=4,
            cursor="hand2"
        ).pack(side=tk.RIGHT)

        self.notif_listbox = tk.Listbox(
            right_frame,
            font=("Segoe UI", 11),
            bg="#F8FAFC",
            fg=TEXT_DARK,
            relief="solid",
            bd=1,
            selectbackground=PRIMARY_COLOR
        )
        self.notif_listbox.pack(fill=tk.BOTH, expand=True)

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

    def handle_delete_alert(self, alert_id):
        if messagebox.askyesno("Confirmare", f"Ștergi alerta cu ID-ul {alert_id}?"):
            self.controller.remove_my_alert(alert_id)
            self.refresh_alerts_and_notifications()

    def handle_mark_read(self):
        self.controller.mark_notifications_as_read()
        self.refresh_alerts_and_notifications()

    def refresh_alerts_and_notifications(self):
        alerts = self.controller.get_my_alerts()
        rows_data = []
        for aid, kw, cat in alerts:
            rows_data.append({
                "values": (aid, kw or "-", cat or "Orice"),
                "btn_text": "✖ Șterge",
                "btn_bg": DANGER_COLOR,
                "btn_hover": DANGER_HOVER,
                "btn_command": lambda alert_id=aid: self.handle_delete_alert(alert_id),
            })

        self.alerts_table.populate(rows_data, empty_message="Nu ai alerte active momentan.")

        self.notif_listbox.delete(0, tk.END)
        notifs = self.controller.get_my_notifications()
        if not notifs:
            self.notif_listbox.insert(tk.END, "Nu ai notificări momentan.")
        else:
            for nid, msg, created_at, is_read in notifs:
                prefix = "🔔 [NOU] " if is_read == 0 else "✓ [Citit] "
                self.notif_listbox.insert(tk.END, f"{prefix}{msg}")