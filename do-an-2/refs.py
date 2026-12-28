# (khóa, ngôn ngữ, nội dung theo IEEE). Trong mỗi ngôn ngữ, thứ tự là thứ tự alphabet theo tác giả.
W = "[Trực tuyến]. Available: {} [Truy cập: 28-12-2026]."


def web(url: str) -> str:
    return W.format(url)


REFS = [
    ("da1", "vi", "Phan Lê Minh và Đặng Phú Thiện, “Xây dựng hệ thống quản lý dự án thông minh tích hợp AI Agent,” "
                  "Báo cáo Đồ án 1, Khoa Công nghệ Phần mềm, Trường Đại học Công nghệ Thông tin, ĐHQG-HCM, 2026."),
    ("tika", "en", "Apache Software Foundation, “Apache Tika.” " + web("https://tika.apache.org/")),
    ("asana-ai", "en", "Asana, “AI Teammates,” Asana Help Center, 2026. " + web("https://help.asana.com/s/article/ai-teammates")),
    ("asana-meet", "en", "Asana, “AI Meetings,” Asana Help Center, 2026. " + web("https://help.asana.com/s/article/asana-meetings")),
    ("jira-ai", "en", "Atlassian, “Jira: AI features.” " + web("https://www.atlassian.com/software/jira/ai")),
    ("bergstra", "en", "J. Bergstra and Y. Bengio, “Random search for hyper-parameter optimization,” "
                       "*Journal of Machine Learning Research*, vol. 13, no. 10, pp. 281–305, 2012."),
    ("clickup-assign", "en", "ClickUp, “Automatically assign tasks using AI,” ClickUp Help Center. "
                             + web("https://help.clickup.com/hc/en-us/articles/38333921529623")),
    ("clickup-sync", "en", "ClickUp, “Use AI Notetaker to take notes and record SyncUps,” ClickUp Help Center. "
                           + web("https://help.clickup.com/hc/en-us/articles/30565324050199")),
    ("cockburn", "en", "A. Cockburn, “Hexagonal architecture,” HaT Technical Report 2005.02, 2005. "
                       + web("https://alistair.cockburn.us/hexagonal-architecture")),
    ("rfc6455", "en", "I. Fette and A. Melnikov, “The WebSocket Protocol,” RFC 6455, Internet Engineering Task Force, Dec. 2011."),
    ("rfc9110", "en", "R. Fielding, M. Nottingham, and J. Reschke, “HTTP Semantics,” RFC 9110, Internet Engineering Task Force, Jun. 2022."),
    ("gof", "en", "E. Gamma, R. Helm, R. Johnson, and J. Vlissides, *Design Patterns: Elements of Reusable Object-Oriented Software*. "
                  "Reading, MA, USA: Addison-Wesley, 1994."),
    ("gemini-emb", "en", "Google, “Embeddings,” Gemini API Documentation. " + web("https://ai.google.dev/gemini-api/docs/embeddings")),
    ("mediapipe", "en", "Google, “Image segmentation guide,” Google AI Edge – MediaPipe Solutions. "
                        + web("https://ai.google.dev/edge/mediapipe/solutions/vision/image_segmenter")),
    ("rfc6749", "en", "D. Hardt, Ed., “The OAuth 2.0 Authorization Framework,” RFC 6749, Internet Engineering Task Force, Oct. 2012."),
    ("hf-region", "en", "Hugging Face, “Storage regions on the Hub,” Hugging Face Hub Documentation. "
                        + web("https://huggingface.co/docs/hub/storage-regions")),
    ("hf-sleep", "en", "Hugging Face, “Using GPU Spaces: Set a custom sleep time,” Hugging Face Hub Documentation. "
                       + web("https://huggingface.co/docs/hub/spaces-gpus")),
    ("webrtc", "en", "C. Jennings, F. Castelli, H. Boström, and J.-I. Bruaroey, Eds., “WebRTC: Real-Time Communication in Browsers,” "
                     "W3C Recommendation, Mar. 2025. " + web("https://www.w3.org/TR/webrtc/")),
    ("rfc7519", "en", "M. Jones, J. Bradley, and N. Sakimura, “JSON Web Token (JWT),” RFC 7519, Internet Engineering Task Force, May 2015."),
    ("rfc8445", "en", "A. Keranen, C. Holmberg, and J. Rosenberg, “Interactive Connectivity Establishment (ICE): A Protocol for Network "
                      "Address Translator (NAT) Traversal,” RFC 8445, Internet Engineering Task Force, Jul. 2018."),
    ("lc4j", "en", "LangChain4j, “RAG (Retrieval-Augmented Generation).” " + web("https://docs.langchain4j.dev/tutorials/rag/")),
    ("rag", "en", "P. Lewis *et al.*, “Retrieval-augmented generation for knowledge-intensive NLP tasks,” in "
                  "*Advances in Neural Information Processing Systems*, vol. 33, 2020, pp. 9459–9474."),
    ("ltr", "en", "T.-Y. Liu, “Learning to rank for information retrieval,” *Foundations and Trends in Information Retrieval*, "
                  "vol. 3, no. 3, pp. 225–331, 2009."),
    ("lk-egress", "en", "LiveKit, “Egress overview,” LiveKit Documentation. " + web("https://docs.livekit.io/transport/media/ingress-egress/egress/")),
    ("lk-sfu", "en", "LiveKit, “LiveKit SFU,” LiveKit Documentation. " + web("https://docs.livekit.io/reference/internals/livekit-sfu/")),
    ("lk-ports", "en", "LiveKit, “Ports and firewall,” LiveKit Documentation. "
                       + web("https://docs.livekit.io/transport/self-hosting/ports-firewall/")),
    ("lk-hook", "en", "LiveKit, “Webhooks & events,” LiveKit Documentation. " + web("https://docs.livekit.io/home/server/webhooks/")),
    ("rfc9700", "en", "T. Lodderstedt, J. Bradley, A. Labunets, and D. Fett, “Best Current Practice for OAuth 2.0 Security,” RFC 9700, "
                      "Internet Engineering Task Force, Jan. 2025."),
    ("hnsw", "en", "Y. A. Malkov and D. A. Yashunin, “Efficient and robust approximate nearest neighbor search using hierarchical navigable "
                   "small world graphs,” *IEEE Transactions on Pattern Analysis and Machine Intelligence*, vol. 42, no. 4, pp. 824–836, Apr. 2020."),
    ("teams-fac", "en", "Microsoft, “Facilitator in Microsoft Teams meetings,” Microsoft Support. "
                        + web("https://support.microsoft.com/en-us/teams/copilot/facilitator-in-microsoft-teams-meetings")),
    ("viquad", "en", "K. V. Nguyen, S. Q. Tran, L. T. Nguyen, T. V. Huynh, S. T. Luu, and N. L.-T. Nguyen, “VLSP 2021 – ViMRC Challenge: "
                     "Vietnamese machine reading comprehension,” *VNU Journal of Science: Computer Science and Communication Engineering*, "
                     "vol. 38, no. 2, 2022, doi: 10.25073/2588-1086/vnucsce.340."),
    ("otel", "en", "OpenTelemetry Authors, “What is OpenTelemetry?” " + web("https://opentelemetry.io/docs/what-is-opentelemetry/")),
    ("rfc8489", "en", "M. Petit-Huguenin *et al.*, “Session Traversal Utilities for NAT (STUN),” RFC 8489, Internet Engineering Task Force, Feb. 2020."),
    ("pgvector", "en", "pgvector, “Open-source vector similarity search for Postgres,” GitHub repository. "
                       + web("https://github.com/pgvector/pgvector")),
    ("prom-agent", "en", "B. Płotka, “Introducing Prometheus Agent Mode, an efficient and cloud-native way for metric forwarding,” "
                         "Prometheus Blog, Nov. 2021. " + web("https://prometheus.io/blog/2021/11/16/agent/")),
    ("pg-lock", "en", "PostgreSQL Global Development Group, “SELECT – The Locking Clause,” PostgreSQL Documentation. "
                      + web("https://www.postgresql.org/docs/current/sql-select.html")),
    ("rfc8656", "en", "T. Reddy, A. Johnston, P. Matthews, and J. Rosenberg, “Traversal Using Relays around NAT (TURN),” RFC 8656, "
                      "Internet Engineering Task Force, Feb. 2020."),
    ("saaty", "en", "T. L. Saaty, *The Analytic Hierarchy Process*. New York, NY, USA: McGraw-Hill, 1980."),
    ("rfc7636", "en", "N. Sakimura, J. Bradley, and N. Agarwal, “Proof Key for Code Exchange by OAuth Public Clients,” RFC 7636, "
                      "Internet Engineering Task Force, Sep. 2015."),
    ("oidc", "en", "N. Sakimura, J. Bradley, M. Jones, B. de Medeiros, and C. Mortimore, “OpenID Connect Core 1.0 incorporating errata set 2,” "
                   "OpenID Foundation, Dec. 2023. " + web("https://openid.net/specs/openid-connect-core-1_0.html")),
    ("scrum", "en", "K. Schwaber and J. Sutherland, “The Scrum Guide,” Nov. 2020. " + web("https://scrumguides.org/scrum-guide.html")),
    ("spring-stomp", "en", "Spring, “STOMP: Overview,” Spring Framework Reference Documentation. "
                           + web("https://docs.spring.io/spring-framework/reference/web/websocket/stomp/overview.html")),
    ("spring-oauth", "en", "Spring, “OAuth 2.0 Client: Core interfaces and classes,” Spring Security Reference Documentation. "
                           + web("https://docs.spring.io/spring-security/reference/servlet/oauth2/client/core.html")),
    ("stomp", "en", "STOMP Specification Group, “STOMP Protocol Specification, Version 1.2.” "
                    + web("https://stomp.github.io/stomp-specification-1.2.html")),
    ("tawos", "en", "V. Tawosi, A. Al-Subaihin, R. Moussa, and F. Sarro, “A versatile dataset of agile open source software projects,” in "
                    "*Proc. 19th International Conference on Mining Software Repositories (MSR)*, 2022, pp. 707–711."),
    ("mrr", "en", "E. M. Voorhees, “The TREC-8 question answering track report,” in *Proc. 8th Text REtrieval Conference (TREC-8)*, 1999, pp. 77–82."),
    ("ogd", "en", "M. Zinkevich, “Online convex programming and generalized infinitesimal gradient ascent,” in "
                  "*Proc. 20th International Conference on Machine Learning (ICML)*, 2003, pp. 928–936."),
]
