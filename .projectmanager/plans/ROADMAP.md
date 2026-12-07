# Storyteller AI Agent — Roadmap

> **Status:** ~65–70% complete
> **Complexity:** Large
> Core backend services, UI, packaging, and benchmarking are in place and installable. Remaining work covers model quality evaluation, multiplayer hardening, frontend modularity and tests, and repository/build hygiene.

---

## Overview

```mermaid
flowchart LR
    P1[Phase 1: Foundations ✅] --> P2[Phase 2: Core Features ✅]
    P2 --> P3[Phase 3: Packaging & Benchmarks ✅]
    P3 --> P4[Phase 4: Repo & Build Hygiene]
    P4 --> P5[Phase 5: Frontend Modularity & Tests]
    P4 --> P6[Phase 6: Model Quality Evaluation]
    P5 --> P7[Phase 7: Multiplayer Hardening]
    P6 --> P8[Phase 8: Long-Campaign Context]
    P4 --> P9[Phase 9: CI/CD]
    P5 --> P9
    P7 --> P10[Phase 10: Release Polish]
    P8 --> P10
    P9 --> P10
```

---

## Phase 1 — Architecture & Foundations ✅

- [x] ADR 0001: SQLite event log with snapshots
- [x] ADR 0002: Deterministic server-side dice
- [x] ADR 0003: Pack format
- [x] ADR 0004: LLM tool loop and context strategy
- [x] ADR 0005: SSE multiplayer transport
- [x] ADR 0006: React/Vite frontend
- [x] Loopback-only desktop entry point with host validation (`desktop_entry.py`)
- [x] `security` and `retry` utilities

**🏁 Milestone M1: Architecture accepted** — *Complete*

---

## Phase 2 — Core Backend & Frontend Features ✅

### Backend services
- [x] `turn_service` and `turn_policy`
- [x] `tool_registry`
- [x] `session_manager` and `session_zero_service`
- [x] `save_service` and `sheet_migration`
- [x] `pack_importer`
- [x] `pdf_ingest` with optional Tesseract OCR
- [x] `runtime_settings`

### LLM configuration
- [x] Multi-provider configuration UI
- [x] Ollama model pull jobs with progress tracking
- [x] CPU/auto mode
- [x] Credential presence flags (no secret echo)

### Frontend
- [x] Campaign list and creation
- [x] Chat with client message IDs (idempotent turns)
- [x] Rulesets and campaign bible
- [x] Dynamic sheet field schemas

### Testing
- [x] Pytest suite for backend

**🏁 Milestone M2: Playable single-player loop** — *Complete*

---

## Phase 3 — Packaging & Benchmarking ✅

- [x] Inno Setup EXE installer
- [x] ZIP distribution with `Install.cmd`
- [x] Model tiers (Qwen3 1.7B / 4B / 8B)
- [x] Repair flow
- [x] User data preserved in `%LOCALAPPDATA%`
- [x] Optional WinGet OCR package
- [x] LLM load benchmark harness (`benchmarks/llm_load`: TTFT, tokens/s vs. T5.8 targets)
- [x] `scripts/benchmark_models.py`
- [x] `scripts/measure_local_performance.py`

**🏁 Milestone M3: Installable on Windows** — *Complete*

---

## Phase 4 — Repository & Build Hygiene 🔧

> **Priority:** High — unblocks CI and clarifies source of truth.
> **Dependencies:** None

### Source of truth
- [ ] Confirm `storyteller_ai/backend` is the canonical backend source
- [ ] Remove backend duplicates from `windows_installer/output/**`
- [ ] Remove committed minified bundles and Inno Setup examples (C#, C)

### Ignore rules
- [ ] Add `windows_installer/output/` to `.gitignore`
- [ ] Add `.pytest_cache/` to `.gitignore`
- [ ] Add `dist/`, `node_modules/`, and build caches to `.gitignore`
- [ ] Purge already-tracked artifacts (`git rm --cached`)

### Dependency management
- [ ] Add/verify `pyproject.toml` with locked dependencies (e.g. `uv.lock` or `requirements.lock`)
- [ ] Add/verify `storyteller_ai/web/package.json` with lockfile
- [ ] Pin Node and Python versions (`.nvmrc`, `.python-version`)

### Build scripts
- [ ] Create a build script that generates the installer payload from source
- [ ] Ensure build is reproducible from a clean checkout

### Documentation
- [ ] Add root `README.md` with dev setup instructions
- [ ] Link `README.md` → `docs/STORYTELLER_PLAN.md` and `docs/adr/`
- [ ] Document the build and packaging process

**🏁 Milestone M4: Clean, reproducible repository**

---

## Phase 5 — Frontend Modularity & Tests 🧩

> **Dependencies:** Phase 4 (`package.json` verified)

### Component split
- [ ] Extract `CampaignList` from `App.tsx`
- [ ] Extract `ChatPane`
- [ ] Extract `SheetPanel`
- [ ] Extract `AISettings`
- [ ] Extract `Library` (rulesets, packs, PDFs)
- [ ] Introduce shared API client and state hooks
- [ ] Reduce `App.tsx` to routing/layout only

### Testing
- [ ] Set up Vitest + React Testing Library
- [ ] Unit tests for each extracted component
- [ ] Tests for idempotent message submission (client message IDs)
- [ ] Set up Playwright
- [ ] E2E smoke test: create campaign → send turn → see response → save

**🏁 Milestone M5: Modular, tested frontend**

---

## Phase 6 — Model Quality Evaluation 🎲

> **Dependencies:** Phase 4 (reproducible environment)

- [ ] Design scripted game-turn scenarios (combat, skill checks, social, rules lookup)
- [ ] Measure **tool-call validity** (schema-valid, correct tool chosen)
- [ ] Measure **fabricated-roll rate** (narrated rolls without dice tool call)
- [ ] Measure **rule adherence** against loaded rulesets
- [ ] Run suite across Qwen3 1.7B / 4B / 8B
- [ ] Combine quality results with existing TTFT/tokens-per-second data
- [ ] Update `benchmarks/README` with quality findings
- [ ] Select and document the default model per hardware tier
- [ ] Add guardrails in `turn_policy` for detected fabricated rolls (if needed)

**🏁 Milestone M6: Evidence-based default model selected**

---

## Phase 7 — Multiplayer Hardening 🌐

> **Dependencies:** Phase 5 (modular frontend), ADR 0005

- [ ] Verify server-side SSE broadcast to all session participants
- [ ] Implement reconnect with `Last-Event-ID` replay from the event log
- [ ] Implement turn arbitration (ordering, locking, conflict handling)
- [ ] Frontend multiplayer UI: presence, turn indicator, reconnect state
- [ ] Backend tests for replay and arbitration
- [ ] Playwright multi-client E2E test
- [ ] Document LAN/hosting constraints given loopback-only default

**🏁 Milestone M7: Reliable multiplayer sessions**

---

## Phase 8 — Long-Campaign Context Management 📜

> **Dependencies:** Phase 6 (default model and context budget known), ADR 0004

- [ ] Audit current context strategy against the 16K budget on 4B/8B
- [ ] Implement/validate rolling summarization of older turns
- [ ] Snapshot-based prompt compaction using event-log snapshots
- [ ] Prioritize campaign bible and active sheets in context
- [ ] Add token-budget telemetry per turn
- [ ] Long-campaign regression test (e.g. 200+ turns) for coherence and budget

**🏁 Milestone M8: Stable long campaigns on local models**

---

## Phase 9 — Continuous Integration ⚙️

> **Dependencies:** Phase 4; Phase 5 for frontend jobs

- [ ] CI job: pytest (backend)
- [ ] CI job: frontend lint, type-check, build, and Vitest
- [ ] CI job: Playwright smoke test
- [ ] CI job: installer build on Windows runner
- [ ] Publish installer artifacts from CI (not from repository)
- [ ] Optional nightly job: model evaluation suite (Phase 6)

**🏁 Milestone M9: Automated build and test pipeline**

---

## Phase 10 — Release Polish 🚀

> **Dependencies:** Phases 7, 8, 9

- [ ] Add ZIP uninstall script (`Uninstall.cmd`) with option to keep user data
- [ ] Code-sign the installer and executables
- [ ] Verify SmartScreen behavior after signing
- [ ] Write release notes and user guide
- [ ] Final end-to-end QA on clean Windows machines across model tiers
- [ ] Tag v1.0 release

**🏁 Milestone M10: v1.0 Release**

---

## Milestone Summary

| Milestone | Description | Status | Depends On |
|---|---|---|---|
| M1 | Architecture accepted | ✅ Done | — |
| M2 | Playable single-player loop | ✅ Done | M1 |
| M3 | Installable on Windows | ✅ Done | M2 |
| M4 | Clean, reproducible repository | ⏳ Next | — |
| M5 | Modular, tested frontend | ⬜ Planned | M4 |
| M6 | Default model selected | ⬜ Planned | M4 |
| M7 | Reliable multiplayer | ⬜ Planned | M5 |
| M8 | Stable long campaigns | ⬜ Planned | M6 |
| M9 | CI pipeline | ⬜ Planned | M4, M5 |
| M10 | v1.0 Release | ⬜ Planned | M7, M8, M9 |

---

## Known Risks

| Risk | Impact | Mitigation |
|---|---|---|
| Context overflow on 4B/8B models (16K) | Degraded narrative coherence | Phase 8 summarization and compaction |
| Fabricated dice rolls by LLM | Breaks deterministic-dice guarantee | Phase 6 evaluation plus `turn_policy` guardrails |
| Ambiguous backend source of truth | Divergent code and bugs | Phase 4 cleanup |
| Unsigned installer | SmartScreen warnings reduce adoption | Phase 10 code signing |
| SSE multiplayer under-tested | Desyncs and lost events | Phase 7 replay and arbitration tests |