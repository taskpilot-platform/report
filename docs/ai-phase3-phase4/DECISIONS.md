# Architectural Decision Records (ADRs): AI Agent Phase 3 & 4

## ADR-01: Primary Model Selection (Gemma 4 26B + GPT-OSS 120B Fallback)
- **Context**: Benchmark on 02/11/2026 showed Gemma 4 26B achieves 85% tool accuracy via Gemini API. Llama on OpenRouter experiences >50% HTTP 402 errors.
- **Decision**: Select `gemma-4-26b-a4b-it` via Gemini API as the primary model (aligns with Thesis Outline section 5). Set `openai/gpt-oss-120b` on Groq as the single high-speed fallback.
- **Consequence**: Full compliance with university thesis requirements without deviation filings. Fast fallback provides 97% reliability.

## ADR-02: Single-Agent Execution Loop
- **Context**: Prior implementation performed 4-5 sequential LLM rounds per message (gatekeeper, model r0, intermediate, model r1, communicator).
- **Decision**: Deactivate gatekeeper, intermediate streamer, and final communicator by configuration flags (`ai.routing.gatekeeper-enabled=false`, `ai.chat.intermediate-response-enabled=false`, `ai.chat.communicator-enabled=false`).
- **Consequence**: Reduces synchronous roundtrips from 4-5 down to 1-2 calls, decreasing p50 latency from >10s to <4s.

## ADR-03: Backend Streaming Thought-Block Filter
- **Context**: Gemma 4 outputs internal chain-of-thought enclosed in `<thought>...</thought>`. 38/38 benchmark responses leaked reasoning blocks.
- **Decision**: Implement `ThoughtBlockStreamFilter` directly in backend streaming engine before emitting SSE tokens.
- **Consequence**: Completely prevents thought leakage regardless of client or model variation.

## ADR-04: Deterministic Pure-Java Tool Selection ($\le 12$ Tools)
- **Context**: Supplying 30-40 tool schemas consumes ~5,000 tokens, degrading LLM accuracy to 71% and triggering Groq 8k TPM rate limits.
- **Decision**: Implement `ToolSelectionPolicy` in pure Java with token-boundary keyword matching to filter tools down to $\le 12$ tools per turn.
- **Consequence**: Reduces tool schema tokens to <2,500 tokens; eliminates token exhaustion 429 errors.

## ADR-05: Redundant Tool Taxonomy Consolidation
- **Context**: Overlapping tools (e.g. `updateTask` vs `patchTask`) cause model confusion and wrong tool selection.
- **Decision**: Retain only canonical `patch*` tools in the facade and expose runtime aliases for backward compatibility.
- **Consequence**: Eliminates tool overlap while preserving chat history compatibility.

## ADR-06: Batch Task Creation via Single Pending Action
- **Context**: Converting meeting action items into tasks could require 5-10 separate confirmations, creating frustrating UX.
- **Decision**: Bundle action items into a single `PendingAiAction` batch preview. Execute tasks individually on confirmation with idempotency markers (`[meeting:{id}#item:{index}]`).
- **Consequence**: Seamless one-click confirmation for users; idempotent against duplicate executions.

## ADR-07: Chat AI Scope Bound to Project-Level Stream
- **Context**: Current database schema implements project-level chat rooms (`ProjectChatMessageEntity`, topic `/topic/projects/{id}/chat`).
- **Decision**: Bind Chat AI tools to `projectId` as the channel identifier rather than designing unbacked sub-channels.
- **Consequence**: Zero schema divergence; works with existing STOMP WebSocket channels.

## ADR-08: Dynamic File Category Classification
- **Context**: `project_files` table lacks a category enum column.
- **Decision**: Classify files dynamically at read-time via `FileCategoryClassifier` based on file extension and MIME type.
- **Consequence**: Avoids unnecessary database schema alterations while enabling rich category-based filtering for AI tools.

## ADR-09: Meeting Summarization Multi-Source Cascade
- **Context**: Live audio transcription from WebM requires external GPU pipelines not currently available in backend.
- **Decision**: Cascade meeting sources in priority order: `transcript` $\rightarrow$ `notes` $\rightarrow$ `chat messages during meeting window` $\rightarrow$ `description`. Add Flyway `V40` for notes and AI summary.
- **Consequence**: Enables rich meeting summarization using existing text sources without requiring real-time speech-to-text infrastructure.

## ADR-10: Manager-Only Channel Announcements
- **Context**: Unrestricted channel announcements could lead to spam.
- **Decision**: Enforce `projectSecurityService.validateManager` on `sendChannelAnnouncement` before creating a pending action.
- **Consequence**: Protects project channels against unauthorized broadcast messages.

## ADR-11: Database Chat Search via ILIKE
- **Context**: Project chat history volume is moderate (<100k messages).
- **Decision**: Use Spring Data JPA JPQL with `lower(content) like lower(:keyword)`.
- **Consequence**: Simple, portable, and fast without requiring external search engines or Postgres extensions.

## ADR-12: Safe File Route Exposure
- **Context**: Chat history persists LLM responses. Leaking signed S3 URLs or Google Drive storage keys would cause security vulnerabilities.
- **Decision**: Return application relative routes (`/projects/{id}/files/{fileId}`) and authenticated API endpoints (`/api/v1/projects/.../download`).
- **Consequence**: 100% authorization checks enforced on download; no credential leaks.
