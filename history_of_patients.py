import tkinter as tk
from tkinter import ttk, messagebox
# استيراد نظام الاتصال الخاص بك
from db import create_connection, close_connection

class FinancialReportPage:
    def __init__(self, parent):
        # --- نظام الفتح والقفل الموحد ---
        self.parent = parent
        if self.parent:
            self.parent.withdraw()
        
        self.win = tk.Toplevel(parent) if parent else tk.Tk()
        self.win.title("Dental Clinic - السجل المالي التفصيلي")
        self.win.state("zoomed")
        self.win.configure(bg="#f8f9fa")

        # جلب قائمة المرضى للبحث الذكي
        self.all_patients = self.get_all_patient_names()

        self.win.protocol("WM_DELETE_WINDOW", self.go_back)
        self.build_ui()

    def go_back(self):
        self.win.destroy()
        if self.parent:
            self.parent.deiconify()
            self.parent.state('zoomed')

    def get_all_patient_names(self):
        conn = create_connection()
        try:
            cur = conn.cursor()
            cur.execute("SELECT name FROM patients")
            # ضمان جلب القيم كنصوص بسيطة
            return [str(row[0]) for row in cur.fetchall()]
        except: return []
        finally: close_connection(conn)

    def build_ui(self):
        # --- الهيدر (Header) ---
        header = tk.Frame(self.win, bg="#2c3e50", height=70)
        header.pack(fill="x")
        
        tk.Label(header, text="كشف حساب المريض والتفاصيل المالية", font=("Segoe UI", 18, "bold"), 
                 bg="#2c3e50", fg="white").pack(side="left", padx=30, pady=15)
        
        tk.Button(header, text="العودة للرئيسية ←", font=("Segoe UI", 10, "bold"), 
                  bg="#e74c3c", fg="white", command=self.go_back, padx=20).pack(side="right", padx=30)

        # --- منطقة البحث الذكي ---
        search_frame = tk.Frame(self.win, bg="white", bd=1, relief="flat")
        search_frame.pack(fill="x", padx=30, pady=20)

        inner_search = tk.Frame(search_frame, bg="white", padx=15, pady=10)
        inner_search.pack()

        tk.Label(inner_search, text="ابحث عن اسم المريض:", bg="white", font=("Segoe UI", 11, "bold")).pack(side="left", padx=10)
        
        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(inner_search, textvariable=self.search_var, width=45, 
                                     font=("Segoe UI", 12), bd=2, relief="groove", justify="right")
        self.search_entry.pack(side="left", padx=5)
        
        # قائمة الاقتراحات (Floating Listbox)
        self.suggestion_list = tk.Listbox(self.win, height=5, font=("Segoe UI", 11), 
                                          bd=1, relief="solid", bg="#fffde7")
        self.search_var.trace_add("write", self.update_suggestions)
        self.suggestion_list.bind("<<ListboxSelect>>", self.on_suggestion_select)

        # --- كروت ملخص الحالة المالية (Stat Cards) ---
        stats_container = tk.Frame(self.win, bg="#f8f9fa")
        stats_container.pack(fill="x", padx=30, pady=10)
        
        self.total_billed_lbl = self.create_stat_card(stats_container, "إجمالي تكلفة العلاج", "#34495e", 0)
        self.total_paid_lbl = self.create_stat_card(stats_container, "إجمالي المدفوع", "#27ae60", 1)
        self.total_due_lbl = self.create_stat_card(stats_container, "المتبقي (ديون)", "#e67e22", 2)

        # --- منطقة الجداول (Tables) ---
        container = tk.Frame(self.win, bg="#f8f9fa")
        container.pack(fill="both", expand=True, padx=30, pady=10)

        # 1. جدول الفواتير
        self.add_table_header(container, "📋 سجل الفواتير العامة")
        self.bill_tree = self.create_tree(container, 
            ("رقم الفاتورة", "التاريخ", "إجمالي المبلغ", "المدفوع", "المتبقي"))

        # 2. جدول الإجراءات الطبية
        self.add_table_header(container, "🦷 تفاصيل الإجراءات الطبية")
        self.treat_tree = self.create_tree(container, 
            ("رقم الزيارة", "السن", "نوع العلاج", "السعر", "التاريخ"))

        # 3. سجل عمليات الدفع
        self.add_table_header(container, "💰 سجل عمليات الدفع النقدي")
        self.pay_tree = self.create_tree(container, 
            ("رقم العملية", "رقم الفاتورة", "المبلغ", "الطريقة", "التاريخ"))

    def create_stat_card(self, parent, title, color, col):
        card = tk.Frame(parent, bg="white", bd=0, highlightthickness=1, highlightbackground="#dee2e6")
        card.grid(row=0, column=col, padx=10, sticky="nsew")
        parent.columnconfigure(col, weight=1)
        tk.Label(card, text=title, bg="white", fg="#7f8c8d", font=("Segoe UI", 10)).pack(pady=(10, 0))
        lbl = tk.Label(card, text="0.00 EGP", bg="white", fg=color, font=("Segoe UI", 16, "bold"))
        lbl.pack(pady=(0, 15))
        return lbl

    def create_tree(self, parent, columns):
        frame = tk.Frame(parent)
        frame.pack(fill="x", pady=(0, 15))
        tree = ttk.Treeview(frame, columns=columns, show="headings", height=5)
        scrolly = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrolly.set)
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, anchor="center", width=120)
        tree.pack(side="left", fill="x", expand=True)
        scrolly.pack(side="right", fill="y")
        return tree

    def add_table_header(self, parent, text):
        tk.Label(parent, text=text, font=("Segoe UI", 11, "bold"), bg="#f8f9fa", fg="#2c3e50").pack(anchor="e", pady=(5, 5))

    # ================= منطق البيانات (Data Logic) =================

    def update_suggestions(self, *args):
        search_term = self.search_var.get().lower()
        self.suggestion_list.delete(0, tk.END)
        if not search_term:
            self.suggestion_list.place_forget()
            return
        matches = [n for n in self.all_patients if search_term in n.lower()]
        if matches:
            # تحديث الموقع ليكون أسفل خانة البحث مباشرة
            x = self.search_entry.winfo_rootx() - self.win.winfo_rootx()
            y = self.search_entry.winfo_rooty() - self.win.winfo_rooty() + 35
            self.suggestion_list.place(x=x, y=y, width=self.search_entry.winfo_width())
            for n in matches: self.suggestion_list.insert(tk.END, n)
            self.suggestion_list.lift()
        else:
            self.suggestion_list.place_forget()

    def on_suggestion_select(self, event):
        if not self.suggestion_list.curselection(): return
        name = self.suggestion_list.get(self.suggestion_list.curselection())
        self.search_var.set(name)
        self.suggestion_list.place_forget()
        self.fetch_all_details(name)

    def fetch_all_details(self, patient_name):
        # تنظيف الجداول قبل جلب بيانات جديدة
        for tree in [self.bill_tree, self.treat_tree, self.pay_tree]:
            for row in tree.get_children(): tree.delete(row)

        conn = create_connection()
        cur = conn.cursor()
        try:
            # 1. جلب ID المريض لضمان البحث الدقيق
            cur.execute("SELECT patient_id FROM patients WHERE name = ?", (patient_name.strip(),))
            p_res = cur.fetchone()
            if not p_res: return
            p_id = p_res[0]

            # 2. جلب الفواتير (JOIN مع الزيارات برقم ID المريض)
            cur.execute("""
                SELECT b.bill_id, b.bill_date, b.total_amount, b.paid_amount, b.remaining_amount
                FROM bills b 
                JOIN visits v ON b.visit_id = v.visit_id
                WHERE v.patient_id = ?
            """, (p_id,))
            
            bills = cur.fetchall()
            total_b, total_p, total_r = 0.0, 0.0, 0.0
            bill_ids = []

            for b in bills:
                # حل مشكلة sqlite3.Row عبر تحويله لقائمة بسيطة
                vals = [b[i] for i in range(len(b))]
                self.bill_tree.insert("", "end", values=vals)
                total_b += float(vals[2]) if vals[2] else 0
                total_p += float(vals[3]) if vals[3] else 0
                total_r += float(vals[4]) if vals[4] else 0
                bill_ids.append(vals[0])

            # 3. جلب العلاجات
            cur.execute("""
                SELECT t.visit_id, t.tooth_number, t.treatment_type, t.price, t.treatment_date
                FROM treatments t
                JOIN visits v ON t.visit_id = v.visit_id
                WHERE v.patient_id = ?
            """, (p_id,))
            for treat in cur.fetchall():
                t_vals = [treat[i] for i in range(len(treat))]
                self.treat_tree.insert("", "end", values=t_vals)

            # 4. جلب المدفوعات
            if bill_ids:
                placeholders = ','.join(['?'] * len(bill_ids))
                cur.execute(f"""
                    SELECT payment_id, bill_id, amount, payment_method, payment_date 
                    FROM payments 
                    WHERE bill_id IN ({placeholders})
                """, bill_ids)
                for pay in cur.fetchall():
                    p_vals = [pay[i] for i in range(len(pay))]
                    self.pay_tree.insert("", "end", values=p_vals)

            # تحديث الملخص المالي العلوي
            self.total_billed_lbl.config(text=f"{total_b:,.2f} EGP")
            self.total_paid_lbl.config(text=f"{total_p:,.2f} EGP")
            self.total_due_lbl.config(text=f"{total_r:,.2f} EGP")

        except Exception as e:
            messagebox.showerror("خطأ", f"تعذر جلب البيانات: {e}")
        finally:
            close_connection(conn)

def open_history_window(parent):
    FinancialReportPage(parent)

if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    open_history_window(root)
    root.mainloop()