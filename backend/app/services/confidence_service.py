from sqlalchemy.orm import Session
from app.models.case import Case




DETECTION_THRESHOLD = 0.50
HIGH_CONFIDENCE = 0.85
MODERATE_CONFIDENCE = 0.65


def get_confidence(probability: float) -> float:
    if probability >= DETECTION_THRESHOLD:
        return probability

    return 1 - probability


def get_confidence_level(confidence: float) -> str:
    if confidence >= HIGH_CONFIDENCE:
        return "High"

    if confidence >= MODERATE_CONFIDENCE:
        return "Moderate"

    return "Low"


def build_confidence_item(condition: str, probability: float) -> dict:
    if probability >= DETECTION_THRESHOLD:
        prediction = "Detected"
    else:
        prediction = "Not detected"

    confidence = get_confidence(probability)

    return {
        "condition": condition,
        "prediction": prediction,
        "probability": round(probability, 4),
        "confidence": round(confidence, 4),
        "confidence_percentage": round(confidence * 100, 1),
        "level": get_confidence_level(confidence),
    }


def build_confidence_items(saved_prediction) -> list:
    return [
        build_confidence_item("Cardiomegaly", saved_prediction.cardiomegaly_probability),
        build_confidence_item("Pleural Effusion", saved_prediction.pleural_effusion_probability),
        build_confidence_item("Atelectasis", saved_prediction.atelectasis_probability),
    ]
# Handed the database connection, a case ID and the logged-in user's ID.
def get_case_confidence(db: Session, case_id, user_id):

    # Ask the database: find the case with this ID that ALSO belongs to
    # this user. ".first()" means "give me one row, or nothing".
    case = (
        db.query(Case)
        .filter(Case.case_id == case_id, Case.user_id == user_id)
        .first()
    )

    # No such case, or it has no saved prediction: hand back "nothing".
    if case is None or case.prediction is None:
        return None

    # Found it. Build the reply. "case.prediction" is the saved row of
    # three probabilities that belongs to this case.
    return {
        "case_id": str(case.case_id),
        "report_number": case.report_number,
        "model_version": case.prediction.model_version,
        "items": build_confidence_items(case.prediction),
    }

