"""
Einfache Sprachversion ohne Daily.co oder pipecat
Diese Version verwendet OpenAI Whisper fuer Speech-to-Text und Cartesia fuer Text-to-Speech
"""
import os
import sys
import asyncio
from datetime import datetime
from dotenv import load_dotenv
from calendar_service_simple import CalendarService
from openai import OpenAI

load_dotenv(override=True)

# تنظیمات
calendar_service = CalendarService()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

current_time = datetime.now()
name = "Matthew"
email = "matthew@gmail.com"
location = "Melbourne, Australia"

# تعریف توابع برای OpenAI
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

# پیام‌های اولیه
messages = [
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
        - Date and time: {current_time.strftime('%B %d, %Y %I:%M %p')} (AEDT timezone)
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

def record_audio(duration=20):
    """Audio vom Mikrofon aufnehmen"""
    try:
        import pyaudio
        import wave
        
        CHUNK = 1024
        FORMAT = pyaudio.paInt16
        CHANNELS = 1
        RATE = 16000
        
        p = pyaudio.PyAudio()
        
        print(f"🎤 Aufnahme laeuft... ({duration} Sekunden)")
        stream = p.open(format=FORMAT,
                      channels=CHANNELS,
                      rate=RATE,
                      input=True,
                      frames_per_buffer=CHUNK)
        
        frames = []
        for _ in range(0, int(RATE / CHUNK * duration)):
            data = stream.read(CHUNK)
            frames.append(data)
        
        stream.stop_stream()
        stream.close()
        p.terminate()
        
        # ذخیره موقت
        temp_file = "temp_audio.wav"
        wf = wave.open(temp_file, 'wb')
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(p.get_sample_size(FORMAT))
        wf.setframerate(RATE)
        wf.writeframes(b''.join(frames))
        wf.close()
        
        return temp_file
    except ImportError:
        print("❌ PyAudio ist nicht installiert. Bitte installieren:")
        print("  Windows: pip install pyaudio")
        print("  Linux: sudo apt-get install portaudio19-dev && pip install pyaudio")
        print("  Mac: brew install portaudio && pip install pyaudio")
        return None
    except Exception as e:
        print(f"❌ Fehler beim Aufnehmen: {e}")
        return None

def text_to_speech(text):
    """Text zu Sprache mit Cartesia konvertieren"""
    try:
        import requests
        
        api_key = os.getenv("CARTESIA_API_KEY")
        if not api_key:
            print("⚠️ CARTESIA_API_KEY ist nicht gesetzt. Antwort wird als Text angezeigt.")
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
            audio_file = "temp_response.wav"
            with open(audio_file, "wb") as f:
                f.write(response.content)
            return audio_file
        else:
            print(f"⚠️ Fehler bei TTS: {response.status_code}")
            return None
    except Exception as e:
        print(f"⚠️ Fehler bei TTS: {e}")
        return None

def play_audio(audio_file):
    """Audiodatei abspielen"""
    try:
        import pygame
        pygame.mixer.init()
        pygame.mixer.music.load(audio_file)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            pygame.time.wait(100)
        pygame.mixer.quit()
    except ImportError:
        print("⚠️ pygame ist nicht installiert. Bitte installieren: pip install pygame")
        return False
    except Exception as e:
        print(f"⚠️ Fehler beim Abspielen: {e}")
        return False

async def main_async():
    print("=" * 60)
    print("Google Calendar Voice Agent - Sprachversion")
    print("=" * 60)
    print("Sprechen Sie ins Mikrofon. Zum Beenden Ctrl+C druecken.")
    print("=" * 60)
    print()
    
    # Abhaengigkeiten pruefen
    try:
        import pyaudio
    except ImportError:
        print("❌ PyAudio ist nicht installiert.")
        print("Bitte installieren:")
        print("  Windows: pip install pyaudio")
        print("  Linux: sudo apt-get install portaudio19-dev && pip install pyaudio")
        print("  Mac: brew install portaudio && pip install pyaudio")
        return
    
    try:
        import pygame
    except ImportError:
        print("⚠️ pygame ist nicht installiert. Audio wird nicht abgespielt.")
        print("Bitte installieren: pip install pygame")
    
    while True:
        try:
            # Audio aufnehmen
            audio_file = record_audio(duration=20)
            if not audio_file:
                continue
            
            print("🔄 Verarbeitung...")
            
            # Audio zu Text mit Whisper konvertieren
            with open(audio_file, "rb") as f:
                transcript = client.audio.transcriptions.create(
                    model="whisper-1",
                    file=f,
                    language="de"
                )
            
            user_input = transcript.text
            print(f"\n🎤 Sie sagten: {user_input}")
            
            if user_input.lower() in ['quit', 'exit', 'stop', 'beenden', 'aufhören', 'ende']:
                print("\n👋 Auf Wiedersehen!")
                break
            
            if not user_input:
                continue
            
            # اضافه کردن پیام کاربر
            messages.append({"role": "user", "content": user_input})
            
            # فراخوانی OpenAI
            response = client.chat.completions.create(
                model="gpt-4",
                messages=messages,
                tools=functions,
                tool_choice="auto"
            )
            
            message = response.choices[0].message
            
            # بررسی اینکه آیا باید تابعی فراخوانی شود
            if message.tool_calls:
                import json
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
                    
                    print(f"\n[📅 Calling function: {function_name}]")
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
            
            # نمایش و پخش پاسخ
            assistant_message = message.content or ""
            if assistant_message:
                print(f"\n🤖 Assistant: {assistant_message}")
                
                # Zu Audio konvertieren und abspielen
                audio_response = text_to_speech(assistant_message)
                if audio_response:
                    print("🔊 Antwort wird abgespielt...")
                    play_audio(audio_response)
            
            if not message.tool_calls:
                messages.append({"role": "assistant", "content": assistant_message})
            
            # Temporaere Dateien loeschen
            try:
                if os.path.exists(audio_file):
                    os.remove(audio_file)
                if os.path.exists("temp_response.wav"):
                    os.remove("temp_response.wav")
            except:
                pass
            
        except KeyboardInterrupt:
            print("\n\n👋 Auf Wiedersehen!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            import traceback
            traceback.print_exc()

def main():
    """Hauptfunktion fuer async Ausfuehrung"""
    try:
        asyncio.run(main_async())
    except KeyboardInterrupt:
        print("\n\n👋 Auf Wiedersehen!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

