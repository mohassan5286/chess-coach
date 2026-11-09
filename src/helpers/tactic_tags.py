from collections.abc import Sequence

import chess
from chess_detect.context import MoveContext
from chess_detect.detectors import (
    DiscoveredCheckDetector,
    ExploitingPinDetector,
    PinDetector,
    RemovingDefenderMateDetector,
    RemovingDefenderMaterialDetector,
    SkewerDetector,
    TrappedPieceDetector,
)
from chess_tactics.exchange import get_capture_exchange_evaluation
from chess_tactics.mistakes import (
    hanging_piece_not_captured,
    hung_fork,
    hung_moved_piece,
    hung_other_piece,
    left_piece_hanging,
    missed_fork,
    started_bad_trade,
)
from chess_tactics.tactics import is_forking_move, is_hanging

from controllers.enums import MistakeTag, StrengthTag

PIECE_VALUE = {
    chess.PAWN: 1,
    chess.KNIGHT: 3,
    chess.BISHOP: 3,
    chess.ROOK: 5,
    chess.QUEEN: 9,
    chess.KING: 100,
}
SLIDERS = (chess.BISHOP, chess.ROOK, chess.QUEEN)


def mistake_tags(board: chess.Board, move: chess.Move, best_sans: Sequence[str] | None, reply_sans: Sequence[str] | None) -> set[str]:
    mover = board.turn
    board_after = board.copy()
    board_after.push(move)

    best_line = _parse_line(board, best_sans)
    reply_line = _parse_line(board_after, reply_sans)
    best_first, reply_first = best_line[:1], reply_line[:1]

    checks = {
        MistakeTag.HUNG_PIECE: lambda: (
            hung_moved_piece(board, move, reply_first)
            or hung_other_piece(board, move, best_first or None)
            or left_piece_hanging(board, move, best_first)
        ),
        MistakeTag.MISSED_FREE_PIECE: lambda: hanging_piece_not_captured(board, move, best_first),
        MistakeTag.BAD_TRADE: lambda: started_bad_trade(board, move, reply_first),
        MistakeTag.ALLOWED_FORK: lambda: hung_fork(board, move, reply_first),
        MistakeTag.MISSED_FORK: lambda: missed_fork(board, move, best_first),
        MistakeTag.ALLOWED_MATE: lambda: _mated_side(board_after, reply_line) == mover,
        MistakeTag.MISSED_MATE: lambda: best_line[:1] != [move] and _mated_side(board, best_line) == (not mover),
    }
    return {tag.value for tag, check in checks.items() if check()}


def strength_tags(board: chess.Board, move: chess.Move, best_sans: Sequence[str] | None, previous: tuple[chess.Board, chess.Move] | None = None) -> set[str]:
    mover = board.turn
    board_after = board.copy()
    board_after.push(move)
    if board_after.is_checkmate():
        return {StrengthTag.FOUND_MATE.value}

    best_line = _parse_line(board, best_sans)
    ctx = MoveContext(board, move)
    is_new_capture = board.is_capture(move) and not _is_recapture(move, previous)

    checks = {
        StrengthTag.FOUND_MATE: lambda: best_line[:1] == [move] and _mated_side(board, best_line) == (not mover),
        StrengthTag.WON_FREE_PIECE: lambda: is_new_capture and _wins_free_piece(board, move),
        StrengthTag.GOOD_TRADE: lambda: is_new_capture and _wins_trade(board, move),
        StrengthTag.FORK: lambda: is_forking_move(board, move),
        StrengthTag.PIN: lambda: _is_pin(ctx),
        StrengthTag.SKEWER: lambda: SkewerDetector().detect(ctx),
        StrengthTag.DISCOVERED_ATTACK: lambda: _discovered_attack(board, move, board_after) or DiscoveredCheckDetector().detect(ctx),
        StrengthTag.REMOVED_DEFENDER: lambda: RemovingDefenderMaterialDetector().detect(ctx) or RemovingDefenderMateDetector().detect(ctx),
        StrengthTag.TRAPPED_PIECE: lambda: TrappedPieceDetector().detect(ctx),
    }
    return {tag.value for tag, check in checks.items() if check()}


def _parse_line(board: chess.Board, sans: Sequence[str] | None) -> list[chess.Move]:
    board = board.copy()
    moves = []
    for san in sans or []:
        try:
            move = board.parse_san(san)
        except ValueError:
            break
        moves.append(move)
        board.push(move)
    return moves


def _mated_side(board: chess.Board, moves: list[chess.Move]) -> chess.Color | None:
    board = board.copy()
    for move in moves:
        board.push(move)
        if board.is_checkmate():
            return board.turn
    return None


def _is_recapture(move: chess.Move, previous: tuple[chess.Board, chess.Move] | None) -> bool:
    if not previous:
        return False
    previous_board, previous_move = previous
    return previous_move.to_square == move.to_square and previous_board.is_capture(previous_move)


def _wins_free_piece(board: chess.Board, move: chess.Move) -> bool:
    return (
        not board.is_en_passant(move)
        and board.piece_type_at(move.to_square) != chess.PAWN
        and not board.is_attacked_by(not board.turn, move.to_square)
        and get_capture_exchange_evaluation(board, move) > 0
    )


def _wins_trade(board: chess.Board, move: chess.Move) -> bool:
    return (
        not board.is_en_passant(move)
        and board.is_attacked_by(not board.turn, move.to_square)
        and get_capture_exchange_evaluation(board, move) >= 2
    )


def _is_pin(ctx: MoveContext) -> bool:
    pin = PinDetector()
    if pin.detect(ctx):
        pinned = ctx.board_after.piece_at(pin._pinned_sq)
        if pinned and pinned.piece_type != chess.PAWN:
            return True
    return ExploitingPinDetector().detect(ctx)


def _discovered_attack(board: chess.Board, move: chess.Move, board_after: chess.Board) -> bool:
    mover = board.turn
    for piece_type in SLIDERS:
        for square in board.pieces(piece_type, mover):
            if square == move.from_square:
                continue
            newly_attacked = board_after.attacks_mask(square) & ~board.attacks_mask(square)
            for target in chess.SquareSet(newly_attacked):
                victim = board_after.piece_at(target)
                if (
                    victim
                    and victim.color != mover
                    and PIECE_VALUE[victim.piece_type] >= 3
                    and move.from_square in chess.SquareSet(chess.between(square, target))
                    and _worth_attacking(board_after, target, PIECE_VALUE[piece_type])
                    and _adds_threat(board, move, board_after)
                ):
                    return True
    return False


def _adds_threat(board: chess.Board, move: chess.Move, board_after: chess.Board) -> bool:
    if board.is_capture(move):
        return True
    mover_value = PIECE_VALUE[board_after.piece_type_at(move.to_square)]
    return any(
        board_after.color_at(target) == (not board.turn) and _worth_attacking(board_after, target, mover_value)
        for target in board_after.attacks(move.to_square)
    )


def _worth_attacking(board: chess.Board, square: chess.Square, attacker_value: int) -> bool:
    piece_type = board.piece_type_at(square)
    return PIECE_VALUE[piece_type] > attacker_value or (piece_type != chess.KING and is_hanging(board, square))
