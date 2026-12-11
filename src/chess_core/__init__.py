import os

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ["HF_HUB_VERBOSITY"] = "error"

from .chess_encoder import ChessEncoder  # noqa: E402
from .chess_embedder import ChessEmbedder  # noqa: E402
