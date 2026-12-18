from typing import Any, Dict, List

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import get_db
from services import alerts as alert_service

router = APIRouter(prefix="/v1/dashboard", tags=["Dashboard"])


class AlertItem(BaseModel):
    id: str
    source: str
    severity: str
    priority_score: int
    title: str
    message: str
    metadata: Dict[str, Any]


@router.get("/alerts", response_model=List[AlertItem])
def get_dashboard_alerts(request: Request, db: Session = Depends(get_db)):
    user_id = int(request.state.user["sub"])
    return alert_service.get_dashboard_alerts(db=db, user_id=user_id)
