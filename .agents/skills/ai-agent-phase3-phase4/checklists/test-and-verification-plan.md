# Test and Verification Plan: AI Agent Phase 3 & 4

## 1. Test Layering Strategy

```text
Unit Tests (Fast, In-Memory)
  ├── Pure Logic: FileCategoryClassifierTest, ThoughtBlockStreamFilterTest, KeywordMatcherTest
  ├── Selection: ToolSelectionPolicyTest (40+ intent cases)
  ├── Tools & Adapters: FileAiToolsTest, ChatAiToolsTest, MeetingAiToolsTest, Project*AdapterTest
  └── Summarization: MeetingSummaryParserTest, ActionItemAssigneeResolverTest, MeetingSummarizationServiceTest

Component / MockMvc Tests (Spring Context Slices)
  └── Notes API: ProjectMeetingControllerNotesTest

Integration Tests (@Tag("integration"))
  ├── Database: Flyway V40 schema & JSONB mapping
  └── End-to-End Tools Flow: WorkspaceToolsFlowIT (Mock LLM, HITL execution)
```

---

## 2. Verification Gates & Checklists

### Gate A: Contracts & Specs
- [ ] All DTO records and Port interfaces compiled in `taskpilot-contracts`.
- [ ] Skill package initialized with all 5 core files.
- [ ] Baseline test status recorded.

### Gate B: AI Harness Optimization
- [ ] `ThoughtBlockStreamFilterTest` passes 15+ edge cases (partial chunks, unclosed tags, attributes, mixed text).
- [ ] Single-agent loop passes: exactly $\le 2$ LLM calls per tool interaction.
- [ ] No occurrences of `"Benchmark"` mock string remaining in `streaming/**` or `ToolCallingRegistryService`.
- [ ] `ToolSelectionPolicyTest` passes 100% of defined intent assertions.
- [ ] Maximum tools per request $\le 12$ (15 on retry).

### Gate C: Phase 3 Workspace (Files & Chat)
- [ ] `FileCategoryClassifierTest` verifies all standard MIME types and extensions.
- [ ] `ProjectFileAdapterTest` correctly filters, formats human file sizes, and generates safe application routes.
- [ ] `ProjectChatAdapterTest` truncates messages at 500 characters and enforces manager validation for announcements.
- [ ] `ChatAiToolsTest` enforces HITL confirmation before message broadcast.

### Gate D: Phase 4 Workspace (Meetings)
- [ ] Flyway migration `V40` applies without syntax error on PostgreSQL.
- [ ] `ProjectMeetingAdapterTest` validates start/end times and Vietnamese timezone formatting.
- [ ] `MeetingSummarizationServiceTest` handles empty source without LLM invocation, uses cache when available, and bounds map-reduce chunking.
- [ ] `MeetingAiToolsTest` creates idempotent task batch with `[meeting:X#item:Y]` markers.

### Gate E: Zero-Regression & Full Suite Pass
- [ ] `.\mvnw.cmd test` passes with zero regressions against baseline.
- [ ] New components achieve $\ge 80\%$ line coverage.
