"""
Telegram chatbot that answers questions grounded in MongoDB data via Groq's
llama-3.3-70b-versatile, and pushes a Telegram notification whenever a
document is inserted or updated in the configured MongoDB collection.

Template project: change MONGO_URI (and optionally MONGO_DB_NAME /
MONGO_COLLECTION_NAME) in .env to point this at a different dataset — no
code changes required.
"""
import asyncio
import os
import re
import threading

from aiogram import Bot, Dispatcher, executor, types
from dotenv import load_dotenv
from groq import Groq

from database import get_context_documents, watch_collection

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")  # optional: chat notified on new data
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
ASSISTANT_OWNER_NAME = os.getenv("ASSISTANT_OWNER_NAME", "Bharathikannan")

if not TELEGRAM_BOT_TOKEN:
    raise RuntimeError("TELEGRAM_BOT_TOKEN is not set. Add it to your .env file.")
if not GROQ_API_KEY:
    raise RuntimeError("GROQ_API_KEY is not set. Add it to your .env file.")

groq_client = Groq(api_key=GROQ_API_KEY)

bot = Bot(token=TELEGRAM_BOT_TOKEN)
dispatcher = Dispatcher(bot)


class Reference:
    """Keeps the assistant's last reply so follow-up messages stay in context."""

    def __init__(self) -> None:
        self.response = ""


reference = Reference()


def clear_past():
    """Clear the past response from the reference object."""
    reference.response = ""


@dispatcher.message_handler(commands=["clear"])
async def clear(message: types.Message):
    """Handler to clear the past response from the reference object."""
    clear_past()
    await message.reply("Cleared past response")


@dispatcher.message_handler(commands=["start"])
async def welcome(message: types.Message):
    """This handler receives messages with `/start`."""
    await message.reply(
        f"Hi! I'm {ASSISTANT_OWNER_NAME}'s professional chat assistant.\n"
        f"Ask me anything about {ASSISTANT_OWNER_NAME}'s education, skills, "
        "experience, or projects."
    )


@dispatcher.message_handler(commands=["help"])
async def helper(message: types.Message):
    """A handler to display the help menu."""
    help_command = f"""
Here's what I can do:
/start - start the conversation
/clear - clear the past conversation and context
/help - show this help menu

Just send me a message and I'll answer with details about {ASSISTANT_OWNER_NAME}'s
education, skills, experience, and projects.
"""
    await message.reply(help_command)


GREETING_RESPONSE = (
    f"I'm {ASSISTANT_OWNER_NAME}'s chat assistant, and I'm here to explain his "
    "expertise and projects. What would you like to know?"
)
GREETING_PHRASES = {
    "hi", "hii", "hiii", "hiiii", "hello", "helo", "hey", "heyy", "heya",
    "hiya", "yo", "sup", "greetings",
    "good morning", "good afternoon", "good evening",
    "hi there", "hello there", "hey there",
}


def _is_greeting(text: str) -> bool:
    normalized = re.sub(r"[^\w\s]", "", text.strip().lower())
    return normalized in GREETING_PHRASES


def _ask_groq(user_text: str, context: str, previous_response: str) -> str:
    """Blocking Groq call, run off the event loop via asyncio.to_thread."""
    system_prompt = (
        f"You are {ASSISTANT_OWNER_NAME}'s professional chat assistant. Answer "
        f"questions about {ASSISTANT_OWNER_NAME}'s education, skills, professional "
        "experience, and projects clearly, confidently, and in a professional "
        "tone, using the background information below as your source of truth. "
        "If something isn't covered by this information, say you don't have "
        "that detail rather than guessing. Never mention databases, data "
        "sources, or how this information was stored or retrieved — just "
        "answer naturally, as a knowledgeable professional assistant would.\n\n"
        f"Background information:\n{context}"
    )
    messages = [{"role": "system", "content": system_prompt}]
    if previous_response:
        messages.append({"role": "assistant", "content": previous_response})
    messages.append({"role": "user", "content": user_text})

    response = groq_client.chat.completions.create(model=GROQ_MODEL, messages=messages)
    return response.choices[0].message.content


@dispatcher.message_handler()
async def chat(message: types.Message):
    """Handler that answers using MongoDB data via the Groq API."""
    print(f">>> User (chat_id={message.chat.id}): \n\t{message.text}")

    if _is_greeting(message.text):
        reference.response = GREETING_RESPONSE
        await bot.send_message(chat_id=message.chat.id, text=GREETING_RESPONSE)
        return

    context = get_context_documents()
    reply_text = await asyncio.to_thread(_ask_groq, message.text, context, reference.response)
    reference.response = reply_text
    print(f">>> Assistant: \n\t{reply_text}")
    await bot.send_message(chat_id=message.chat.id, text=reply_text)


NOTIFICATION_SKIP_FIELDS = {"_id", "type", "id"}


def _humanize_field(key: str) -> str:
    return key.replace("_", " ").strip().title()


def _humanize_value(value) -> str:
    if isinstance(value, list):
        return ", ".join(str(v) for v in value)
    if isinstance(value, dict):
        return "; ".join(f"{_humanize_field(k)}: {_humanize_value(v)}" for k, v in value.items())
    return str(value)


def _format_notification(document: dict, operation_type: str) -> str:
    """Render a document as plain, readable text instead of raw JSON."""
    verb = "added" if operation_type == "insert" else "updated"
    category = str(document.get("type", "record")).replace("_", " ")
    title = document.get("name") or document.get("title") or document.get("degree") or category.title()

    lines = [f"{category.title()} {verb}: {title}"]
    for key, value in document.items():
        if key in NOTIFICATION_SKIP_FIELDS or value in (None, ""):
            continue
        if key in ("name", "title", "degree") and str(value) == str(title):
            continue
        lines.append(f"{_humanize_field(key)}: {_humanize_value(value)}")

    text = "\n".join(lines)
    if len(text) > 3500:
        text = text[:3500] + "\n... (truncated)"
    return text


def _watch_and_notify(loop: asyncio.AbstractEventLoop) -> None:
    """Runs in a background thread; notifies TELEGRAM_CHAT_ID on inserts/updates."""
    if not TELEGRAM_CHAT_ID:
        print("[notifications] TELEGRAM_CHAT_ID not set - skipping data-change notifications.")
        return

    def on_change(document: dict, operation_type: str) -> None:
        text = _format_notification(document, operation_type)
        print(f"[notifications] {text.splitlines()[0]}")
        asyncio.run_coroutine_threadsafe(
            bot.send_message(chat_id=TELEGRAM_CHAT_ID, text=text), loop
        )

    watch_collection(on_change)


async def on_startup(_dispatcher: Dispatcher) -> None:
    loop = asyncio.get_running_loop()
    threading.Thread(target=_watch_and_notify, args=(loop,), daemon=True).start()


if __name__ == "__main__":
    executor.start_polling(dispatcher, skip_updates=False, on_startup=on_startup)
