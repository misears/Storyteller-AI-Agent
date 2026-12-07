# AI Development Continuation Guide

## Project Context
- **Project:** Storyteller AI Agent
- **Description:** Storyteller AI is a local-first, AI-driven tabletop RPG game master. A Python backend (FastAPI/uvicorn, inferred from `desktop_entry.py` and `backend.main:app`) orchestrates an LLM tool loop with server-authoritative dice, character sheets, rulesets/setting packs, campaign 'bibles', Session Zero setup, and SQLite event-log persistence. A React + TypeScript + Vite single-page app (`storyteller_ai/web/src/App.tsx`) provides campaigns, chat, dice, sheets, a library, and AI provider settings for Ollama, OpenAI, and Anthropic. The app ships as a Windows desktop application through an Inno Setup or ZIP installer that provisions Python, a virtual environment, Ollama, and a Qwen3 model.
- **Progress:** 65-70% - The core backend services, UI, packaging, and benchmarking are in place and installable. Remaining work covers model quality evaluation, multiplayer hardening, frontend modularity and tests, and repository/build hygiene.

## What's Been Done
✅ Architecture decisions recorded and accepted in `docs/adr/0001`–`0006`: SQLite event log with snapshots, deterministic server-side dice, pack format, LLM tool loop/context strategy, SSE multiplayer transport, and the React/Vite frontend
✅ Backend service layer: `turn_service`, `turn_policy`, `tool_registry`, `session_manager`, `session_zero_service`, `save_service`, `sheet_migration`, `pack_importer`, `pdf_ingest`, `runtime_settings`, `retry`, and `security`
✅ Loopback-only desktop entry point with host validation in `desktop_entry.py`
✅ Multi-provider LLM configuration UI with Ollama model pull jobs and progress tracking, CPU/auto mode, and credential presence flags
✅ Frontend features for campaign list/creation, chat with client message IDs (idempotent turns), rulesets, campaign bible, and dynamic sheet field schemas
✅ PDF ingestion with optional Tesseract OCR for scanned rulebooks
✅ Windows installer (Inno Setup EXE and ZIP/`Install.cmd`) with model tiers (1.7B/4B/8B), repair flow, data preserved in `%LOCALAPPDATA%`, and an optional WinGet OCR package
✅ LLM load benchmark harness in `benchmarks/llm_load` (TTFT and tokens/s against T5.8 targets) plus `scripts/benchmark_models.py` and `scripts/measure_local_performance.py`
✅ A pytest test suite

## What Needs to Be Done
1. Build artifacts are committed or scanned: `windows_installer/output/**` duplicates the backend, includes a minified bundle and InnoSetup examples (C#, C), and inflates the file count. `.pytest_cache` is also present.
2. No detected `pyproject.toml`/`requirements.txt` or `package.json` at the scanned root, which makes dependency management and reproducibility unclear
3. The benchmark README states that tool-call quality and fabricated-roll rate are not yet assessed; no scripted game-turn evaluation suite exists for choosing the default model
4. Multiplayer over SSE (ADR 0005) has limited evidence in the frontend. `App.tsx` appears to be a single monolithic component.
5. No frontend tests or E2E tests are evident
6. The ZIP install path has no uninstaller, so removal is manual
7. Context-window management for long campaigns is a risk on 4B/8B models (16K context budget)
8. The source of truth for the backend is ambiguous: only installer payload copies appear in the sample, not `storyteller_ai/backend`

## Recommended Development Order
### Step 1: Exclude `windows_installer/output/`, `.pytest_cache/`, and `dist/` via `.gitignore`, and generate the payload only in a build script or CI job

### Step 2: Add or verify `pyproject.toml` (with locked dependencies) and `storyteller_ai/web/package.json`, and document dev setup in a root `README.md` linked to `docs/STORYTELLER_PLAN.md`

### Step 3: Build a scripted game-turn evaluation suite that measures tool-call validity, fabricated-roll rate, and rule adherence across the Qwen3 tiers, then pick the default model

### Step 4: Split `App.tsx` into components (CampaignList, ChatPane, SheetPanel, AISettings, Library) and add Vitest tests plus a Playwright E2E smoke test

### Step 5: Finish and verify SSE multiplayer: broadcast, reconnect with `Last-Event-ID` replay from the event log, and turn arbitration

### Step 6: Implement or validate context summarization and snapshot-based prompt compaction for long campaigns

### Step 7: Add CI covering pytest, frontend build/tests, and an installer build on a Windows runner

### Step 8: Add a ZIP uninstall script and code-sign the installer to reduce SmartScreen friction

## Key Files to Review
- `scripts\measure_local_performance.py`
- `scripts\benchmark_models.py`
- `windows_installer\output\tools\InnoSetup\Examples\MyDll\C#\Properties\AssemblyInfo.cs`
- `windows_installer\output\tools\InnoSetup\Examples\MyDll\C#\MyDll.cs`
- `benchmarks\__init__.py`
- `windows_installer\output\tools\InnoSetup\Examples\MyDll\C\MyDll.c`
- `benchmarks\llm_load\benchmark.py`
- `benchmarks\llm_load\__init__.py`
- `storyteller_ai\web\vite.config.ts`
- `storyteller_ai\desktop_entry.py`
- `storyteller_ai\web\src\vite-env.d.ts`
- `storyteller_ai\web\src\main.tsx`
- `storyteller_ai\web\src\App.tsx`
- `windows_installer\output\StorytellerAI-Install\payload\app\frontend\dist\assets\index-BLi6hBJp.js`
- `windows_installer\output\StorytellerAI-Install\payload\app\desktop_entry.py`

## Technical Notes
- **Languages:** Python, C#, C, TypeScript, JavaScript
- **Frameworks:** None

---

When the AI-Guided Development mode is started, use this guide to understand
what has been accomplished and what should be built next.

*Generated: 2026-12-07T21:23:29.530Z*
