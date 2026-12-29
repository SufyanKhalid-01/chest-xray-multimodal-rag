import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import require_radiologist
from app.database.session import get_db
from app.models.user import User
from app.schemas.uncertainty import UncertaintyResponse
from app.services.uncertainty_service import get_case_uncertainty


# Every URL in this file starts with /api/uncertainty.
router = APIRouter(
    prefix="/api/uncertainty",
    tags=["Uncertainty"]
)


# A GET request to /api/uncertainty/<case id> returns
# the uncertainty result that was saved for that case.
@router.get("/{case_id}", response_model=UncertaintyResponse)
def get_uncertainty_for_case(
    case_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_radiologist)
):
    result = get_case_uncertainty(
        db=db,
        case_id=case_id,
        user_id=current_user.user_id
    )

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Uncertainty result not found for this case"
        )

    return result
