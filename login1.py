import tkinter as tk
from tkinter import messagebox
from db import create_connection

import patients
import appointments
import visits
import history_of_patients
import payments


# ---------------- LOGIN FUNCTION ---------------- #

def login():
    username = entry_user.get()
    password = entry_pass.get()

    conn = create_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    row = cur.fetchone()
    conn.close()

    if row:
        messagebox.showinfo("Success", "Login Successful")
        root.withdraw()
        open_dashboard()
    else:
        messagebox.showerror("Error", "Wrong username or password")


# ---------------- DASHBOARD ---------------- #

def open_dashboard():
    dash = tk.Toplevel()
    dash.title("Dental Clinic System")
    dash.state('zoomed')
    dash.configure(bg="#eef3f7")

    tk.Label(dash, text="Dental Clinic Dashboard",
             font=("Segoe UI", 22, "bold"),
             bg="#eef3f7", fg="#1f4e79").pack(pady=30)

    btn_style = {
        "font":("Segoe UI",12,"bold"),
        "width":22,
        "height":2
    }

    tk.Button(dash, text="Patients", bg="#3498db", fg="white",
              command=lambda: patients.open_patient_window(dash), **btn_style).pack(pady=8)

    tk.Button(dash, text="Appointments", bg="#27ae60", fg="white",
              command=lambda: appointments.open_appointments_window(dash), **btn_style).pack(pady=8)

    tk.Button(dash, text="Visits", bg="#9b59b6", fg="white",
              command=lambda: visits.open_visits_window(dash), **btn_style).pack(pady=8)

    tk.Button(dash, text="Patient History", bg="#f39c12", fg="white",
              command=lambda: history_of_patients.open_history_window(dash), **btn_style).pack(pady=8)

    tk.Button(dash, text="Payments", bg="#2c3e50", fg="white",
              command=lambda: payments.open_payments_window(dash), **btn_style).pack(pady=8)

    tk.Button(dash, text="Logout", bg="#e74c3c", fg="white",
              command=lambda: logout(dash), **btn_style).pack(pady=30)


def logout(dash):
    dash.destroy()
    root.deiconify()
    root.state('zoomed')


# ---------------- LOGIN UI ---------------- #

root = tk.Tk()
root.title("Login")
root.state('zoomed')
root.configure(bg="#dfe6e9")

frame = tk.Frame(root, bg="white", bd=2, relief="ridge")
frame.place(relx=0.5, rely=0.5, anchor="center", width=420, height=360)

tk.Label(frame, text="Dental Clinic Login",
         font=("Segoe UI", 18, "bold"), bg="white").pack(pady=20)

tk.Label(frame, text="Username", bg="white").pack()
entry_user = tk.Entry(frame, font=("Segoe UI", 12))
entry_user.pack(pady=6)

tk.Label(frame, text="Password", bg="white").pack()
entry_pass = tk.Entry(frame, show="*", font=("Segoe UI", 12))
entry_pass.pack(pady=6)

tk.Button(frame, text="Login",
          font=("Segoe UI", 12, "bold"),
          bg="#1f4e79", fg="white",
          width=18, command=login).pack(pady=20)

root.mainloop()
