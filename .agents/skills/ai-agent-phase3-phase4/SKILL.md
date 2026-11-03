---
name: ai-agent-phase3-phase4
description: Comprehensive governance, implementation, and verification skill for TaskPilot AI Agent Phase 3 (Workspace Chat & Files) and Phase 4 (Video Meeting & Recording), encompassing AI harness optimization, multi-module ports and adapters, human-in-the-loop pending actions, and thought-block stream filtering.
---

# TaskPilot AI Agent Phase 3 & Phase 4 Governance Skill

This skill governs the systematic implementation, architecture adherence, and zero-regression verification for extending the **TaskPilot AI Agent** across **Phase 3 (Workspace: Chat & Files)** and **Phase 4 (Workspace: Video Meeting & Recording)**, based on empirical benchmarks (`PHAN_TICH_MODEL_AI_AGENT.md`) and the project roadmap (`MASTER_PLAN_AI_PHASE3_PHASE4.md`).

---

## 🏛️ Core Architectural Invariants (Non-Negotiable)

1. **Hexagonal Architecture Boundary**:
   - `taskpilot-ai` strictly depends only on `taskpilot-contracts` (pure domain ports & DTOs) and `taskpilot-infrastructure`.
   - Never import entity or internal service packages from `com.taskpilot.projects.*` into `taskpilot-ai`.
   - Implement outward-facing adapters in `taskpilot-projects` (`ProjectFileAdapter`, `ProjectChatAdapter`, `ProjectMeetingAdapter`).

2. **Single-Agent Loop with Pure Java Tool Selection**:
   - Do NOT run multi-turn conversational ping-pong across different LLMs for a single user turn.
   - Limit tool schema sent to the primary model to $\le 12$ domain-focused tools per turn (max 15 on retry) to prevent exceeding token/minute rate limits.
   - Use token-based boundary matching (`KeywordMatcher`) to eliminate substring collision bugs.

3. **Backend Thought-Block Filtering**:
   - Guarantee 0% leakage of internal model reasoning (`<thought>`, `<think>`, `<dthink>`) across SSE streaming chunks.
   - Filter at the backend streaming boundary (`ThoughtBlockStreamFilter`) before emitting tokens to client SSE connections.

4. **Human-in-the-Loop (HITL) for All Write Operations**:
   - Every mutation tool (`sendChannelAnnouncement`, `scheduleMeeting`, `createTasksFromMeetingActionItems`) must create a `PendingAiAction` requiring explicit user confirmation before executing.
   - Single confirmation action for batch task creation; execute per-item with idempotent deduplication markers.

5. **Max File Size Limit**:
   - No newly created component in `taskpilot-ai` may exceed **400–500 LOC**.
   - Facade `TaskPilotAiTools` delegates domain logic directly to discrete domain tools (`FileAiTools`, `ChatAiTools`, `MeetingAiTools`).

---

## 📂 Multi-Module Directory Structure

```text
taskpilot-contracts/
└── src/main/java/com/taskpilot/contracts/workspace/
    ├── file/
    │   ├── FileCategory.java
    │   ├── StorageTier.java
    │   ├── ProjectFileSummaryDto.java
    │   ├── ProjectFileDetailDto.java
    │   ├── FileAccessLinkDto.java
    │   └── ProjectFilePort.java
    ├── chat/
    │   ├── ChatMessageSummaryDto.java
    │   ├── ChatSearchCriteria.java
    │   └── ProjectChatPort.java
    └── meeting/
        ├── MeetingListItemDto.java
        ├── MeetingDetailDto.java
        ├── ScheduleMeetingCommand.java
        ├── MeetingSourceKind.java
        ├── MeetingSourceTextDto.java
        ├── TaskActionItemDto.java
        ├── MeetingSummaryDto.java
        ├── MeetingTaskCreationResultDto.java
        └── ProjectMeetingPort.java

taskpilot-projects/
└── src/main/java/com/taskpilot/projects/
    ├── files/adapter/out/ProjectFileAdapter.java
    ├── files/service/FileCategoryClassifier.java
    ├── chat/adapter/out/ProjectChatAdapter.java
    └── meetings/adapter/out/ProjectMeetingAdapter.java

taskpilot-ai/
└── src/main/java/com/taskpilot/ai/
    ├── tools/domain/
    │   ├── FileAiTools.java
    │   ├── ChatAiTools.java
    │   └── MeetingAiTools.java
    ├── tools/selection/
    │   ├── ToolSelectionPolicy.java
    │   ├── KeywordMatcher.java
    │   └── SelectionRule.java
    ├── streaming/filter/
    │   └── ThoughtBlockStreamFilter.java
    └── workspace/meeting/
        ├── MeetingSummarizationService.java
        ├── MeetingSummaryParser.java
        └── ActionItemAssigneeResolver.java
```

---

## 📋 Phase Execution Checklist & Governance

Follow the strict phase progression defined in [`workflows/ai-phase3-phase4-workflow.md`](workflows/ai-phase3-phase4-workflow.md):
- **Phase A**: Specifications, Documentation, Contracts & Skill setup.
- **Phase B**: AI Harness Optimization (Single-agent loop, ThoughtBlock filter, KeywordMatcher, ToolSelectionPolicy, Mock removal).
- **Phase C**: Phase 3 Workspace Implementation (Files & Chat tools, Ports/Adapters, Search).
- **Phase D**: Phase 4 Workspace Implementation (Meetings, Summarization, Action Items to Tasks, Flyway V40).
- **Phase E**: Comprehensive Testing (Unit, JaCoCo, Tool Selection matrix, Integration).
- **Phase F**: UAT Verification (18 Scenarios), VERIFICATION matrix & Handover.
