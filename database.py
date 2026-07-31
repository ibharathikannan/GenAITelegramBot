"""
MongoDB connection and data-access helpers.

Template project: to point this bot at a different MongoDB, change MONGO_URI
(and optionally MONGO_DB_NAME / MONGO_COLLECTION_NAME) in .env. No code
changes are required.
"""
import os
from typing import Callable

from bson.json_util import dumps
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import PyMongoError

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "chatbot_db")
MONGO_COLLECTION_NAME = os.getenv("MONGO_COLLECTION_NAME", "data")
CONTEXT_DOC_LIMIT = int(os.getenv("CONTEXT_DOC_LIMIT", "50"))
CONTEXT_CHAR_LIMIT = int(os.getenv("CONTEXT_CHAR_LIMIT", "20000"))

# Documents are ordered by this type priority (rather than recency) before
# truncating, so small/important categories always survive being fed to the
# LLM even if the collection grows past CONTEXT_CHAR_LIMIT. Types not listed
# here sort last.
CONTEXT_TYPE_PRIORITY = ["profile", "education", "service", "skill", "project"]

if not MONGO_URI:
    raise RuntimeError("MONGO_URI is not set. Add it to your .env file.")

client = MongoClient(MONGO_URI)
db = client[MONGO_DB_NAME]
collection = db[MONGO_COLLECTION_NAME]


def get_context_documents() -> str:
    """
    Fetch the most recent documents from the configured collection and
    render them as JSON, ready to drop into an LLM system prompt. Ordered by
    CONTEXT_TYPE_PRIORITY and truncated at document boundaries (never
    mid-document) once CONTEXT_CHAR_LIMIT is reached, so large collections
    don't blow the model's context window.
    """
    try:
        docs = list(collection.find().sort("_id", -1).limit(CONTEXT_DOC_LIMIT))
    except PyMongoError as exc:
        return f"(Could not read MongoDB data: {exc})"

    if not docs:
        return "(No documents found in the configured MongoDB collection.)"

    def priority(doc: dict) -> int:
        doc_type = doc.get("type", "")
        return (
            CONTEXT_TYPE_PRIORITY.index(doc_type)
            if doc_type in CONTEXT_TYPE_PRIORITY
            else len(CONTEXT_TYPE_PRIORITY)
        )

    docs.sort(key=priority)

    parts = []
    total_len = 0
    for doc in docs:
        rendered = dumps(doc, indent=2)
        if parts and total_len + len(rendered) > CONTEXT_CHAR_LIMIT:
            parts.append("... (truncated, remaining documents omitted)")
            break
        parts.append(rendered)
        total_len += len(rendered)
    return "\n\n".join(parts)


def watch_collection(on_change: Callable[[dict, str], None]) -> None:
    """
    Blocking loop that watches the configured collection for inserted,
    updated, or replaced documents and calls on_change(document, operation_type)
    for each one. Meant to run in a background thread.

    Requires MongoDB to run as a replica set (MongoDB Atlas does this by
    default) — change streams aren't available on standalone servers.
    """
    try:
        with collection.watch(
            [{"$match": {"operationType": {"$in": ["insert", "update", "replace"]}}}],
            full_document="updateLookup",
        ) as stream:
            for change in stream:
                document = change.get("fullDocument")
                if document is not None:
                    on_change(document, change["operationType"])
    except PyMongoError as exc:
        print(f"[database] Change stream watcher stopped: {exc}")
