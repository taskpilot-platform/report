"""Chạy backend TaskPilot trên máy với cơ sở dữ liệu tạm và kho tệp giả lập.
Dùng: python -X utf8 chay_be.py <tệp jar> <cổng> [--ai] [--db-cong=<cổng cơ sở dữ liệu, mặc định 55441>]
Cần biến JAVA_HOME (JDK 25). Có --ai thì cần thêm TP_ENV_FILE là đường dẫn tệp .env của kho backend: khóa của
Gemini/Groq/OpenRouter được đọc từ đó và truyền qua biến môi trường, không in ra và không đưa vào dòng lệnh. Mọi biến khác trong .env (kể cả cơ sở dữ liệu chung) đều bị bỏ qua."""
import os, re, subprocess, sys
jar, cong, ai = sys.argv[1], sys.argv[2], "--ai" in sys.argv
giu = {"SYSTEMROOT", "PATH", "TEMP", "TMP", "USERPROFILE", "APPDATA", "LOCALAPPDATA", "COMSPEC", "PATHEXT", "WINDIR", "SYSTEMDRIVE", "JAVA_TOOL_OPTIONS", "NUMBER_OF_PROCESSORS", "PROCESSOR_ARCHITECTURE"}
env = {k: v for k, v in os.environ.items() if k.upper() in giu}
if ai:
    for d in open(os.environ["TP_ENV_FILE"], encoding="utf-8"):
        m = re.match(r"\s*((?:GEMINI|GROQ|OPENROUTER|AI)_[A-Z0-9_]+)\s*=\s*(.*?)\s*$", d)
        if m: env[m[1]] = m[2].strip("\"'")
cong_db = next((x.split("=")[1] for x in sys.argv if x.startswith("--db-cong=")), "55441")
db = f"jdbc:postgresql://127.0.0.1:{cong_db}/tp_report"
a = ["--spring.profiles.active=dev", f"--server.port={cong}", "--server.address=127.0.0.1",
     f"--spring.datasource.url={db}", "--spring.datasource.username=uat", "--spring.datasource.password=uat_local_only",
     f"--spring.flyway.url={db}", "--spring.flyway.user=uat", "--spring.flyway.password=uat_local_only",
     "--spring.mail.host=localhost", "--spring.mail.port=1025",
     "--supabase.s3.endpoint=http://127.0.0.1:19999", "--supabase.s3.access-key=x", "--supabase.s3.secret-key=x",
     "--supabase.s3.bucket=avatars", "--supabase.s3.document-bucket=documents",
     "--supabase.s3.public-url=http://127.0.0.1:19999/public", "--google.drive.folder-id=x"]
if not ai: a += ["--ai.gemini.api-key=demo", "--ai.groq.enabled=false", "--ai.openrouter.enabled=false"]
java = os.path.join(os.environ["JAVA_HOME"], "bin", "java")
sys.exit(subprocess.call([java, "--enable-preview", "-Xmx512m", "-XX:+UseSerialGC", "-XX:TieredStopAtLevel=1", "-jar", jar] + a, env=env))
