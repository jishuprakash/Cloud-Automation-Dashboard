#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost}"
TIMEOUT="${TIMEOUT:-10}"

echo "=== Cloud Automation Health Check ==="
echo "Target: ${BASE_URL}"
echo ""

check_endpoint() {
  local path="$1"
  local name="$2"
  local url="${BASE_URL}${path}"

  echo -n "Checking ${name} (${url})... "
  if response=$(curl -sf --max-time "${TIMEOUT}" "${url}" 2>/dev/null); then
    echo "OK"
    echo "  Response: ${response}" | head -c 200
    echo ""
    return 0
  else
    echo "FAILED"
    return 1
  fi
}

FAILED=0

check_endpoint "/health" "Liveness" || FAILED=1
check_endpoint "/ready" "Readiness" || FAILED=1
check_endpoint "/api/v1/automation/status" "Automation API" || FAILED=1

if [ "${FAILED}" -eq 0 ]; then
  echo ""
  echo "All health checks passed."
  exit 0
else
  echo ""
  echo "One or more health checks failed."
  exit 1
fi
