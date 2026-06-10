# backend/controllers/bot_controller.py
import os
import asyncio
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from services import bot_service as svc

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome_text = "¡Hola! Soy tu bot de preguntas frecuentes (SmartBot). Escribeme tu duda y con gusto te responderé."
    await update.message.reply_text(welcome_text)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user.username or update.message.from_user.first_name or "UsuarioTelegram"
    text = update.message.text
    
    response_text = svc.process_message(user, text)
    await update.message.reply_text(response_text)

def start_bot():
    token = os.environ.get('TELEGRAM_BOT_TOKEN')
    if not token or token == "tu_token_aqui_123456789":
        print("Telegram Bot Token no configurado o invalido. El bot no se iniciará.")
        return
        
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        application = Application.builder().token(token).build()
        application.add_handler(CommandHandler("start", start_command))
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
        
        print("Iniciando bot de Telegram en modo Polling...")
        application.run_polling(drop_pending_updates=True, stop_signals=None)
    except Exception as e:
        print(f"Error al iniciar el bot de Telegram: {e}")
