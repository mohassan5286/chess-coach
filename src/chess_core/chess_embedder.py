import chess
import torch

from chess_core import ChessEncoder
from chess_core.enums import EmbedderSetting, Turn


class ChessEmbedder:
    def __init__(self) -> None:
        self.model = ChessEncoder.from_pretrained(EmbedderSetting.REPO_ID.value).eval()

    @staticmethod
    def _encode(fen: str) -> tuple[list[float], int]:
        board = chess.Board(fen)
        squares = [0.0] * len(chess.SQUARES)
        for square, piece in board.piece_map().items():
            sign = 1 if piece.color == chess.WHITE else -1
            squares[square] = float(sign * piece.piece_type)
        turn = Turn.WHITE if board.turn == chess.WHITE else Turn.BLACK
        return squares, turn.value

    @torch.no_grad()
    def embed(self, fens: list[str]) -> list[list[float]]:
        boards, turns = zip(*(self._encode(fen) for fen in fens))
        return self.model(torch.tensor(boards, dtype=torch.float32), torch.tensor(turns, dtype=torch.long)).mean(dim=1).tolist()
    