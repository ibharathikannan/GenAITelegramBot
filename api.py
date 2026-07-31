"""
FastAPI backend exposing CRUD endpoints over the same MongoDB collection the
Telegram bot reads from (profile, education, skills, services, projects), so
the Angular admin UI can edit that data directly.

The bot's own polling loop is started in this process's startup event too,
so a single process (and single Docker container) serves the API, the
notification watcher, and the Telegram bot.

Template project: swap MONGO_URI / MONGO_DB_NAME / MONGO_COLLECTION_NAME in
.env to point this at a different dataset. The CRUD endpoints below assume
documents with a "type" field ("profile", "education", "skill", "service",
"project") — adjust ITEM_TYPES if your schema differs.
"""
import asyncio
import os
from typing import List

from bson import ObjectId
from bson.errors import InvalidId
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import main as bot_main
from database import collection

app = FastAPI(title="Profile Admin API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def _oid(item_id: str) -> ObjectId:
    try:
        return ObjectId(item_id)
    except (InvalidId, TypeError):
        raise HTTPException(status_code=400, detail="Invalid id")


def _serialize(doc: dict) -> dict:
    doc = dict(doc)
    doc["id"] = str(doc.pop("_id"))
    doc.pop("type", None)
    return doc


class ContactInfo(BaseModel):
    email: str = ""
    phone: str = ""


class Profile(BaseModel):
    name: str = ""
    title: str = ""
    subtitle: str = ""
    location: str = ""
    tagline: str = ""
    contact: ContactInfo = ContactInfo()


class EducationItem(BaseModel):
    degree: str
    institution: str
    location: str = ""
    description: str = ""


class SkillItem(BaseModel):
    name: str
    category: str = ""
    description: str = ""


class ServiceItem(BaseModel):
    title: str
    description: str = ""


class ProjectItem(BaseModel):
    name: str
    description: str = ""
    technologies: List[str] = []
    link: str = ""


@app.get("/api/profile")
def get_profile():
    doc = collection.find_one({"type": "profile"})
    return _serialize(doc) if doc else {}


@app.put("/api/profile")
def update_profile(payload: Profile):
    data = payload.model_dump()
    data["type"] = "profile"
    collection.update_one({"type": "profile"}, {"$set": data}, upsert=True)
    return get_profile()


def _list_items(item_type: str) -> List[dict]:
    return [_serialize(d) for d in collection.find({"type": item_type})]


def _create_item(item_type: str, payload: BaseModel) -> dict:
    data = payload.model_dump()
    data["type"] = item_type
    result = collection.insert_one(data)
    return _serialize(collection.find_one({"_id": result.inserted_id}))


def _update_item(item_type: str, item_id: str, payload: BaseModel) -> dict:
    data = payload.model_dump()
    data["type"] = item_type
    result = collection.update_one({"_id": _oid(item_id), "type": item_type}, {"$set": data})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Not found")
    return _serialize(collection.find_one({"_id": _oid(item_id)}))


def _delete_item(item_type: str, item_id: str) -> dict:
    result = collection.delete_one({"_id": _oid(item_id), "type": item_type})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Not found")
    return {"deleted": True}


@app.get("/api/education")
def list_education():
    return _list_items("education")


@app.post("/api/education")
def create_education(payload: EducationItem):
    return _create_item("education", payload)


@app.put("/api/education/{item_id}")
def update_education(item_id: str, payload: EducationItem):
    return _update_item("education", item_id, payload)


@app.delete("/api/education/{item_id}")
def delete_education(item_id: str):
    return _delete_item("education", item_id)


@app.get("/api/skills")
def list_skills():
    return _list_items("skill")


@app.post("/api/skills")
def create_skill(payload: SkillItem):
    return _create_item("skill", payload)


@app.put("/api/skills/{item_id}")
def update_skill(item_id: str, payload: SkillItem):
    return _update_item("skill", item_id, payload)


@app.delete("/api/skills/{item_id}")
def delete_skill(item_id: str):
    return _delete_item("skill", item_id)


@app.get("/api/services")
def list_services():
    return _list_items("service")


@app.post("/api/services")
def create_service(payload: ServiceItem):
    return _create_item("service", payload)


@app.put("/api/services/{item_id}")
def update_service(item_id: str, payload: ServiceItem):
    return _update_item("service", item_id, payload)


@app.delete("/api/services/{item_id}")
def delete_service(item_id: str):
    return _delete_item("service", item_id)


@app.get("/api/projects")
def list_projects():
    return _list_items("project")


@app.post("/api/projects")
def create_project(payload: ProjectItem):
    return _create_item("project", payload)


@app.put("/api/projects/{item_id}")
def update_project(item_id: str, payload: ProjectItem):
    return _update_item("project", item_id, payload)


@app.delete("/api/projects/{item_id}")
def delete_project(item_id: str):
    return _delete_item("project", item_id)


@app.on_event("startup")
async def start_bot():
    await bot_main.on_startup(bot_main.dispatcher)
    asyncio.create_task(bot_main.dispatcher.start_polling())


# Serve the built Angular app (if present) at the web root. Mounted last so
# it doesn't shadow the /api/* routes above.
_STATIC_DIR = os.path.join(os.path.dirname(__file__), "frontend_dist")
if os.path.isdir(_STATIC_DIR):
    app.mount("/", StaticFiles(directory=_STATIC_DIR, html=True), name="frontend")
