#!/usr/bin/env bash
# Builds the factory image and runs the task generator inside Docker (Linux/macOS).
# Usage (from the project folder):  bash factory/run_in_docker.sh 5
# Export your provider keys (e.g. GROQ_API_KEY) in your shell first.
set -euo pipefail
cd "$(dirname "$0")/.."
COUNT="${1:-5}"
ENV_ARGS=()
for n in GROQ_API_KEY GROQ_API_KEY_2 GROQ_API_KEY_3 GROQ_API_KEY_4 GROQ_API_KEY_5 GROQ_API_KEY_6 \
         MISTRAL_API_KEY NVIDIA_API_KEY OPENROUTER_API_KEY GEMINI_API_KEY; do
  if [ -n "${!n:-}" ]; then ENV_ARGS+=(-e "$n"); fi
done
docker build -t click-task-factory -f factory/Dockerfile factory
docker run --rm "${ENV_ARGS[@]}" \
  -v "$PWD/tasks:/factory/tasks" -v "$PWD/work:/factory/work" \
  click-task-factory python -u factory/generate.py "$COUNT"
