# Acceptance Criteria: AI Agent Phase 3 & Phase 4

## 1. General Invariants & Non-Functional Criteria

1. **Security & Authorization**:
   - Every file, chat, or meeting inquiry requires project membership. Non-members must receive `FORBIDDEN` without data disclosure.
   - Internal storage credentials, S3 bucket names, or signed URLs must NEVER be leaked in chat responses (`getProjectFileLink` returns application routes and authenticated download URLs only).

2. **Resilience & Token Efficiency**:
   - Total LLM calls per tool interaction must be $\le 2$ on p50.
   - Number of tools presented to the LLM per round must not exceed **12 tools** (15 on expanded retry).
   - Tool schema token count must not exceed **2,500 tokens**.
   - Output length capped at 4,000 characters with explicit `truncated` marker when cut.

3. **Thought-Block Sanitization**:
   - Zero `<thought>`, `<think>`, or `<dthink>` tags displayed to the client or saved in chat history.

4. **Human-in-the-Loop (HITL)**:
   - Mutation tools must NEVER write changes prior to user confirmation.
   - Confirmation must execute the planned action exactly once.

---

## 2. Specific Functional Acceptance Criteria

### Phase 3: Files & Chat
- **AC-F1 (File Search vs RAG Disambiguation)**:
  - Query "file có tên SRS" routes to `searchProjectFiles`.
  - Query "nội dung SRS quy định gì" routes to `searchProjectKnowledge` (RAG).
- **AC-F2 (File Access Links)**:
  - Returned links format as `/projects/{projectId}/files/{fileId}` or `/api/v1/projects/{projectId}/files/{fileId}/download`.
  - No direct S3 or Google Drive direct access links returned.
- **AC-C1 (Chat History & Search)**:
  - `getChannelMessages` returns recent messages truncated to 500 characters per message.
  - `searchChatMessages` correctly queries text, sender, and date filters via database query.
- **AC-C2 (Channel Announcement HITL)**:
  - Only users with `MANAGER` role can propose announcements.
  - The tool produces a pending confirmation preview. The message is broadcast via STOMP only after user confirmation.

### Phase 4: Meetings & Recording
- **AC-M1 (Meeting Scheduling)**:
  - `scheduleMeeting` validates that start time is in the future and duration is $\le 8$ hours.
  - Generates a pending action with human-readable local time (`Asia/Ho_Chi_Minh`).
- **AC-M2 (Meeting Summarization)**:
  - When meeting has no notes or transcript, the tool returns a helpful guide without invoking any LLM calls.
  - When notes exist, summarization returns structured JSON (`overview`, `keyDecisions`, `actionItems`, `openQuestions`).
  - Cached summaries are reused without re-invoking LLM unless `forceRefresh=true`.
- **AC-M3 (Batch Task Creation from Action Items)**:
  - Produces a single `PendingAiAction` for the batch.
  - Individual action item failures do not abort successful tasks.
  - Inserts `[meeting:{id}#item:{index}]` marker to prevent duplicate tasks upon re-execution.
