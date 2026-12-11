# Chess Coach

An open-source chess coaching app. Analyze your games, track your progress, practice puzzles tailored to your mistakes, and ask an LLM coach what to improve.

## Technology

- Python and FastAPI (backend)
- React and TypeScript (frontend)
- LangGraph (LLM coach)
- Stockfish engine (game analysis)
- MongoDB and Qdrant (data and puzzle search)
- Docker

## Features

- **Accounts:** each user creates an account to store their own data.
- **Game review:** analyze a game to see your best moves and mistakes, with a report on accuracy and estimated Elo.
- **Dashboard:** track accuracy, Elo, and the number of wins and losses over time.
- **Review history:** every reviewed game is saved so you can reopen it at any time.
- **LLM coach:** a coach that knows your games. Ask things like "how can I improve?" or "what should I focus on?".
- **Mistake-based puzzles:** generate Lichess puzzles very similar to your own mistakes, so you stop repeating them.
- **Level-based puzzles:** generate Lichess puzzles that match your level, and choose the phase and theme you want to practice.
- **Profile:** your own metrics, such as most played opening and total games played.

## Run with Docker

Requirements: Docker with the Compose plugin, Git, and `curl`.

```bash
# 1. Clone
git clone https://github.com/YOUR_GITHUB_USER/chess-coach.git
cd chess-coach

# 2. Download the data (puzzle seed and Qdrant snapshot)
chmod +x scripts/download_data.sh
./scripts/download_data.sh

# 3. Create the env files and edit the values
cp docker/env/.env.app.example docker/env/.env.app
cp docker/env/.env.mongodb.example docker/env/.env.mongodb

# 4. Build and start everything
docker compose -f docker/docker-compose.yml up --build -d --wait
```

Then open:

- Frontend: http://localhost:5173
- Backend API docs: http://localhost:8000/docs

The first start is slow because images are built and models are downloaded. Later starts reuse the cache.

Useful commands:

```bash
docker compose -f docker/docker-compose.yml ps        # service status
docker compose -f docker/docker-compose.yml logs -f app
docker compose -f docker/docker-compose.yml down      # stop (keeps data)
docker compose -f docker/docker-compose.yml down -v   # stop and delete all data
```

## Development setup

Run the databases in Docker, and the backend and frontend on your machine.

Requirements: Python 3.11, Node.js and npm, Docker, and Stockfish (`sudo apt install stockfish` on Ubuntu, or download it from stockfishchess.org).

```bash
# 1. Clone and download the data
git clone https://github.com/YOUR_GITHUB_USER/chess-coach.git
cd chess-coach
./scripts/download_data.sh

# 2. Create the env files
cp docker/env/.env.app.example docker/env/.env.app
cp docker/env/.env.mongodb.example docker/env/.env.mongodb

# 3. Start only MongoDB, Qdrant, and the seed restore job
docker compose -f docker/docker-compose.yml up -d mongodb qdrant restore-mongo

# 4. Backend
python -m venv .venv
source .venv/bin/activate
pip install -r src/requirements.txt
export MONGO_HOST=localhost QDRANT_URL=http://localhost:6333 QDRANT_COLLECTION=puzzles
uvicorn TODO_MODULE:app --reload --port 8000   # TODO: your FastAPI entry point

# 5. Frontend (in a second terminal)
cd frontend
npm ci
npm run dev
```

The frontend runs on http://localhost:5173 and the backend on http://localhost:8000.

`src/requirements.txt` installs the CPU-only build of PyTorch, so no GPU is needed.

## Data

The data is not stored in git. It is published in the GitHub release `data-v1` and fetched by `scripts/download_data.sh`:

| File | Location | Purpose |
|---|---|---|
| `mongo` | `data/seed/mongo` | MongoDB puzzles seed, restored automatically on first start |
| `puzzles.snapshot` | `data/seed/puzzles.snapshot` | Qdrant snapshot of the puzzles collection |
| `lichess_db_puzzle.csv.zst` | `data/raw/` | Raw Lichess puzzle database, only needed to rebuild the seed |

## Open source

Chess Coach is open source. Contributions, issues, and pull requests are welcome.

License: TODO (for example MIT; add a `LICENSE` file to the repo).

## Credits

This project builds on the work of the original authors:

- [chess-tactics](https://github.com/mohassan5286/chess-tactics) by mohassan5286
- [game-review](https://github.com/mohassan5286/chess) by mohassan5286

Puzzle data comes from the [Lichess puzzle database](https://database.lichess.org/#puzzles) (CC0).# Chess Coach

An open-source chess coaching app. Analyze your games, track your progress, practice puzzles tailored to your mistakes, and ask an LLM coach what to improve.

## Technology

- Python and FastAPI (backend)
- React and TypeScript (frontend)
- LangGraph (LLM coach)
- Stockfish engine (game analysis)
- MongoDB and Qdrant (data and puzzle search)
- Docker

## Features

- **Accounts:** each user creates an account to store their own data.
- **Game review:** analyze a game to see your best moves and mistakes, with a report on accuracy and estimated Elo.
- **Dashboard:** track accuracy, Elo, and the number of wins and losses over time.
- **Review history:** every reviewed game is saved so you can reopen it at any time.
- **LLM coach:** a coach that knows your games. Ask things like "how can I improve?" or "what should I focus on?".
- **Mistake-based puzzles:** generate Lichess puzzles very similar to your own mistakes, so you stop repeating them.
- **Level-based puzzles:** generate Lichess puzzles that match your level, and choose the phase and theme you want to practice.
- **Profile:** your own metrics, such as most played opening and total games played.

## Run with Docker

Requirements: Docker with the Compose plugin, Git, and `curl`.

```bash
# 1. Clone
git clone https://github.com/YOUR_GITHUB_USER/chess-coach.git
cd chess-coach

# 2. Download the data (puzzle seed and Qdrant snapshot)
chmod +x scripts/download_data.sh
./scripts/download_data.sh

# 3. Create the env files and edit the values
cp docker/env/.env.app.example docker/env/.env.app
cp docker/env/.env.mongodb.example docker/env/.env.mongodb

# 4. Build and start everything
docker compose -f docker/docker-compose.yml up --build -d --wait
```

Then open:

- Frontend: http://localhost:5173
- Backend API docs: http://localhost:8000/docs

The first start is slow because images are built and models are downloaded. Later starts reuse the cache.

Useful commands:

```bash
docker compose -f docker/docker-compose.yml ps        # service status
docker compose -f docker/docker-compose.yml logs -f app
docker compose -f docker/docker-compose.yml down      # stop (keeps data)
docker compose -f docker/docker-compose.yml down -v   # stop and delete all data
```

## Development setup

Run the databases in Docker, and the backend and frontend on your machine.

Requirements: Python 3.11, Node.js and npm, Docker, and Stockfish (`sudo apt install stockfish` on Ubuntu, or download it from stockfishchess.org).

```bash
# 1. Clone and download the data
git clone https://github.com/YOUR_GITHUB_USER/chess-coach.git
cd chess-coach
./scripts/download_data.sh

# 2. Create the env files
cp docker/env/.env.app.example docker/env/.env.app
cp docker/env/.env.mongodb.example docker/env/.env.mongodb

# 3. Start only MongoDB, Qdrant, and the seed restore job
docker compose -f docker/docker-compose.yml up -d mongodb qdrant restore-mongo

# 4. Backend
python -m venv .venv
source .venv/bin/activate
pip install -r src/requirements.txt
export MONGO_HOST=localhost QDRANT_URL=http://localhost:6333 QDRANT_COLLECTION=puzzles
uvicorn TODO_MODULE:app --reload --port 8000   # TODO: your FastAPI entry point

# 5. Frontend (in a second terminal)
cd frontend
npm ci
npm run dev
```

The frontend runs on http://localhost:5173 and the backend on http://localhost:8000.

`src/requirements.txt` installs the CPU-only build of PyTorch, so no GPU is needed.

## Data

The data is not stored in git. It is published in the GitHub release `data-v1` and fetched by `scripts/download_data.sh`:

| File | Location | Purpose |
|---|---|---|
| `mongo` | `data/seed/mongo` | MongoDB puzzles seed, restored automatically on first start |
| `puzzles.snapshot` | `data/seed/puzzles.snapshot` | Qdrant snapshot of the puzzles collection |
| `lichess_db_puzzle.csv.zst` | `data/raw/` | Raw Lichess puzzle database, only needed to rebuild the seed |

## Open source

Chess Coach is open source. Contributions, issues, and pull requests are welcome.

License: TODO (for example MIT; add a `LICENSE` file to the repo).

## Credits

This project builds on the work of the original authors:

- [chess-tactics](https://github.com/mohassan5286/chess-tactics) by mohassan5286
- [game-review](https://github.com/mohassan5286/chess) by mohassan5286

Puzzle data comes from the [Lichess puzzle database](https://database.lichess.org/#puzzles) (CC0).V# Chess Coach

An open-source chess coaching app. Analyze your games, track your progress, practice puzzles tailored to your mistakes, and ask an LLM coach what to improve.

## Technology

- Python and FastAPI (backend)
- React and TypeScript (frontend)
- LangGraph (LLM coach)
- Stockfish engine (game analysis)
- MongoDB and Qdrant (data and puzzle search)
- Docker

## Features

- **Accounts:** each user creates an account to store their own data.
- **Game review:** analyze a game to see your best moves and mistakes, with a report on accuracy and estimated Elo.
- **Dashboard:** track accuracy, Elo, and the number of wins and losses over time.
- **Review history:** every reviewed game is saved so you can reopen it at any time.
- **LLM coach:** a coach that knows your games. Ask things like "how can I improve?" or "what should I focus on?".
- **Mistake-based puzzles:** generate Lichess puzzles very similar to your own mistakes, so you stop repeating them.
- **Level-based puzzles:** generate Lichess puzzles that match your level, and choose the phase and theme you want to practice.
- **Profile:** your own metrics, such as most played opening and total games played.

## Run with Docker

Requirements: Docker with the Compose plugin, Git, and `curl`.

```bash
# 1. Clone
git clone https://github.com/YOUR_GITHUB_USER/chess-coach.git
cd chess-coach

# 2. Download the data (puzzle seed and Qdrant snapshot)
chmod +x scripts/download_data.sh
./scripts/download_data.sh

# 3. Create the env files and edit the values
cp docker/env/.env.app.example docker/env/.env.app
cp docker/env/.env.mongodb.example docker/env/.env.mongodb

# 4. Build and start everything
docker compose -f docker/docker-compose.yml up --build -d --wait
```

Then open:

- Frontend: http://localhost:5173
- Backend API docs: http://localhost:8000/docs

The first start is slow because images are built and models are downloaded. Later starts reuse the cache.

Useful commands:

```bash
docker compose -f docker/docker-compose.yml ps        # service status
docker compose -f docker/docker-compose.yml logs -f app
docker compose -f docker/docker-compose.yml down      # stop (keeps data)
docker compose -f docker/docker-compose.yml down -v   # stop and delete all data
```

## Development setup

Run the databases in Docker, and the backend and frontend on your machine.

Requirements: Python 3.11, Node.js and npm, Docker, and Stockfish (`sudo apt install stockfish` on Ubuntu, or download it from stockfishchess.org).

```bash
# 1. Clone and download the data
git clone https://github.com/YOUR_GITHUB_USER/chess-coach.git
cd chess-coach
./scripts/download_data.sh

# 2. Create the env files
cp docker/env/.env.app.example docker/env/.env.app
cp docker/env/.env.mongodb.example docker/env/.env.mongodb

# 3. Start only MongoDB, Qdrant, and the seed restore job
docker compose -f docker/docker-compose.yml up -d mongodb qdrant restore-mongo

# 4. Backend
python -m venv .venv
source .venv/bin/activate
pip install -r src/requirements.txt
export MONGO_HOST=localhost QDRANT_URL=http://localhost:6333 QDRANT_COLLECTION=puzzles
uvicorn TODO_MODULE:app --reload --port 8000   # TODO: your FastAPI entry point

# 5. Frontend (in a second terminal)
cd frontend
npm ci
npm run dev
```

The frontend runs on http://localhost:5173 and the backend on http://localhost:8000.

`src/requirements.txt` installs the CPU-only build of PyTorch, so no GPU is needed.

## Data

The data is not stored in git. It is published in the GitHub release `data-v1` and fetched by `scripts/download_data.sh`:

| File | Location | Purpose |
|---|---|---|
| `mongo` | `data/seed/mongo` | MongoDB puzzles seed, restored automatically on first start |
| `puzzles.snapshot` | `data/seed/puzzles.snapshot` | Qdrant snapshot of the puzzles collection |
| `lichess_db_puzzle.csv.zst` | `data/raw/` | Raw Lichess puzzle database, only needed to rebuild the seed |

## Open source

Chess Coach is open source. Contributions, issues, and pull requests are welcome.

License: TODO (for example MIT; add a `LICENSE` file to the repo).

## Credits

This project builds on the work of the original authors:

- [chess-tactics](https://github.com/mohassan5286/chess-tactics) by mohassan5286
- [game-review](https://github.com/mohassan5286/chess) by mohassan5286

Puzzle data comes from the [Lichess puzzle database](https://database.lichess.org/#puzzles) (CC0).