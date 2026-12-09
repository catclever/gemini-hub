#!/usr/bin/env bash
set -euo pipefail

export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"

REPO_DIR="/Users/kael/Library/XDG_Exile/gemini"
LOCK_DIR="/tmp/sync_gemini_hub.lock"
LOG_DIR="$HOME/Library/Logs"
LOG_FILE="$LOG_DIR/sync_gemini_hub.log"

mkdir -p "$LOG_DIR"

log() {
    printf '[%s] %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$*" >> "$LOG_FILE"
}

if ! mkdir "$LOCK_DIR" 2>/dev/null; then
    log "SKIP: another sync instance is already running"
    exit 0
fi
trap 'rmdir "$LOCK_DIR" 2>/dev/null || true' EXIT

cd "$REPO_DIR"

# Skip if a rebase or merge is already in progress
if [[ -d .git/rebase-merge || -d .git/rebase-apply || -f .git/MERGE_HEAD ]]; then
    log "SKIP: git rebase/merge in progress"
    exit 0
fi

BRANCH="$(git rev-parse --abbrev-ref HEAD)"
if [[ "$BRANCH" != "main" ]]; then
    log "SKIP: current branch is '$BRANCH' (expected 'main')"
    exit 0
fi

# Stage only whitelisted metadata paths
git add -A -- Projects/ GEMINI.md kb/

COMMITTED=0
if ! git diff --cached --quiet; then
    COMMIT_MSG="chore(sync): daily sync Projects, GEMINI.md, and kb ($(date '+%Y-%m-%d'))"
    git commit -m "$COMMIT_MSG" >> "$LOG_FILE" 2>&1
    COMMITTED=1
    log "COMMITTED: $COMMIT_MSG"
fi

# Pull latest remote changes safely (autostash handles dirty config/ files)
if ! git pull --rebase --autostash origin main >> "$LOG_FILE" 2>&1; then
    log "ERROR: git pull --rebase failed, aborting rebase"
    git rebase --abort >> "$LOG_FILE" 2>&1 || true
    exit 1
fi

AHEAD_COUNT="$(git rev-list --count origin/main..HEAD)"
if [[ "$AHEAD_COUNT" -gt 0 ]]; then
    if git push origin main >> "$LOG_FILE" 2>&1; then
        log "PUSHED: $AHEAD_COUNT commit(s) to origin/main"
    else
        log "ERROR: git push origin main failed"
        exit 1
    fi
elif [[ "$COMMITTED" -eq 0 ]]; then
    log "OK: already up to date, nothing to sync"
fi
