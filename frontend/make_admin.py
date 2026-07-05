@"
import sqlite3
conn = sqlite3.connect('ticket_booking.db')
conn.execute("UPDATE users SET is_admin = 1 WHERE email = 'lavanya.s.@princedrkvasudevan.com'")
conn.commit()
print('Done, rows updated:', conn.total_changes)
"@ | Out-File -Encoding utf8 make_admin.py