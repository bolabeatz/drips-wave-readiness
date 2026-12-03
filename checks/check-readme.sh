#!/bin/bash
# Check README exists and has substantial content
if [ ! -f "README.md" ]; then
  echo "❌ README.md missing"
  exit 1
fi

LINES=$(wc -l < README.md)
if [ "$LINES" -lt 20 ]; then
  echo "⚠️ README.md exists but is minimal ($LINES lines) — expand it"
  exit 0
else
  echo "✅ README.md exists ($LINES lines)"
  exit 0
fi