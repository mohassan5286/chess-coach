from enum import Enum


class ProgressGroupFormat(str, Enum):
    DAY = "%Y-%m-%d"
    MONTH = "%Y-%m"


class ReportField(str, Enum):
    SUMMARY = "$report_data.summary"
    DID_WELL = "$report_data.did_well"
    MISSED = "$report_data.missed"
    ESTIMATED_ELO = "$report_data.summary.estimated_elo"
    ACCURACY = "$report_data.summary.accuracy"
    OPENING_ACCURACY = "$report_data.summary.phase_accuracy.opening"
    MIDDLEGAME_ACCURACY = "$report_data.summary.phase_accuracy.middlegame"
    ENDGAME_ACCURACY = "$report_data.summary.phase_accuracy.endgame"
    TOTAL_MOVES = "$report_data.summary.total_moves"
    