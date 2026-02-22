import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from db import create_connection, close_connection

class VisitsPage:
    def __init__(self, parent):
        # --- التعديل 1: نظام الفتح والقفل وحفظ حجم الداشبورد ---
        self.parent = parent
        if self.parent:
            self.parent.withdraw()  # إخفاء الداشبورد
        
        # إنشاء نافذة الزيارات كـ Toplevel
        self.win = tk.Toplevel(parent)
        self.win.title("إدارة زيارات المرضى")
        self.win.state("zoomed")
        self.win.configure(bg="#eef2f3")

        self.conn = create_connection()
        self.cur = self.conn.cursor()

        self.build_ui()
        self.load_visits()
        self.load_patients()

        # تأمين العودة عند إغلاق النافذة من X
        self.win.protocol("WM_DELETE_WINDOW", self.go_back)

    def go_back(self):
        """إغلاق صفحة الزيارات وإعادة إظهار الداشبورد ملء الشاشة"""
        close_connection(self.conn)  # ← التعديل هنا
        self.win.destroy()
        if self.parent:
            self.parent.deiconify()
            self.parent.state('zoomed') # ضمان بقاء الحجم ثابتاً (مكبراً)

    # ================= UI =================
    def build_ui(self):
        # الهيدر مع زر العودة
        header = tk.Frame(self.win, bg="#2c3e50")
        header.pack(fill="x")

        tk.Label(header, text="إدارة زيارات العيادة", font=("Segoe UI", 18, "bold"), 
                 bg="#2c3e50", fg="white", pady=15).pack(side="left", padx=20)

        # زر العودة الاحترافي
        tk.Button(header, text="العودة للرئيسية ←", font=("Segoe UI", 10, "bold"), 
                  bg="#e74c3c", fg="white", command=self.go_back, padx=15).pack(side="right", padx=20)

        main = tk.Frame(self.win, bg="#eef2f3")
        main.pack(fill="both", expand=True, padx=20, pady=20)

        # ===== LEFT FORM =====
        form = tk.Frame(main, bg="white", bd=2, relief="groove")
        form.pack(side="left", fill="y", padx=10)

        def lbl(text, r):
            tk.Label(form, text=text, bg="white", font=("Segoe UI", 10)).grid(row=r, column=0, sticky="w", pady=6, padx=5)

        lbl("المريض (Patient):", 0)
        self.patient_combo = ttk.Combobox(form, width=25)
        self.patient_combo.grid(row=0, column=1, padx=5)

        lbl("اسم الطبيب (Doctor):", 1)
        self.doctor_entry = tk.Entry(form, width=30)
        self.doctor_entry.grid(row=1, column=1, padx=5)

        lbl("تاريخ الزيارة:", 2)
        self.date_entry = tk.Entry(form)
        self.date_entry.insert(0, datetime.today().strftime("%Y-%m-%d"))
        self.date_entry.grid(row=2, column=1, padx=5)

        lbl("ملاحظات (Notes):", 3)
        self.notes_entry = tk.Entry(form, width=30)
        self.notes_entry.grid(row=3, column=1, padx=5)

        # Buttons
        tk.Button(form, text="إضافة زيارة", bg="#27ae60", fg="white",
                  width=18, command=self.add_visit).grid(row=4, columnspan=2, pady=15)

        tk.Button(form, text="حذف الزيارة", bg="#c0392b", fg="white",
                  width=18, command=self.delete_visit).grid(row=5, columnspan=2)

        # ===== RIGHT TABLE =====
        table_frame = tk.Frame(main, bg="white", bd=2, relief="groove")
        table_frame.pack(side="right", fill="both", expand=True)

        cols = ("ID", "المريض", "الطبيب", "التاريخ", "الملاحظات")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings")

        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=120)

        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.fill_form)

    # ================= الوظائف الأساسية =================
    def load_patients(self):
        try:
            self.cur.execute("SELECT name, patient_id FROM patients")
            patients = self.cur.fetchall()
            self.patient_map = {p[0]: p[1] for p in patients}
            self.patient_combo["values"] = list(self.patient_map.keys())
        except: pass

    def load_visits(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        try:
            self.cur.execute("""
                SELECT v.visit_id, p.name, v.doctor_name, v.visit_date, v.notes
                FROM visits v
                JOIN patients p ON v.patient_id = p.patient_id
                ORDER BY v.visit_date DESC
            """)
            for row in self.cur.fetchall():
                self.tree.insert("", "end", values=tuple(row))
        except: pass

    def add_visit(self):
        name = self.patient_combo.get()
        doc_name = self.doctor_entry.get()
        date = self.date_entry.get()
        notes = self.notes_entry.get()

        if name not in self.patient_map:
            messagebox.showerror("خطأ", "يرجى اختيار مريض صحيح")
            return

        try:
            datetime.strptime(date, "%Y-%m-%d")
            self.cur.execute("""
                INSERT INTO visits (patient_id, doctor_name, visit_date, notes)
                VALUES (?, ?, ?, ?)
            """, (self.patient_map[name], doc_name, date, notes))
            self.conn.commit()
            self.load_visits()
            messagebox.showinfo("نجاح", "تمت إضافة الزيارة بنجاح")
        except Exception as e:
            messagebox.showerror("خطأ", f"حدث خطأ: {str(e)}")

    def delete_visit(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("تنبيه", "اختر زيارة لحذفها")
            return
        visit_id = self.tree.item(selected[0])["values"][0]
        if messagebox.askyesno("تأكيد", "هل أنت متأكد من حذف هذه الزيارة؟"):
            self.cur.execute("DELETE FROM visits WHERE visit_id=?", (visit_id,))
            self.conn.commit()
            self.load_visits()

    def fill_form(self, event):
        selected = self.tree.selection()
        if not selected: return
        data = self.tree.item(selected[0])["values"]
        self.patient_combo.set(data[1])
        self.doctor_entry.delete(0, tk.END)
        self.doctor_entry.insert(0, data[2])
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, data[3])
        self.notes_entry.delete(0, tk.END)
        self.notes_entry.insert(0, data[4])

# --- التعديل 2: دالة الفتح المصححة للداشبورد ---
def open_visits_window(parent):
    if not parent:
        messagebox.showerror("Error", "يجب فتح هذه الصفحة من الداشبورد")
        return
    VisitsPage(parent)

if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    open_visits_window(root)
    root.mainloop()
    close_connection(create_connection())  # ← التعديل هنا