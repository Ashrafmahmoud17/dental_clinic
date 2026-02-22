import tkinter as tk
from tkinter import messagebox
from db import create_connection

# استيراد ملفاتك البرمجية
import patients
import appointments
import visits
import history_of_patients
import payments

# ---------------- LOGIN FUNCTION (Connected to DB) ---------------- #

def login():
    username = entry_user.get()
    password = entry_pass.get()

    try:
        conn = create_connection()
        cur = conn.cursor()
        # التأكد من صحة اسم الجدول والأعمدة في قاعدة بياناتك
        cur.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        row = cur.fetchone()
        conn.close()

        if row:
            messagebox.showinfo("Success", "Welcome to Dental Clinic System")
            root.withdraw()
            open_dashboard()
        else:
            messagebox.showerror("Error", "Invalid username or password")
    except Exception as e:
        messagebox.showerror("Database Error", f"Error: {str(e)}")

# ---------------- DASHBOARD UI (Sidebar Design) ---------------- #

def open_dashboard():
    dash = tk.Toplevel()
    dash.title("Dental Clinic System - Dashboard")
    dash.state('zoomed')
    dash.configure(bg="#f1f5f9")

    # --- Sidebar ---
    sidebar = tk.Frame(dash, bg="#1e293b", width=260)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    # Logo Area
    logo_frame = tk.Frame(sidebar, bg="#1e293b", pady=30)
    logo_frame.pack(fill="x")
    tk.Label(logo_frame, text="🦷 DENTAL", font=("Segoe UI", 20, "bold"), bg="#1e293b", fg="#38bdf8").pack()
    tk.Label(logo_frame, text="MANAGEMENT", font=("Segoe UI", 8, "bold"), bg="#1e293b", fg="#94a3b8").pack()

    # Navigation Buttons
    def create_nav_btn(text, icon, command):
        btn = tk.Button(sidebar, text=f"  {icon}  {text}", font=("Segoe UI", 11, "bold"),
                        bg="#1e293b", fg="#f1f5f9", bd=0, cursor="hand2", 
                        activebackground="#334155", activeforeground="#38bdf8",
                        anchor="w", padx=30, pady=15, command=command)
        btn.pack(fill="x")
        btn.bind("<Enter>", lambda e: btn.config(bg="#334155"))
        btn.bind("<Leave>", lambda e: btn.config(bg="#1e293b"))

    tk.Frame(sidebar, height=10, bg="#1e293b").pack()
    
    create_nav_btn("Patients", "👥", lambda: patients.open_patient_window(dash))
    create_nav_btn("Appointments", "📅", lambda: appointments.open_appointments_window(dash))
    create_nav_btn("Visits", "🏥", lambda: visits.open_visits_window(dash))
    create_nav_btn("Patient History", "📜", lambda: history_of_patients.open_history_window(dash))
    create_nav_btn("Payments", "💳", lambda: payments.open_payments_window(dash))

    # Logout Button
    tk.Button(sidebar, text="🚪 Logout", font=("Segoe UI", 11, "bold"),
              bg="#ef4444", fg="white", bd=0, cursor="hand2", pady=12,
              command=lambda: logout(dash)).pack(side="bottom", fill="x", padx=20, pady=30)

    # --- Main Content ---
    content = tk.Frame(dash, bg="#f1f5f9")
    content.pack(side="right", fill="both", expand=True)

    # Top Welcome Bar
    top_bar = tk.Frame(content, bg="white", height=70)
    top_bar.pack(fill="x", padx=1, pady=1)
    tk.Label(top_bar, text="Clinic Overview", font=("Segoe UI", 14, "bold"), 
             bg="white", fg="#1e293b").pack(side="left", padx=30, pady=20)

    # Quick Stats Section
    stats_frame = tk.Frame(content, bg="#f1f5f9")
    stats_frame.pack(fill="x", padx=40, pady=40)

    def create_stat_box(title, value, color):
        box = tk.Frame(stats_frame, bg="white", padx=25, pady=25, highlightthickness=1, highlightbackground="#e2e8f0")
        box.pack(side="left", expand=True, fill="both", padx=10)
        tk.Label(box, text=title, font=("Segoe UI", 10, "bold"), bg="white", fg="#64748b").pack(anchor="w")
        tk.Label(box, text=value, font=("Segoe UI", 22, "bold"), bg="white", fg=color).pack(anchor="w", pady=(10, 0))

    create_stat_box("Total Patients", "Syncing...", "#0ea5e9")
    create_stat_box("Today's Visits", "Checking...", "#10b981")
    create_stat_box("System Status", "Online", "#f59e0b")

def logout(dash):
    dash.destroy()
    root.deiconify()
    root.state('zoomed')

# ---------------- LOGIN UI (Modern Split Design) ---------------- #

root = tk.Tk()
root.title("Dental Clinic Login")
root.state('zoomed')
root.configure(bg="#0f172a")

# Center Container
login_container = tk.Frame(root, bg="white", bd=0)
login_container.place(relx=0.5, rely=0.5, anchor="center", width=850, height=550)

# Left Side (Visual)
left_panel = tk.Frame(login_container, bg="#1e293b")
left_panel.place(x=0, y=0, relwidth=0.45, relheight=1)

tk.Label(left_panel, text="Dental Clinic\nSystem", font=("Segoe UI", 26, "bold"), 
         bg="#1e293b", fg="white", justify="center").place(relx=0.5, rely=0.45, anchor="center")
tk.Label(left_panel, text="v2.0 Professional Edition", font=("Segoe UI", 9), 
         bg="#1e293b", fg="#94a3b8").place(relx=0.5, rely=0.6, anchor="center")

# Right Side (Form)
right_panel = tk.Frame(login_container, bg="white", padx=50)
right_panel.place(relx=0.45, y=0, relwidth=0.55, relheight=1)

tk.Label(right_panel, text="Account Login", font=("Segoe UI", 20, "bold"), 
         bg="white", fg="#1e293b").pack(pady=(70, 40))

# Inputs
tk.Label(right_panel, text="USERNAME", font=("Segoe UI", 9, "bold"), bg="white", fg="#64748b").pack(anchor="w")
entry_user = tk.Entry(right_panel, font=("Segoe UI", 12), bg="#f8fafc", bd=0, highlightthickness=1, highlightbackground="#cbd5e1")
entry_user.pack(fill="x", ipady=10, pady=(5, 25))

tk.Label(right_panel, text="PASSWORD", font=("Segoe UI", 9, "bold"), bg="white", fg="#64748b").pack(anchor="w")
entry_pass = tk.Entry(right_panel, show="●", font=("Segoe UI", 12), bg="#f8fafc", bd=0, highlightthickness=1, highlightbackground="#cbd5e1")
entry_pass.pack(fill="x", ipady=10, pady=(5, 40))

# Login Button
btn_login = tk.Button(right_panel, text="LOGIN", font=("Segoe UI", 12, "bold"), 
                      bg="#38bdf8", fg="white", bd=0, cursor="hand2", command=login)
btn_login.pack(fill="x", ipady=12)

root.mainloop()