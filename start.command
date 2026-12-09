#!/bin/bash
# «Математикалық детектив» курсын осы компьютерде ашады (Mac).
# Екі рет басыңыз. Кіру Firebase арқылы жүреді, сондықтан интернет керек.
# Терезені жапсаңыз, сервер тоқтайды.
cd "$(dirname "$0")" || exit 1

PY=""
for c in python3.12 python3.13 python3.11 python3; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import http.server' >/dev/null 2>&1; then PY="$c"; break; fi
done
if [ -z "$PY" ]; then
  echo "Python табылмады. Орнатыңыз: https://www.python.org/downloads/"
  echo "Немесе курсты сайттан ашыңыз: https://danshikdev.github.io/MathDetective/"
  read -r -p "Enter басыңыз..." _; exit 1
fi

PORT=8080
while lsof -nP -iTCP:$PORT -sTCP:LISTEN >/dev/null 2>&1; do PORT=$((PORT+1)); done
URL="http://127.0.0.1:$PORT/"

"$PY" tools/serve.py "$PORT" docs &
SERVER=$!
trap 'kill $SERVER 2>/dev/null' EXIT INT TERM
for _ in 1 2 3 4 5 6 7 8 9 10; do curl -s -o /dev/null "$URL" && break; sleep 0.5; done

echo "Курс ашылды: $URL"
echo "Мұғалім панелі: ${URL}teacher.html"
echo "Тоқтату үшін осы терезені жабыңыз немесе Ctrl+C басыңыз."
open "$URL"
wait $SERVER
