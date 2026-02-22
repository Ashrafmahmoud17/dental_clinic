import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import calendar
# استيراد نظام الاتصال الخاص بك
from db import create_connection, close_connection

class AppointmentCalendar:
    def __init__(self, parent):
        # --- التعديل 1: نظام الفتح والقفل ---
        self.parent = parent
        if self.parent:
            self.parent.withdraw()  # إخفاء الداشبورد فوراً
        
        self.win = tk.Toplevel(parent) if parent else tk.Tk()
        self.win.title("Appointments Manager")
        self.win.state("zoomed")
        self.win.configure(bg="#eef2f3")

        self.today = datetime.today()
        self.month = self.today.month
        self.year = self.today.year

        self.data = {}
        self.selected_day = None
        self.selected_record = None
        
        # جلب أسماء المرضى للبحث الذكي
        self.all_patients = self.get_patients_list()

        self.build_layout()
        self.load_data()

        # تأمين العودة عند إغلاق النافذة من X
        self.win.protocol("WM_DELETE_WINDOW", self.go_back)

    def go_back(self):
        """ إغلاق الصفحة الحالية وإعادة إظهار الداشبورد """
        self.win.destroy()
        if self.parent:
            self.parent.deiconify()
            self.parent.state('zoomed')

    def get_patients_list(self):
        try:
            conn = create_connection()
            cur = conn.cursor()
            cur.execute("SELECT name FROM patients")
            names = [row[0] for row in cur.fetchall()]
            close_connection(conn)
            return names
        except: return []

    def build_layout(self):
        # --- الشريط العلوي (Header) ---
        header = tk.Frame(self.win, bg="#1f2c3c", height=60)
        header.pack(fill="x")

        tk.Button(header, text="◀", font=("Segoe UI", 14), bg="#3498db",
                  fg="white", command=self.prev_month).pack(side="left", padx=15, pady=10)

        self.lbl = tk.Label(header, font=("Segoe UI", 16, "bold"),
                            bg="#1f2c3c", fg="white")
        self.lbl.pack(side="left", expand=True)

        # زر العودة مدمج
        tk.Button(header, text="Back", font=("Segoe UI", 10, "bold"), bg="#e74c3c",
                  fg="white", command=self.go_back).pack(side="right", padx=15)

        tk.Button(header, text="▶", font=("Segoe UI", 14), bg="#3498db",
                  fg="white", command=self.next_month).pack(side="right", padx=15, pady=10)

        # الجسم الرئيسي
        body = tk.Frame(self.win, bg="#eef2f3")
        body.pack(fill="both", expand=True, padx=15, pady=15)

        # التقويم (يسار)
        self.calendar_frame = tk.Frame(body, bg="white", bd=2, relief="groove")
        self.calendar_frame.pack(side="left", fill="both", expand=True, padx=10)

        # اللوحة الجانبية (يمين)
        right = tk.Frame(body, bg="white", bd=2, relief="groove", width=420)
        right.pack(side="right", fill="y", padx=10)
        right.pack_propagate(False)

        # ===== FILTER =====
        tk.Label(right, text="Filter Status", bg="white", font=("Segoe UI", 9, "bold")).pack(pady=(10,0))
        self.filter_var = tk.StringVar(value="All")
        status_filter = ttk.Combobox(right, textvariable=self.filter_var, state="readonly", 
                                     values=["All", "Scheduled", "Completed", "Cancelled"])
        status_filter.pack(fill="x", padx=20, pady=5)
        status_filter.bind("<<ComboboxSelected>>", lambda e: self.show_day(self.selected_day))

        # ===== APPOINTMENT LIST =====
        tk.Label(right, text="Day Appointments", font=("Segoe UI", 12, "bold"), bg="white").pack(pady=5)
        self.listbox = tk.Listbox(right, height=8, font=("Segoe UI", 10))
        self.listbox.pack(fill="x", padx=20)
        self.listbox.bind("<<ListboxSelect>>", self.load_selected)

        # ===== FORM =====
        form = tk.Frame(right, bg="white")
        form.pack(pady=15, padx=10, fill="x")

        def lbl_func(t, r): tk.Label(form, text=t, bg="white", font=("Segoe UI", 9)).grid(row=r, column=0, sticky="w", pady=5)

        # البحث الذكي
        lbl_func("Patient Name", 0)
        self.patient_var = tk.StringVar()
        self.patient_entry = tk.Entry(form, textvariable=self.patient_var, width=28, font=("Segoe UI", 10))
        self.patient_entry.grid(row=0, column=1, padx=4, pady=5)
        
        # قائمة الاقتراحات (تظهر تحت الاسم)
        self.suggestion_list = tk.Listbox(right, height=3, font=("Segoe UI", 9), bg="#fff9c4")
        self.patient_var.trace_add("write", self.update_suggestions)
        self.suggestion_list.bind("<<ListboxSelect>>", self.on_suggestion_select)

        lbl_func("Time (HH:MM)", 1)
        self.time_entry = tk.Entry(form, width=28, font=("Segoe UI", 10))
        self.time_entry.grid(row=1, column=1, padx=4, pady=5)

        lbl_func("Day", 2)
        self.day_entry = tk.Entry(form, width=28, font=("Segoe UI", 10))
        self.day_entry.grid(row=2, column=1, padx=4, pady=5)

        lbl_func("Month", 3)
        self.month_entry = tk.Entry(form, width=28, font=("Segoe UI", 10))
        self.month_entry.grid(row=3, column=1, padx=4, pady=5)

        lbl_func("Visit Type", 4)
        self.visit_type_var = tk.StringVar(value="General")
        ttk.Combobox(form, textvariable=self.visit_type_var, width=25, state="readonly",
                     values=["General", "Consultation", "Follow-up", "Emergency"]).grid(row=4, column=1, pady=5)

        lbl_func("Status", 5)
        self.status_var = tk.StringVar(value="Scheduled")
        ttk.Combobox(form, textvariable=self.status_var, width=25, state="readonly",
                     values=["Scheduled", "Completed", "Cancelled"]).grid(row=5, column=1, pady=5)

        tk.Button(right, text="Save (Add/Update)", bg="#27ae60", fg="white", font=("Segoe UI", 10, "bold"),
                  width=25, height=2, command=self.save_appointment).pack(pady=10)

        tk.Button(right, text="Delete", bg="#c0392b", fg="white", font=("Segoe UI", 10),
                  width=25, command=self.delete_appointment).pack()

    # ================= وظائف البحث التلقائي =================
    def update_suggestions(self, *args):
        search_term = self.patient_var.get().lower()
        self.suggestion_list.delete(0, tk.END)
        if not search_term:
            self.suggestion_list.pack_forget()
            return
        matches = [n for n in self.all_patients if search_term in n.lower()]
        if matches:
            self.suggestion_list.pack(fill="x", padx=40)
            for m in matches: self.suggestion_list.insert(tk.END, m)
        else:
            self.suggestion_list.pack_forget()

    def on_suggestion_select(self, event):
        if not self.suggestion_list.curselection(): return
        name = self.suggestion_list.get(self.suggestion_list.curselection())
        self.patient_var.set(name)
        self.suggestion_list.pack_forget()

    # ================= منطق البيانات والتقويم =================
    def show_day(self, day):
        if not day: return
        self.selected_day = day
        self.day_entry.delete(0, tk.END); self.day_entry.insert(0, day)
        self.month_entry.delete(0, tk.END); self.month_entry.insert(0, self.month)
        self.listbox.delete(0, tk.END)
        key = f"{self.year}-{self.month:02d}-{day:02d}"
        status_filter = self.filter_var.get()
        if key in self.data:
            found = False
            for rec in self.data[key]:
                if status_filter == "All" or rec[3] == status_filter:
                    self.listbox.insert(tk.END, f"{rec[0]} | {rec[1]} | {rec[2]} | {rec[3]}")
                    found = True
            if not found: self.listbox.insert(tk.END, "No matches for filter")
        else: self.listbox.insert(tk.END, "No appointments")

    def load_selected(self, e):
        if not self.listbox.curselection(): return
        text = self.listbox.get(self.listbox.curselection())
        if "|" not in text: return
        name, time, visit, status = [x.strip() for x in text.split("|")]
        self.patient_var.set(name)
        self.time_entry.delete(0, tk.END); self.time_entry.insert(0, time)
        self.visit_type_var.set(visit)
        self.status_var.set(status)
        self.selected_record = (name, time)

    def save_appointment(self):
        name = self.patient_var.get()
        time = self.time_entry.get()
        try:
            day = int(self.day_entry.get())
            month = int(self.month_entry.get())
        except:
            messagebox.showerror("Error", "Invalid Day/Month")
            return

        date_str = f"{self.year}-{month:02d}-{day:02d}"
        conn = create_connection()
        cur = conn.cursor()
        
        # التأكد من وجود المريض
        cur.execute("SELECT patient_id FROM patients WHERE name=?", (name,))
        row = cur.fetchone()
        if not row:
            messagebox.showerror("Error", "Patient not found")
            return
        patient_id = row[0]

        # التحقق من الوقت
        if ":" not in time:
            messagebox.showerror("Error", "Use HH:MM format")
            return

        cur.execute("INSERT INTO appointments (patient_id, appointment_date, appointment_time, visit_type, status) VALUES (?, ?, ?, ?, ?)",
                    (patient_id, date_str, time, self.visit_type_var.get(), self.status_var.get()))
        conn.commit()
        close_connection(conn)
        messagebox.showinfo("Success", "Appointment Saved")
        self.load_data()

    def delete_appointment(self):
        if not self.selected_record: return
        name, time = self.selected_record
        date_str = f"{self.year}-{int(self.month_entry.get()):02d}-{int(self.day_entry.get()):02d}"
        conn = create_connection()
        cur = conn.cursor()
        cur.execute("SELECT patient_id FROM patients WHERE name=?", (name,))
        row = cur.fetchone()
        if row:
            cur.execute("DELETE FROM appointments WHERE patient_id=? AND appointment_date=? AND appointment_time=?", (row[0], date_str, time))
            conn.commit()
        close_connection(conn)
        self.load_data()

    def load_data(self):
        conn = create_connection()
        cur = conn.cursor()
        # تعديل الاستعلام ليتناسب مع SQLite
        cur.execute("""
        SELECT a.appointment_date, a.appointment_time, a.visit_type, a.status, p.name
        FROM appointments a JOIN patients p ON a.patient_id=p.patient_id
        WHERE strftime('%m', a.appointment_date) = ? AND strftime('%Y', a.appointment_date) = ?
        """, (f"{self.month:02d}", str(self.year)))
        
        self.data.clear()
        for date, time, visit, status, name in cur.fetchall():
            key = str(date)
            self.data.setdefault(key, []).append((name, str(time)[:5], visit, status))
        close_connection(conn)
        self.create_calendar()

    def create_calendar(self):
        for w in self.calendar_frame.winfo_children(): w.destroy()
        self.lbl.config(text=f"{calendar.month_name[self.month]} {self.year}")
        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        for i, d in enumerate(days):
            tk.Label(self.calendar_frame, text=d, bg="#dfe6e9", font=("Segoe UI", 10, "bold")).grid(row=0, column=i, sticky="nsew")

        cal = calendar.monthcalendar(self.year, self.month)
        for r, week in enumerate(cal, start=1):
            for c, day in enumerate(week):
                if day != 0:
                    key = f"{self.year}-{self.month:02d}-{day:02d}"
                    count = len(self.data.get(key, []))
                    color = "#2ecc71" if count > 0 else "#95a5a6"
                    if count >= 5: color = "#e74c3c"
                    
                    tk.Button(self.calendar_frame, text=f"{day}\n({count})", bg=color, fg="white",
                              font=("Segoe UI", 10), command=lambda d=day: self.show_day(d)).grid(row=r, column=c, sticky="nsew")

        for i in range(7): self.calendar_frame.columnconfigure(i, weight=1)
        for i in range(len(cal) + 1): self.calendar_frame.rowconfigure(i, weight=1)

    def prev_month(self):
        self.month = 12 if self.month == 1 else self.month - 1
        if self.month == 12: self.year -= 1
        self.load_data()

    def next_month(self):
        self.month = 1 if self.month == 12 else self.month + 1
        if self.month == 1: self.year += 1
        self.load_data()

# --- دالة الفتح من الداشبورد ---
def open_appointments_window(parent):
    AppointmentCalendar(parent)

if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    open_appointments_window(root)
    root.mainloop()