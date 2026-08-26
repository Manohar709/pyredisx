# PyRedisX

A **Redis-inspired in-memory database built from scratch in Python**, featuring a custom TCP server, RESP-style protocol, concurrent client handling, TTL expiration, AOF persistence, monitoring, JWT-protected FastAPI APIs, React dashboard, automated tests, and Docker Compose deployment.

> Built to understand the internals behind an in-memory database — from raw TCP communication to persistence and a full-stack management interface.

---

## Demo

![PyRedisX Dashboard](docs/dashboard.png)

### Highlights

- Custom **TCP server** on port `6379`
- Custom **RESP-style protocol** parser and encoder
- In-memory **Strings, Lists, and Sets**
- Concurrent clients using **multithreading + RLock**
- **TTL expiration** with lazy + background cleanup
- **Append Only File (AOF)** persistence and recovery
- Runtime metrics through an `INFO` command
- **FastAPI** management API
- **JWT authentication**
- **React** monitoring dashboard
- Full stack containerized with **Docker Compose**
- **15 automated tests passing**

---

## Architecture

```mermaid
flowchart LR
    U[Browser]
    F[React Dashboard]
    A[FastAPI API]
    R[PyRedisX TCP Server]
    E[Command Executor]
    S[Storage Engine]

    T[TTL Manager]
    P[AOF Persistence]
    M[Metrics]

    U --> F
    F -->|HTTP + JSON + JWT| A
    A -->|TCP + RESP| R
    R --> E
    E --> S

    S --> T
    S --> P
    S --> M
```

### Request Flow

```text
React Dashboard
      │
      │ HTTP + JSON + JWT
      ▼
FastAPI Management API
      │
      │ TCP + RESP
      ▼
PyRedisX TCP Server
      │
      ▼
RESP Parser
      │
      ▼
Command Executor
      │
      ▼
Storage Engine
   ┌──┼──────────────┐
   ▼  ▼              ▼
 TTL  AOF          Metrics
```

FastAPI intentionally communicates with PyRedisX through **TCP + RESP** instead of directly accessing the internal storage engine.

---

## Core Features

### In-Memory Data Structures

| Type | Supported Commands |
|---|---|
| Strings | `SET`, `GET`, `DEL`, `EXISTS`, `INCR` |
| Lists | `LPUSH`, `RPUSH`, `LPOP`, `RPOP` |
| Sets | `SADD`, `SISMEMBER` |
| Expiration | `EXPIRE` |
| Monitoring | `INFO` |

Example:

```text
SET counter 10
INCR counter
GET counter

> 11
```

---

### TCP + RESP Protocol

Clients communicate with PyRedisX over TCP.

A command:

```text
SET name Manohar
```

is encoded using a RESP-style representation and parsed by the server into:

```python
["SET", "name", "Manohar"]
```

The parsed command is then routed to the command executor and storage engine.

---

### Concurrent Client Handling

Each client connection is handled by a separate thread:

```text
Client A ──> Thread A ──┐
Client B ──> Thread B ──┼──> Shared Storage
Client C ──> Thread C ──┘
```

Shared state is protected using Python's `threading.RLock` to prevent race conditions during concurrent operations.

---

### TTL Expiration

TTL is implemented using an absolute expiration timestamp:

```python
expire_at = time.time() + ttl_seconds
```

PyRedisX combines:

```text
Lazy expiration
      +
Background cleanup thread
```

Lazy expiration removes expired keys when accessed, while the background worker periodically cleans expired keys that are never accessed again.

---

## AOF Persistence

Write operations are appended to:

```text
pyredisx.aof
```

Example:

```text
SET name Manohar
SET counter 10
INCR counter
```

When the server restarts, PyRedisX replays the AOF commands to reconstruct its in-memory state.

### Persistence Across Restart

The following value was stored:

```text
SET persistence_demo survives_restart
```

The containers were stopped and restarted.

Without executing `SET` again:

```text
GET persistence_demo
```

returned:

```text
survives_restart
```

![AOF Persistence](docs/persistence.png)

---

## Management API

FastAPI acts as the management gateway between the React application and PyRedisX.

```text
Browser
   │
   │ HTTP / JSON
   ▼
FastAPI :8000
   │
   │ TCP / RESP
   ▼
PyRedisX :6379
```

### API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/login` | Authentication |
| `GET` | `/health` | Server health |
| `GET` | `/metrics` | Runtime metrics |
| `GET` | `/keys/{key}` | Read key |
| `POST` | `/keys` | Create/update key |
| `DELETE` | `/keys/{key}` | Delete key |
| `POST` | `/command` | Execute command |

![FastAPI Swagger](docs/swagger.png)

---

## Authentication

Management endpoints are protected using **JWT Bearer authentication**.

```text
Username + Password
        │
        ▼
    POST /login
        │
        ▼
   JWT generated
        │
        ▼
Authorization: Bearer <token>
        │
        ▼
 Protected APIs
```

Credentials and JWT secrets are loaded from environment variables instead of being hardcoded into the application.

![PyRedisX Login](docs/login.png)

---

## Monitoring Dashboard

The React dashboard provides:

- server online/offline status
- connected clients
- total commands
- key count
- server uptime
- key lookup
- command execution
- authenticated access

![PyRedisX Dashboard](docs/dashboard.png)

---

## Dockerized Stack

The complete application runs as three containers:

```text
React Frontend :5173
        │
        ▼
FastAPI API :8000
        │
        ▼
PyRedisX Server :6379
```

Docker Compose handles container creation, networking, configuration, and startup.

Inside Docker, FastAPI connects to:

```text
pyredisx:6379
```

using Docker's internal service networking.

![Docker Compose Services](docs/docker.png)

---

## Automated Testing

Tests cover the core storage, persistence, TTL, and authentication behavior.

```bash
python -m pytest tests -v
```

Current result:

```text
15 passed
```

![PyRedisX Test Suite](docs/tests.png)

---

## Quick Start

### 1. Clone

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd pyredisx-fullstack
```

### 2. Configure environment

Create `.env`:

```env
JWT_SECRET=your-secret-key
ADMIN_USERNAME=admin
ADMIN_PASSWORD=your-password
```

> `.env` is ignored by Git and should never be committed.

### 3. Start everything

```bash
docker compose up --build
```

Open:

| Service | URL |
|---|---|
| Dashboard | `http://localhost:5173` |
| FastAPI | `http://localhost:8000` |
| Swagger | `http://localhost:8000/docs` |
| PyRedisX | `localhost:6379` |

Stop the stack:

```bash
docker compose down
```

---

## Project Structure

```text
pyredisx-fullstack/
│
├── pyredisx/
│   ├── commands/        # Command execution
│   ├── monitoring/      # Runtime metrics
│   ├── persistence/     # AOF persistence
│   ├── protocol/        # RESP protocol
│   ├── storage/         # In-memory storage engine
│   ├── ttl/             # Expiration manager
│   └── server.py        # TCP server
│
├── api/
│   ├── main.py          # FastAPI endpoints
│   ├── auth.py          # JWT authentication
│   └── redis_client.py  # TCP client
│
├── frontend/            # React dashboard
├── tests/               # Automated tests
├── docs/                # README screenshots
│
├── Dockerfile.redis
├── Dockerfile.api
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## Key Engineering Decisions

| Problem | Approach |
|---|---|
| Client/server communication | TCP sockets |
| Command serialization | RESP-style protocol |
| Concurrent clients | Thread per client |
| Shared-state safety | `RLock` |
| Fast key access | In-memory hash-based storage |
| Key expiration | Timestamp + lazy/background cleanup |
| Durability | Append Only File |
| Recovery | Replay AOF on startup |
| Monitoring | Custom `INFO` command |
| Management layer | FastAPI |
| Authentication | JWT |
| User interface | React |
| Deployment | Docker Compose |
| Verification | Pytest |

---

## Current Scope

PyRedisX is a systems-learning project rather than a production Redis replacement.

Currently implemented:

```text
TCP Server              ✓
RESP Protocol            ✓
Strings / Lists / Sets   ✓
Multithreading           ✓
TTL Expiration           ✓
AOF Persistence          ✓
AOF Recovery             ✓
Runtime Metrics          ✓
FastAPI API              ✓
JWT Authentication       ✓
React Dashboard          ✓
Docker Compose           ✓
Automated Tests          ✓
```

Future extensions include **LRU/LFU eviction, AOF compaction, Pub/Sub, transactions, replication, connection pooling, and benchmarking**.

---

## Tech Stack

**Core:** Python, TCP/IP, Multithreading, RESP  
**Backend:** FastAPI, JWT, Pydantic  
**Frontend:** React, Vite  
**Persistence:** Append Only File (AOF)  
**Testing:** Pytest  
**DevOps:** Docker, Docker Compose