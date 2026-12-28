from typing import TypedDict


class StudyState(TypedDict):
    document_text: str
    user_request: str
    summary_style: str

    analysis: str
    summary: str
    feedback: str

    attempts: int
    approved: bool