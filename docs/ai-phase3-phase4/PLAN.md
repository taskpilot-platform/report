# Detailed Execution Plan: AI Agent Phase 3 & Phase 4

- **Project**: TaskPilot Graduation Thesis (Đồ án 2 - UIT)
- **Scope**: AI Agent Phase 3 (Workspace Chat & Files) + Phase 4 (Video Meeting & Recording) + AI Harness Optimization
- **Execution Mode**: `/goal` with Antigravity Hands & Claude Opus Brain architecture

---

## Phase A: Baseline, Contracts & Specifications
- [x] A0: Git feature branch `feat/ai-phase3-phase4` created in backend.
- [x] A1: Skill package created in `report/.agents/skills/ai-agent-phase3-phase4/`.
- [x] A2: Skill mirrored to `taskpilot/.agents/skills/`.
- [ ] A3: Documentation suite (`PLAN`, `ACCEPTANCE_CRITERIA`, `DECISIONS`, `UAT`, `VERIFICATION`, `STATUS`).
- [ ] A4: `taskpilot-contracts` Workspace File module (`FileCategory`, `StorageTier`, DTOs, `ProjectFilePort`).
- [ ] A5: `taskpilot-contracts` Workspace Chat module (DTOs, `ChatSearchCriteria`, `ProjectChatPort`).
- [ ] A6: `taskpilot-contracts` Workspace Meeting module (DTOs, `ScheduleMeetingCommand`, `MeetingSourceTextDto`, `ProjectMeetingPort`).
- [ ] A7: Pure unit tests for contract enums (`FileCategoryTest`).

---

## Phase B: AI Harness Optimization
- [ ] B1: Primary Model Gemma 4 26B configuration + fallback GPT-OSS 120B on Groq.
- [ ] B2: `ThoughtBlockStreamFilter` implementation with unit tests covering partial chunks and malformed tags.
- [ ] B3: Single-Agent Loop: Disable synchronous gatekeeper LLM, intermediate streamer, and final communicator.
- [ ] B4: Remove mock "Benchmark" branches from production streaming engine.
- [ ] B5: Add document/RAG keywords to `SmartRoutingService` and unhide `queryProjects` in read intent.
- [ ] B6: Implement `ToolSelectionPolicy` and `KeywordMatcher` (bound tools $\le 12$).
- [ ] B7: Merge redundant tools in facade and register runtime aliases.
- [ ] B8: Fast timeout fallback (failover directly to GPT-OSS on timeout/5xx) and `LlmCallTracker`.
- [ ] B9: Reflection test `TaskPilotAiToolsRegistrationTest` ensuring 100% `@Tool` coverage.

---

## Phase C: Phase 3 Workspace (Files & Chat)
- [ ] C1: Add `userId` overload methods in `ProjectFileService` and `ProjectChatService`.
- [ ] C2: Implement search JPQL query in `ProjectChatMessageRepository`.
- [ ] C3: Implement `ProjectFileAdapter` (with `FileCategoryClassifier`) and `ProjectChatAdapter`.
- [ ] C4: Implement `FileAiTools`.
- [ ] C5: Implement `ChatAiTools` (enforcing HITL on `sendChannelAnnouncement`).
- [ ] C6: Register File & Chat tools in `TaskPilotAiTools` facade and tool metadata.
- [ ] C7: Update frontend `WRITE_TOOL_NAMES` for `sendChannelAnnouncement`.
- [ ] C8: Unit tests for File & Chat adapters and AI tools.

---

## Phase D: Phase 4 Workspace (Meetings & Recording)
- [ ] D1: Create Flyway migration `V40__add_meeting_notes_transcript_ai_summary.sql` and entity mappings.
- [ ] D2: Add notes and summary persistence methods in `ProjectMeetingService` and PUT endpoint.
- [ ] D3: Implement `ProjectMeetingAdapter` (meeting listing, timezone validation, source text aggregation).
- [ ] D4: Implement `MeetingSummarizationService`, `MeetingSummaryParser`, and `ActionItemAssigneeResolver`.
- [ ] D5: Implement `MeetingAiTools` (`scheduleMeeting` and `createTasksFromMeetingActionItems` with HITL).
- [ ] D6: Register Meeting tools in `TaskPilotAiTools` facade and tool metadata.
- [ ] D7: Add placeholder `MeetingTranscriptionPort`.
- [ ] D8: Update frontend `WRITE_TOOL_NAMES` for meeting write tools.
- [ ] D9: Comprehensive unit tests for Meeting tools, adapters, and summarizer.

---

## Phase E: Comprehensive Testing
- [ ] E1: Verify all new classes have $\ge 80\%$ line coverage.
- [ ] E2: Execute all unit and mock tests.
- [ ] E3: Execute PostgreSQL integration tests.
- [ ] E4: Verify end-to-end tool execution flow with mock LLM (`WorkspaceToolsFlowIT`).
- [ ] E5: Run full test suite (`.\mvnw.cmd test`) with 0 regressions.

---

## Phase F: UAT Verification & Handover
- [ ] F1: Prepare sample test data for demo scenarios.
- [ ] F2: Execute 18 UAT scenarios and record results.
- [ ] F3: Complete `VERIFICATION.md` trace matrix.
- [ ] F4: Finalize `STATUS.md`.
- [ ] F5: Sync progress tracking in skill and progress-tracker logs.
