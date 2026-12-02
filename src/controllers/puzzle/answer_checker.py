import chess

from controllers.enums import AnswerStatus


def parse_move(board: chess.Board, text: str) -> chess.Move | None:
    for parse in (board.parse_san, board.parse_uci):
        try:
            return parse(text)
        except ValueError:
            continue
    return None


def check_answer(fen: str, line: list[str], moves: list[str]) -> tuple[AnswerStatus, str | None] | None:
    board = chess.Board(fen)
    for i, text in enumerate(moves):
        solver_ply, reply_ply = 2 * i, 2 * i + 1
        if solver_ply >= len(line):
            return None
        expected = board.parse_san(line[solver_ply])
        if parse_move(board, text) != expected:
            return AnswerStatus.FAILED, None
        board.push(expected)
        if reply_ply >= len(line):
            return (AnswerStatus.SOLVED, None) if i == len(moves) - 1 else None
        board.push_san(line[reply_ply])
    return (AnswerStatus.CONTINUE, line[2 * len(moves) - 1]) if moves else None
