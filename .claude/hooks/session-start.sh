#!/bin/bash
# SessionStart hook: prepare OpenMontage in Claude Code on the web / mobile
# remote sessions. Mirrors the manual setup documented in README.md.
set -euo pipefail

# Only needed in remote (web/mobile) containers; local machines are
# expected to be set up via `make setup`.
if [ "${CLAUDE_CODE_REMOTE:-}" != "true" ]; then
  exit 0
fi

cd "$CLAUDE_PROJECT_DIR"

echo "[session-start] Installing Python dependencies..."
python3 -m pip install -q -r requirements-dev.txt

echo "[session-start] Installing zero-key extras (piper-tts, yt-dlp)..."
python3 -m pip install -q piper-tts yt-dlp

if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "[session-start] Installing FFmpeg..."
  apt-get update -qq 2>/dev/null || true
  apt-get install -y -qq ffmpeg 2>/dev/null \
    || echo "[session-start] WARN: ffmpeg install failed; video_post tools will be unavailable" >&2
fi

if [ ! -d remotion-composer/node_modules ]; then
  echo "[session-start] Installing Remotion composer dependencies..."
  (cd remotion-composer && npm install --no-audit --no-fund --loglevel=error)
fi

if [ -f .env.example ] && [ ! -f .env ]; then
  cp .env.example .env
fi

echo "[session-start] OpenMontage remote environment ready."
