#!/bin/bash
# Check if LICENSE file exists
if [ -f "LICENSE" ] || [ -f "LICENSE.md" ] || [ -f "LICENSE.txt" ]; then
  echo "✅ LICENSE exists"
  exit 0
else
  echo "❌ LICENSE missing — add a LICENSE file (MIT recommended)"
  exit 1
fi