from fastapi import APIRouter, Query

from app.services.audit_service import list_recent_assessments

router = APIRouter(tags=["history"])


@router.get("/history")
def get_history(limit: int = Query(default=20, ge=1, le=100)) -> dict[str, list[dict]]:
    return {"items": list_recent_assessments(limit=limit)}
