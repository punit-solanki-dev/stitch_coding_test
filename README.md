# Support Ticket Management System (PoC)

An asynchronously processed, AI-enriched support ticket dashboard built using **FastAPI**, **React**, **Redis**, and **PostgreSQL**. The application leverages **Google Gemini AI** to automatically summarize, prioritize, analyze for spam, and route customer tickets in the background with real-time WebSocket notifications.

---

## Architecture Decisions

The system is designed with a decoupled, modular service-oriented architecture:

```mermaid
graph TD
    User([Support Agent / Admin]) <--> |HTTP / JSON / WebSockets| API[FastAPI Server]
    API <--> |SQLModel / psycopg2| DB[(PostgreSQL Database)]
    API --> |Enqueue Job / Publish Event| Queue[Redis Task Queue]
    Worker[AI Job Processor] --> |Dequeue / LPOP| Queue
    Worker --> |Update Ticket & Publish Event| DB
    Worker --> |Consolidated API Request| Gemini[Google Gemini AI]
```

### 1. Backend Stack
- **FastAPI**: Modern, fast web framework utilizing Python async capabilities to handle WebSocket connections and API requests concurrently.
- **SQLModel**: A wrapper around SQLAlchemy and Pydantic, unifying the database schema definitions and API validation models to reduce boilerplate.
- **Astral `uv`**: Fast package installer and resolver used to maintain clean virtual environments and dependencies inside docker containers.

### 2. Custom Lightweight Task Queue
- To avoid introducing heavy task brokers like Celery or RQ (which require substantial setup and configuration overhead), the system uses a custom queue client built directly on Redis list operations (`rpush` and non-blocking `lpop` with sleep intervals).
- The AI background worker runs independently, pulling from the queue, performing analysis, updating the PostgreSQL database, and logging timeline audit trails.

### 3. Consolidated AI Pipeline
- Calling Gemini AI four separate times for each ticket (for Summary, Priority, Spam, and Department routing) is slow and risks hitting the 5-requests-per-minute free-tier rate limits.
- **Decision**: Combined all four checks into a single structured query using `gemini-2.0-flash`. The model responds in a single structured JSON block, reducing API latency and conserving rate-limit quota by 75%. If the API key is not configured, the worker falls back gracefully to a regex-based heuristic analysis pipeline.

### 4. Real-Time WebSocket Alerts & Updates
- Since processing runs in an asynchronous worker container, the backend utilizes Redis Pub/Sub channels to bridge communication.
- When the worker completes processing, it publishes a message on the `ticket_updates` channel.
- The FastAPI server runs a background async listener loop that listens on the channel and broadcasts the update to all connected frontend WebSocket clients, prompting real-time status toasts and in-place DOM updates.

### 5. Frontend & Navigation
- Styled with utility-first **Tailwind CSS** featuring a clean, responsive dark-themed dashboard.
- Uses **React Router** (`react-router-dom`) to structure the UI into distinct pages:
  - `/dashboard` — Ticket list grid and glassmorphic stats cards.
  - `/tickets/:id` — Detail card, action state machine panel, and action timeline.
  - `/agents` — Team members directory.

---

## Environment Variables

The backend application expects configuration variables loaded either from environment exports or a `.env.local` file inside the `backend/` directory:

| Variable | Description | Default / Example |
| :--- | :--- | :--- |
| `ENV` | Environment mode (`local`, `stage`, `prod`) | `local` |
| `DB_HOST` | Host address of PostgreSQL server | `db` (or `localhost` for host run) |
| `DB_PORT` | Port of PostgreSQL server | `5432` |
| `DB_USERNAME` | Username for database connection | `postgres` |
| `DB_PASSWORD` | Password for database connection | `postgres` |
| `DB_NAME` | Database schema name | `support_tickets` |
| `REDIS_URL` | Redis server URL | `redis://redis:6379` |
| `CORS_ORIGINS`| List of frontend origins allowed to fetch APIs | `http://localhost:5173,http://localhost:3000` |
| `GEMINI_API_KEY`| API key for Google Gemini model | `AIzaSy...` |

---

## Setup & Running Locally

### Prerequisites
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (including Compose)
- [Node.js](https://nodejs.org/) (version 18+ recommended)
- [uv](https://github.com/astral-sh/uv) (optional, for local python execution)

---

### Step 1: Configure Environment
Create a `backend/.env.local` file with your Google Gemini credentials:
```bash
# backend/.env.local
ENV=local
GEMINI_API_KEY=your_gemini_api_key_here
```

---

### Step 2: Boot Docker Services
Run the start script to automatically parse environment files, clean system build caches, spin up dependencies, and start backend services:
```bash
sh start.sh
```
This builds and launches four containerized services:
1. **`support-db`**: PostgreSQL database exposed on port `5432`.
2. **`support-redis`**: Redis server exposed on port `6379`.
3. **`support-worker`**: AI background job worker.
4. **`support-api`**: FastAPI server exposed on port `8080`.

To view service logs:
```bash
docker compose -f docker-compose.yml -f docker-compose.db.yml -f docker-compose.queue.yml logs -f
```

To stop all containerized services:
```bash
sh stop.sh
```

---

### Step 3: Seed the Database (Optional)
To populate the database with pre-configured support agents and test tickets, execute the seeding script.

**Using Docker Compose (Recommended)**:
```bash
docker compose exec api uv run python seed.py
```

**Running Locally on Host**:
```bash
cd backend
uv run python seed.py
cd ..
```

---

### Step 4: Run the Frontend
Run the Vite development server on the host machine for real-time hot-reloading:
```bash
cd frontend
npm install
npm run dev
```
Open [http://localhost:5173](http://localhost:5173) in your browser.

---

## API Documentation Access

FastAPI automatically generates interactive documentation endpoints:

- **Swagger UI**: [http://localhost:8080/api/v1/docs](http://localhost:8080/api/v1/docs)
- **ReDoc**: [http://localhost:8080/api/v1/redoc](http://localhost:8080/api/v1/redoc)

---

## Tradeoffs and Assumptions

1. **Custom Redis Queue vs Celery**:
   - *Tradeoff*: A custom list-based client is simple, contains no heavy scheduler dependencies, and runs easily in a single script. However, it lacks advanced features like task retries, schedules, and task results storage out of the box.
   - *Assumption*: For a PoC-level application, lightweight and deterministic execution is prioritized over enterprise-scale scheduler reliability.

2. **WebSocket connection management in StrictMode**:
   - *Tradeoff*: React's StrictMode double-renders effects in development, creating duplicate sockets. We track state using an `isCleanedUp` boolean inside `useEffect` cleanup to terminate and ignore unmounted connections.

3. **Gemini API Rate Limiting**:
   - *Tradeoff*: To respect the Free Tier's 5-RPM limit, we consolidate requests. If the worker encounters rate-limiting errors (`429`), it catches them and falls back gracefully to local heuristic analyzers so that processing never fails.
