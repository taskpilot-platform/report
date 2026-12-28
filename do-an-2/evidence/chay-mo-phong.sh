#!/usr/bin/env bash
# Chạy lại mô phỏng ở mục 5.4 của báo cáo (mất khoảng nửa phút).
# Dùng: bash chay-mo-phong.sh <tệp taskpilot-app-0.0.1-SNAPSHOT.jar> [thư mục JDK 25]
# Tệp jar được tạo bằng lệnh ./mvnw clean package -DskipTests trong kho backend.
set -euo pipefail
jar="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
here="$(cd "$(dirname "$0")" && pwd)"
bin="${2:-${JAVA_HOME:-}}"; bin="${bin:+$bin/bin/}"
work="$(mktemp -d)"; trap 'rm -rf "$work"' EXIT
cd "$work"; mkdir lib out
unzip -qoj "$jar" 'BOOT-INF/lib/jackson*' 'BOOT-INF/lib/jspecify*' 'BOOT-INF/lib/slf4j-api*' \
  'BOOT-INF/lib/spring-beans*' 'BOOT-INF/lib/spring-context-[0-9]*' 'BOOT-INF/lib/spring-core*' \
  'BOOT-INF/lib/spring-jdbc*' 'BOOT-INF/lib/spring-tx*' 'BOOT-INF/lib/spring-web-[0-9]*' \
  'BOOT-INF/lib/taskpilot-ai*' 'BOOT-INF/lib/taskpilot-contracts*' 'BOOT-INF/lib/taskpilot-infrastructure*' -d lib
cp "$here/MoPhongHocTrongSo.java" .
sep=':'; case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) sep=';';; esac
"${bin}javac" -encoding UTF-8 --enable-preview --release 25 -cp 'lib/*' -d out MoPhongHocTrongSo.java 2>javac.log || { cat javac.log >&2; exit 1; }
"${bin}java" --enable-preview -cp "out${sep}lib/*" MoPhongHocTrongSo 2>&1 | grep -vE 'SLF4J|^Picked'
