#!/bin/bash
# Check GitHub Actions workflows exist
if [ ! -d ".github/workflows" ]; then
  echo "❌ No CI workflows — add .github/workflows/ci.yml"
  exit 1
fi

shopt -s nullglob
workflows=(.github/workflows/*.yml .github/workflows/*.yaml)
if [ "${#workflows[@]}" -gt 0 ]; then
  echo "✅ CI workflows exist (${#workflows[@]} found)"
  exit 0
else
  echo "❌ No CI workflows — add .github/workflows/ci.yml"
  exit 1
fi
