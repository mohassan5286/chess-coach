#!/bin/bash
set -e
cd /app
export PYTHONPATH="/app/src:${PYTHONPATH:-}"

QDRANT_URL="${QDRANT_URL:-http://qdrant:6333}"
QDRANT_COLLECTION="${QDRANT_COLLECTION:-puzzles}"
QDRANT_SNAPSHOT="data/seed/puzzles.snapshot"

restore_qdrant() {
    echo "[entrypoint] Checking Qdrant collection '${QDRANT_COLLECTION}'..."
    status=$(curl -s -o /dev/null -w "%{http_code}" "${QDRANT_URL}/collections/${QDRANT_COLLECTION}" || true)

    if [ "$status" = "200" ]; then
        echo "[entrypoint] Collection already exists, skipping restore."
        return
    fi

    if [ ! -f "$QDRANT_SNAPSHOT" ]; then
        echo "[entrypoint] Error: ${QDRANT_SNAPSHOT} not found."
        exit 1
    fi

    echo "[entrypoint] Restoring Qdrant snapshot (this can take a few minutes)..."
    curl --fail --show-error --progress-bar \
        -X POST "${QDRANT_URL}/collections/${QDRANT_COLLECTION}/snapshots/upload?priority=snapshot&wait=true" \
        -F "snapshot=@${QDRANT_SNAPSHOT}"
    echo
    echo "[entrypoint] Qdrant restore done."
}

case "$1" in
  app)
    restore_qdrant

    echo "[entrypoint] Starting API on :8000..."
    uvicorn src.main:app --host 0.0.0.0 --port 8000 &

    echo "[entrypoint] Starting frontend on :5173..."
    cd /app/frontend
    npm run dev -- --host 0.0.0.0 &

    wait -n
    exit 1
    ;;
  rebuild)
    if [ ! -f data/raw/lichess_db_puzzle.csv.zst ]; then
        echo "[entrypoint] Error: data/raw/lichess_db_puzzle.csv.zst not found."
        exit 1
    fi
    python -m src.scripts.import_lichess_puzzles data/raw/lichess_db_puzzle.csv.zst
    python -m src.scripts.index_puzzles
    echo "REBUILD DONE"
    ;;
  *)
    echo "Usage: entrypoint.sh app|rebuild"
    exit 1
    ;;
esac
