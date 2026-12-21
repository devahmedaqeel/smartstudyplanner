import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), "smart_study_planner.db")
con = sqlite3.connect(db_path)
cur = con.cursor()
cur.execute("UPDATE users SET full_name = 'System Administrator' WHERE role = 'admin'")
con.commit()
print("Updated admin:", con.total_changes)
cur.execute("SELECT id, username, email, full_name, role FROM users WHERE role = 'admin'")
print("Admin in DB:", cur.fetchall())
con.close()
