import chess
import torch

from helpers.chess_encoder import ChessEncoder
from helpers.enums import EmbedderSetting


class ChessEmbedder:
    def __init__(self) -> None:
        self.model = ChessEncoder.from_pretrained(EmbedderSetting.REPO_ID.value).eval()

    @staticmethod
    def _encode(fen: str) -> tuple[list[float], int]:
        board = chess.Board(fen)
        squares = [0.0] * 64
        for square, piece in board.piece_map().items():
            squares[square] = float(piece.piece_type if piece.color == chess.WHITE else -piece.piece_type)
        return squares, 0 if board.turn == chess.WHITE else 1

    def embed(self, fens: list[str]) -> list[list[float]]:
        encoded = [self._encode(fen) for fen in fens]
        boards = torch.tensor([board for board, _ in encoded], dtype=torch.float32)
        turns = torch.tensor([turn for _, turn in encoded], dtype=torch.long)
        with torch.no_grad():
            return self.model(boards, turns).mean(dim=1).tolist()
        