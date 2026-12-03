#!/bin/bash
# Check GitHub Actions workflows exist
if [ -d ".github/workflows" ] && [ "$(ls .github/workflows/*.yml 2>/dev/null | wc -l)" -gt 0 ]; then
  echo "✅ CI workflows exist ($(ls .github/workflows/*.yml | wc -l) found)"
  exit 0
else
  echo "❌ No CI workflows — add .github/workflows/ci.yml"
  exit 1
fi