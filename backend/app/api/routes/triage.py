from fastapi import APIRouter

from app.schemas.triage import TriageRequest, TriageResponse
from app.services.triage_service import run_triage_assessment

router = APIRouter(tags=["triage"])


@router.post("/triage", response_model=TriageResponse)
def triage(request: TriageRequest) -> TriageResponse:
    return run_triage_assessment(request)
