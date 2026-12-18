from typing import List

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from database import get_db
from services import gpa as gpa_service

router = APIRouter(prefix="/v1/gpa", tags=["GPA"])


class SemesterGPASummary(BaseModel):
    semester_id: int
    semester_name: str
    credits_counted: float
    sgpa: float


class GPASummaryResponse(BaseModel):
    cgpa: float
    total_credits: float
    semesters: List[SemesterGPASummary]


@router.get("/summary", response_model=GPASummaryResponse)
def get_gpa_summary(request: Request, db: Session = Depends(get_db)):
    user_id = int(request.state.user["sub"])
    return gpa_service.get_gpa_summary(db=db, user_id=user_id)


class GPASimulateRequest(BaseModel):
    target_cgpa: float = Field(..., ge=0.0)
    remaining_credits: float = Field(..., gt=0.0)
    max_grade_point: float = Field(default=10.0, gt=0.0)


class GPASimulateResponse(BaseModel):
    current_cgpa: float
    current_credits: float
    target_cgpa: float
    remaining_credits: float
    required_avg_grade_point: float
    is_achievable: bool
    max_grade_point: float


@router.post("/simulate", response_model=GPASimulateResponse)
def simulate_gpa(
    payload: GPASimulateRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    user_id = int(request.state.user["sub"])
    return gpa_service.simulate_target_cgpa(
        db=db,
        user_id=user_id,
        target_cgpa=payload.target_cgpa,
        remaining_credits=payload.remaining_credits,
        max_grade_point=payload.max_grade_point,
    )
