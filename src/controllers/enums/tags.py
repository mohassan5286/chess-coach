from enum import StrEnum


class MistakeTag(StrEnum):
    HUNG_PIECE = "hung_piece"
    MISSED_FREE_PIECE = "missed_free_piece"
    BAD_TRADE = "bad_trade"
    ALLOWED_FORK = "allowed_fork"
    MISSED_FORK = "missed_fork"
    ALLOWED_MATE = "allowed_mate"
    MISSED_MATE = "missed_mate"


class StrengthTag(StrEnum):
    FOUND_MATE = "found_mate"
    WON_FREE_PIECE = "won_free_piece"
    GOOD_TRADE = "good_trade"
    FORK = "fork"
    PIN = "pin"
    SKEWER = "skewer"
    DISCOVERED_ATTACK = "discovered_attack"
    REMOVED_DEFENDER = "removed_defender"
    TRAPPED_PIECE = "trapped_piece"
    