"""
نسخه ساده و مستقل بدون نیاز به Daily.co یا pipecat
این نسخه مستقیماً از OpenAI و Google Calendar API استفاده می‌کند
"""
import os
import sys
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

# توابع تقویم از طریق calendar_service فراخوانی می‌شوند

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
    """اجرای توابع تقویم"""
    if function_name == "create_calendar_event":
        # تبدیل start_time به start_time_str
        if "start_time" in arguments:
            arguments["start_time_str"] = arguments.pop("start_time")
        return await calendar_service.create_calendar_event(**arguments)
    elif function_name == "get_free_availability":
        # تبدیل start_time و end_time به start_time_str و end_time_str
        if "start_time" in arguments:
            arguments["start_time_str"] = arguments.pop("start_time")
        if "end_time" in arguments:
            arguments["end_time_str"] = arguments.pop("end_time")
        return await calendar_service.get_free_availability(**arguments)
    elif function_name == "update_calendar_event":
        # تبدیل start_time به start_time_str
        if "start_time" in arguments:
            arguments["start_time_str"] = arguments.pop("start_time")
        return await calendar_service.update_calendar_event(**arguments)
    elif function_name == "cancel_calendar_event":
        return await calendar_service.cancel_calendar_event(**arguments)
    else:
        return {"error": f"Unknown function: {function_name}"}

async def main_async():
    print("=" * 60)
    print("Google Calendar Voice Agent - Text Version")
    print("=" * 60)
    print("Type your messages. Type 'quit' or 'exit' to end the conversation.")
    print("=" * 60)
    print()
    
    while True:
        try:
            # دریافت ورودی کاربر
            user_input = input("\nYou: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\nGoodbye!")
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
                # اضافه کردن پاسخ assistant به پیام‌ها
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
                
                # اجرای تمام tool calls
                for tool_call in message.tool_calls:
                    function_name = tool_call.function.name
                    arguments = json.loads(tool_call.function.arguments)
                    
                    print(f"\n[Calling function: {function_name}]")
                    function_result = await run_function_call(function_name, arguments)
                    
                    # اضافه کردن نتیجه tool call به پیام‌ها
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "name": function_name,
                        "content": json.dumps(function_result)
                    })
                
                # دریافت پاسخ نهایی از LLM
                response = client.chat.completions.create(
                    model="gpt-4",
                    messages=messages,
                    tools=functions,
                    tool_choice="auto"
                )
                message = response.choices[0].message
            
            # نمایش پاسخ
            assistant_message = message.content or ""
            if assistant_message:
                print(f"\nAssistant: {assistant_message}")
            
            # اضافه کردن پاسخ به تاریخچه (اگر tool call نبود)
            if not message.tool_calls:
                messages.append({"role": "assistant", "content": assistant_message})
            
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}")
            import traceback
            traceback.print_exc()

def main():
    """تابع اصلی برای اجرای async"""
    import asyncio
    try:
        asyncio.run(main_async())
    except KeyboardInterrupt:
        print("\n\nGoodbye!")
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

