# SPEC.md — Storyteller AI Agent

## 1. Architecture Overview

Storyteller AI is a **local-first AI game master** for tabletop RPGs. It consists of a Python backend that runs an LLM tool loop with server-authoritative game state, a React SPA frontend, and a Windows installer that provisions the full runtime (Python, venv, Ollama, Qwen3 model).

```mermaid
flowchart LR
    subgraph Desktop["Windows Desktop Install"]
        DE[desktop_entry.py] --> API
        subgraph Backend["Python Backend (FastAPI/uvicorn)"]
            API[backend.main:app] --> TS[turn_service]
            TS --> TP[turn_policy]
            TS --> TOOLS[Tool Registry<br/>dice / sheets / bible]
            TS --> LLM[LLM Provider Adapter]
            TOOLS --> DB[(SQLite Event Log)]
        end
        UI[React + Vite SPA<br/>frontend/dist] -->|HTTP/JSON| API
    end
    LLM --> OLL[Ollama / Qwen3 local]
    LLM -.optional.-> OAI[OpenAI API]
    LLM -.optional.-> ANT[Anthropic API]
```

**Design principles**

- **Local-first:** default provider is Ollama; cloud providers are opt-in.
- **Server-authoritative:** dice rolls, HP, inventory and other state mutations happen only in backend tools, never in LLM text.
- **Event-sourced persistence:** campaign state is derived from an append-only SQLite event log.

## 2. Key Components

| Component | Path | Responsibility |
|---|---|---|
| Desktop entry | `storyteller_ai/desktop_entry.py` | Boots uvicorn with `backend.main:app`, serves static frontend, opens browser/window |
| API app | `backend/main.py` | FastAPI routes for campaigns, turns, dice, sheets, library, settings |
| Turn service | `backend/services/turn_service.py` | Orchestrates the LLM tool loop for a player turn |
| Turn policy | `backend/services/turn_policy.py` | Rules for tool-call limits, allowed tools, retries, output validation |
| Web SPA | `storyteller_ai/web/src/App.tsx` | Campaign list, chat, dice tray, character sheets, library, provider settings |
| Route lister | `storyteller_ai/scripts/list_routes.py` | Dev utility to dump registered API routes |
| Benchmarks | `benchmarks/llm_load/benchmark.py`, `scripts/benchmark_models.py` | LLM latency/throughput comparison across models |
| Perf measurement | `scripts/measure_local_performance.py` | Local hardware performance profiling |
| Installer | `windows_installer/` | Inno Setup / ZIP packaging; provisions runtime and model |

> **Note:** `windows_installer/output/tools/InnoSetup/Examples/MyDll/*` (C, C#) are vendored Inno Setup samples and are **not** part of the application.

## 3. Data Models

Illustrative models (Pydantic-style):

```python
class Campaign(BaseModel):
    id: str
    name: str
    ruleset_id: str            # e.g. "d20-basic"
    setting_pack_id: str | None
    bible: CampaignBible
    session_zero_complete: bool
    created_at: datetime

class CampaignBible(BaseModel):
    tone: str
    themes: list[str]
    lines_and_veils: list[str] # safety tools from Session Zero
    world_facts: list[str]
    npcs: list[dict]

class CharacterSheet(BaseModel):
    id: str
    campaign_id: str
    name: str
    stats: dict[str, int]
    hp: int
    max_hp: int
    inventory: list[str]

class DiceRoll(BaseModel):
    expression: str            # "2d6+3"
    rolls: list[int]
    modifier: int
    total: int
    seed_ref: str | None

class Event(BaseModel):
    seq: int
    campaign_id: str
    type: Literal["message", "roll", "sheet_update", "bible_update", "system"]
    payload: dict
    created_at: datetime
```

**SQLite schema (core)**

```sql
CREATE TABLE campaigns (id TEXT PRIMARY KEY, data JSON NOT NULL, created_at TEXT);
CREATE TABLE events (
    seq INTEGER PRIMARY KEY AUTOINCREMENT,
    campaign_id TEXT NOT NULL REFERENCES campaigns(id),
    type TEXT NOT NULL,
    payload JSON NOT NULL,
    created_at TEXT NOT NULL
);
CREATE INDEX idx_events_campaign ON events(campaign_id, seq);
```

## 4. API / Interfaces

### REST (representative)

| Method | Route | Purpose |
|---|---|---|
| `GET` | `/api/campaigns` | List campaigns |
| `POST` | `/api/campaigns` | Create campaign (starts Session Zero) |
| `GET` | `/api/campaigns/{id}/events` | Replay event log |
| `POST` | `/api/campaigns/{id}/turns` | Submit player input, run GM turn |
| `POST` | `/api/dice/roll` | Server-side dice roll |
| `GET/PUT` | `/api/campaigns/{id}/sheets/{sheet_id}` | Character sheet access |
| `GET` | `/api/library` | Rulesets & setting packs |
| `GET/PUT` | `/api/settings/provider` | AI provider config (Ollama/OpenAI/Anthropic) |

Use `scripts/list_routes.py` to obtain the authoritative route list.

### LLM Provider Interface

```python
class LLMProvider(Protocol):
    async def chat(
        self,
        messages: list[dict],
        tools: list[ToolSpec],
    ) -> LLMResponse: ...   # text and/or tool_calls
```

Implementations: `OllamaProvider`, `OpenAIProvider`, `AnthropicProvider`.

### Tool Interface (LLM-callable)

```python
TOOLS = {
    "roll_dice":       (expression: str, reason: str) -> DiceRoll,
    "get_sheet":       (character_id: str) -> CharacterSheet,
    "update_sheet":    (character_id: str, patch: dict) -> CharacterSheet,
    "query_bible":     (topic: str) -> list[str],
    "add_world_fact":  (fact: str) -> None,
}
```

## 5. Implementation Details

### Turn Loop

```mermaid
sequenceDiagram
    participant UI
    participant API
    participant Turn as TurnService
    participant LLM
    participant Tools
    participant DB
    UI->>API: POST /turns {text}
    API->>Turn: run_turn()
    Turn->>DB: append player message event
    loop until final text or policy limit
        Turn->>LLM: chat(context, tools)
        LLM-->>Turn: tool_calls?
        Turn->>Tools: execute (validated by TurnPolicy)
        Tools->>DB: append events
    end
    Turn->>DB: append GM narration event
    API-->>UI: narration + new events
```

**Turn policy** enforces:
- Max tool iterations per turn (prevents loops).
- Tool allow-list based on phase (Session Zero vs. play).
- Rejection of narrated dice results lacking a matching `roll_dice` event.
- Retry/fallback on malformed tool-call JSON (common with small local models).

**Context assembly:** system prompt (ruleset + bible + safety lines) → character summaries → trimmed recent event window.

### Frontend
- Vite + React + TypeScript; entry `main.tsx` → `App.tsx`.
- Built to `frontend/dist` and served statically by the backend.
- `vite.config.ts` proxies `/api` to the backend in dev.

### Packaging
1. Build SPA (`npm run build`).
2. Copy backend + `dist` into `payload/app`.
3. Installer (Inno Setup or ZIP + script): install Python → create venv → `pip install` → install Ollama → `ollama pull qwen3` → create shortcut to `desktop_entry.py`.

## 6. Testing Strategy

| Layer | Approach |
|---|---|
| Unit | `pytest` for dice parser, sheet patching, turn policy rules, event replay |
| Tool loop | Mock `LLMProvider` returning scripted tool-call sequences; assert events and policy enforcement |
| API | FastAPI `TestClient` against temp SQLite DB |
| Frontend | Vitest + React Testing Library for components; type-check via `tsc --noEmit` |
| E2E | Launch `desktop_entry.py`, drive UI with Playwright against a stub provider |
| Performance | `benchmarks/llm_load` and `scripts/benchmark_models.py` for tokens/sec and turn latency per model |
| Installer | Smoke test on clean Windows VM: install, launch, complete a turn offline |

```python
def test_dice_is_server_authoritative(fake_llm, client):
    fake_llm.script([tool_call("roll_dice", expression="1d20")], text("You rolled 20!"))
    r = client.post("/api/campaigns/c1/turns", json={"text": "I attack"})
    rolls = [e for e in r.json()["events"] if e["type"] == "roll"]
    assert len(rolls) == 1  # narration must be backed by a real roll event
```