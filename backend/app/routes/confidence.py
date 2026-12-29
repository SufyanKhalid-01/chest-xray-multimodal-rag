# uuid is Python's tool for the long ID format the cases use.
import uuid

# FastAPI's building blocks for a URL.
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

# The second guard from the login lesson: must be a logged-in radiologist.
from app.core.dependencies import require_radiologist
# Hands us a database connection for each request.
from app.database.session import get_db
from app.models.user import User
# Your form and your worker.
from app.schemas.confidence import ConfidenceResponse
from app.services.confidence_service import get_case_confidence


# Every URL in this file starts with /api/confidence.
router = APIRouter(
    prefix="/api/confidence",
    tags=["Confidence"]
)


# A GET request to /api/confidence/<some case id> runs this function.
# response_model says the reply must fit your ConfidenceResponse form.
@router.get("/{case_id}", response_model=ConfidenceResponse)
def get_confidence_for_case(
    # Taken from the URL. If it isn't a valid ID, FastAPI rejects it itself.
    case_id: uuid.UUID,
    # "Depends" means: before running me, go and fetch this.
    db: Session = Depends(get_db),
    current_user: User = Depends(require_radiologist)
):
    # Send the worker to the filing cabinet.
    result = get_case_confidence(
        db=db,
        case_id=case_id,
        user_id=current_user.user_id
    )

    # Nothing came back: answer 404, "not found".
    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found"
        )

    # Otherwise hand the reply to the frontend.
    return result