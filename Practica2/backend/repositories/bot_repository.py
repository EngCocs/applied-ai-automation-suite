# backend/repositories/bot_repository.py
from config.db import get_db_connection

def find_faq_by_keyword(keyword):
    conn = get_db_connection()
    if conn is None:
        raise Exception("Database connection error")
    try:
        cur = conn.cursor()
        search_pattern = f"%{keyword}%"
        cur.execute(
            "SELECT question, answer FROM faqs WHERE question ILIKE %s OR answer ILIKE %s LIMIT 1",
            (search_pattern, search_pattern)
        )
        row = cur.fetchone()
        cur.close()
        if row:
            return {
                "question": row[0],
                "answer": row[1]
            }
        return None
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
