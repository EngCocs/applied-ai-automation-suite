import os
import psycopg2

def get_db_connection():
    try:
        
        conn = psycopg2.connect(
            host=os.environ.get('POSTGRES_HOST', 'db'),
            database=os.environ.get('POSTGRES_DB', 'smartbot_db'),
            user=os.environ.get('POSTGRES_USER', 'postgres'),
            password=os.environ.get('POSTGRES_PASSWORD', 'tu_password_seguro')
        )
        return conn
    except Exception as e:
        print(f"Error conectando a la base de datos: {e}")
        return None