from datetime import datetime
from pydantic import BaseModel


class DashboardStats(BaseModel):
    total_cases: int
    cases_this_week: int
    most_common_condition: str | None
    no_abnormality_cases: int


class RecentCase(BaseModel):
    case_id: str
    report_number: str
    analysis_date: datetime | None
    status: str
    predicted_conditions: list[str]


class DashboardResponse(BaseModel):
    stats: DashboardStats
    recent_cases: list[RecentCase]
    condition_distribution: dict[str, int]