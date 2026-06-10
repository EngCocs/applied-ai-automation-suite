# backend/controllers/auth_controller.py
from flask import Blueprint, request, jsonify
from services import auth_service as svc

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/api/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    username = data.get('username')
    password = data.get('password')
    
    res, code = svc.login(username, password)
    return jsonify(res), code
