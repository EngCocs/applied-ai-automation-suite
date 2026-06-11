# backend/controllers/admin_controller.py
from flask import Blueprint, request, jsonify
from services import admin_service as svc

admin_bp = Blueprint('admin', __name__)

# Rutas de Categorias 

@admin_bp.route('/api/categories', methods=['GET'])
def get_categories():
    res, code = svc.get_all_categories()
    return jsonify(res), code

@admin_bp.route('/api/categories/<int:id>', methods=['GET'])
def get_category(id):
    res, code = svc.get_category_by_id(id)
    return jsonify(res), code

@admin_bp.route('/api/categories', methods=['POST'])
def create_category():
    data = request.get_json() or {}
    res, code = svc.create_category(data)
    return jsonify(res), code

@admin_bp.route('/api/categories/<int:id>', methods=['PUT'])
def update_category(id):
    data = request.get_json() or {}
    res, code = svc.update_category(id, data)
    return jsonify(res), code

@admin_bp.route('/api/categories/<int:id>', methods=['DELETE'])
def delete_category(id):
    res, code = svc.delete_category(id)
    return jsonify(res), code

# Rutas de FAQs 

@admin_bp.route('/api/faqs', methods=['GET'])
def get_faqs():
    res, code = svc.get_all_faqs()
    return jsonify(res), code

@admin_bp.route('/api/faqs/<int:id>', methods=['GET'])
def get_faq(id):
    res, code = svc.get_faq_by_id(id)
    return jsonify(res), code

@admin_bp.route('/api/faqs', methods=['POST'])
def create_faq():
    data = request.get_json() or {}
    res, code = svc.create_faq(data)
    return jsonify(res), code

@admin_bp.route('/api/faqs/<int:id>', methods=['PUT'])
def update_faq(id):
    data = request.get_json() or {}
    res, code = svc.update_faq(id, data)
    return jsonify(res), code

@admin_bp.route('/api/faqs/<int:id>', methods=['DELETE'])
def delete_faq(id):
    res, code = svc.delete_faq(id)
    return jsonify(res), code

#  RUTAS PARA AJUSTES 

@admin_bp.route('/api/settings/telegram_group', methods=['GET'])
def get_group_id():
    from config.db import get_db_connection
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT value FROM settings WHERE key='telegram_group_id'")
        row = cur.fetchone()
        cur.close()
        return jsonify({"status": "success", "data": row[0] if row else ""}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        if conn:
            conn.close()

@admin_bp.route('/api/settings/telegram_group', methods=['PUT'])
def update_group_id():
    from config.db import get_db_connection
    data = request.get_json()
    group_id = data.get('group_id', '')
    
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        # Actualiza el valor y si por algun motivo no existe la llave, la crea
        cur.execute("""
            INSERT INTO settings (key, value) VALUES ('telegram_group_id', %s)
            ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value
        """, (group_id,))
        conn.commit()
        cur.close()
        return jsonify({"status": "success", "message": "ID del grupo actualizado"}), 200
    except Exception as e:
        conn.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        if conn:
            conn.close()

# RUTAS PARA ESTADÍSTICAS 
@admin_bp.route('/api/stats', methods=['GET'])
def get_stats():
    from config.db import get_db_connection
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        # 1. Total de consultas
        cur.execute("SELECT COUNT(*) FROM query_logs")
        total_queries = cur.fetchone()[0]
        
        # 2. Últimas 10 consultas (historial)
        cur.execute("SELECT telegram_user, query_text, response_text, created_at FROM query_logs ORDER BY created_at DESC LIMIT 10")
        logs = [{"user": r[0], "query": r[1], "response": r[2], "date": str(r[3])} for r in cur.fetchall()]
        
        cur.close()
        return jsonify({
            "status": "success", 
            "data": {
                "total_queries": total_queries,
                "recent_logs": logs
            }
        }), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        if conn:
            conn.close()