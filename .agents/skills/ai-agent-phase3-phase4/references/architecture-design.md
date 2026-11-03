# Architecture Design: TaskPilot AI Agent Phase 3 & 4

## 1. Domain Ports & Hexagonal Boundary

TaskPilot enforces strict Hexagonal architecture:
- `taskpilot-contracts`: Contains outward-facing ports, DTOs, and domain enums. Zero external library dependencies beyond Java standard library.
- `taskpilot-projects`: Implements adapters for File, Chat, and Meeting domains, interacting with JPA entities and Spring services.
- `taskpilot-ai`: Acts as a pure consumer of `taskpilot-contracts`. It calls `ProjectFilePort`, `ProjectChatPort`, `ProjectMeetingPort`, and `TaskCommandPort` without knowing internal project entities.

```
+-------------------------------------------------------+
|                    taskpilot-ai                       |
|  [FileAiTools]     [ChatAiTools]     [MeetingAiTools] |
+-------------------------------------------------------+
                           |
                           v  (calls Port interfaces)
+-------------------------------------------------------+
|                  taskpilot-contracts                  |
|  [ProjectFilePort] [ProjectChatPort] [ProjectMeetingPort]
+-------------------------------------------------------+
                           ^
                           |  (implements Port interfaces)
+-------------------------------------------------------+
|                  taskpilot-projects                   |
| [ProjectFileAdapter][ProjectChatAdapter][ProjectMeetingAdapter]
+-------------------------------------------------------+
```

---

## 2. Dynamic Tool Selection Architecture

Rather than dumping all 70+ tools into every LLM request (which consumes >5k tokens and degrades accuracy), TaskPilot uses a deterministic two-pass `ToolSelectionPolicy`:

1. **Essential Core Tools**: Always present in every request:
   - `queryProjects`, `confirmPendingAction`, `cancelPendingAction`.
   - `searchProjectKnowledge` included whenever question format or knowledge intent is detected.
2. **Domain Scoping**:
   - Matches intent keywords using token-boundary matching (`KeywordMatcher`).
   - Resolves target domain: `FILE`, `CHAT`, `MEETING`, `TASK`, `SPRINT`, `AHP`, `NOTIFICATION`.
3. **Intent-Sensitive Filtering**:
   - Write tools included only when write verbs or mutations are detected.
   - Read tools included for data lookup and ID resolution.
4. **Hard Ceiling**:
   - Ranked candidates capped at **12 tools** (maximum 15 on retry).

---

## 3. Streaming Thought-Block Filter

Gemma 4 models output reasoning tokens enclosed in `<thought>...</thought>` tags. The `ThoughtBlockStreamFilter` intercepts streaming tokens:
- **Stateful Buffer**: Retains trailing tokens if they form a prefix of an opening/closing tag (e.g. `"<tho"`).
- **Suppression**: Tokens between `<thought>` and `</thought>` (or `<think>` and `</think>`) are filtered from the SSE `token` stream.
- **Fall-Through**: If an LLM returns ONLY thought content without answer text, the engine treats it as an empty response and immediately invokes the fast fallback (GPT-OSS 120B).
