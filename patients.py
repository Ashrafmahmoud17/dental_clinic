import tkinter as tk
from tkinter import ttk, messagebox
import re
# استيراد نظام الاتصال المتفق عليه
from db import create_connection, close_connection

class PatientManagement:
    def __init__(self, parent):
        # --- نظام الفتح والقفل ---
        self.parent = parent
        if self.parent:
            self.parent.withdraw()  # إخفاء الداشبورد
        
        self.win = tk.Toplevel(parent) if parent else tk.Tk()
        self.win.title("Dental Clinic - Patient Management")
        self.win.state("zoomed")
        self.win.configure(bg="#eef2f7")

        # تأمين العودة عند إغلاق النافذة من X
        self.win.protocol("WM_DELETE_WINDOW", self.go_back)

        self.build_layout()
        self.load_patients()

    def go_back(self):
        self.win.destroy()
        if self.parent:
            self.parent.deiconify()
            self.parent.state('zoomed')

    # ================== التحقق والعمليات ==================
    def valid_egypt_phone(self, phone):
        return re.match(r"^01[0125][0-9]{8}$", phone)

    def clear_fields(self):
        self.entry_name.delete(0, tk.END)
        self.entry_age.delete(0, tk.END)
        self.combo_gender.set("")
        self.entry_phone.delete(0, tk.END)
        self.entry_address.delete(0, tk.END)
        self.text_history.delete("1.0", tk.END)

    def load_patients(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT patient_id, name, age, gender, phone FROM patients")
        rows = cursor.fetchall()
        for r in rows:
            self.tree.insert("", tk.END, values=(r[0], r[1], r[2], r[3], r[4]))
        close_connection(conn)

    def add_patient(self):
        name = self.entry_name.get()
        age = self.entry_age.get()
        gender = self.combo_gender.get()
        phone = self.entry_phone.get()
        address = self.entry_address.get()
        history = self.text_history.get("1.0", tk.END).strip()

        if not self.valid_egypt_phone(phone):
            messagebox.showerror("Error", "رقم الهاتف غير صحيح (يجب أن يكون مصرياً)")
            return

        conn = create_connection()
        cursor = conn.cursor()
        
        # التأكد من عدم التكرار
        cursor.execute("SELECT * FROM patients WHERE name=? AND address=?", (name, address))
        if cursor.fetchone():
            messagebox.showerror("Error", "هذا المريض مسجل بالفعل بنفس الاسم والعنوان")
            close_connection(conn)
            return
        
        cursor.execute(
            "INSERT INTO patients (name, age, gender, phone, address, medical_history) VALUES (?, ?, ?, ?, ?, ?)",
            (name, age, gender, phone, address, history)
        )
        conn.commit()
        close_connection(conn)

        messagebox.showinfo("Success", "تم إضافة المريض بنجاح")
        self.clear_fields()
        self.load_patients()

    def update_patient(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "برجاء اختيار مريض من الجدول")
            return

        patient_id = int(self.tree.item(selected[0])['values'][0])
        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE patients SET name=?, age=?, gender=?, phone=?, address=?, medical_history=? WHERE patient_id=?",
            (self.entry_name.get(), self.entry_age.get(), self.combo_gender.get(), 
             self.entry_phone.get(), self.entry_address.get(), self.text_history.get("1.0", tk.END).strip(), patient_id)
        )
        conn.commit()
        close_connection(conn)
        messagebox.showinfo("Updated", "تم تحديث البيانات")
        self.load_patients()

    def delete_patient(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "برجاء اختيار مريض")
            return

        if messagebox.askyesno("Confirm", "هل أنت متأكد من حذف هذا المريض؟"):
            patient_id = int(self.tree.item(selected[0])['values'][0])
            conn = create_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM patients WHERE patient_id=?", (patient_id,))
            conn.commit()
            close_connection(conn)
            messagebox.showinfo("Deleted", "تم الحذف بنجاح")
            self.clear_fields()
            self.load_patients()

    def select_patient(self, event):
        selected = self.tree.selection()
        if not selected: return

        patient_id = int(self.tree.item(selected[0])['values'][0])
        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM patients WHERE patient_id=?", (patient_id,))
        p = cursor.fetchone()
        close_connection(conn)

        if p:
            self.clear_fields()
            self.entry_name.insert(0, p[1])
            self.entry_age.insert(0, p[2])
            self.combo_gender.set(p[3])
            self.entry_phone.insert(0, p[4])
            self.entry_address.insert(0, p[5])
            self.text_history.insert("1.0", p[6])

    def search_patients(self, event=None):
        query = self.entry_search.get().strip()
        for row in self.tree.get_children(): self.tree.delete(row)

        conn = create_connection()
        cursor = conn.cursor()
        if query:
            cursor.execute("SELECT patient_id, name, age, gender, phone FROM patients WHERE name LIKE ?", (f"%{query}%",))
        else:
            cursor.execute("SELECT patient_id, name, age, gender, phone FROM patients")
        
        for r in cursor.fetchall():
            self.tree.insert("", tk.END, values=(r[0], r[1], r[2], r[3], r[4]))
        close_connection(conn)

    # ================== بناء الواجهة ==================
    def build_layout(self):
        # الهيدر
        top_frame = tk.Frame(self.win, bg="#1f4e79", height=70)
        top_frame.pack(fill="x")
        
        tk.Label(top_frame, text="🦷 Patient Management", font=("Segoe UI", 18, "bold"), 
                 bg="#1f4e79", fg="white").pack(side="left", padx=20, pady=15)
        
        tk.Button(top_frame, text="← Back", font=("Segoe UI", 10, "bold"), bg="#e74c3c", 
                  fg="white", command=self.go_back, width=10).pack(side="right", padx=20)

        main_container = tk.Frame(self.win, bg="#eef2f7")
        main_container.pack(fill="both", expand=True, padx=20, pady=10)

        # فورم الإدخال (يسار)
        form_frame = tk.LabelFrame(main_container, text=" Patient Information ", bg="white", font=("Segoe UI", 10, "bold"))
        form_frame.pack(side="left", fill="y", padx=10, pady=10)

        fields = [("Name", 0), ("Age", 1), ("Gender", 2), ("Phone", 3), ("Address", 4)]
        for lbl_text, row in fields:
            tk.Label(form_frame, text=lbl_text, bg="white").grid(row=row, column=0, padx=10, pady=10, sticky="e")

        self.entry_name = tk.Entry(form_frame, width=30)
        self.entry_name.grid(row=0, column=1, padx=10)
        
        self.entry_age = tk.Entry(form_frame, width=30)
        self.entry_age.grid(row=1, column=1, padx=10)

        self.combo_gender = ttk.Combobox(form_frame, values=["Male", "Female"], width=27)
        self.combo_gender.grid(row=2, column=1, padx=10)

        self.entry_phone = tk.Entry(form_frame, width=30)
        self.entry_phone.grid(row=3, column=1, padx=10)

        self.entry_address = tk.Entry(form_frame, width=30)
        self.entry_address.grid(row=4, column=1, padx=10)

        tk.Label(form_frame, text="Medical History", bg="white").grid(row=5, column=0, padx=10, pady=10, sticky="ne")
        self.text_history = tk.Text(form_frame, height=5, width=22)
        self.text_history.grid(row=5, column=1, padx=10, pady=10)

        # أزرار التحكم
        btn_frame = tk.Frame(form_frame, bg="white")
        btn_frame.grid(row=6, column=0, columnspan=2, pady=20)

        tk.Button(btn_frame, text="Add", bg="#27ae60", fg="white", width=10, command=self.add_patient).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Update", bg="#2980b9", fg="white", width=10, command=self.update_patient).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Delete", bg="#c0392b", fg="white", width=10, command=self.delete_patient).pack(side="left", padx=5)

        # الجدول والبحث (يمين)
        right_frame = tk.Frame(main_container, bg="#eef2f7")
        right_frame.pack(side="right", fill="both", expand=True, padx=10)

        search_bar = tk.Frame(right_frame, bg="#eef2f7")
        search_bar.pack(fill="x", pady=(0, 10))
        
        tk.Label(search_bar, text="Search Name:", bg="#eef2f7", font=("Segoe UI", 10)).pack(side="left")
        self.entry_search = tk.Entry(search_bar, width=40)
        self.entry_search.pack(side="left", padx=10)
        self.entry_search.bind("<KeyRelease>", self.search_patients)

        cols = ("ID", "Name", "Age", "Gender", "Phone")
        self.tree = ttk.Treeview(right_frame, columns=cols, show="headings")
        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100, anchor="center")
        
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.select_patient)

# --- دالة الفتح الصحيحة ---
def open_patient_window(parent_dashboard):
    PatientManagement(parent_dashboard)

if __name__ == "__main__":
    open_patient_window(None)
    