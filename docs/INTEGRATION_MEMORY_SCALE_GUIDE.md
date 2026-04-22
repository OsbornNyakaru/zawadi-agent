# Zawadi Agent — Integration, Memory & Scale Guide

> **Project**: `zawadi_agent` (Google ADK)
> **Model**: Gemini 2.0 Flash / 2.5 Flash
> **Date**: April 2026

---

## Table of Contents

1. [Telegram & ERP Integration](#1-telegram--erp-integration)
2. [Memory & Long-Term Context](#2-memory--long-term-context)
3. [Optimising for Heavy / Bulk Workloads](#3-optimising-for-heavy--bulk-workloads)
4. [Recommended Roadmap](#4-recommended-roadmap)

---

## 1. Telegram & ERP Integration

### 1.1 Telegram Integration

#### Why Telegram?

Zawadi already communicates with clients over messaging apps. A Telegram bot removes the need to open the ADK web UI — she can paste a brief directly in a chat and get a proposal back in seconds.

#### Architecture

```mermaid
flowchart LR
    A[Client on Telegram] -->|message| B[Telegram Bot API]
    B -->|webhook / polling| C[Python Bot Server]
    C -->|run_async| D[ADK Runner]
    D -->|tool calls| E[Tools: proposal / search / email / docs]
    E -->|result| D
    D -->|response| C
    C -->|sendMessage| B
    B --> A
```

#### Three Integration Approaches

| Approach | Complexity | Best For |
|---|---|---|
| **`adkt` wrapper library** | Low | Quick prototype; auto-maps `chat_id` → ADK session |
| **Custom `python-telegram-bot`** | Medium | Full control over UX, buttons, approval flows |
| **MCP via Composio** | Medium | Standardised tool protocol; reusable across channels |

#### Minimal Custom Implementation

```python
# telegram_bot.py
import asyncio
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from zawadi_agent.agent import root_agent

session_service = InMemorySessionService()
runner = Runner(agent=root_agent, app_name="zawadi_tg", session_service=session_service)

async def handle_message(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    chat_id = str(update.effective_chat.id)
    user_id = str(update.effective_user.id)

    # Get or create a session for this Telegram chat
    session = await session_service.get_session(
        app_name="zawadi_tg", user_id=user_id, session_id=chat_id
    )
    if session is None:
        session = await session_service.create_session(
            app_name="zawadi_tg", user_id=user_id, session_id=chat_id
        )

    # Run the agent
    from google.genai import types
    user_msg = types.Content(
        role="user",
        parts=[types.Part(text=update.message.text)]
    )
    response_text = ""
    async for event in runner.run_async(
        user_id=user_id, session_id=chat_id, new_message=user_msg
    ):
        if event.content and event.content.parts:
            response_text += event.content.parts[0].text or ""

    await update.message.reply_text(response_text or "Hmm, I didn't catch that.")

app = ApplicationBuilder().token("YOUR_TELEGRAM_BOT_TOKEN").build()
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
app.run_polling()
```

#### Human-in-the-Loop for Email Sending

The `send_email` tool requires Zawadi's explicit approval. In Telegram this maps naturally to inline keyboard buttons:

```python
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

async def show_email_approval(update, draft_text, recipient):
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("✅ Send it", callback_data="approve_email")],
        [InlineKeyboardButton("✏️ Edit first", callback_data="edit_email")],
        [InlineKeyboardButton("❌ Cancel", callback_data="cancel_email")],
    ])
    await update.message.reply_text(
        f"📧 Ready to send to {recipient}:\n\n{draft_text}",
        reply_markup=keyboard,
    )
```

#### Key Considerations

- **Session per chat_id**: Each Telegram conversation maps to one ADK session, preserving multi-turn context.
- **Async throughout**: Use `async def` handlers so the bot stays responsive while the LLM is thinking.
- **File delivery**: When `create_market_analysis_doc` returns a file path, send the `.docx` back as a Telegram document attachment.
- **Rate limits**: Telegram allows ~30 messages/second globally. Batch responses if the agent produces long output.

---

### 1.2 ERP Integration

#### Why ERP?

If Zawadi scales into a small agency, she needs project tracking, invoicing, and client management — all ERP territory. The agent can become the **natural-language interface** to that system.

#### Integration Patterns

```mermaid
flowchart TD
    subgraph Agent Layer
        A[Zawadi Agent]
    end
    subgraph Middleware
        B[REST API / GraphQL Gateway]
        C[Apigee API Management]
    end
    subgraph ERP Systems
        D[Odoo / ERPNext]
        E[SAP Business One]
        F[Custom Django ERP]
    end
    A -->|tool call| B
    A -->|MCP| C
    B --> D
    B --> E
    C --> F
```

#### Option A: Custom ADK Tools wrapping ERP APIs

Create thin wrapper tools that call the ERP's REST endpoints:

```python
import httpx
from zawadi_agent.config import get_erp_config

async def create_invoice(
    client_name: str,
    project_type: str,
    amount_kes: int,
    due_date: str,
) -> dict:
    """Create an invoice in the ERP system for a completed project."""
    cfg = get_erp_config()
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            f"{cfg.base_url}/api/invoices",
            headers={"Authorization": f"Bearer {cfg.api_key}"},
            json={
                "customer": client_name,
                "description": f"{project_type} services",
                "amount": amount_kes,
                "currency": "KES",
                "due_date": due_date,
            },
        )
        resp.raise_for_status()
        return {"status": "created", "invoice_id": resp.json()["id"]}
```

#### Option B: MCP Connectors

Use Model Context Protocol to connect to ERP systems via standardised tool servers. Google Cloud provides 100+ pre-built connectors through Apigee. This is ideal for SAP, Oracle, or Dynamics integrations.

#### Option C: Database-Level Integration (Lightweight ERPs)

For lightweight ERPs like Odoo or ERPNext that expose JSON-RPC or REST APIs, tools can directly query and mutate records. Wrap each operation (create project, update status, generate invoice) as a separate ADK tool with clear docstrings.

#### Security Considerations

| Concern | Mitigation |
|---|---|
| **Data exposure** | Use scoped API keys; never give the agent full admin access |
| **Destructive actions** | Require human approval before creating invoices or updating financials |
| **Audit trail** | Log every tool call with timestamp, user, and parameters |
| **Credential management** | Store ERP credentials in `.env` or a secrets manager, never in code |

---

## 2. Memory & Long-Term Context

### 2.1 Current State of the Zawadi Agent

The agent currently uses **`InMemorySessionService`** (visible in the ADK startup logs). This means:

- ✅ Multi-turn context works within a single session
- ❌ All memory is lost when the server restarts
- ❌ No cross-session memory (Zawadi can't say "remember that Mike from last week?")

### 2.2 How ADK Memory Works

ADK separates memory into three layers:

```mermaid
flowchart TB
    subgraph "Layer 1: Turn Context"
        A["Current message + tool results<br/>Always in the prompt"]
    end
    subgraph "Layer 2: Session State"
        B["Full conversation history<br/>session.events list<br/>session.state key-value store"]
    end
    subgraph "Layer 3: Long-Term Memory"
        C["Cross-session facts & preferences<br/>Stored in MemoryService<br/>Retrieved via semantic search"]
    end
    A --> B --> C
```

| Layer | Scope | Persistence | Current Status |
|---|---|---|---|
| **Turn context** | Single LLM call | Ephemeral | ✅ Working |
| **Session state** | One conversation | In-memory (lost on restart) | ⚠️ Volatile |
| **Long-term memory** | Across all sessions | Persistent store required | ❌ Not configured |

### 2.3 Does the LLM Context Window Provide Sufficient Memory?

**Short answer: Yes for single sessions, No for long-term recall.**

| Model | Context Window | Equivalent Text |
|---|---|---|
| Gemini 2.0 Flash | **1,000,000 tokens** | ~750,000 words / ~1,500 pages |
| Gemini 2.5 Flash | **1,000,000 tokens** | ~750,000 words / ~1,500 pages |

Within a single session, Gemini can hold an enormous amount of context — far more than a typical client conversation. The agent could process hundreds of back-and-forth messages before hitting the limit.

**However, context window ≠ persistent memory:**

- The context window is **per-request**. Each API call includes the full conversation history.
- Once the session ends or the server restarts, that history vanishes (with in-memory storage).
- Costs scale linearly with context size — sending 500K tokens every turn gets expensive.
- There's a **quality degradation** in the "lost-in-the-middle" phenomenon: models attend more strongly to the beginning and end of long contexts.

### 2.4 Implementing Persistent Session Storage

Replace `InMemorySessionService` with a database-backed service:

#### Option A: Local File Storage (Simple)

ADK's built-in `LocalSessionService` persists sessions to disk:

```python
from google.adk.sessions import LocalSessionService

session_service = LocalSessionService(
    storage_dir="./session_data"
)
```

**Pros**: Zero infrastructure. **Cons**: Single-machine only, no concurrent access.

#### Option B: Redis (Production)

```python
# Requires: pip install google-adk[redis]
from google.adk.sessions import RedisSessionService

session_service = RedisSessionService(
    redis_url="redis://localhost:6379",
    key_prefix="zawadi:",
)
```

**Pros**: Fast, handles concurrent access, supports TTL for session expiry.

#### Option C: Vertex AI Sessions (Google Cloud)

For production on GCP, use Vertex AI's managed session service with automatic persistence and scaling.

### 2.5 Implementing Long-Term Memory

Long-term memory lets the agent recall facts across sessions — e.g., "Mike prefers minimalist designs" or "Brew & Bite's brand colors are orange and brown."

#### Architecture

```mermaid
flowchart LR
    A[Conversation Ends] -->|extract facts| B[Fact Extraction]
    B -->|embed| C[Vector Embeddings]
    C -->|store| D[(Vector DB: Vertex AI Memory Bank / Pinecone / ChromaDB)]
    E[New Conversation Starts] -->|query| D
    D -->|relevant memories| F[Injected into Agent Context]
    F --> G[Agent Responds with Historical Awareness]
```

#### Using ADK's Built-in Memory Tools

```python
from google.adk.tools import PreloadMemoryTool, LoadMemoryTool

root_agent = Agent(
    name="zawadi_proposal_agent",
    model="gemini-2.0-flash",
    instruction=AGENT_INSTRUCTIONS,
    tools=[
        draft_proposal,
        search_web,
        create_market_analysis_doc,
        send_email,
        LoadMemoryTool(),        # Agent can query memory on-demand
    ],
    before_agent_callback=PreloadMemoryTool(),  # Auto-load relevant memories at session start
)
```

#### Practical Recommendations

| Scenario | Recommended Approach |
|---|---|
| Workshop / demo | `InMemorySessionService` (current setup) |
| Solo freelancer on one machine | `LocalSessionService` + file-based memory |
| Small team / multiple devices | Redis sessions + ChromaDB for memory |
| Production / agency scale | Vertex AI Agent Engine with Memory Bank |

### 2.6 Context Management Best Practices

1. **Summarise old turns**: Instead of feeding 200 raw messages, periodically compress history into a summary.
2. **Use session state for structured data**: Store extracted client details in `session.state` rather than relying on the model to recall them from conversation history.
3. **Separate working memory from knowledge**: Keep the immediate conversation lean; query the knowledge bank only when needed.
4. **Set TTLs**: Auto-expire sessions after 30 days of inactivity to prevent unbounded storage growth.

---

## 3. Optimising for Heavy / Bulk Workloads

### 3.1 The Scenario

A vendor (e.g., a design agency using Zawadi's system) needs to contact **50–500 clients** with personalised proposals within a short timeframe — say, a promotional campaign or quarterly follow-ups.

### 3.2 Current Limitations

| Bottleneck | Current State | Impact |
|---|---|---|
| **Sequential execution** | One message at a time via ADK web UI | 50 clients = 50 manual interactions |
| **API rate limits** | Free tier: 15 RPM for Gemini 2.0 Flash | Hard cap on throughput |
| **Single session** | All conversations share one session context | Cross-contamination risk |
| **No queue** | No retry or scheduling mechanism | Failures require manual re-runs |

### 3.3 Optimised Architecture

```mermaid
flowchart TD
    A[CSV/Database: Client List] --> B[Task Queue - Redis/Pub-Sub]
    B --> C1[Worker 1: ADK Runner]
    B --> C2[Worker 2: ADK Runner]
    B --> C3[Worker N: ADK Runner]
    C1 --> D[Gemini API]
    C2 --> D
    C3 --> D
    C1 --> E[Email Service]
    C2 --> E
    C3 --> E
    C1 --> F[Results DB]
    C2 --> F
    C3 --> F
    F --> G[Dashboard / Status Report]
```

### 3.4 Implementation Strategy

#### Step 1: Batch Runner with Concurrency Control

```python
import asyncio
import csv
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from zawadi_agent.agent import root_agent

MAX_CONCURRENT = 5  # Stay within API rate limits

async def process_client(runner, semaphore, client_row):
    async with semaphore:
        session_id = f"batch_{client_row['email']}"
        user_id = "zawadi_batch"

        session_service = runner._session_service
        session = await session_service.create_session(
            app_name="zawadi_batch",
            user_id=user_id,
            session_id=session_id,
        )

        brief = (
            f"Draft and send a proposal to {client_row['name']} "
            f"at {client_row['email']} for {client_row['project_type']}, "
            f"budget KES {client_row['budget']}, deadline {client_row['deadline']}."
        )

        message = types.Content(
            role="user",
            parts=[types.Part(text=brief)]
        )

        result = ""
        async for event in runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=message,
        ):
            if event.content and event.content.parts:
                result += event.content.parts[0].text or ""

        return {"client": client_row["name"], "status": "done", "response": result}

async def run_batch(csv_path: str):
    session_service = InMemorySessionService()
    runner = Runner(
        agent=root_agent,
        app_name="zawadi_batch",
        session_service=session_service,
    )
    semaphore = asyncio.Semaphore(MAX_CONCURRENT)

    with open(csv_path) as f:
        clients = list(csv.DictReader(f))

    tasks = [process_client(runner, semaphore, row) for row in clients]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    # Report
    success = sum(1 for r in results if isinstance(r, dict) and r["status"] == "done")
    failed = len(results) - success
    print(f"Batch complete: {success} succeeded, {failed} failed")
    return results

if __name__ == "__main__":
    asyncio.run(run_batch("clients.csv"))
```

#### Step 2: Rate Limit Management

```python
import time

class RateLimiter:
    """Token-bucket rate limiter for Gemini API calls."""

    def __init__(self, requests_per_minute: int = 15):
        self.rpm = requests_per_minute
        self.interval = 60.0 / requests_per_minute
        self._last_call = 0.0
        self._lock = asyncio.Lock()

    async def acquire(self):
        async with self._lock:
            now = time.monotonic()
            wait = self._last_call + self.interval - now
            if wait > 0:
                await asyncio.sleep(wait)
            self._last_call = time.monotonic()
```

#### Step 3: Retry with Exponential Backoff

```python
import random

async def process_with_retry(runner, semaphore, client_row, max_retries=3):
    for attempt in range(max_retries):
        try:
            return await process_client(runner, semaphore, client_row)
        except Exception as e:
            if "429" in str(e) and attempt < max_retries - 1:
                wait = (2 ** attempt) + random.uniform(0, 1)
                print(f"Rate limited on {client_row['name']}, retrying in {wait:.1f}s")
                await asyncio.sleep(wait)
            else:
                return {"client": client_row["name"], "status": "error", "error": str(e)}
```

### 3.5 Scaling Tiers

| Scale | Clients | Architecture | API Tier Needed |
|---|---|---|---|
| **Small** | 1–20 | Single async script, semaphore=3 | Free tier (15 RPM) |
| **Medium** | 20–200 | Task queue (Redis + Celery), 3–5 workers | Pay-as-you-go ($0.10/1M input tokens) |
| **Large** | 200–2000+ | Kubernetes + Pub/Sub + KEDA autoscaling | Enterprise / provisioned throughput |

### 3.6 Cost Optimisation for Bulk Operations

| Strategy | Savings | Trade-off |
|---|---|---|
| **Use Flash models** (2.0/2.5 Flash) | ~10x cheaper than Pro | Slightly less nuanced reasoning |
| **Template-based proposals** | Skip LLM for simple cases | Less personalisation |
| **Context caching** | Cache system prompt + tool definitions | Requires Google Cloud setup |
| **Batch API** | Up to 50% discount on async batch calls | Results delivered within 24h, not real-time |
| **Minimise context per call** | Reduce token count | Requires summarisation logic |

### 3.7 Session Isolation for Batch Processing

> [!IMPORTANT]
> Each client in a batch **must** get a unique session. Sharing sessions between clients causes context cross-contamination — the agent might reference Client A's details when drafting Client B's proposal.

```python
# ✅ Correct: unique session per client
session_id = f"batch_{campaign_id}_{client_email}"

# ❌ Wrong: shared session
session_id = "batch_session"  # All clients share context!
```

### 3.8 Monitoring & Observability

For production batch runs, track these metrics:

- **Throughput**: clients processed per minute
- **Latency**: p50/p95/p99 per-client processing time
- **Error rate**: percentage of failed tool calls or LLM errors
- **Token usage**: input + output tokens per client (cost tracking)
- **Queue depth**: pending tasks in the queue (for scaling decisions)

Use ADK's built-in tracing (visible in the Events/Traces tab of the web UI) during development, then export to Cloud Monitoring or Datadog in production.

---

## 4. Recommended Roadmap

| Phase | Timeline | Deliverables |
|---|---|---|
| **Phase 1: Telegram Bot** | Week 1–2 | Bot responds to briefs, drafts proposals, sends docs as attachments |
| **Phase 2: Persistent Memory** | Week 2–3 | Redis sessions + local vector store for client history |
| **Phase 3: ERP Tools** | Week 3–5 | Invoice creation, project tracking, client database tools |
| **Phase 4: Batch Processing** | Week 5–6 | CSV-driven bulk proposal + email pipeline with retry logic |
| **Phase 5: Production Deploy** | Week 6–8 | Cloud Run / Vertex AI Agent Engine, monitoring, alerting |

---

> [!NOTE]
> All code examples are illustrative and designed to work with the current `zawadi_agent` package structure. The agent's existing tools (`draft_proposal`, `search_web`, `create_market_analysis_doc`, `send_email`) integrate directly into every architecture described above without modification.
