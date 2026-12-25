from sqlalchemy.orm import Session

from app.models.case import Case
from app.models.uncertainty_result import UncertaintyResult


# Cut-off points for the uncertainty level.
# The score is the spread of the model's answers on a 0-1 scale,
# so 0.05 means "the answers moved by about 5 percentage points".
LOW_UNCERTAINTY_LIMIT = 0.05
MODERATE_UNCERTAINTY_LIMIT = 0.10

UNCERTAINTY_METHOD = "MC Dropout"

# Shown on the screen so nobody mistakes the score for a promise.
UNCERTAINTY_NOTE = (
    "This uncertainty score is an estimate of how steady the model's "
    "answer is. It is not a guarantee that the prediction is correct."
)


def get_uncertainty_level(score: float) -> str:
    # Small spread = the model gave nearly the same answer every time.
    if score < LOW_UNCERTAINTY_LIMIT:
        return "Low"
    if score < MODERATE_UNCERTAINTY_LIMIT:
        return "Moderate"
    return "High"


def build_uncertainty_item(condition: str, score: float) -> dict:
    return {
        "condition": condition,
        "uncertainty": round(score, 4),
        "uncertainty_percentage": round(score * 100, 1),
        "level": get_uncertainty_level(score),
    }


def build_uncertainty_summary(raw_uncertainty: dict) -> dict:
    """
    Turn the raw MC Dropout numbers from the model
    into what we save and what we send to the screen.
    """

    items = [
        build_uncertainty_item(condition, score)
        for condition, score in raw_uncertainty["per_condition"].items()
    ]

    # One score for the whole case: the most uncertain condition.
    # If the model is unsure about any one finding,
    # the case deserves a closer manual review.
    case_score = max(item["uncertainty"] for item in items)

    return {
        "score": case_score,
        "percentage": round(case_score * 100, 1),
        "level": get_uncertainty_level(case_score),
        "method": raw_uncertainty["method"],
        "passes": raw_uncertainty["passes"],
        "note": UNCERTAINTY_NOTE,
        "items": items,
    }


def get_case_uncertainty(db: Session, case_id, user_id):
    """
    Read the saved uncertainty result of one case.
    Returns None if the case is not this user's,
    or if no uncertainty was saved for it.
    """

    case = (
        db.query(Case)
        .filter(Case.case_id == case_id, Case.user_id == user_id)
        .first()
    )

    if case is None:
        return None

    saved = (
        db.query(UncertaintyResult)
        .filter(UncertaintyResult.case_id == case_id)
        .first()
    )

    if saved is None:
        return None

    return {
        "case_id": str(case.case_id),
        "report_number": case.report_number,
        "uncertainty_score": saved.uncertainty_score,
        "uncertainty_percentage": round(saved.uncertainty_score * 100, 1),
        "uncertainty_level": saved.uncertainty_level,
        "method": UNCERTAINTY_METHOD,
        "note": UNCERTAINTY_NOTE,
    }
