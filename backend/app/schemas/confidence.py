
# Borrow BaseModel, a tool that checks data against a description.
from pydantic import BaseModel


# The blueprint for ONE form (one disease).
# The six names must match  dictionary labels letter for letter.
class ConfidenceItem(BaseModel):
    condition: str
    prediction: str
    probability: float
    confidence: float
    confidence_percentage: float
    level: str


# The blueprint for the WHOLE reply for one case.
class ConfidenceResponse(BaseModel):
    # Which case this is.
    case_id: str
    report_number: str

    # Text or empty: the database allows this column to be blank.
    model_version: str | None


    items: list[ConfidenceItem]