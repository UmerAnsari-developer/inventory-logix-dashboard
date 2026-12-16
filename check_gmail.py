import sys
sys.path.insert(0, '.')
from app import create_app
app = create_app()
with app.app_context():
    from app.database.connection import get_connection
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, username, email, role, is_active FROM users WHERE email LIKE '%gmail%'")
    for row in cur.fetchall():
        print('id=' + str(row['id']) + ', username=' + row['username'] + ', email=' + row['email'] + ', role=' + row['role'] + ', active=' + str(row['is_active']))
