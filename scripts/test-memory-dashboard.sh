#!/bin/bash
# Regression test for skills/memory-dashboard/scripts/server.py. Exit 0 when every case passes.
set -uo pipefail

server="$(cd "$(dirname "$0")/.." && pwd)/skills/memory-dashboard/scripts/server.py"
tmp=$(mktemp -d)
fails=0

export MEMORY_DASHBOARD_ROOT="$tmp/projects"
export MEMORY_DASHBOARD_STATE="$tmp/state.json"
export MEMORY_DASHBOARD_NO_OPEN=1

cleanup() {
  python3 "$server" stop >/dev/null 2>&1
  rm -rf "$tmp"
}
trap cleanup EXIT

check() {
  local name=$1 got=$2 want=$3
  if [ "$got" = "$want" ]; then
    echo "ok    $name"
  else
    echo "FAIL  $name: got '$got', want '$want'"
    fails=$((fails + 1))
  fi
}

# Prints the HTTP status. Args: method, path, [JSON body], [token], [Host header].
req() {
  local args=(-s -o "$tmp/body" -w '%{http_code}' -X "$1"
              -H "X-Token: ${4-$token}" -H "Host: ${5-localhost:$port}")
  [ -n "${3-}" ] && args+=(-H 'Content-Type: application/json' --data "$3")
  curl "${args[@]}" "http://127.0.0.1:$port$2"
}

body() { cat "$tmp/body"; }
mtime() { jq -r .mtime_ns "$tmp/body"; }
file_json() { jq -cn --arg p "$1" --arg n "$2" --arg t "${3-}" --arg m "${4-}" \
  '{project: $p, name: $n, text: $t, mtime_ns: $m}'; }
alive() { kill -0 "$1" 2>/dev/null && echo yes || echo no; }

# Fixture: two projects with memories, one empty memory folder, and a file outside the root.
mkdir -p "$tmp/projects/p1/memory" "$tmp/projects/p2/memory" "$tmp/projects/empty/memory"
printf '%s\n' '- [A](a.md) — first' '- [AA](aa.md) — second' > "$tmp/projects/p1/memory/MEMORY.md"
printf -- '---\nname: a\noriginSessionId: 123\n---\n\nbody a\n' > "$tmp/projects/p1/memory/a.md"
printf 'body aa\n' > "$tmp/projects/p1/memory/aa.md"
printf 'body b\n' > "$tmp/projects/p2/memory/b.md"
printf 'secret\n' > "$tmp/outside.md"
ln -s "$tmp/outside.md" "$tmp/projects/p1/memory/link.md"

url=$(python3 "$server" start)
check "start prints a URL" "${url%%\?*}" "http://127.0.0.1:$(jq -r .port "$MEMORY_DASHBOARD_STATE" 2>/dev/null)/"
port=$(jq -r .port "$MEMORY_DASHBOARD_STATE")
token=$(jq -r .token "$MEMORY_DASHBOARD_STATE")
pid=$(jq -r .pid "$MEMORY_DASHBOARD_STATE")
check "state file is private" "$(stat -c %a "$MEMORY_DASHBOARD_STATE")" 600
check "listens on 127.0.0.1 only" "$(ss -ltnH "sport = :$port" | awk '{print $4}')" "127.0.0.1:$port"

check "no token is refused" "$(req GET /api/memories '' '')" 403
check "wrong token is refused" "$(req GET /api/memories '' wrong)" 403
check "wrong Host is refused" "$(req GET /api/memories '' "$token" "evil.test:$port")" 403
check "page needs the token" "$(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:$port/")" 403
check "page loads with the token" "$(curl -s -o /dev/null -w '%{http_code}' "$url")" 200

check "list status" "$(req GET /api/memories)" 200
check "list shows projects with files" "$(jq -c '[.[].project]' "$tmp/body")" '["p1","p2"]'
check "list shows file names" "$(jq -c '[.[] | select(.project=="p1") | .files[].name]' "$tmp/body")" \
  '["MEMORY.md","a.md","aa.md"]'

check "read status" "$(req GET '/api/file?project=p1&name=a.md')" 200
check "read returns exact text" "$(jq -r .text "$tmp/body")" "$(cat "$tmp/projects/p1/memory/a.md")"
cp "$tmp/projects/p1/memory/a.md" "$tmp/a.orig"
check "save unchanged text" "$(req PUT /api/file "$(file_json p1 a.md "$(cat "$tmp/a.orig")
" "$(mtime)")")" 200
check "unchanged save keeps every byte" "$(cmp -s "$tmp/a.orig" "$tmp/projects/p1/memory/a.md" && echo same)" same

req GET '/api/file?project=p2&name=b.md' >/dev/null
check "save new text" "$(req PUT /api/file "$(file_json p2 b.md 'new b' "$(mtime)")")" 200
check "new text on disk" "$(cat "$tmp/projects/p2/memory/b.md")" "new b"

req GET '/api/file?project=p2&name=b.md' >/dev/null
check "save without text is refused" "$(req PUT /api/file "$(jq -cn --arg m "$(mtime)" '{project: "p2", name: "b.md", mtime_ns: $m}')")" 400
check "refused save keeps the file" "$(cat "$tmp/projects/p2/memory/b.md")" "new b"
check "bad Content-Length is refused" "$(curl -s -o /dev/null -w '%{http_code}' -X PUT -H "X-Token: $token" \
  -H "Host: localhost:$port" -H 'Content-Length: abc' "http://127.0.0.1:$port/api/file")" 400

req GET '/api/file?project=p1&name=MEMORY.md' >/dev/null
check "save MEMORY.md" "$(req PUT /api/file "$(file_json p1 MEMORY.md "$(jq -r .text "$tmp/body")" "$(mtime)")")" 200

req GET '/api/file?project=p1&name=aa.md' >/dev/null
old=$(mtime)
sleep 0.05
printf 'changed by claude\n' > "$tmp/projects/p1/memory/aa.md"
check "stale save is refused" "$(req PUT /api/file "$(file_json p1 aa.md 'mine' "$old")")" 409
check "stale save leaves the file" "$(cat "$tmp/projects/p1/memory/aa.md")" "changed by claude"

check "project .. is refused" "$(req GET '/api/file?project=..&name=a.md')" 404
check "name with ../ is refused" "$(req GET '/api/file?project=p1&name=../../outside.md')" 400
check "absolute name is refused" "$(req GET '/api/file?project=p1&name=/etc/passwd')" 400
check "dotfile is refused" "$(req GET '/api/file?project=p1&name=.hidden.md')" 400
check "symlink read is refused" "$(req GET '/api/file?project=p1&name=link.md')" 400
check "symlink write is refused" "$(req PUT /api/file "$(file_json p1 link.md 'x' 0)")" 400
check "outside file untouched" "$(cat "$tmp/outside.md")" secret

req GET '/api/file?project=p1&name=a.md' >/dev/null
check "delete status" "$(req DELETE /api/file "$(file_json p1 a.md '' "$(mtime)")")" 200
check "deleted file is gone" "$([ -e "$tmp/projects/p1/memory/a.md" ] && echo exists || echo gone)" gone
check "index line for a.md removed" "$(grep -c '(a.md)' "$tmp/projects/p1/memory/MEMORY.md")" 0
check "index line for aa.md kept" "$(grep -c '(aa.md)' "$tmp/projects/p1/memory/MEMORY.md")" 1
req GET '/api/file?project=p1&name=MEMORY.md' >/dev/null
check "deleting MEMORY.md is refused" "$(req DELETE /api/file "$(file_json p1 MEMORY.md '' "$(mtime)")")" 400

check "start again reuses the server" "$(python3 "$server" start)" "$url"
check "one server process" "$(pgrep -fc "$server serve")" 1

python3 "$server" stop >/dev/null
sleep 0.5
check "stop ends the process" "$(alive "$pid")" no
check "stop removes the state file" "$([ -e "$MEMORY_DASHBOARD_STATE" ] && echo exists || echo gone)" gone

MEMORY_DASHBOARD_IDLE=3 python3 "$server" start >/dev/null
pid=$(jq -r .pid "$MEMORY_DASHBOARD_STATE")
for _ in $(seq 20); do [ "$(alive "$pid")" = no ] && break; sleep 0.5; done
check "idle server stops by itself" "$(alive "$pid")" no
check "idle stop removes the state file" "$([ -e "$MEMORY_DASHBOARD_STATE" ] && echo exists || echo gone)" gone

[ "$fails" -eq 0 ]
