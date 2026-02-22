import sqlite3

def create_connection():
    try:
        conn = sqlite3.connect("clinic.db")
        conn.row_factory = sqlite3.Row  # مهم عشان تستخدم row["name"]
        print("Connected to SQLite ✅")
        return conn
    except Exception as e:
        print("Error:", e)
        return None

def close_connection(conn):
    if conn:
        conn.close()
        print("Connection closed 🔒")
conn = create_connection()


import appointments
from db import create_connection, close_connection

def create_admin_user():
    conn = create_connection()
    cur = conn.cursor()
    
    # تأكد من أن جدول users يحتوي على أعمدة username و password
    username = "admin"
    password = "admin123"
    
    try:
        cur.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        print("✅ Admin user created successfully!")
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        close_connection(conn)

if __name__ == "__main__":
    conn = create_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM patients")
    patients = cur.fetchall()
    for patient in patients:
        print(dict(patient))  # طباعة كل مريض كقاموس
    
    close_connection(conn)