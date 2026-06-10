# backend/services/auth_service.py
from repositories import auth_repository as repo

def login(username, password):
    if not username or not password:
        return {"status": "error", "message": "Username and password are required"}, 400
    try:
        user = repo.get_user_by_username(username)
        if not user or user["password_hash"] != password:
            return {"status": "error", "message": "Invalid credentials"}, 401
        
        # Generar un token simple (para fines prácticos)
        token = "token_de_prueba_secret_12345"
        return {
            "status": "success",
            "message": "Login successful",
            "token": token
        }, 200
    except Exception as e:
        return {"status": "error", "message": str(e)}, 500
