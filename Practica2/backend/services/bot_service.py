# backend/services/bot_service.py
from repositories import bot_repository as repo

def process_message(telegram_user, query_text):
    response_text = "No encontré respuesta"
    query_text_clean = query_text.replace('?', '').replace('¿', '')
    try:
        faq = repo.find_faq_by_keyword(query_text_clean)
        if faq:
            response_text = faq["answer"]
    except Exception as e:
        response_text = f"Error al buscar respuesta: {str(e)}"
    finally:
        try:
            repo.log_query(telegram_user, query_text, response_text)
        except Exception as log_error:
            print(f"Error registrando logs en db: {log_error}")
            
    return response_text
