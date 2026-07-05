import sqlite3
conn = sqlite3.connect('ticket_booking.db')
rows = conn.execute("SELECT id, email, is_admin FROM users").fetchall()
for r in rows:
    print(r)
