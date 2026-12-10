# Campus Lost & Found Express

## 1. Descrierea proiectului

**Campus Lost & Found Express** este o aplicație desktop dezvoltată în Python, concepută pentru centralizarea, gestionarea și recuperarea rapidă a obiectelor pierdute sau găsite într-un campus universitar.

Aplicația este proiectată pe o arhitectură modulară orientată pe obiecte (**OOP**), bazată pe design pattern-ul **Command**, care separă complet interfața grafică de logica de afaceri și de stratul de persistență a datelor:
* **Interfața grafică (GUI):** Realizată cu biblioteca standard **`tkinter`**, utilizând componente vizuale personalizate (câmpuri și butoane cu colțuri rotunjite, tabele delimitate pe celule cu butoane individuale pe fiecare rând).
* **Coordonarea aplicației:** Gestionată de clasa centrală `CampusLostFoundController`, care intermediază toate cererile dintre interfață și acțiunile asupra bazei de date.
* **Persistența datelor:** Bază de date relațională locală **SQLite** (`campus_lf.db`), cu creare și migrare automată a tabelelor la pornire.
* **Sincronizarea timpului:** Preluarea datei și orei exacte pentru fusul orar `Europe/Bucharest` printr-un API REST extern (`time.now`) folosind pachetul **`requests`**, cu mecanism automat de rezervă (*fallback*) pe ceasul local în lipsa conexiunii la internet.

---

## 2. Structura proiectului
```text
campus-lost-found-express/
├── main.py                    # Punctul de intrare în aplicație (inițializează DB și pornește GUI)
├── gui_app.py                 # Interfața grafică completă (Login/Register, Căutare, Publicare, Alerte)
├── app_controller.py          # Coordonatorul central (CampusLostFoundController)
├── db_init.py                 # Crearea și migrarea automată a tabelelor SQLite
├── auth_action.py             # Înregistrare, autentificare și criptare parole (SHA-256)
├── add_item_action.py         # Validarea și salvarea obiectelor găsite în baza de date
├── search_items_action.py     # Căutarea și filtrarea obiectelor active + calcul timp scurs
├── update_status_action.py    # Actualizarea statusului unui obiect în „Recuperat”
├── alert_manager_action.py    # Gestionarea abonamentelor de alertă și livrarea notificărilor
├── user_model.py              # Modelul de date pentru utilizator
├── item_model.py              # Modelul de date pentru obiectele găsite
├── datetime_service.py        # Serviciul de preluare și normalizare a orei din API extern
├── time_calculator.py         # Calculul diferenței de timp în limbaj natural
├── incarca_txt.py             # Script utilitar pentru popularea bazei de date din fișiere .txt
├── utilizatori.txt            # Date de test pentru utilizatori (25 de conturi)
├── obiecte.txt                # Date de test pentru obiecte (75 de înregistrări)
├── pyproject.toml             # Configurația proiectului și dependențele externe
└── uv.lock                    # Blocarea versiunilor exacte ale pachetelor Python
```

## 3. Instrucțiuni complete de rulare

### Cerințe preliminare
* **Python 3.10+** instalat pe sistem (compatibil inclusiv cu Python 3.14).
* Conexiune la internet (opțională, recomandată pentru sincronizarea orei prin API-ul `time.now`; în mod offline aplicația folosește automat ora locală a sistemului).

### Pasul 1: Descărcarea proiectului
Clonează depozitul de pe GitHub și deschide folderul în **PyCharm** (sau într-un terminal):
```bash
git clone [https://github.com/mariaciurea09/campus-lost-found-express.git](https://github.com/mariaciurea09/campus-lost-found-express.git)
cd campus-lost-found-express
```

### Pasul 2: Configurarea mediului virtual și instalarea dependențelor
Proiectul utilizează singura dependență externă **`requests`** (restul modulelor – `tkinter`, `sqlite3`, `hashlib`, `datetime`, `os` – fac parte din biblioteca standard Python). Alege una dintre următoarele metode:

* **Varianta A — Folosind `uv` (recomandat, folosește `pyproject.toml` și `uv.lock`):**
  ```bash
  uv sync
  ```
* **Varianta B — Folosind `pip` în terminal:**
  ```bash
  python -m pip install requests
  ```
  *(Dacă mediul virtual `.venv` nu este activat în terminal pe Windows, rulează: `.\.venv\Scripts\python.exe -m pip install requests`)*
* **Varianta C — Direct din interfața PyCharm:**
  1. Mergi la **File → Settings → Project → Python Interpreter**.
  2. Apasă butonul **`+`**, caută **`requests`** și apasă **Install Package**.

### Pasul 3: Popularea bazei de date cu date de test (opțional)
Pentru a încărca cei 25 de utilizatori din `utilizatori.txt` și cele 75 de obiecte din `obiecte.txt` în baza de date `campus_lf.db`, rulează scriptul de import:
```bash
python incarca_txt.py
```
*(În PyCharm: click dreapta pe **`incarca_txt.py` → Run 'incarca_txt'**.)*

### Pasul 4: Pornirea aplicației
Rulează punctul principal de intrare al aplicației:
```bash
python main.py
```
*(În PyCharm: click dreapta pe **`main.py` → Run 'main'**.)*

La prima pornire, sistemul creează automat fișierul **`campus_lf.db`** (dacă nu există deja) împreună cu toate tabelele necesare și deschide fereastra de autentificare.

### Pasul 5: Conturi de test disponibile
Dacă ai rulat pasul de populare (`incarca_txt.py`), te poți autentifica imediat folosind oricare dintre conturile predefinite (sau îți poți crea un cont nou din tab-ul **Cont Nou (Register)**):
* **Utilizator:** `maria` | **Parolă:** `maria1234`
* **Utilizator:** `larisa` | **Parolă:** `larisa1234`
* **Utilizator:** `andrei` | **Parolă:** `andrei1234`

---

## 4. Funcționalități implementate (detaliat)

### 4.1. Arhitectura modulară și inițializarea bazei de date (`app_controller.py`, `db_init.py`)
* **Separarea responsabilităților prin Command Pattern:** Interfața grafică nu conține interogări SQL și nu apelează direct servicii externe. Orice acțiune a utilizatorului este transmisă către `CampusLostFoundController`, care verifică starea sesiunii curente și delegă operația către clasa de comandă corespunzătoare (`AuthAction`, `AddItemAction`, `SearchItemsAction`, `UpdateStatusAction`, `AlertManagerAction`).
* **Crearea și migrarea automată a schemei SQLite (`DatabaseInitializer`):** La inițializarea sistemului se generează automat cele 4 tabele relaționale:
  * `users` (`id`, `username`, `email`, `password_hash`) – stochează conturile utilizatorilor;
  * `items` (`id`, `title`, `category`, `location`, `date_time`, `status`, `reported_by`) – stochează obiectele găsite;
  * `alerts` (`id`, `user_id`, `keyword`, `category`, `contact`) – stochează regulile de monitorizare ale utilizatorilor;
  * `notifications` (`id`, `user_id`, `message`, `created_at`, `is_read`) – stochează notificările generate la apariția obiectelor potrivite.
* **Migrare sigură fără pierdere de date:** `db_init.py` inspectează structura existentă a tabelelor folosind `PRAGMA table_info(...)` și actualizează automat coloanele lipsă fără a șterge înregistrările deja salvate.

### 4.2. Autentificarea, înregistrarea și securitatea conturilor (`auth_action.py`, `user_model.py`)
* **Crearea conturilor noi (`register`):** Validează completarea tuturor câmpurilor (`username`, `email`, `password`), impune o lungime minimă de 4 caractere pentru parolă și previne crearea conturilor duplicate prin constrângerea `UNIQUE` pe numele de utilizator.
* **Criptarea parolelor cu SHA-256:** Parolele nu sunt salvate niciodată în format text clar în baza de date; înainte de inserare, sunt convertite într-un digest hexazecimal de 64 de caractere folosind algoritmul **SHA-256** (`hashlib.sha256`).
* **Controlul sesiunii (`login` / `logout`):** La autentificare, credențialele sunt verificate în baza de date, utilizatorul activ (`UserModel`) este reținut în `controller.current_user`, iar accesul la funcțiile de publicare, căutare, recuperare și alerte este permis doar utilizatorilor autentificați.

### 4.3. Publicarea obiectelor găsite (`add_item_action.py`, `item_model.py`)
* **Validarea datelor introduse:** Sistemul verifică să nu existe câmpuri goale pentru titlu, categorie sau locația preluării înainte de a efectua inserarea în SQLite.
* **Asocierea automată cu autorul și starea inițială:** Fiecare obiect este încapsulat într-o instanță `ItemModel`, primește implicit statusul `'Activ'`, este asociat cu numele utilizatorului autentificat (`reported_by`) și primește un ID unic generat automat (`cursor.lastrowid`).

### 4.4. Sincronizarea orei prin API extern și calculul timpului relativ (`datetime_service.py`, `time_calculator.py`)
* **Preluarea orei exacte din API (`DateTimeService`):** Interoghează endpoint-ul `https://time.now/developer/api/time?timezone=Europe%2FBucharest` (cu `timeout=5` secunde) pentru a obține ora oficială a României. Răspunsul brut în format ISO 8601 este normalizat în formatul standard `YYYY-MM-DD HH:MM:SS`.
* **Mecanism automat de rezervă (Fallback):** Dacă conexiunea la internet lipsește sau API-ul nu răspunde (`requests.RequestException`), serviciul comută transparent pe ora locală a sistemului (`datetime.now()`), garantând funcționarea neîntreruptă a aplicației.
* **Calculul timpului scurs (`TimeCalculator`):** La fiecare afișare a listei de obiecte active, timestamp-ul salvat la publicare este comparat cu ora curentă preluată din API, iar diferența este convertită într-un format ușor de citit (ex. *„acum câteva secunde”*, *„acum 15 minute”*, *„acum 3 ore”*, *„acum 2 zile”*, *„acum o lună”*).

### 4.5. Căutarea, filtrarea și marcarea obiectelor recuperate (`search_items_action.py`, `update_status_action.py`)
* **Filtrare dinamică în SQLite:** `SearchItemsAction` selectează exclusiv obiectele cu `status = 'Activ'`, permițând căutarea combinată după cuvânt-cheie în titlu (`LIKE %keyword%`) și filtrarea după categorie (`Electronice`, `Accesorii`, `Acte`, `Chei`, `Bagaje`, `Îmbrăcăminte`, `Altele` sau `Toate`).
* **Actualizarea individuală a statusului:** Prin `UpdateStatusAction`, fiecare obiect activ poate fi marcat individual drept `'Recuperat'` (`UPDATE items SET status = ? WHERE id = ?`). După confirmarea utilizatorului, obiectul este eliminat imediat din lista obiectelor active.

### 4.6. Sistemul de alerte și notificări automate (`alert_manager_action.py`)
* **Abonamente personalizate (`create_alert`, `delete_alert`):** Utilizatorii își pot defini una sau mai multe reguli de alertă bazate pe cuvânt-cheie, categorie sau combinația acestora, salvate în tabelul `alerts` cu legătură către `user_id` și adresa de email a utilizatorului.
* **Declanșare automată la publicarea unui obiect (`trigger_alerts`):** Ori de câte ori un utilizator publică un obiect nou, sistemul verifică toate regulile active din `alerts` (potrivire *case-insensitive* pe categorie sau pe prezența cuvântului-cheie în titlu) și generează automat înregistrări în tabelul `notifications` (`is_read = 0`) pentru toți utilizatorii abonați.
* **Alerte pop-up la autentificare și panou de notificări:** Dacă un utilizator are notificări necitite în momentul conectării, aplicația afișează imediat o fereastră pop-up informativă cu obiectele găsite. În tab-ul *Alertele Mele*, utilizatorul poate vizualiza istoricul notificărilor (`[NOU]` / `[Citit]`), le poate marca pe toate ca citite (`mark_all_read`) și își poate șterge individual abonamentele active.

### 4.7. Interfața grafică personalizată și importul din fișiere text (`gui_app.py`, `incarca_txt.py`)
* **Componente vizuale personalizate în `tkinter`:**
  * `RoundedEntry` și `RoundedButton` – câmpuri de introducere și butoane cu colțuri rotunjite și efecte vizuale la focalizare/*hover*;
  * `BorderedGridTable` – tabel personalizat cu linii de despărțire verticale și orizontale aliniate între antet și rânduri, derulare cu rotița mouse-ului și coloană dedicată de acțiuni individuale pe fiecare rând (`☑ Recuperat` pentru obiecte, `✖ Șterge` pentru alerte).
* **Organizare pe 3 secțiuni principale:**
  1. **Obiecte Active (Căutare):** Bară de filtrare după cuvânt-cheie și categorie + tabelul complet al obiectelor active cu autorul, timpul scurs și buton individual de recuperare.
  2. **Publică Obiect Găsit:** Formular centrat pentru înregistrarea rapidă a unui obiect nou.
  3. **Alertele Mele:** Formular de activare a alertelor (`🔔 Activează Alertă`), tabelul cu *Alerte active* și lista de *Notificări primite*.
* **Import automat de date (`incarca_txt.py`):** Script autonom care determină calea absolută a directorului proiectului (`os.path.abspath(__file__)`), citește fișierele `utilizatori.txt` și `obiecte.txt` în codare UTF-8, criptează parolele utilizatorilor, evită duplicarea înregistrărilor și populează baza de date `campus_lf.db`.
