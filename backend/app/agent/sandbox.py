"""
Sandbox isolation: each experiment run gets a unique Agno session_id.
Format: klab_{run_id}
This ensures no session history leaks between runs.
"""


def make_session_id(run_id: str) -> str:
    return f"klab_{run_id}"


def run_id_from_session(session_id: str) -> str:
    return session_id.removeprefix("klab_")
