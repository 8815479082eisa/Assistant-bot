"""
Telegram Bot fuer Google Calendar Voice Agent
Dieser Bot verwendet OpenAI Whisper fuer Speech-to-Text und Cartesia fuer Text-to-Speech
"""
import os
import asyncio
import json
from datetime import datetime
from dotenv import load_dotenv
from calendar_service_simple import CalendarService
from openai import OpenAI

try:
    from telegram import Update
    from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
    HAS_TELEGRAM = True
except ImportError:
    HAS_TELEGRAM = False
    # Dummy classes برای جلوگیری از خطا
    class Update:
        pass
    class ContextTypes:
        class DEFAULT_TYPE:
            pass

load_dotenv(override=True)

# Einstellungen
calendar_service = CalendarService()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

current_time = datetime.now()
name = "Matthew"
email = "matthew@gmail.com"
location = "Melbourne, Australia"

# Funktionen fuer OpenAI definieren
functions = [
    {
        "type": "function",
        "function": {
            "name": "create_calendar_event",
            "description": "Create a new calendar event",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Title of the event"},
                    "description": {"type": "string", "description": "Description of the event"},
                    "start_time": {"type": "string", "description": "Start time in ISO format (e.g., 2024-03-20T14:00:00)"},
                    "attendees": {"type": "array", "items": {"type": "string"}, "description": "List of attendee email addresses"}
                },
                "required": ["title", "start_time"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_free_availability",
            "description": "Get free time slots in the calendar",
            "parameters": {
                "type": "object",
                "properties": {
                    "start_time": {"type": "string", "description": "Start time in ISO format"},
                    "end_time": {"type": "string", "description": "End time in ISO format"},
                },
                "required": ["start_time", "end_time"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "update_calendar_event",
            "description": "Update an existing calendar event",
            "parameters": {
                "type": "object",
                "properties": {
                    "event_id": {"type": "string", "description": "ID of the event to update"},
                    "title": {"type": "string", "description": "New title (optional)"},
                    "description": {"type": "string", "description": "New description (optional)"},
                    "start_time": {"type": "string", "description": "New start time in ISO format (optional)"},
                },
                "required": ["event_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "cancel_calendar_event",
            "description": "Cancel/delete an existing calendar event",
            "parameters": {
                "type": "object",
                "properties": {
                    "event_id": {"type": "string", "description": "ID of the event to cancel"},
                },
                "required": ["event_id"],
            },
        },
    },
]

# Initiale Nachrichten
def get_initial_messages():
    return [
        {
            "role": "system",
            "content": f"""You are a helpful calendar assistant. 
            Help users manage their Google Calendar through natural conversation.
            
            Instructions:
            1. If the user asks for availability, use get_free_availability. Only show times between 9am and 5pm.
            2. If the user asks to create a calendar event, use create_calendar_event. Create it for 30 minutes.
            3. If the user asks to update a calendar event, use update_calendar_event.
            4. If the user asks to cancel a calendar event, use cancel_calendar_event.
            
            Current information:
            - Date and time: {datetime.now().strftime('%B %d, %Y %I:%M %p')} (AEDT timezone)
            - User's name: {name}
            - User's email: {email}
            - Location: {location}
            """
        },
        {
            "role": "system",
            "content": "Start by introducing yourself as a calendar assistant and ask what the user would like to do."
        }
    ]

# User sessions speichern
user_sessions = {}

async def run_function_call(function_name, arguments):
    """Kalenderfunktionen ausfuehren"""
    if function_name == "create_calendar_event":
        if "start_time" in arguments:
            arguments["start_time_str"] = arguments.pop("start_time")
        return await calendar_service.create_calendar_event(**arguments)
    elif function_name == "get_free_availability":
        if "start_time" in arguments:
            arguments["start_time_str"] = arguments.pop("start_time")
        if "end_time" in arguments:
            arguments["end_time_str"] = arguments.pop("end_time")
        return await calendar_service.get_free_availability(**arguments)
    elif function_name == "update_calendar_event":
        if "start_time" in arguments:
            arguments["start_time_str"] = arguments.pop("start_time")
        return await calendar_service.update_calendar_event(**arguments)
    elif function_name == "cancel_calendar_event":
        return await calendar_service.cancel_calendar_event(**arguments)
    else:
        return {"error": f"Unknown function: {function_name}"}

def text_to_speech(text):
    """Text zu Sprache mit Cartesia konvertieren"""
    try:
        import requests
        
        api_key = os.getenv("CARTESIA_API_KEY")
        if not api_key:
            return None
        
        url = "https://api.cartesia.ai/tts/v1/speech"
        headers = {
            "x-api-key": api_key,
            "Content-Type": "application/json"
        }
        data = {
            "model_id": "sonic-english",
            "text": text,
            "voice_id": "421b3369-f63f-4b03-8980-37a44df1d4e8"
        }
        
        response = requests.post(url, json=data, headers=headers)
        if response.status_code == 200:
            return response.content
        else:
            return None
    except Exception as e:
        print(f"Fehler bei TTS: {e}")
        return None

async def process_message(user_id, text):
    """Nachricht verarbeiten und Antwort generieren"""
    # Session initialisieren falls nicht vorhanden
    if user_id not in user_sessions:
        user_sessions[user_id] = {
            "messages": get_initial_messages()
        }
    
    messages = user_sessions[user_id]["messages"]
    
    # Benutzernachricht hinzufuegen
    messages.append({"role": "user", "content": text})
    
    # OpenAI aufrufen
    response = client.chat.completions.create(
        model="gpt-4",
        messages=messages,
        tools=functions,
        tool_choice="auto"
    )
    
    message = response.choices[0].message
    
    # Pruefen ob Funktion aufgerufen werden soll
    if message.tool_calls:
        messages.append({
            "role": "assistant",
            "content": message.content,
            "tool_calls": [
                {
                    "id": tc.id,
                    "type": tc.type,
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments
                    }
                } for tc in message.tool_calls
            ]
        })
        
        for tool_call in message.tool_calls:
            function_name = tool_call.function.name
            arguments = json.loads(tool_call.function.arguments)
            
            function_result = await run_function_call(function_name, arguments)
            
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": function_name,
                "content": json.dumps(function_result)
            })
        
        response = client.chat.completions.create(
            model="gpt-4",
            messages=messages,
            tools=functions,
            tool_choice="auto"
        )
        message = response.choices[0].message
    
    # Antwort extrahieren
    assistant_message = message.content or ""
    
    if not message.tool_calls:
        messages.append({"role": "assistant", "content": assistant_message})
    
    return assistant_message

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler fuer /start Befehl"""
    welcome_message = (
        "👋 Willkommen beim Google Calendar Voice Agent!\n\n"
        "Ich kann Ihnen helfen:\n"
        "📅 Termine zu erstellen\n"
        "🔍 Verfuegbare Zeiten zu finden\n"
        "✏️ Termine zu aktualisieren\n"
        "❌ Termine zu loeschen\n\n"
        "Sie koennen mir Textnachrichten senden oder Sprachnachrichten aufnehmen.\n"
        "Verwenden Sie /help fuer weitere Informationen."
    )
    await update.message.reply_text(welcome_message)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler fuer /help Befehl"""
    help_text = (
        "📚 Verfuegbare Befehle:\n\n"
        "/start - Bot starten\n"
        "/help - Diese Hilfe anzeigen\n"
        "/reset - Gespraech zuruecksetzen\n\n"
        "💡 Tipps:\n"
        "- Senden Sie Textnachrichten oder Sprachnachrichten\n"
        "- Ich verstehe sowohl Deutsch als auch Englisch\n"
        "- Beispiel: 'Erstelle einen Termin fuer morgen um 15 Uhr'"
    )
    await update.message.reply_text(help_text)

async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler fuer /reset Befehl"""
    user_id = update.effective_user.id
    if user_id in user_sessions:
        del user_sessions[user_id]
    await update.message.reply_text("✅ Gespraech zurueckgesetzt. Beginnen wir von vorne!")

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler fuer Textnachrichten"""
    user_id = update.effective_user.id
    text = update.message.text
    
    # Typing-Indikator anzeigen
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
    
    try:
        response = await process_message(user_id, text)
        await update.message.reply_text(response)
    except Exception as e:
        await update.message.reply_text(f"❌ Fehler: {str(e)}")

async def handle_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler fuer Sprachnachrichten"""
    user_id = update.effective_user.id
    voice = update.message.voice
    
    # Typing-Indikator anzeigen
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
    
    try:
        # Sprachnachricht herunterladen
        file = await context.bot.get_file(voice.file_id)
        
        # Temporare Datei speichern
        temp_file = f"temp_voice_{user_id}.ogg"
        await file.download_to_drive(temp_file)
        
        # Mit Whisper zu Text konvertieren
        with open(temp_file, "rb") as f:
            transcript = client.audio.transcriptions.create(
                model="whisper-1",
                file=f,
                language="de"
            )
        
        user_text = transcript.text
        await update.message.reply_text(f"🎤 Sie sagten: {user_text}")
        
        # Nachricht verarbeiten
        response = await process_message(user_id, user_text)
        
        # Antwort senden
        await update.message.reply_text(response)
        
        # Optional: Antwort als Sprachnachricht senden
        audio_data = text_to_speech(response)
        if audio_data:
            from io import BytesIO
            audio_file = BytesIO(audio_data)
            audio_file.name = "response.ogg"
            await update.message.reply_voice(voice=audio_file, duration=len(response) // 10)
        
        # Temporare Datei loeschen
        try:
            os.remove(temp_file)
        except:
            pass
            
    except Exception as e:
        await update.message.reply_text(f"❌ Fehler bei der Sprachverarbeitung: {str(e)}")

async def handle_audio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler fuer Audiodateien"""
    await handle_voice(update, context)

def main():
    """Hauptfunktion"""
    if not HAS_TELEGRAM:
        print("❌ python-telegram-bot ist nicht installiert.")
        print("Bitte installieren: pip install python-telegram-bot")
        return
    
    if not TELEGRAM_BOT_TOKEN:
        print("❌ TELEGRAM_BOT_TOKEN ist nicht in .env gesetzt!")
        print("Bitte erstellen Sie einen Bot bei @BotFather und fuegen Sie den Token zu .env hinzu:")
        print("TELEGRAM_BOT_TOKEN=your_token_here")
        return
    
    # Bot initialisieren
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    
    # Handler registrieren
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("reset", reset))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    application.add_handler(MessageHandler(filters.VOICE, handle_voice))
    application.add_handler(MessageHandler(filters.AUDIO, handle_audio))
    
    # Bot starten
    print("🤖 Telegram Bot wird gestartet...")
    print("Druecken Sie Ctrl+C zum Beenden")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()

