# Telegram MongoDB Chatbot (Template)

A Telegram bot that answers questions grounded in your MongoDB data, using
Groq's `llama-3.3-70b-versatile` for inference. It also watches your MongoDB
collection and sends a Telegram notification whenever data is inserted or
updated, and ships an Angular admin UI for editing that data directly.

This is designed as a **reusable template**: to point it at a different
project, you only need to change a few environment variables — no code
changes required.

## How it works

- On every message, the bot fetches the most recent documents from your
  configured MongoDB collection and passes them to the LLM as grounding
  context, so answers are based on your data instead of the model's
  general knowledge.
- A background task watches the same collection via a
  [MongoDB change stream](https://www.mongodb.com/docs/manual/changeStreams/)
  and pushes a plain-text Telegram message to `TELEGRAM_CHAT_ID` whenever a
  document is inserted or updated. This requires MongoDB to run as a replica
  set — MongoDB Atlas clusters are replica sets by default, so this works
  out of the box there.
- [api.py](api.py) is a FastAPI backend exposing CRUD endpoints
  (`/api/profile`, `/api/education`, `/api/skills`, `/api/services`,
  `/api/projects`) over the same collection, and the [frontend/](frontend/)
  Angular app is a small admin UI built on top of it — tabs to view, add,
  edit, and delete each type of record. One process runs all of it: the API
  server, the bot's polling loop, and (in Docker) the built Angular app
  served as static files — see `api.py`'s `startup` event and the
  `frontend_dist` static mount.

## Setup

1. Create and activate a virtual environment, then install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env` and fill in the values:

   ```bash
   cp .env.example .env
   ```

   | Variable                | Required | Description                                                              |
   | ------------------------ | -------- | -------------------------------------------------------------------------- |
   | `TELEGRAM_BOT_TOKEN`      | yes      | From [@BotFather](https://t.me/BotFather): `/newbot`                       |
   | `TELEGRAM_CHAT_ID`        | no       | Chat to notify when new data is inserted. Leave blank to disable.          |
   | `ASSISTANT_OWNER_NAME`    | no       | Name used in the bot's persona (prompt, greeting, `/start`, `/help`). Defaults to `Bharathikannan`. |
   | `GROQ_API_KEY`            | yes      | From the [Groq console](https://console.groq.com/keys)                    |
   | `GROQ_MODEL`              | no       | Defaults to `llama-3.3-70b-versatile`                                      |
   | `MONGO_URI`               | yes      | MongoDB connection string (Atlas recommended for change streams)          |
   | `MONGO_DB_NAME`           | no       | Defaults to `chatbot_db`                                                   |
   | `MONGO_COLLECTION_NAME`   | no       | Defaults to `data`                                                         |
   | `CONTEXT_DOC_LIMIT`       | no       | Max documents fed to the LLM per question (default `50`)                  |
   | `CONTEXT_CHAR_LIMIT`      | no       | Max characters of MongoDB context sent to the LLM (default `8000`)        |

3. Run the bot on its own:

   ```bash
   python main.py
   ```

   Or run the API (which also starts the bot, plus the admin endpoints):

   ```bash
   uvicorn api:app --reload --port 8000
   ```

4. Talk to your bot on Telegram — `/start`, `/help`, `/clear`, or just ask it
   a question about the data in your MongoDB collection.

## Admin UI (Angular)

[frontend/](frontend/) is a small Angular app for editing the profile,
education, skills, services, and projects data directly, instead of writing
to MongoDB by hand.

For local development, run the API and the Angular dev server side by side:

```bash
uvicorn api:app --reload --port 8000
```

```bash
cd frontend
npm install
npm start   # ng serve, http://localhost:4200
```

The dev server talks to `http://localhost:8000` automatically (see
`frontend/src/app/api-base.ts`). In production (Docker), the Angular app is
built and served by the same FastAPI process at `/`, so there's only one
URL and no separate frontend server to run.

## Reusing this template for another project

To point this bot at a different dataset, change only these three env vars:

```ini
MONGO_URI=<your new connection string>
MONGO_DB_NAME=<your database name>
MONGO_COLLECTION_NAME=<your collection name>
```

Everything else (bot commands, LLM grounding, insert notifications) works
automatically against the new collection.

## Docker

The image is a multi-stage build: the Angular app is built in a `node`
stage, then copied as static files into the final Python image alongside
the API and bot — one image, one container, one process.

Build the image:

```bash
docker build -t telegram-chatbot .
```

Run it, passing your `.env` file and publishing port 8000:

```bash
docker run --rm --env-file .env -p 8000:8000 telegram-chatbot
```

Open `http://localhost:8000` for the admin UI. The Telegram bot's polling
loop and the MongoDB change-stream notifier both start automatically in the
same container — no separate `python main.py` needed.

## CI/CD: Build and Push to ACR

[.github/workflows/build-and-push-to-acr.yml](.github/workflows/build-and-push-to-acr.yml)
builds the Docker image and pushes it to Azure Container Registry on every
push to `main`. It's templated so the same workflow works for other
projects — set these in the GitHub repo:

**Secrets** (Settings → Secrets and variables → Actions → Secrets):

| Secret               | Description                                   |
| -------------------- | ---------------------------------------------- |
| `ACR_LOGIN_SERVER`    | e.g. `myregistry.azurecr.io`                   |
| `ACR_USERNAME`        | ACR admin username (or service principal ID)   |
| `ACR_PASSWORD`        | ACR admin password (or service principal secret)|

**Variables** (Settings → Secrets and variables → Actions → Variables):

| Variable      | Description                                                          |
| ------------- | --------------------------------------------------------------------- |
| `IMAGE_NAME`  | Optional. Defaults to the GitHub repository name if not set.          |

The pushed image is tagged both `latest` and with the triggering commit SHA.

## Run from terminal:

docker build -t mlprojectdocker.azurecr.io/telegramchatbotmlproject:latest .

docker login mlprojectdocker.azurecr.io

docker push mlprojectdocker.azurecr.io/telegramchatbotmlproject:latest


