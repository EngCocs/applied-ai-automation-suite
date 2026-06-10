# backend/repositories/admin_repository.py
from config.db import get_db_connection

# Categorias

def get_all_categories():
    conn = get_db_connection()
    if conn is None:
        raise Exception("Database connection error")
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, name FROM categories ORDER BY id ASC")
        rows = cur.fetchall()
        categories = [{"id": row[0], "name": row[1]} for row in rows]
        cur.close()
        return categories
    finally:
        conn.close()

def get_category_by_id(category_id):
    conn = get_db_connection()
    if conn is None:
        raise Exception("Database connection error")
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, name FROM categories WHERE id = %s", (category_id,))
        row = cur.fetchone()
        cur.close()
        if row:
            return {"id": row[0], "name": row[1]}
        return None
    finally:
        conn.close()

def create_category(name):
    conn = get_db_connection()
    if conn is None:
        raise Exception("Database connection error")
    try:
        cur = conn.cursor()
        cur.execute("INSERT INTO categories (name) VALUES (%s) RETURNING id, name", (name,))
        row = cur.fetchone()
        conn.commit()
        cur.close()
        return {"id": row[0], "name": row[1]}
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def update_category(category_id, name):
    conn = get_db_connection()
    if conn is None:
        raise Exception("Database connection error")
    try:
        cur = conn.cursor()
        cur.execute("UPDATE categories SET name = %s WHERE id = %s RETURNING id, name", (name, category_id))
        row = cur.fetchone()
        conn.commit()
        cur.close()
        if row:
            return {"id": row[0], "name": row[1]}
        return None
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def delete_category(category_id):
    conn = get_db_connection()
    if conn is None:
        raise Exception("Database connection error")
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM categories WHERE id = %s RETURNING id", (category_id,))
        row = cur.fetchone()
        conn.commit()
        cur.close()
        if row:
            return row[0]
        return None
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

# FAQs

def get_all_faqs():
    conn = get_db_connection()
    if conn is None:
        raise Exception("Database connection error")
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, category_id, question, answer FROM faqs ORDER BY id ASC")
        rows = cur.fetchall()
        faqs = [{"id": row[0], "category_id": row[1], "question": row[2], "answer": row[3]} for row in rows]
        cur.close()
        return faqs
    finally:
        conn.close()

def get_faq_by_id(faq_id):
    conn = get_db_connection()
    if conn is None:
        raise Exception("Database connection error")
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, category_id, question, answer FROM faqs WHERE id = %s", (faq_id,))
        row = cur.fetchone()
        cur.close()
        if row:
            return {"id": row[0], "category_id": row[1], "question": row[2], "answer": row[3]}
        return None
    finally:
        conn.close()

def create_faq(category_id, question, answer):
    conn = get_db_connection()
    if conn is None:
        raise Exception("Database connection error")
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO faqs (category_id, question, answer) VALUES (%s, %s, %s) RETURNING id, category_id, question, answer",
            (category_id, question, answer)
        )
        row = cur.fetchone()
        conn.commit()
        cur.close()
        return {"id": row[0], "category_id": row[1], "question": row[2], "answer": row[3]}
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def update_faq(faq_id, category_id, question, answer):
    conn = get_db_connection()
    if conn is None:
        raise Exception("Database connection error")
    try:
        cur = conn.cursor()
        cur.execute(
            "UPDATE faqs SET category_id = %s, question = %s, answer = %s, updated_at = CURRENT_TIMESTAMP WHERE id = %s RETURNING id, category_id, question, answer",
            (category_id, question, answer, faq_id)
        )
        row = cur.fetchone()
        conn.commit()
        cur.close()
        if row:
            return {"id": row[0], "category_id": row[1], "question": row[2], "answer": row[3]}
        return None
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def delete_faq(faq_id):
    conn = get_db_connection()
    if conn is None:
        raise Exception("Database connection error")
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM faqs WHERE id = %s RETURNING id", (faq_id,))
        row = cur.fetchone()
        conn.commit()
        cur.close()
        if row:
            return row[0]
        return None
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()
