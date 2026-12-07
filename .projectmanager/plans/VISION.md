# Storyteller AI — Vision

> **A private, offline-capable AI game master that anyone can install with one click and that plays by the rules.**

---

## 1. Purpose & Goals

Storyteller AI brings the experience of a skilled tabletop RPG game master to any Windows PC. It does this without accounts or subscriptions, and players' stories never have to leave their own machine.

### Core Goals

- **Local-first and private:** Run entirely offline on local models through Ollama. Cloud providers such as OpenAI and Anthropic are optional.
- **Rules you can trust:** The server rolls every die and checks every rule. The AI narrates outcomes and never invents them.
- **Effortless setup:** Non-technical users get a working game master from a single installer, with no terminal, Python, or model configuration required.
- **Persistent worlds:** Campaigns are durable, replayable, and recoverable through an event-sourced history.
- **Bring your own game:** Users can import rulesets and settings from their own PDFs and pack files.

---

## 2. Key Features & Capabilities

| Area | Capability |
|---|---|
| **AI Game Master** | An LLM tool loop with a server-authoritative tool registry, turn policy, and a context strategy tuned for small local models |
| **Deterministic Dice** | Server-side, reproducible rolls recorded in the event log (ADR 0002) |
| **Character Sheets** | Dynamic field schemas driven by the ruleset, with versioned sheet migration |
| **Rulesets & Setting Packs** | A defined pack format (ADR 0003), a pack importer, and PDF ingestion with optional Tesseract OCR |
| **Campaign Bible** | Canonical world facts, NPCs, and lore that keep the narrative consistent |
| **Session Zero** | Guided campaign setup covering tone, boundaries, characters, and expectations |
| **Persistence** | A SQLite event log with snapshots (ADR 0001), plus save, restore, and replay |
| **Idempotent Turns** | Client message IDs prevent duplicate actions on retry |
| **Multi-Provider AI** | Ollama, OpenAI, and Anthropic, with model pull progress, CPU/auto mode, and credential status |
| **Multiplayer** | Local-network play over Server-Sent Events (ADR 0005) |
| **Windows Installer** | An Inno Setup EXE or ZIP that provisions Python, a virtual environment, Ollama, and Qwen3 (1.7B/4B/8B tiers), with a repair flow and data preserved in `%LOCALAPPDATA%` |
| **Security** | A loopback-only desktop entry point with host validation |

```mermaid
flowchart LR
    UI[React + Vite SPA] -->|HTTP / SSE| API[FastAPI Backend]
    API --> TS[Turn Service & Policy]
    TS --> TR[Tool Registry]
    TR --> DICE[Deterministic Dice]
    TR --> SHEETS[Character Sheets]
    TR --> BIBLE[Campaign Bible]
    TS --> LLM{LLM Provider}
    LLM --> OL[Ollama - local]
    LLM --> OA[OpenAI]
    LLM --> AN[Anthropic]
    API --> DB[(SQLite Event Log + Snapshots)]
    API --> PACKS[Packs & PDF Ingest]
```

---

## 3. Target Users

- **Solo players** who want a game master available whenever they are.
- **Small groups** playing together on a home network.
- **Privacy-conscious gamers** who prefer that their creative content stays local.
- **Non-technical Windows users** who expect a normal app install experience.
- **Game designers and hobbyists** who want to playtest their own rulesets and settings.
- **Power users** who want to bring their own cloud API keys or larger local models.

---

## 4. Success Criteria

### Experience
- Installation and the first playable turn take **under 15 minutes** on a typical Windows PC, with no manual steps.
- Player-facing responses on recommended hardware meet the **T5.8 latency targets** for time to first token (TTFT) and tokens per second.
- The game master stays coherent across **long campaigns** of 100 or more turns on 4B/8B models within a 16K context budget.

### Integrity
- **Zero fabricated rolls:** every mechanical outcome traces back to a server dice event.
- **Tool-call accuracy** is measured by a scripted game-turn evaluation suite and drives the choice of default model.
- Campaign state is **fully reconstructable** from the event log.

### Engineering Quality
- Builds are reproducible from declared dependencies (`pyproject.toml` and `package.json`).
- `storyteller_ai/backend` is the single source of truth for backend code, and build outputs are excluded from version control.
- Backend unit tests, frontend component tests, and E2E tests run in CI.
- Both the EXE and ZIP install paths support clean install, repair, and **uninstall**.

---

## 5. Near-Term Priorities

1. **Repository hygiene:** Remove `windows_installer/output/**` and `.pytest_cache` from the repo, establish a canonical backend location, and add dependency manifests.
2. **Game-turn evaluation suite:** Score tool-call quality and fabricated-roll rate across model tiers.
3. **Frontend modularization:** Break `App.tsx` into feature modules and add Vitest and Playwright coverage.
4. **Multiplayer completion:** Bring full SSE multiplayer support into the UI.
5. **Long-campaign memory:** Add summarization, retrieval from the campaign bible, and context budgeting.
6. **ZIP uninstaller:** Provide a scripted removal that preserves or exports user data.

---

## 6. Long-Term Vision

Storyteller AI aims to become **the trusted, open home for AI-assisted tabletop play.** The game master should be:

- **Faithful** to the rules, the world, and the players' choices.
- **Portable** across hardware, from a modest laptop to a GPU workstation and eventually beyond Windows.
- **Extensible** through a community ecosystem of shareable rulesets, setting packs, and adventure modules.
- **Social** enough to support seamless group play, both locally and across trusted networks.
- **Respectful** of player ownership: campaigns, data, and imported content always belong to the user.

> *Every table deserves a game master. Storyteller AI makes sure there is always one ready to play.*