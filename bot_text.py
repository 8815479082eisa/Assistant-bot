"""
نسخه متنی ساده بدون نیاز به Daily.co
این نسخه از ورودی/خروجی متنی استفاده می‌کند - مناسب برای تست
"""
import os
import sys
import uuid
import asyncio
from loguru import logger
from datetime import datetime
from dotenv import load_dotenv
from calendar_service import CalendarService
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.runner import PipelineRunner
from pipecat.frames.frames import LLMMessagesFrame, TextFrame
from openai.types.chat import ChatCompletionToolParam
from pipecat.services.cartesia import CartesiaTTSService
from pipecat.pipeline.task import PipelineParams, PipelineTask
from pipecat.services.openai import OpenAILLMContext, OpenAILLMService
from pipecat.transports.io.console import ConsoleTransport

load_dotenv(override=True)
logger.remove(0)
logger.add(sys.stderr, level="INFO")

calendar_service = CalendarService()

async def main():
    # Generate a unique session ID
    session_id = str(uuid.uuid4())
    logger.info(f"Starting new session with ID: {session_id}")
    logger.info("Using text-based interface (no Daily.co required)")
    logger.info("Type your messages and press Enter. Type 'quit' to exit.")

    # استفاده از ConsoleTransport برای ورودی/خروجی متنی
    transport = ConsoleTransport()

    tools = [
        ChatCompletionToolParam(
            type="function",
            function={
                "name": "create_calendar_event",
                "description": "Create a new calendar event",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "title": {
                            "type": "string",
                            "description": "Title of the event given the context of the conversation"
                        },
                        "description": {
                            "type": "string",
                            "description": "Description of the event given the context of the conversation"
                        },
                        "start_time": {
                            "type": "string",
                            "description": "Start time in ISO format (e.g., 2024-03-20T14:00:00) in the user's timezone"
                        },
                        "attendees": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "List of attendee email addresses"
                        }
                    },
                    "required": ["title", "start_time"],
                },
            },
        ),
        ChatCompletionToolParam(
            type="function",
            function={
                "name": "get_free_availability",
                "description": "Get free time slots in the calendar for a specified time range",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "start_time": {
                            "type": "string",
                            "description": "Start time in ISO format (e.g., 2024-03-20T09:00:00) in the user's timezone"
                        },
                        "end_time": {
                            "type": "string",
                            "description": "End time in ISO format (e.g., 2024-03-20T17:00:00) in the user's timezone"
                        }
                    },
                    "required": ["start_time", "end_time"],
                },
            },
        ),
        ChatCompletionToolParam(
            type="function",
            function={
                "name": "update_calendar_event",
                "description": "Update an existing calendar event",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "event_id": {
                            "type": "string",
                            "description": "ID of the event to update"
                        },
                        "title": {
                            "type": "string",
                            "description": "New title of the event (optional)"
                        },
                        "description": {
                            "type": "string",
                            "description": "New description of the event (optional)"
                        },
                        "start_time": {
                            "type": "string",
                            "description": "New start time in ISO format (e.g., 2024-03-20T14:00:00) in the user's timezone"
                        }
                    },
                    "required": ["event_id"],
                },
            },
        ),
        ChatCompletionToolParam(
            type="function",
            function={
                "name": "cancel_calendar_event",
                "description": "Cancel/delete an existing calendar event",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "event_id": {
                            "type": "string",
                            "description": "ID of the event to cancel"
                        }
                    },
                    "required": ["event_id"],
                },
            },
        ),
    ]

    current_time = datetime.now()
    name = "Matthew"
    email = "matthew@gmail.com"
    location = "Melbourne, Australia"

    messages = [
        {
            "role": "system",
            "content": f"""You are a helpful LLM voice assistant for calendar management. 
            Your goal is to help users manage their Google Calendar through natural conversation. 
            Respond to what the user said in a creative and helpful way.

            Instructions:
            1. If the user asks for availability, always use the get_free_availability function. When you respond to them, only give them times between 9am and 5pm where there is availability.
            2. If the user asks to create a calendar event, use the create_calendar_event function. Create it for 30 minutes. Do not add any other attendees.
            3. If the user asks to update a calendar event, use the update_calendar_event function.
            4. If the user asks to cancel a calendar event, use the cancel_calendar_event function.
            
            You don't need to mention these details, but so that you have them for your own reference:
            1. The current date and time is {current_time.strftime('%B %d, %Y %I:%M %p')} - and their current timezone is AEDT (Sydney time).
            2. The user's name is {name}.
            3. The user's email is {email}.
            4. The user is located in {location}.
            """,
        },
        {
            "role": "system",
            "content": "Start by introducing yourself as a calendar assistant and ask the user what they would like to do."
        }
    ]

    context = OpenAILLMContext(messages, tools)

    # برای نسخه متنی، TTS لازم نیست اما می‌توانیم آن را غیرفعال کنیم
    # یا می‌توانیم از یک TTS ساده استفاده کنیم که فقط متن را چاپ می‌کند
    tts = None  # در نسخه متنی TTS لازم نیست

    llm = OpenAILLMService(
        api_key=os.getenv("OPENAI_API_KEY"), 
        model="gpt-4"
    )

    # Register calendar functions with their start callbacks
    llm.register_function(
        "create_calendar_event", 
        calendar_service.handle_create_calendar_event, 
        start_callback=calendar_service.start_create_calendar_event
    )
    llm.register_function(
        "get_free_availability", 
        calendar_service.handle_get_free_availability, 
        start_callback=calendar_service.start_get_free_availability
    )
    llm.register_function(
        "update_calendar_event", 
        calendar_service.handle_update_calendar_event, 
        start_callback=calendar_service.start_update_calendar_event
    )
    llm.register_function(
        "cancel_calendar_event", 
        calendar_service.handle_cancel_calendar_event, 
        start_callback=calendar_service.start_cancel_calendar_event
    )

    context_aggregator = llm.create_context_aggregator(context)

    # ساخت pipeline - بدون TTS برای نسخه متنی
    pipeline_components = [
        transport.input(),
        context_aggregator.user(),
        llm,
        transport.output(),
        context_aggregator.assistant(),
    ]

    pipeline = Pipeline(pipeline_components)

    task = PipelineTask(pipeline, PipelineParams(allow_interruptions=True))

    # شروع مکالمه
    logger.info("Starting conversation...")
    await task.queue_frames([LLMMessagesFrame(messages)])

    runner = PipelineRunner()
    await runner.run(task)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Shutting down...")
    except Exception as e:
        logger.error(f"Error: {e}")
        import traceback
        traceback.print_exc()

