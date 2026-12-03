#!/bin/bash
# Check .gitignore covers required patterns
if [ ! -f ".gitignore" ]; then
  echo "❌ .gitignore missing"
  exit 1
fi

REQUIRED=(".env" "node_modules" "build/" "target/" "*.wasm")
MISSING=()
for pattern in "${REQUIRED[@]}"; do
  if ! grep -qF "$pattern" .gitignore; then
    MISSING+=("$pattern")
  fi
done

if [ ${#MISSING[@]} -eq 0 ]; then
  echo "✅ .gitignore covers required patterns"
  exit 0
else
  echo "❌ .gitignore missing: ${MISSING[*]}"
  exit 1
fi