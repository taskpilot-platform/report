# Traceability & Verification Matrix: AI Agent Phase 3 & 4

| Req ID | Target Requirement | Implementation Class : Method | Test Class : Test Case | Verification Result |
|:---:|---|---|---|:---:|
| **F-01**| Dynamic file classification | `FileCategoryClassifier.java:classify` | `FileCategoryClassifierTest` | PENDING |
| **F-02**| List & search project files | `ProjectFileAdapter.java:listProjectFiles` | `ProjectFileAdapterTest` | PENDING |
| **F-03**| Safe file access route | `ProjectFileAdapter.java:getFileAccessLink` | `ProjectFileAdapterTest` | PENDING |
| **F-04**| Project file AI tools | `FileAiTools.java:listProjectFiles` | `FileAiToolsTest` | PENDING |
| **C-01**| Search chat messages JPQL | `ProjectChatMessageRepository.java:search` | `ProjectChatServiceSearchTest` | PENDING |
| **C-02**| Project chat AI adapter | `ProjectChatAdapter.java:searchMessages` | `ProjectChatAdapterTest` | PENDING |
| **C-03**| Channel announcement HITL | `ChatAiTools.java:sendChannelAnnouncement` | `ChatAiToolsTest` | PENDING |
| **M-01**| Meeting notes schema migration | `V40__add_meeting_notes_transcript_ai_summary.sql` | `FlywayMigrationTest` | PENDING |
| **M-02**| Meeting notes API | `ProjectMeetingController.java:updateNotes` | `ProjectMeetingControllerNotesTest` | PENDING |
| **M-03**| Meeting adapter & source text | `ProjectMeetingAdapter.java:getMeetingSourceText` | `ProjectMeetingAdapterTest` | PENDING |
| **M-04**| Structured summary parsing | `MeetingSummaryParser.java:parse` | `MeetingSummaryParserTest` | PENDING |
| **M-05**| Meeting AI tools | `MeetingAiTools.java:scheduleMeeting` | `MeetingAiToolsTest` | PENDING |
| **M-06**| Action items to tasks batch | `MeetingAiTools.java:createTasksFromMeetingActionItems` | `MeetingAiToolsTest` | PENDING |
| **H-01**| Thought-block stream filtering | `ThoughtBlockStreamFilter.java:accept` | `ThoughtBlockStreamFilterTest` | PENDING |
| **H-02**| Pure Java tool selection | `ToolSelectionPolicy.java:selectTools` | `ToolSelectionPolicyTest` | PENDING |
| **H-03**| Token keyword matcher | `KeywordMatcher.java:matches` | `KeywordMatcherTest` | PENDING |
| **H-04**| Fast timeout failover | `TimeoutFallbackHandler.java:handle` | `TimeoutFallbackHandlerTest` | PENDING |
| **H-05**| Facade tool reflection parity | `TaskPilotAiToolsRegistrationTest` | `TaskPilotAiToolsRegistrationTest` | PENDING |
