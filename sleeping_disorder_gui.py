import tkinter as tk
from tkinter import messagebox, ttk
import sqlite3, webbrowser
from PIL import Image, ImageTk

# -------------------- DATABASE SETUP --------------------

conn = sqlite3.connect("sleep_disorder.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
id INTEGER PRIMARY KEY AUTOINCREMENT,
firstname TEXT,
lastname TEXT,
email TEXT UNIQUE,
password TEXT,
approved INTEGER DEFAULT 0,
role TEXT DEFAULT 'user'
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS user_activity(
id INTEGER PRIMARY KEY AUTOINCREMENT,
user_email TEXT,
activity TEXT,
timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

conn.commit()

current_user = {"email": None, "firstname": None, "lastname": None}

# -------------------- LOGGING FUNCTION --------------------

def log_activity(user_email, activity):
    try:
        cursor.execute(
            "INSERT INTO user_activity(user_email, activity) VALUES (?, ?)",
            (user_email if user_email else "Unknown", activity)
        )
        conn.commit()
    except Exception as e:
        print("Logging error:", e)

# -------------------- MAIN WINDOW --------------------

root = tk.Tk()
root.title("Sleep Disorder Diagnosis System")
root.state('zoomed')
root.configure(bg="navyblue")

frames = {}

# -------------------- NAVBAR --------------------

def add_navbar(frame, buttons):
    bar = tk.Frame(frame, bg="#000080", height=50)
    bar.pack(fill="x", side="top")
    bar.lift()

    for text, cmd in buttons:
        tk.Button(
            bar,
            text=text,
            command=cmd,
            bg="#000080",
            fg="white",
            font=("Arial", 12, "bold"),
            padx=28,
            pady=10,
            relief="flat",
            bd=0
        ).pack(side="right", padx=10)

    return bar

# -------------------- BACKGROUND SETUP FUNCTION --------------------

def set_background(frame, img_path=None):
    if img_path:
        try:
            bg_image = Image.open(img_path)
            screen_w = root.winfo_screenwidth()
            screen_h = root.winfo_screenheight()
            bg_image = bg_image.resize((screen_w, screen_h), Image.Resampling.LANCZOS)
            bg_photo = ImageTk.PhotoImage(bg_image)

            bg_label = tk.Label(frame, image=bg_photo)
            bg_label.image = bg_photo
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
            bg_label.lower()

        except Exception as e:
            print("Background Error:", e)
            tk.Label(frame, text="Background Image Not Found", fg="red", bg="white").pack()

    else:
        frame.configure(bg="white")

# -------------------- PATHS --------------------

home_img_path = r"C:\Users\Jyothi\Downloads\picture.png"
other_pages_img_path = r"C:\Users\Jyothi\Downloads\pic2.jpg"

# -------------------- FRAME CREATION --------------------

def create_frame(name):
    frame = tk.Frame(root, bg="white")
    frames[name] = frame
    return frame

def show_frame(name):
    for f in frames.values():
        f.pack_forget()
    frames[name].pack(fill="both", expand=True)

# =================================================================
# HOME PAGE
# =================================================================

home_frame = create_frame("home")
set_background(home_frame, img_path=home_img_path)

add_navbar(home_frame, [
    ("Login", lambda: show_frame("user_login")),
    ("Register", lambda: show_frame("user_register"))
])

title = tk.Label(
    home_frame,
    text="Sleep Disorder Diagnosis System",
    font=("Helvetica", 40, "bold"),
    fg="white",
    bg="#00BFFF"
)
title.pack(pady=50)

frames["home"] = home_frame

# =================================================================
# CHOICE PAGE
# =================================================================

choice_frame = create_frame("home_choice")
set_background(choice_frame, img_path=other_pages_img_path)

add_navbar(choice_frame, [("Home", lambda: show_frame("home"))])

tk.Label(
    choice_frame,
    text="Proceed using the menu above",
    font=("Helvetica", 28, "bold"),
    bg="white",
    fg="#6d28d9"
).pack(pady=150)

frames["home_choice"] = choice_frame

# =================================================================
# REGISTER PAGE
# =================================================================

register_frame = create_frame("user_register")
set_background(register_frame, img_path=other_pages_img_path)

add_navbar(register_frame, [
    ("Home", lambda: show_frame("home")),
    ("Login", lambda: show_frame("user_login"))
])

reg_box = tk.Frame(register_frame, bg="white", bd=5, relief="ridge")
reg_box.place(relx=0.5, rely=0.40, anchor="center")

tk.Label(reg_box, text="Registration", font=("Helvetica", 22, "bold"), bg="white").grid(row=0, column=0, columnspan=2, pady=20)

style_font = ("Calibri", 14)

def create_entry(master, label_text, row, col, show=None):
    tk.Label(master, text=label_text, bg="white", font=style_font).grid(row=row, column=col, pady=8, padx=10, sticky="e")
    e = tk.Entry(master, width=30, font=style_font, show=show, bd=2, relief="groove")
    e.grid(row=row, column=col+1, pady=8, padx=10)
    return e

fname_entry = create_entry(reg_box, "First Name:", 1, 0)
lname_entry = create_entry(reg_box, "Last Name:", 2, 0)
email_entry = create_entry(reg_box, "Email:", 3, 0)

# Gender
tk.Label(reg_box, text="Gender:", bg="white", font=style_font).grid(row=4, column=0, pady=8, padx=10, sticky="e")
gender_var = tk.StringVar()
gender_box = ttk.Combobox(reg_box, textvariable=gender_var, values=["Male", "Female", "Other"], width=27, state="readonly", font=style_font)
gender_box.current(0)
gender_box.grid(row=4, column=1, pady=8, padx=10)

password_entry = create_entry(reg_box, "Password:", 5, 0)
repassword_entry = create_entry(reg_box, "Re-enter Password:", 6, 0, show="")

def register_user():
    fn = fname_entry.get().strip()
    ln = lname_entry.get().strip()
    em = email_entry.get().strip()
    pw = password_entry.get().strip()
    repw = repassword_entry.get().strip()

    if fn == "admin" and ln == "admin123" and em == "admin123@gmail.com" and pw == "2223":
        messagebox.showinfo("Admin Detected", "Welcome Admin!")
        show_frame("admin_dashboard")
        return

    if not fn or not ln or not em or not pw:
        messagebox.showwarning("Error", "All fields required!")
        return

    if pw != repw:
        messagebox.showerror("Error", "Passwords do not match!")
        return

    try:
        cursor.execute("INSERT INTO users(firstname,lastname,email,password,approved,role) VALUES (?,?,?,?,0,'user')",
                       (fn, ln, em, pw))
        conn.commit()
        messagebox.showinfo("Registered", "Wait for admin approval.")
        show_frame("user_login")

    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "Email already exists!")

tk.Button(
    reg_box, text="Register",
    bg="#000080", fg="white",
    font=("Helvetica", 14, "bold"),
    width=20,
    command=register_user
).grid(row=7, column=0, columnspan=2, pady=15)

frames["user_register"] = register_frame

# =================================================================
# LOGIN PAGE
# =================================================================

login_frame = create_frame("user_login")
set_background(login_frame, img_path=other_pages_img_path)

add_navbar(login_frame, [
    ("Home", lambda: show_frame("home")),
    ("Register", lambda: show_frame("user_register"))
])

login_box = tk.Frame(login_frame, bg="white", bd=4, relief="ridge")
login_box.place(relx=0.5, rely=0.35, anchor="center")

tk.Label(login_box, text="Login", font=("Helvetica", 22, "bold"), bg="white").grid(row=0, column=0, columnspan=2, pady=20)

login_email = create_entry(login_box, "Email:", 1, 0)
login_password = create_entry(login_box, "Password:", 2, 0, show="*")

def login_user():
    em = login_email.get().strip()
    pw = login_password.get().strip()

    if em == "admin123@gmail.com" and pw == "2223":
        show_frame("admin_dashboard")
        return

    cursor.execute("SELECT * FROM users WHERE email=? AND password=?", (em, pw))
    user = cursor.fetchone()

    if not user:
        messagebox.showerror("Error", "Invalid login.")
        return

    if user[5] == 0:
        messagebox.showwarning("Not Approved", "Admin approval pending.")
        return

    current_user["email"] = user[3]
    show_frame("user_dashboard")

tk.Button(
    login_box, text="Login",
    bg="#000080", fg="white",
    font=("Arial", 14, "bold"),
    command=login_user
).grid(row=3, column=0, columnspan=2, pady=20)

frames["user_login"] = login_frame

# =================================================================
# USER DASHBOARD
# =================================================================

user_frame = create_frame("user_dashboard")
set_background(user_frame, img_path=other_pages_img_path)

add_navbar(user_frame, [
    ("Home", lambda: show_frame("home")),
    ("Logout", lambda: show_frame("home"))
])

tk.Label(
    user_frame,
    text="User Dashboard",
    font=("Helvetica", 32, "bold"),
    fg="#6d28d9",
    bg="white"
).pack(pady=80)

def open_prediction():
    webbrowser.open("http://127.0.0.1:5000")

tk.Button(
    user_frame, text="Predict Sleep Disorder",
    bg="#6d28d9", fg="white",
    font=("Arial", 16),
    width=25,
    command=open_prediction
).pack(pady=20)

frames["user_dashboard"] = user_frame

# =================================================================
# ADMIN DASHBOARD
# =================================================================

admin_frame = create_frame("admin_dashboard")
set_background(admin_frame, img_path=other_pages_img_path)

add_navbar(admin_frame, [
    ("Logout", lambda: show_frame("home")),
    ("View Reports", lambda: open_reports())
])

tk.Label(
    admin_frame,
    text="Admin Dashboard",
    font=("Helvetica", 32, "bold"),
    fg="#6d28d9",
    bg="white"
).pack(pady=20)

main_admin_box = tk.Frame(admin_frame, bg="white", bd=5)
main_admin_box.pack(pady=10, padx=40, fill="both", expand=True)

tk.Label(
    main_admin_box,
    text="User Management (CRUD + Role Toggle)",
    font=("Helvetica", 18, "bold"),
    bg="white"
).pack(pady=10)

cols = ("ID", "First Name", "Last Name", "Email", "Approved", "Role")

tree = ttk.Treeview(main_admin_box, columns=cols, show="headings", height=10)

for c in cols:
    tree.heading(c, text=c)
    tree.column(c, width=150)

tree.pack(pady=10, padx=20, fill="x")

def refresh_users():
    for row in tree.get_children():
        tree.delete(row)

    cursor.execute("SELECT id, firstname, lastname, email, approved, role FROM users")

    for row in cursor.fetchall():
        tree.insert("", "end", values=row)

refresh_users()

btn_frame = tk.Frame(main_admin_box, bg="white")
btn_frame.pack(pady=10)

tk.Button(btn_frame, text="Refresh", bg="#6d28d9", fg="white", command=refresh_users).pack(side="left", padx=5)

# ADD USER
def add_user():
    win = tk.Toplevel(root)
    win.title("Add User")
    win.geometry("400x350")

    tk.Label(win, text="Add New User", font=("Helvetica", 16, "bold")).pack(pady=10)

    fn = tk.Entry(win)
    ln = tk.Entry(win)
    em = tk.Entry(win)
    pw = tk.Entry(win, show="*")

    tk.Label(win, text="First Name").pack(); fn.pack(pady=5)
    tk.Label(win, text="Last Name").pack(); ln.pack(pady=5)
    tk.Label(win, text="Email").pack(); em.pack(pady=5)
    tk.Label(win, text="Password").pack(); pw.pack(pady=5)

    def save():
        cursor.execute("INSERT INTO users(firstname, lastname, email, password, approved, role) VALUES (?,?,?,?,1,'user')",
                       (fn.get(), ln.get(), em.get(), pw.get()))
        conn.commit()
        refresh_users()
        win.destroy()

    tk.Button(win, text="Save", bg="#6d28d9", fg="white", command=save).pack(pady=10)

# APPROVE USER
def approve_user():
    sel = tree.selection()
    if not sel:
        return
    uid = tree.item(sel[0])["values"][0]
    cursor.execute("UPDATE users SET approved=1 WHERE id=?", (uid,))
    conn.commit()
    refresh_users()

# REMOVE USER
def remove_user():
    sel = tree.selection()
    if not sel:
        return
    uid = tree.item(sel[0])["values"][0]
    cursor.execute("DELETE FROM users WHERE id=?", (uid,))
    conn.commit()
    refresh_users()

# NEW ✔ TOGGLE ROLE BUTTON
def toggle_role():
    sel = tree.selection()
    if not sel:
        messagebox.showwarning("Select User", "Please select a user to toggle role.")
        return

    uid, fname, lname, email, approved, role = tree.item(sel[0])["values"]

    new_role = "admin" if role == "user" else "user"

    cursor.execute("UPDATE users SET role=? WHERE id=?", (new_role, uid))
    conn.commit()

    messagebox.showinfo("Success", f"Role changed to: {new_role}")
    refresh_users()

tk.Button(btn_frame, text="Add", bg="#10b981", fg="white", command=add_user).pack(side="left", padx=5)
tk.Button(btn_frame, text="Approve", bg="#2563eb", fg="white", command=approve_user).pack(side="left", padx=5)
tk.Button(btn_frame, text="Remove", bg="#ef4444", fg="white", command=remove_user).pack(side="left", padx=5)

# ⭐ NEW BUTTON
tk.Button(btn_frame, text="Toggle Role", bg="#f59e0b", fg="white",
          command=toggle_role).pack(side="left", padx=5)

# -------------------- REPORTS --------------------

def open_reports():
    win = tk.Toplevel(root)
    win.title("User Activity Report")
    win.geometry("900x500")

    tk.Label(win, text="User Activity Logs", font=("Helvetica", 22, "bold")).pack(pady=10)

    cols = ("ID", "Email", "Activity", "Timestamp")
    log_tree = ttk.Treeview(win, columns=cols, show="headings", height=20)

    for c in cols:
        log_tree.heading(c, text=c)
        log_tree.column(c, width=200)

    log_tree.pack(fill="both", expand=True)

    cursor.execute("SELECT * FROM user_activity ORDER BY id DESC")

    for row in cursor.fetchall():
        log_tree.insert("", "end", values=row)

frames["admin_dashboard"] = admin_frame

# -------------------- START APP --------------------

show_frame("home")
root.mainloop()
