import tkinter as tk
from tkinter import messagebox
from db import create_connection

# استيراد الملفات الخاصة بك
import patients
import appointments
import visits
import history_of_patients
import payments

# ---------------- LOGIN FUNCTION ---------------- #

def login():
    username = entry_user.get()
    password = entry_pass.get()

    try:
        conn = create_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        row = cur.fetchone()
        conn.close()

        if row:
            messagebox.showinfo("Success", "Welcome back!")
            root.withdraw()
            open_dashboard()
        else:
            messagebox.showerror("Error", "Invalid username or password")
    except Exception as e:
        messagebox.showerror("Database Error", f"Could not connect to database: {e}")

# ---------------- DASHBOARD UI ---------------- #

def open_dashboard():
    dash = tk.Toplevel()
    dash.title("Dental Clinic Management System")
    dash.state('zoomed')
    dash.configure(bg="#f0f2f5") # لون خلفية هادئ

    # --- Header Sidebar (Top) ---
    header = tk.Frame(dash, bg="#1a237e", height=100)
    header.pack(fill="x")
    
    tk.Label(header, text="DENTAL CLINIC PRO", font=("Segoe UI", 24, "bold"), 
             bg="#1a237e", fg="white").pack(side="left", padx=40, pady=25)
    
    tk.Button(header, text="Logout", font=("Segoe UI", 10, "bold"), bg="#ff5252", fg="white",
              bd=0, cursor="hand2", padx=20, command=lambda: logout(dash)).pack(side="right", padx=40)

    # --- Main Container for Cards ---
    container = tk.Frame(dash, bg="#f0f2f5")
    container.place(relx=0.5, rely=0.55, anchor="center")

    # دالة مساعدة لإنشاء "بطاقة" احترافية بدلاً من زر
    def create_card(parent, text, subtext, color, icon_text, command, row, col):
        card = tk.Frame(parent, bg="white", bd=0, highlightthickness=1, highlightbackground="#e0e0e0", 
                        padx=20, pady=20, width=280, height=180)
        card.grid(row=row, column=col, padx=15, pady=15)
        card.grid_propagate(False)
        
        # عند مرور الماوس يتغير اللون (Hover Effect)
        def on_enter(e): card.configure(highlightbackground=color, highlightthickness=2)
        def on_leave(e): card.configure(highlightbackground="#e0e0e0", highlightthickness=1)
        
        card.bind("<Enter>", on_enter)
        card.bind("<Leave>", on_leave)
        
        # أيقونة رمزية (تستخدم نص ضخم كبديل للأيقونة)
        tk.Label(card, text=icon_text, font=("Segoe UI", 28), bg="white", fg=color).pack(pady=(0, 5))
        
        tk.Label(card, text=text, font=("Segoe UI", 14, "bold"), bg="white", fg="#333").pack()
        tk.Label(card, text=subtext, font=("Segoe UI", 9), bg="white", fg="#777").pack(pady=5)
        
        btn = tk.Button(card, text="Open Module", font=("Segoe UI", 9, "bold"), bg=color, fg="white", 
                        bd=0, cursor="hand2", width=15, command=command)
        btn.pack(side="bottom", pady=5)

    # توزيع البطاقات (Grid System)
    # الصف الأول
    create_card(container, "Patients", "Manage patient records", "#2196F3", "👤", 
                lambda: patients.open_patient_window(dash), 0, 0)
    
    create_card(container, "Appointments", "Schedule & calendar", "#4CAF50", "📅", 
                lambda: appointments.open_appointments_window(dash), 0, 1)
    
    create_card(container, "Visits", "Daily check-ups info", "#9C27B0", "🏥", 
                lambda: visits.open_visits_window(dash), 0, 2)

    # الصف الثاني
    create_card(container, "Patient History", "Medical & financial logs", "#FF9800", "📜", 
                lambda: history_of_patients.open_history_window(dash), 1, 0)
    
    create_card(container, "Payments", "Billing & invoices", "#263238", "💳", 
                lambda: payments.open_payments_window(dash), 1, 1)

    # بطاقة معلومات سريعة (إضافية لتكملة الشكل)
    create_card(container, "Reports", "Clinic performance", "#f44336", "📊", 
                lambda: messagebox.showinfo("Info", "Reporting coming soon"), 1, 2)

def logout(dash):
    if messagebox.askyesno("Logout", "Are you sure you want to exit?"):
        dash.destroy()
        root.deiconify()
        root.state('zoomed')

# ---------------- LOGIN UI (Improved) ---------------- #

root = tk.Tk()
root.title("Login - Dental System")
root.state('zoomed')
root.configure(bg="#1a237e") # خلفية داكنة احترافية

# فريم تسجيل الدخول مع ظل بسيط (عبر ريليف)
login_frame = tk.Frame(root, bg="white", bd=0, padx=40, pady=40)
login_frame.place(relx=0.5, rely=0.5, anchor="center", width=450, height=500)

tk.Label(login_frame, text="WELCOME", font=("Segoe UI", 24, "bold"), bg="white", fg="#1a237e").pack(pady=(10, 5))
tk.Label(login_frame, text="Please login to your account", font=("Segoe UI", 10), bg="white", fg="#777").pack(pady=(0, 30))

# حقول الإدخال بتصميم أنيق
def create_input(label_text):
    tk.Label(login_frame, text=label_text, bg="white", font=("Segoe UI", 9, "bold"), fg="#555").pack(anchor="w")
    entry = tk.Entry(login_frame, font=("Segoe UI", 12), bg="#f5f5f5", bd=0, highlightthickness=1, highlightbackground="#ddd")
    entry.pack(fill="x", ipady=8, pady=(5, 20))
    return entry

entry_user = create_input("USERNAME")
entry_pass = create_input("PASSWORD")
entry_pass.configure(show="●")

btn_login = tk.Button(login_frame, text="LOGIN NOW", font=("Segoe UI", 12, "bold"), 
                      bg="#1a237e", fg="white", bd=0, cursor="hand2", command=login)
btn_login.pack(fill="x", ipady=10, pady=10)

root.mainloop()