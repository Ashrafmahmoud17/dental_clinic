from db import create_connection

conn = create_connection()
cursor = conn.cursor()

with open("database.sql", "r") as f:
    cursor.executescript(f.read())

conn.commit()
conn.close()

print("Database Created ✅")