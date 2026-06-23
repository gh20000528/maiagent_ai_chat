# MaiAgent AI Chat Service

## Project Overview

This project is a conversation management system built with Django, PostgreSQL, Redis, and Celery.

The system allows users to create conversations, send messages, and receive AI-generated responses asynchronously through a background task queue.

The implementation is based on Cookiecutter-Django and designed with scalability and maintainability in mind.

---

## Tech Stack

### Backend

* Django
* Django REST Framework
* PostgreSQL

### Async Processing

* Celery
* Redis

### Infrastructure

* Docker
* Docker Compose

---

## System Architecture

```text
Client
  │
  ▼
Django REST API
  │
  ▼
Conversation Service
  │
  ▼
PostgreSQL

User Message
  │
  ▼
Celery Task Queue
  │
  ▼
Mock AI Service
  │
  ▼
Assistant Message
  │
  ▼
PostgreSQL
```

---

## Database Design

### Conversation

| Field         | Type                                      |
| ------------- | ----------------------------------------- |
| id            | Integer                                   |
| user          | ForeignKey(User)                          |
| status        | pending / processing / completed / failed |
| error_message | Text                                      |
| created_at    | DateTime                                  |
| updated_at    | DateTime                                  |

### Message

| Field        | Type                     |
| ------------ | ------------------------ |
| id           | Integer                  |
| conversation | ForeignKey(Conversation) |
| role         | user / assistant         |
| content      | Text                     |
| created_at   | DateTime                 |

---

## ER Diagram

```text
User
 │
 └───< Conversation
            │
            └───< Message
```

---

## API Endpoints

### Create Conversation

POST

```http
/api/conversations/
```

### Get Conversation List

GET

```http
/api/conversations/
```

### Get Conversation Detail

GET

```http
/api/conversations/{id}/
```

### Send Message

POST

```http
/api/conversations/{id}/send_message/
```

Request:

```json
{
  "content": "Hello AI"
}
```

### Search Conversations

GET

```http
/api/conversations/?search=keyword
```

Example:

```http
/api/conversations/?search=Hello
```

Returns conversations containing messages that match the search keyword.


---

## Async Message Workflow

```text
User sends message
        │
        ▼
Save User Message
        │
        ▼
Conversation Status = processing
        │
        ▼
Dispatch Celery Task
        │
        ▼
Generate AI Reply
        │
        ▼
Save Assistant Message
        │
        ▼
Conversation Status = completed
```

If an exception occurs:

```text
Conversation Status = failed
Error Message Saved
```

---

## Local Development

Start services:

```bash
docker compose -f docker-compose.local.yml up -d
```

Run migrations:

```bash
docker compose -f docker-compose.local.yml exec django python manage.py migrate
```

Create superuser:

```bash
docker compose -f docker-compose.local.yml exec django python manage.py createsuperuser
```

Access:

```text
Django API:
http://localhost:8000

Admin:
http://localhost:8000/admin

Flower:
http://localhost:5555
```

---


## Design Decisions

### Why Celery?

AI response generation is handled asynchronously through Celery.

This design prevents the API request from blocking while waiting for the AI response and makes it easier to integrate external LLM providers in the future.

### Why Conversation Status?

A conversation can be in one of four states:

- pending
- processing
- completed
- failed

This allows the client to track asynchronous processing progress and handle failures gracefully.

### Why Separate Conversation and Message?

A conversation represents a chat session.

Messages are stored independently so that a conversation can contain multiple user and assistant interactions.

---

## Future Improvements

* OpenAI / Gemini Integration
* WebSocket Real-Time Streaming
* Message Feedback System
* Multi-Model Routing
* Unit & Integration Testing

## Testing

Run tests:

```bash
docker compose -f docker-compose.local.yml exec django pytest conversations/tests
```

Current coverage includes:

* Conversation creation
* Message sending workflow
* Async AI reply generation
* Conversation search
* User data isolation

Result:

```text
5 passed
```

