# Project Analysis Report
> Generated: 2026-12-07T21:23:29.530Z

## Project Overview
**Name:** Storyteller AI Agent  
**Languages:** Python, C#, C, TypeScript, JavaScript  
**Frameworks:** None detected  
**Complexity:** large  
**Progress:** 65-70% - The core backend services, UI, packaging, and benchmarking are in place and installable. Remaining work covers model quality evaluation, multiplayer hardening, frontend modularity and tests, and repository/build hygiene.

## Description
Storyteller AI is a local-first, AI-driven tabletop RPG game master. A Python backend (FastAPI/uvicorn, inferred from `desktop_entry.py` and `backend.main:app`) orchestrates an LLM tool loop with server-authoritative dice, character sheets, rulesets/setting packs, campaign 'bibles', Session Zero setup, and SQLite event-log persistence. A React + TypeScript + Vite single-page app (`storyteller_ai/web/src/App.tsx`) provides campaigns, chat, dice, sheets, a library, and AI provider settings for Ollama, OpenAI, and Anthropic. The app ships as a Windows desktop application through an Inno Setup or ZIP installer that provisions Python, a virtual environment, Ollama, and a Qwen3 model.

## Inferred Vision
A privacy-respecting, offline-capable AI game master that non-technical Windows users can install with one click. It would run full tabletop RPG campaigns with real rules enforcement (no fabricated dice rolls), importable rulesets and setting packs from PDFs, persistent replayable campaign history, and optional local-network multiplayer, while still supporting cloud LLMs when desired.

## Completed Work
- [x] Architecture decisions recorded and accepted in `docs/adr/0001`–`0006`: SQLite event log with snapshots, deterministic server-side dice, pack format, LLM tool loop/context strategy, SSE multiplayer transport, and the React/Vite frontend
- [x] Backend service layer: `turn_service`, `turn_policy`, `tool_registry`, `session_manager`, `session_zero_service`, `save_service`, `sheet_migration`, `pack_importer`, `pdf_ingest`, `runtime_settings`, `retry`, and `security`
- [x] Loopback-only desktop entry point with host validation in `desktop_entry.py`
- [x] Multi-provider LLM configuration UI with Ollama model pull jobs and progress tracking, CPU/auto mode, and credential presence flags
- [x] Frontend features for campaign list/creation, chat with client message IDs (idempotent turns), rulesets, campaign bible, and dynamic sheet field schemas
- [x] PDF ingestion with optional Tesseract OCR for scanned rulebooks
- [x] Windows installer (Inno Setup EXE and ZIP/`Install.cmd`) with model tiers (1.7B/4B/8B), repair flow, data preserved in `%LOCALAPPDATA%`, and an optional WinGet OCR package
- [x] LLM load benchmark harness in `benchmarks/llm_load` (TTFT and tokens/s against T5.8 targets) plus `scripts/benchmark_models.py` and `scripts/measure_local_performance.py`
- [x] A pytest test suite

## Identified Gaps
- [ ] Build artifacts are committed or scanned: `windows_installer/output/**` duplicates the backend, includes a minified bundle and InnoSetup examples (C#, C), and inflates the file count. `.pytest_cache` is also present.
- [ ] No detected `pyproject.toml`/`requirements.txt` or `package.json` at the scanned root, which makes dependency management and reproducibility unclear
- [ ] The benchmark README states that tool-call quality and fabricated-roll rate are not yet assessed; no scripted game-turn evaluation suite exists for choosing the default model
- [ ] Multiplayer over SSE (ADR 0005) has limited evidence in the frontend. `App.tsx` appears to be a single monolithic component.
- [ ] No frontend tests or E2E tests are evident
- [ ] The ZIP install path has no uninstaller, so removal is manual
- [ ] Context-window management for long campaigns is a risk on 4B/8B models (16K context budget)
- [ ] The source of truth for the backend is ambiguous: only installer payload copies appear in the sample, not `storyteller_ai/backend`

## Existing Documentation
- **.pytest_cache\README.md** (readme): # pytest cache directory #

This directory contains data from the pytest's cache plugin,
which provi...
- **benchmarks\llm_load\README.md** (readme): # LLM Worst-Case Load Bench

This folder benchmarks any model exposed through an **OpenAI-compatib...
- **.projectmanager\tests\README.md** (readme): # Testing Documents

This folder automatically tracks testing documents created by Copilot.

## Supp...
- **windows_installer\README.md** (readme): # Storyteller AI Windows Installer

## For the person installing Storyteller AI

Use `Storytelle...
- **docs\adr\README.md** (readme): # Architecture Decision Records

Short records of the key decisions behind [`../STORYTELLER_PLAN.m...
- **storyteller_ai\README.md** (readme): # Storyteller AI

Storyteller AI is a local-first tabletop RPG campaign assistant. The FastAPI bac...
- **storyteller_ai\.pytest_cache\README.md** (readme): # pytest cache directory #

This directory contains data from the pytest's cache plugin,
which pr...
- **windows_installer\output\StorytellerAI-Install\README.md** (readme): # Storyteller AI Windows Installer

## For the person installing Storyteller AI

Use `Storytelle...
- **storyteller_ai\.venv\Lib\site-packages\pymupdf-1.27.2.3.dist-info\README.md** (readme): <p align="center">
  <a href="https://github.com/pymupdf/PyMuPDF/">
    <img loading="lazy" alt="PyM...
- **.projectmanager\plans\VISION.md** (vision): <!-- copilot-auto-continue:template -->
# Project Vision

## Overview
Describe your project's purpos...
- **.projectmanager\plans\ROADMAP.md** (roadmap): <!-- copilot-auto-continue:template -->
# Project Roadmap

## Current Phase
- [ ] Phase 1: Foundatio...
- **.projectmanager\tests\README.md** (other): # Testing Documents

This folder automatically tracks testing documents created by Copilot.

## Supp...
- **.projectmanager\plans\VISION.md** (other): <!-- copilot-auto-continue:template -->
# Project Vision

## Overview
Describe your project's purpos...
- **.projectmanager\plans\ROADMAP.md** (other): <!-- copilot-auto-continue:template -->
# Project Roadmap

## Current Phase
- [ ] Phase 1: Foundatio...
- **.projectmanager\plans\CURRENT_PHASE.md** (other): <!-- copilot-auto-continue:template -->
# Current Phase: Getting Started

## Objectives
- [ ] Set up...
- **docs\STORYTELLER_PLAN.md** (other): # Storyteller Agent — Architecture & Implementation Plan

> **Status:** Architecture plan accepted...
- **docs\STORYTELLER_PHASE_TASK_LIST.md** (other): # Storyteller AI Phase Task List

The section-by-section tasks, implementation status, and Phase 1...
- **docs\PLAYER_GUIDE.md** (other): # Storyteller AI Player Guide

Create or select a chronicle from the lobby, then write your charac...
- **docs\PACK_AUTHORING.md** (other): # Ruleset Pack Authoring Guide

## Layout

Bundled packs live under `storyteller_ai/backend/cont...
- **docs\OPERATOR_GUIDE.md** (other): # Storyteller AI Operator Guide

## Run locally

Start the backend from `storyteller_ai` with th...
- **docs\IMPLEMENTATION_TASKS.md** (other): 1# Storyteller AI — Implementation and Phase Task Tracker

This is the updateable checklist for br...
- **docs\adr\README.md** (other): # Architecture Decision Records

Short records of the key decisions behind [`../STORYTELLER_PLAN.m...
- **docs\adr\0006-frontend-web-framework.md** (other): # ADR-0006: Frontend — React + TypeScript + Vite single-page app

- **Status:** Accepted
- **Plan...
- **docs\adr\0005-multiplayer-transport-sse.md** (other): # ADR-0005: Multiplayer transport — POST for input, SSE for broadcast

- **Status:** Accepted
- *...
- **docs\adr\0004-llm-tool-loop-and-context-strategy.md** (other): # ADR-0004: LLM tool loop, SYSTEM_PROTOCOL and context strategy

- **Status:** Accepted
- **Plan ...

## Suggested Next Steps
1. Exclude `windows_installer/output/`, `.pytest_cache/`, and `dist/` via `.gitignore`, and generate the payload only in a build script or CI job
2. Add or verify `pyproject.toml` (with locked dependencies) and `storyteller_ai/web/package.json`, and document dev setup in a root `README.md` linked to `docs/STORYTELLER_PLAN.md`
3. Build a scripted game-turn evaluation suite that measures tool-call validity, fabricated-roll rate, and rule adherence across the Qwen3 tiers, then pick the default model
4. Split `App.tsx` into components (CampaignList, ChatPane, SheetPanel, AISettings, Library) and add Vitest tests plus a Playwright E2E smoke test
5. Finish and verify SSE multiplayer: broadcast, reconnect with `Last-Event-ID` replay from the event log, and turn arbitration
6. Implement or validate context summarization and snapshot-based prompt compaction for long campaigns
7. Add CI covering pytest, frontend build/tests, and an installer build on a Windows runner
8. Add a ZIP uninstall script and code-sign the installer to reduce SmartScreen friction

## Source Files (100 total)
<details>
<summary>Click to expand file list</summary>

- scripts\measure_local_performance.py
- scripts\benchmark_models.py
- windows_installer\output\tools\InnoSetup\Examples\MyDll\C#\Properties\AssemblyInfo.cs
- windows_installer\output\tools\InnoSetup\Examples\MyDll\C#\MyDll.cs
- benchmarks\__init__.py
- windows_installer\output\tools\InnoSetup\Examples\MyDll\C\MyDll.c
- benchmarks\llm_load\benchmark.py
- benchmarks\llm_load\__init__.py
- storyteller_ai\web\vite.config.ts
- storyteller_ai\desktop_entry.py
- storyteller_ai\web\src\vite-env.d.ts
- storyteller_ai\web\src\main.tsx
- storyteller_ai\web\src\App.tsx
- windows_installer\output\StorytellerAI-Install\payload\app\frontend\dist\assets\index-BLi6hBJp.js
- windows_installer\output\StorytellerAI-Install\payload\app\desktop_entry.py
- storyteller_ai\scripts\list_routes.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\__init__.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\__init__.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\turn_service.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\turn_policy.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\tool_registry.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\sheet_migration.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\session_zero_service.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\session_manager.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\security.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\save_service.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\runtime_settings.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\retry.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\pdf_ingest.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\pack_importer.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\multiplayer_service.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\llm_validation.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\llm_utils.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\llm_response.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\llm_protocol.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\llm_client.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\game_tools.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\document_store.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\dice_service.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\context_service.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\chat_service.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\character_sheet_store.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\character_service.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\campaign_turn_service.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\campaign_service.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\browser_launcher.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\bible_service.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\app_paths.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\services\ai_setup.py
- windows_installer\output\StorytellerAI-Install\payload\app\backend\rules\__init__.py

... and 50 more files
</details>

---
*This analysis was generated automatically by the AI Project Manager.*
