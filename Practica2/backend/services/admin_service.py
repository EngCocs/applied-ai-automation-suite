# backend/services/admin_service.py
from repositories import admin_repository as repo

#  Logica de Categorias 

def get_all_categories():
    try:
        categories = repo.get_all_categories()
        return {"status": "success", "data": categories}, 200
    except Exception as e:
        return {"status": "error", "message": str(e)}, 500

def get_category_by_id(category_id):
    try:
        category = repo.get_category_by_id(category_id)
        if not category:
            return {"status": "error", "message": "Category not found"}, 404
        return {"status": "success", "data": category}, 200
    except Exception as e:
        return {"status": "error", "message": str(e)}, 500

def create_category(data):
    name = data.get('name')
    if not name:
        return {"status": "error", "message": "Name is required"}, 400
    try:
        new_category = repo.create_category(name)
        return {"status": "success", "data": new_category}, 201
    except Exception as e:
        return {"status": "error", "message": str(e)}, 500

def update_category(category_id, data):
    name = data.get('name')
    if not name:
        return {"status": "error", "message": "Name is required"}, 400
    try:
        updated = repo.update_category(category_id, name)
        if not updated:
            return {"status": "error", "message": "Category not found"}, 404
        return {"status": "success", "data": updated}, 200
    except Exception as e:
        return {"status": "error", "message": str(e)}, 500

def delete_category(category_id):
    try:
        deleted_id = repo.delete_category(category_id)
        if not deleted_id:
            return {"status": "error", "message": "Category not found"}, 404
        return {"status": "success", "message": "Category deleted successfully"}, 200
    except Exception as e:
        return {"status": "error", "message": str(e)}, 500

#  Logica de FAQs 

def get_all_faqs():
    try:
        faqs = repo.get_all_faqs()
        return {"status": "success", "data": faqs}, 200
    except Exception as e:
        return {"status": "error", "message": str(e)}, 500

def get_faq_by_id(faq_id):
    try:
        faq = repo.get_faq_by_id(faq_id)
        if not faq:
            return {"status": "error", "message": "FAQ not found"}, 404
        return {"status": "success", "data": faq}, 200
    except Exception as e:
        return {"status": "error", "message": str(e)}, 500

def create_faq(data):
    category_id = data.get('category_id')
    question = data.get('question')
    answer = data.get('answer')
    if not category_id or not question or not answer:
        return {"status": "error", "message": "category_id, question, and answer are required"}, 400
    try:
        new_faq = repo.create_faq(category_id, question, answer)
        return {"status": "success", "data": new_faq}, 201
    except Exception as e:
        return {"status": "error", "message": str(e)}, 500

def update_faq(faq_id, data):
    category_id = data.get('category_id')
    question = data.get('question')
    answer = data.get('answer')
    if not category_id or not question or not answer:
        return {"status": "error", "message": "category_id, question, and answer are required"}, 400
    try:
        updated = repo.update_faq(faq_id, category_id, question, answer)
        if not updated:
            return {"status": "error", "message": "FAQ not found"}, 404
        return {"status": "success", "data": updated}, 200
    except Exception as e:
        return {"status": "error", "message": str(e)}, 500

def delete_faq(faq_id):
    try:
        deleted_id = repo.delete_faq(faq_id)
        if not deleted_id:
            return {"status": "error", "message": "FAQ not found"}, 404
        return {"status": "success", "message": "FAQ deleted successfully"}, 200
    except Exception as e:
        return {"status": "error", "message": str(e)}, 500
