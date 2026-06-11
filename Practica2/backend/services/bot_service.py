# backend/services/bot_service.py
import unicodedata
from repositories import bot_repository as repo

def normalize_text(text):
    """Limpia el texto: quita tildes, signos y lo pasa a minúsculas."""
    if not text: 
        return ""
    text = ''.join(c for c in unicodedata.normalize('NFD', text) if unicodedata.category(c) != 'Mn')
    return text.replace('?', '').replace('¿', '').strip().lower()

def process_message(telegram_user, query_text):
    response_text = "No encontré respuesta"
    
    # 1. Limpiamos lo que el usuario escribió en Telegram
    user_query_clean = normalize_text(query_text)
    
    try:
        # 2. Traemos todas las FAQs de la BD
        all_faqs = repo.get_all_faqs()
        
        # 3. Buscamos la coincidencia en la memoria de Python
        for faq in all_faqs:
            # Limpiamos la pregunta tal como está guardada en la base de datos
            db_question_clean = normalize_text(faq["question"])
            
            # Si el texto que escribiste es parte de la pregunta en la BD, respondemos
            if user_query_clean in db_question_clean:
                response_text = faq["answer"]
                break
                
    except Exception as e:
        response_text = f"Error al buscar respuesta: {str(e)}"
    finally:
        try:
            repo.log_query(telegram_user, query_text, response_text)
        except Exception as log_error:
            print(f"Error registrando logs en db: {log_error}")
            
    return response_text