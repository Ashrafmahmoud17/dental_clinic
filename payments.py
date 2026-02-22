import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
# استيراد نظام الاتصال الخاص بك
from db import create_connection, close_connection

class BillsPage:
    def __init__(self, parent):
        # --- نظام الفتح والقفل المتوافق مع الداشبورد ---
        self.parent = parent
        if self.parent:
            self.parent.withdraw()  # إخفاء الداشبورد
        
        self.win = tk.Toplevel(parent) if parent else tk.Tk()
        self.win.title("Dental Clinic - Billing System")
        self.win.state("zoomed")
        self.win.configure(bg="#f8f9fa")

        # المتغيرات الأساسية
        self.temp_items = []  # لتخزين العناصر مؤقتاً قبل الحفظ في قاعدة البيانات
        self.all_visits = []

        # تأمين العودة عند إغلاق النافذة من علامة X
        self.win.protocol("WM_DELETE_WINDOW", self.go_back)

        self.build_ui()
        self.load_visits()

    def go_back(self):
        """إغلاق الفواتير وإعادة إظهار الداشبورد"""
        self.win.destroy()
        if self.parent:
            self.parent.deiconify()
            self.parent.state('zoomed')

    def build_ui(self):
        # الشريط العلوي (Header) بنفس أسلوب الأكواد السابقة
        header = tk.Frame(self.win, bg="#2c3e50", height=70)
        header.pack(fill="x")
        
        tk.Label(header, text="إنشاء فاتورة علاجية جديدة", font=("Segoe UI", 20, "bold"), 
                 bg="#2c3e50", fg="white").pack(side="left", padx=25, pady=15)
        
        tk.Button(header, text="العودة للرئيسية ←", font=("Segoe UI", 10, "bold"), 
                  bg="#e74c3c", fg="white", command=self.go_back, padx=15).pack(side="right", padx=25)

        # الحاوية الرئيسية
        main_body = tk.Frame(self.win, bg="#f8f9fa")
        main_body.pack(fill="both", expand=True, padx=25, pady=20)

        # --- الجهة اليسرى: إدخال البيانات (Form) ---
        left_panel = tk.Frame(main_body, bg="white", bd=1, relief="solid", padx=20, pady=20)
        left_panel.pack(side="left", fill="y", padx=10)

        # 1. اختيار الزيارة
        tk.Label(left_panel, text="اختر الزيارة المفتوحة:", bg="white", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.visit_combo = ttk.Combobox(left_panel, width=40, state="readonly")
        self.visit_combo.pack(pady=5)

        tk.Frame(left_panel, height=2, bg="#eee").pack(fill="x", pady=15)

        # 2. إضافة عناصر الفاتورة
        tk.Label(left_panel, text="اسم الخدمة / الإجراء الطبي:", bg="white").pack(anchor="w")
        self.item_name_entry = tk.Entry(left_panel, width=43)
        self.item_name_entry.pack(pady=5)

        tk.Label(left_panel, text="السعر (EGP):", bg="white").pack(anchor="w")
        self.price_entry = tk.Entry(left_panel, width=43)
        self.price_entry.pack(pady=5)

        tk.Button(left_panel, text="إضافة للجدول +", bg="#3498db", fg="white", 
                  command=self.add_to_temp_list, width=35, font=("Segoe UI", 10, "bold")).pack(pady=10)

        tk.Frame(left_panel, height=2, bg="#eee").pack(fill="x", pady=15)

        # 3. تفاصيل الدفع
        tk.Label(left_panel, text="المبلغ المدفوع الآن:", bg="white", fg="#27ae60", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.paid_entry = tk.Entry(left_panel, width=43, font=("Segoe UI", 11))
        self.paid_entry.insert(0, "0")
        self.paid_entry.pack(pady=5)

        tk.Label(left_panel, text="طريقة الدفع:", bg="white").pack(anchor="w")
        self.method_combo = ttk.Combobox(left_panel, values=["Cash (نقدي)", "Card (فيزا)", "Transfer (تحويل)"], width=40)
        self.method_combo.set("Cash (نقدي)")
        self.method_combo.pack(pady=5)

        tk.Button(left_panel, text="حفظ وإصدار الفاتورة", bg="#27ae60", fg="white", 
                  command=self.save_all, width=35, height=2, font=("Segoe UI", 11, "bold")).pack(pady=20)

        # --- الجهة اليمنى: عرض الجدول (Treeview) ---
        right_panel = tk.Frame(main_body, bg="white", bd=1, relief="solid")
        right_panel.pack(side="right", fill="both", expand=True, padx=10)

        cols = ("Service", "Price")
        self.tree = ttk.Treeview(right_panel, columns=cols, show="headings")
        self.tree.heading("Service", text="الخدمة / العلاج")
        self.tree.heading("Price", text="السعر")
        self.tree.column("Price", width=100, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

        # عرض الإجمالي
        self.total_display = tk.Label(right_panel, text="الإجمالي: 0.00 EGP", 
                                      font=("Segoe UI", 18, "bold"), fg="#e67e22", pady=15)
        self.total_display.pack()

    # ================= الوظائف (Logic) =================

    def load_visits(self):
        """جلب الزيارات التي لم تُدفع فواتيرها بالكامل بعد"""
        conn = create_connection()
        cur = conn.cursor()
        try:
            cur.execute("SELECT v.visit_id, p.name FROM visits v JOIN patients p ON v.patient_id = p.patient_id")
            self.all_visits = cur.fetchall()
            self.visit_combo['values'] = [f"Visit #{v[0]} - {v[1]}" for v in self.all_visits]
        except Exception as e:
            print(f"Error loading visits: {e}")
        finally:
            close_connection(conn)

    def add_to_temp_list(self):
        name = self.item_name_entry.get()
        price = self.price_entry.get()
        if not name or not price: return
        try:
            p = float(price)
            self.temp_items.append((name, p))
            self.tree.insert("", "end", values=(name, f"{p:.2f}"))
            self.update_total_label()
            # مسح الحقول للإضافة التالية
            self.item_name_entry.delete(0, tk.END)
            self.price_entry.delete(0, tk.END)
        except ValueError:
            messagebox.showerror("خطأ", "برجاء إدخال رقم صحيح في خانة السعر")

    def update_total_label(self):
        total = sum(item[1] for item in self.temp_items)
        self.total_display.config(text=f"الإجمالي: {total:.2f} EGP")

    def save_all(self):
        if not self.visit_combo.get() or not self.temp_items:
            messagebox.showwarning("تنبيه", "برجاء اختيار زيارة وإضافة خدمة واحدة على الأقل")
            return

        visit_id = self.visit_combo.get().split(" #")[1].split(" -")[0]
        total = sum(item[1] for item in self.temp_items)
        paid = float(self.paid_entry.get() if self.paid_entry.get() else 0)
        remaining = total - paid
        bill_date = datetime.today().strftime('%Y-%m-%d')

        conn = create_connection()
        cur = conn.cursor()
        try:
            # 1. حفظ الفاتورة الرئيسية
            cur.execute("""INSERT INTO bills (visit_id, total_amount, paid_amount, remaining_amount, bill_date)
                           VALUES (?, ?, ?, ?, ?)""", (visit_id, total, paid, remaining, bill_date))
            
            # الحصول على رقم الفاتورة التي تم إنشاؤها للتو
            bill_id = cur.lastrowid 

            # 2. حفظ عناصر الفاتورة (الخدمات)
            for item in self.temp_items:
                cur.execute("INSERT INTO bill_items (bill_id, item_name, price) VALUES (?, ?, ?)", 
                             (bill_id, item[0], item[1]))

            # 3. حفظ عملية الدفع إذا وجد مبلغ مدفوع
            if paid > 0:
                cur.execute("INSERT INTO payments (bill_id, amount, payment_method, payment_date) VALUES (?, ?, ?, ?)", 
                             (bill_id, paid, self.method_combo.get(), bill_date))

            conn.commit()
            messagebox.showinfo("نجاح", f"تم إصدار الفاتورة رقم {bill_id} بنجاح")
            self.go_back() 

        except Exception as e:
            conn.rollback()
            messagebox.showerror("خطأ في قاعدة البيانات", f"لم يتم الحفظ: {str(e)}")
        finally:
            close_connection(conn)

# --- دالة الفتح الموحدة ---
def open_payments_window(parent):
    BillsPage(parent)

if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw() # إخفاء النافذة الأساسية عند التجربة المنفردة
    open_payments_window(root)
    root.mainloop()