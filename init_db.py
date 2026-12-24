import sqlite3

conn = sqlite3.connect("aquaguard.db")
conn.execute("PRAGMA foreign_keys = ON")
cursor=conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS dispensers (
    id TEXT PRIMARY KEY,
    location TEXT NOT NULL
)
""")


cursor.execute("""
CREATE TABLE IF NOT EXISTS cleaning_records (
    id INTEGER PRIMARY KEY,
    dispenser_id TEXT NOT NULL,
    cleaned_on TEXT NOT NULL,
    FOREIGN KEY (dispenser_id) REFERENCES dispensers(id)
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS inspection_records(
    id INTEGER PRIMARY KEY,
    dispenser_id TEXT NOT NULL,
    inspected_on TEXT NOT NULL,
    status TEXT NOT NULL,
    reason TEXT,
    FOREIGN KEY (dispenser_id) REFERENCES dispensers(id)
)
""")


conn.commit()
conn.close()
