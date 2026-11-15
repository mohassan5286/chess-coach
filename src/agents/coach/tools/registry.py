from agents.coach.tools.progress import build_get_progress


def build_tools(report_model) -> list:
    return [build_get_progress(report_model)]
