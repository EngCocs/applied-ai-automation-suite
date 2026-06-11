# backend/repositories/bot_repository.py
from config.db import get_db_connection

def get_all_faqs():
    conn = get_db_connection()
    if conn is None:
        raise Exception("Database connection error")
    try:
        cur = conn.cursor()
        # Traemos TODO el catálogo de preguntas
        cur.execute("SELECT question, answer FROM faqs")
        rows = cur.fetchall()
        cur.close()
        
        if rows:
            return [{"question": row[0], "answer": row[1]} for row in rows]
        return []
    finally:
        conn.close()

def log_query(telegram_user, query_text, response_text):
    conn = get_db_connection()
    if conn is None:
        raise Exception("Database connection error")
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO query_logs (telegram_user, query_text, response_text) VALUES (%s, %s, %s)",
            (telegram_user, query_text, response_text)
        )
        conn.commit()
        cur.close()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()