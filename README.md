# Chess Coach

An open-source chess coaching app. Analyze your games, track your progress, practice Lichess puzzles customized for you, and LLM coach help you improving.

## Technology

- **Backend:** Python, FastAPI
- **Frontend:** React, TypeScript
- **AI coach:** LangGraph (LLM agent)
- **Game analysis:** Stockfish engine
- **Databases:** MongoDB (application data), Qdrant (vector search for puzzles)
- **Deployment:** Docker

## Features

- **Accounts:** each user creates an account to store their own data.
- **Game review:** go through a move-by-move analysis, with a detailed game report.
- **Dashboard:** track your progress through accuracy, estimated Elo, and results.
- **Review history:** every reviewed game is saved so you can reopen it at any time.
- **LLM coach:** a personal coach that knows your games, so you can ask him any question and get advice to help you improve.
- **Mistake-based puzzles:** generate Lichess puzzles similar to your mistakes, so you stop repeating them.
- **Level-based puzzles:** generate Lichess puzzles that match your level, with the phase and theme of your choice.
- **Profile:** your personal info, such as most played openings and total games.

## Run with Docker

**Requirements:** Docker (with the Compose plugin on Linux) and Git.

### 1. Clone the repository

```bash
git clone https://github.com/mohassan5286/chess-coach.git
cd chess-coach
```

### 2. Download the data

Download `mongo` and `puzzles.snapshot` from the [data-v1 release](https://github.com/mohassan5286/chess-coach/releases/tag/data-v1) and place them in `data/seed/`:

```
chess-coach/
└── data/
    └── seed/
        ├── mongo               # MongoDB seed
        └── puzzles.snapshot    # Qdrant snapshot
```

### 3. Configure the environment

```bash
cp docker/env/.env.app.example docker/env/.env.app
cp docker/env/.env.mongodb.example docker/env/.env.mongodb
```

Edit only `docker/env/.env.app` and add your OpenRouter and Cohere API keys.

### 4. Build and start

```bash
docker compose -f docker/docker-compose.yml up --build -d --wait
```

Then open the frontend at http://localhost:5173.

> **Note:** the first start takes a few minutes while Docker builds the images.

## Development setup

Run the databases in Docker, and the backend and frontend on your machine.

**Requirements:** Conda (Miniconda or Anaconda) with Python 3.11, Node.js and npm, Docker, and Stockfish (`sudo apt install stockfish` on Ubuntu, or download it from [stockfishchess.org](https://stockfishchess.org)).

### 1. Clone the repository

```bash
git clone https://github.com/mohassan5286/chess-coach.git
cd chess-coach
```

### 2. Set up the Python environment

```bash
conda create -n chess-coach python=3.11 -y
conda activate chess-coach
pip install -r src/requirements.txt
```

### 3. Configure the environment

```bash
cp src/.env.example src/.env
cp docker/env/.env.mongodb.example docker/env/.env.mongodb
```

Edit only `src/.env` and add your OpenRouter and Cohere API keys.

In `src/core/config.py`, set `STOCKFISH_PATH` to the path of your Stockfish executable:

```python
STOCKFISH_PATH = "/usr/games/stockfish"   # default location after apt install on Ubuntu
```

### 4. Start the databases

```bash
docker compose -f docker/docker-compose.yml up -d mongodb qdrant
```

### 5. Load the puzzles

There are two ways to load the puzzles.

#### Option A: build from the raw data (slower)

**1. Download the data**

Download `lichess_db_puzzle.csv.zst` from the [data-v1 release](https://github.com/mohassan5286/chess-coach/releases/tag/data-v1) and place it in `data/raw/`:

```
chess-coach/
└── data/
    └── raw/
        └── lichess_db_puzzle.csv.zst    # Raw Lichess puzzle database
```

**2. Import and index the puzzles**

With the `chess-coach` conda environment active, run from the project root:

```bash
# Linux / macOS
PYTHONPATH=src python -m scripts.import_lichess_puzzles data/raw/lichess_db_puzzle.csv.zst
PYTHONPATH=src python -m scripts.index_puzzles
```

```powershell
# Windows PowerShell
$env:PYTHONPATH="src"
python -m scripts.import_lichess_puzzles data/raw/lichess_db_puzzle.csv.zst
python -m scripts.index_puzzles
```

Both scripts save a checkpoint, so if one is interrupted, run the same command again to continue. Add `--reset` to start over.

#### Option B: use the seed files (faster)

**1. Download the data**

Download `mongo` and `puzzles.snapshot` from the [data-v1 release](https://github.com/mohassan5286/chess-coach/releases/tag/data-v1) and place them in `data/seed/`:

```
chess-coach/
└── data/
    └── seed/
        ├── mongo               # MongoDB seed
        └── puzzles.snapshot    # Qdrant snapshot
```

**2. Restore MongoDB**

```bash
docker compose -f docker/docker-compose.yml up restore-mongo
```

**3. Upload the Qdrant snapshot**

With Qdrant running, run this from the project root (works on Linux, macOS, and Windows 10/11):

```bash
curl -X POST "http://localhost:6333/collections/puzzles/snapshots/upload?priority=snapshot" -H "Content-Type: multipart/form-data" -F "snapshot=@data/seed/puzzles.snapshot"
```

On Windows PowerShell, use `curl.exe` instead of `curl`, because plain `curl` in PowerShell is an alias for a different command:

```powershell
curl.exe -X POST "http://localhost:6333/collections/puzzles/snapshots/upload?priority=snapshot" -H "Content-Type: multipart/form-data" -F "snapshot=@data/seed/puzzles.snapshot"
```

> **No `curl`?** Upload the file from the Qdrant dashboard instead: open http://localhost:6333/dashboard, go to **Collections**, open the `puzzles` collection (or create it), then use the **Snapshots** tab to upload `data/seed/puzzles.snapshot`.

### 6. Run the backend

```bash
conda activate chess-coach
cd src
uvicorn main:app --reload --port 8000
```

### 7. Run the frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

The frontend runs on http://localhost:5173 and the backend on http://localhost:8000.

## Open source

Chess Coach is open source. Contributions, issues, and pull requests are welcome.
