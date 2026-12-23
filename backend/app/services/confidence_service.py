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


if __name__ == "__main__":
    from types import SimpleNamespace

    fake = SimpleNamespace(
        cardiomegaly_probability=0.9134,
        pleural_effusion_probability=0.62,
        atelectasis_probability=0.08,
    )

    for item in build_confidence_items(fake):
        print(item)