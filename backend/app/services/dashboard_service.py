from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.models.case import Case
from app.models.prediction import Prediction


CLASSIFICATION_THRESHOLDS = {
    "cardiomegaly": 0.50,
    "pleural_effusion": 0.50,
    "atelectasis": 0.50
}


def get_dashboard_stats(
    db: Session,
    user_id
):
    total_cases = (
        db.query(Case)
        .filter(Case.user_id == user_id)
        .count()
    )

    week_start = datetime.now().replace(
        hour=0,
        minute=0,
        second=0,
        microsecond=0
    ) - timedelta(days=datetime.now().weekday())

    cases_this_week = (
        db.query(Case)
        .filter(
            Case.user_id == user_id,
            Case.analysis_date >= week_start
        )
        .count()
    )

    return {
        "total_cases": total_cases,
        "cases_this_week": cases_this_week
    }

def get_condition_distribution(
    db: Session,
    user_id
):
    # 1. Fetch completed cases and their predictions
    predictions = (
        db.query(Prediction)
        .join(
            Case,
            Prediction.case_id == Case.case_id
        )
        .filter(
            Case.user_id == user_id,
            Case.status == "COMPLETED"
        )
        .all()
    )

    # 2. Initialize condition counters
    distribution = {
        "Cardiomegaly": 0,
        "Pleural Effusion": 0,
        "Atelectasis": 0
    }

    # 3. Check each prediction against its threshold
    for prediction in predictions:

        if (
            prediction.cardiomegaly_probability
            >= CLASSIFICATION_THRESHOLDS["cardiomegaly"]
        ):
            distribution["Cardiomegaly"] += 1

        if (
            prediction.pleural_effusion_probability
            >= CLASSIFICATION_THRESHOLDS["pleural_effusion"]
        ):
            distribution["Pleural Effusion"] += 1

        if (
            prediction.atelectasis_probability
            >= CLASSIFICATION_THRESHOLDS["atelectasis"]
        ):
            distribution["Atelectasis"] += 1

    return distribution

def get_most_common_condition(
    distribution: dict
):
    if not any(distribution.values()):
        return None

    return max(
        distribution,
        key=distribution.get
    )

def get_no_abnormality_count(
    db: Session,
    user_id
):
    predictions = (
        db.query(Prediction)
        .join(
            Case,
            Prediction.case_id == Case.case_id
        )
        .filter(
            Case.user_id == user_id,
            Case.status == "COMPLETED"
        )
        .all()
    )

    no_abnormality_count = 0

    for prediction in predictions:

        cardiomegaly_detected = (
            prediction.cardiomegaly_probability
            >= CLASSIFICATION_THRESHOLDS["cardiomegaly"]
        )

        pleural_effusion_detected = (
            prediction.pleural_effusion_probability
            >= CLASSIFICATION_THRESHOLDS["pleural_effusion"]
        )

        atelectasis_detected = (
            prediction.atelectasis_probability
            >= CLASSIFICATION_THRESHOLDS["atelectasis"]
        )

        if not (
            cardiomegaly_detected
            or pleural_effusion_detected
            or atelectasis_detected
        ):
            no_abnormality_count += 1

    return no_abnormality_count

def get_recent_cases(
    db: Session,
    user_id,
    limit: int = 5
):
    recent_cases = (
        db.query(Case)
        .filter(Case.user_id == user_id)
        .order_by(Case.analysis_date.desc())
        .limit(limit)
        .all()
    )

    results = []

    for case in recent_cases:

        predicted_conditions = []

        if case.prediction:

            if (
                case.prediction.cardiomegaly_probability
                >= CLASSIFICATION_THRESHOLDS["cardiomegaly"]
            ):
                predicted_conditions.append("Cardiomegaly")

            if (
                case.prediction.pleural_effusion_probability
                >= CLASSIFICATION_THRESHOLDS["pleural_effusion"]
            ):
                predicted_conditions.append("Pleural Effusion")

            if (
                case.prediction.atelectasis_probability
                >= CLASSIFICATION_THRESHOLDS["atelectasis"]
            ):
                predicted_conditions.append("Atelectasis")

        results.append({
            "case_id": str(case.case_id),
            "report_number": case.report_number,
            "analysis_date": case.analysis_date,
            "status": case.status,
            "predicted_conditions": predicted_conditions
        })

    return results

def get_dashboard_data(
    db: Session,
    user_id
):
    # 1. Get basic statistics
    stats = get_dashboard_stats(db, user_id)

    # 2. Get condition distribution
    distribution = get_condition_distribution(db, user_id)

    # 3. Calculate most common condition
    most_common = get_most_common_condition(distribution)

    # 4. Count cases with no target abnormality
    no_abnormality = get_no_abnormality_count(db, user_id)

    # 5. Get recent cases
    recent_cases = get_recent_cases(db, user_id)

    # 6. Combine everything
    return {
        "stats": {
            "total_cases": stats["total_cases"],
            "cases_this_week": stats["cases_this_week"],
            "most_common_condition": most_common,
            "no_abnormality_cases": no_abnormality
        },
        "recent_cases": recent_cases,
        "condition_distribution": distribution
    }