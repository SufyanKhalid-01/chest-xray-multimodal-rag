from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.core.dependencies import require_radiologist
from app.models.user import User

from app.schemas.dashboard import DashboardResponse
from app.services.dashboard_service import get_dashboard_data


router = APIRouter(
    prefix="/api/dashboard",
    tags=["Dashboard"]
)


@router.get(
    "/",
    response_model=DashboardResponse
)
def get_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_radiologist)
):
    dashboard_data = get_dashboard_data(
        db=db,
        user_id=current_user.user_id
    )

    return dashboard_data