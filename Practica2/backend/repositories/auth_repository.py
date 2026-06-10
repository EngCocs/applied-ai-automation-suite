# backend/repositories/auth_repository.py
from config.db import get_db_connection

def get_user_by_username(username):
    conn = get_db_connection()
    if conn is None:
        raise Exception("Database connection error")
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, username, password_hash FROM admin_users WHERE username = %s", (username,))
        row = cur.fetchone()
        cur.close()
        if row:
            return {
                "id": row[0],
                "username": row[1],
                "password_hash": row[2]
            }
        return None
    finally:
        conn.close()
