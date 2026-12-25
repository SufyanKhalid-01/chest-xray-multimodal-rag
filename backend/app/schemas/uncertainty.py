from pydantic import BaseModel


# The shape of the reply for GET /api/uncertainty/{case_id}.
class UncertaintyResponse(BaseModel):
    case_id: str
    report_number: str
    uncertainty_score: float
    uncertainty_percentage: float
    uncertainty_level: str | None
    method: str
    note: str
