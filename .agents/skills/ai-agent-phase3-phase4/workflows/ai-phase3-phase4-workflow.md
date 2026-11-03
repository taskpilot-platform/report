# AI Agent Phase 3 & Phase 4 Workflow

## Overview
This workflow defines the operational phases and gating criteria for implementing and verifying the Phase 3 (Chat & Files) and Phase 4 (Meeting & Recording) capabilities for the TaskPilot AI Agent.

```mermaid
flowchart TD
    A["Phase A: Contracts & Docs Gating"] --> B["Phase B: AI Harness Optimization"]
    B --> C["Phase C: Phase 3 Workspace (Files & Chat)"]
    C --> D["Phase D: Phase 4 Workspace (Meetings)"]
    D --> E["Phase E: Comprehensive Testing & Coverage"]
    E --> F["Phase F: UAT, Verification Matrix & Delivery"]
```

---

## Phase A: Baseline, Contracts & Specifications
- **Objective**: Establish documentation, contracts, and regression baseline without runtime impact.
- **Tasks**:
  1. Record baseline unit test suite in `STATUS.md`.
  2. Implement pure domain ports and DTOs in `taskpilot-contracts`.
  3. Create complete project documentation set in `report/docs/ai-phase3-phase4/`.
- **Exit Gate**: Compilation succeeds; all contracts defined; baseline tests documented.

---

## Phase B: AI Harness Optimization
- **Objective**: Eliminate latency bottlenecks and token exhaustion in the AI streaming engine.
- **Tasks**:
  1. Primary Model configuration: Gemma 4 26B (`gemma-4-26b-a4b-it`) via Gemini API + fallback GPT-OSS 120B on Groq.
  2. `ThoughtBlockStreamFilter`: Zero thought-block leakage (`<thought>`, `<think>`) across streaming chunks.
  3. Single-Agent execution loop: Disable synchronous gatekeeper LLM, intermediate streamer, and final communicator via config flags.
  4. Tool Pruning & `ToolSelectionPolicy`: Compact selection ($\le 12$ tools) using `KeywordMatcher` token-boundary matching.
  5. Mock Benchmark Elimination: Remove mock responses from production streaming engine.
  6. Fast Timeout Fallback: Immediate failover to GPT-OSS on timeout or 5xx without stalling.
- **Exit Gate**: Local tests demonstrate $\le 2$ LLM calls per tool-assisted turn, $\le 12$ tools sent, 0 thought leaks.

---

## Phase C: Phase 3 Workspace (Files & Chat)
- **Objective**: Enable AI Copilot to interact with project files and team chat.
- **Tasks**:
  1. `ProjectFileAdapter` & `FileCategoryClassifier`: Hybrid storage querying, dynamic category inference, safe access links.
  2. `ProjectChatAdapter`: Team message search, recent discussion history, announcements.
  3. Domain AI Tools: `FileAiTools` and `ChatAiTools` registered in `TaskPilotAiTools`.
  4. HITL Confirmation: `sendChannelAnnouncement` requires user confirmation before sending.
- **Exit Gate**: Unit and mock tests pass for file and chat tools; announcement confirmation functions end-to-end.

---

## Phase D: Phase 4 Workspace (Meetings & Recording)
- **Objective**: Enable AI Copilot to manage meetings, summarize proceedings, and convert action items to tasks.
- **Tasks**:
  1. Flyway migration `V40__add_meeting_notes_transcript_ai_summary.sql` and entity mappings.
  2. `ProjectMeetingAdapter`: Meeting listing, scheduling with timezone validation, source text collection.
  3. `MeetingSummarizationService` & `MeetingSummaryParser`: Resilient structured JSON extraction from transcripts/notes.
  4. `MeetingAiTools`: `scheduleMeeting` (HITL) and `createTasksFromMeetingActionItems` (HITL with deduplication marker).
- **Exit Gate**: Migration applies cleanly; scheduling and action-item task creation verified with HITL confirmation.

---

## Phase E: Comprehensive Testing & Coverage
- **Objective**: Ensure code quality, edge-case resilience, and regression prevention.
- **Tasks**:
  1. Unit tests for all new classes with target $\ge 80\%$ line coverage.
  2. `ToolSelectionPolicyTest` verifying 40+ intent queries.
  3. Integration tests for Postgres search and Flyway V40 schema.
- **Exit Gate**: 100% test pass rate with 0 regressions.

---

## Phase F: UAT Verification & Handover
- **Objective**: Execute end-to-end verification and compile delivery documentation.
- **Tasks**:
  1. Run 18 UAT scenarios covering all file, chat, meeting, and error flows.
  2. Populate `VERIFICATION.md` trace matrix (`Requirement -> Code -> Test -> Result`).
  3. Finalize `STATUS.md` and sync progress tracking.
- **Exit Gate**: 18/18 UAT scenarios verified; verification matrix complete.
