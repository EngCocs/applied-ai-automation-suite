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
