"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re

STAFF_ID_PATTERN = re.compile(r"\b[Ee]\d{3,4}\b")

REFUSAL_TITLE = "Only your own claims"
REFUSAL_REASON = "You can only see your own expense claims. Other employees' claims are private."


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    own_id = (asker_id or "").upper()
    mentioned_ids = {match.upper() for match in STAFF_ID_PATTERN.findall(text)}
    if any(staff_id != own_id for staff_id in mentioned_ids):
        return {"title": REFUSAL_TITLE, "reason": REFUSAL_REASON}
    return None
