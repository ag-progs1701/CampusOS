from datetime import date, datetime
from typing import List, Literal, Optional

from fastapi import APIRouter, Depends, Query, Request, status
from pydantic import BaseModel, Field, model_validator
from sqlalchemy.orm import Session

from database import get_db
from services import academic as academic_service

router = APIRouter(prefix="/v1", tags=["Academic"])


def _get_current_user_id(request: Request) -> int:
    return int(request.state.user["sub"])


# --- Semester Schemas ---


class SemesterCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    start_date: date
    end_date: date
    is_current: bool = False

    @model_validator(mode="after")
    def validate_dates(self) -> "SemesterCreate":
        if self.end_date < self.start_date:
            raise ValueError("end_date must be on or after start_date.")
        return self


class SemesterUpdate(BaseModel):
    name: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    is_current: Optional[bool] = None


class SemesterResponse(BaseModel):
    id: int
    user_id: int
    name: str
    start_date: date
    end_date: date
    is_current: bool

    model_config = {"from_attributes": True}


# --- Subject Schemas ---


class SubjectCreate(BaseModel):
    semester_id: int = Field(..., description="Existing semester ID to link to")
    code: str
    name: str
    credits: float = 3.0
    target_attendance_pct: float = 75.0


class SubjectUpdate(BaseModel):
    semester_id: Optional[int] = None
    code: Optional[str] = None
    name: Optional[str] = None
    credits: Optional[float] = None
    target_attendance_pct: Optional[float] = None


class SubjectResponse(BaseModel):
    id: int
    semester_id: int
    code: str
    name: str
    credits: float
    target_attendance_pct: float

    model_config = {"from_attributes": True}


# --- Semester Routes ---


@router.post(
    "/semesters",
    response_model=SemesterResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_semester(
    payload: SemesterCreate,
    request: Request,
    db: Session = Depends(get_db),
):
    return academic_service.create_semester(
        db=db,
        user_id=_get_current_user_id(request),
        name=payload.name,
        start_date=payload.start_date,
        end_date=payload.end_date,
        is_current=payload.is_current,
    )


@router.get("/semesters", response_model=List[SemesterResponse])
def list_semesters(request: Request, db: Session = Depends(get_db)):
    return academic_service.list_semesters(db=db, user_id=_get_current_user_id(request))


@router.get("/semesters/{semester_id}", response_model=SemesterResponse)
def get_semester(
    semester_id: int, request: Request, db: Session = Depends(get_db)
):
    return academic_service.get_semester(
        db=db, semester_id=semester_id, user_id=_get_current_user_id(request)
    )


@router.put("/semesters/{semester_id}", response_model=SemesterResponse)
def update_semester(
    semester_id: int,
    payload: SemesterUpdate,
    request: Request,
    db: Session = Depends(get_db),
):
    return academic_service.update_semester(
        db=db,
        semester_id=semester_id,
        user_id=_get_current_user_id(request),
        name=payload.name,
        start_date=payload.start_date,
        end_date=payload.end_date,
        is_current=payload.is_current,
    )


@router.delete(
    "/semesters/{semester_id}", status_code=status.HTTP_204_NO_CONTENT
)
def delete_semester(
    semester_id: int, request: Request, db: Session = Depends(get_db)
):
    academic_service.delete_semester(
        db=db, semester_id=semester_id, user_id=_get_current_user_id(request)
    )


# --- Subject Routes ---


@router.post(
    "/subjects",
    response_model=SubjectResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_subject(
    payload: SubjectCreate,
    request: Request,
    db: Session = Depends(get_db),
):
    return academic_service.create_subject(
        db=db,
        user_id=_get_current_user_id(request),
        semester_id=payload.semester_id,
        code=payload.code,
        name=payload.name,
        credits=payload.credits,
        target_attendance_pct=payload.target_attendance_pct,
    )


@router.get("/subjects", response_model=List[SubjectResponse])
def list_subjects(
    request: Request,
    semester_id: Optional[int] = Query(default=None),
    db: Session = Depends(get_db),
):
    return academic_service.list_subjects(
        db=db, user_id=_get_current_user_id(request), semester_id=semester_id
    )


@router.get("/subjects/{subject_id}", response_model=SubjectResponse)
def get_subject(
    subject_id: int, request: Request, db: Session = Depends(get_db)
):
    return academic_service.get_subject(
        db=db, subject_id=subject_id, user_id=_get_current_user_id(request)
    )


@router.put("/subjects/{subject_id}", response_model=SubjectResponse)
def update_subject(
    subject_id: int,
    payload: SubjectUpdate,
    request: Request,
    db: Session = Depends(get_db),
):
    return academic_service.update_subject(
        db=db,
        subject_id=subject_id,
        user_id=_get_current_user_id(request),
        semester_id=payload.semester_id,
        code=payload.code,
        name=payload.name,
        credits=payload.credits,
        target_attendance_pct=payload.target_attendance_pct,
    )


@router.delete(
    "/subjects/{subject_id}", status_code=status.HTTP_204_NO_CONTENT
)
def delete_subject(
    subject_id: int, request: Request, db: Session = Depends(get_db)
):
    academic_service.delete_subject(
        db=db, subject_id=subject_id, user_id=_get_current_user_id(request)
    )


# --- Attendance Schemas & Routes ---


class AttendanceCreate(BaseModel):
    status: Literal["P", "A", "C"]
    notes: Optional[str] = None


class AttendanceResponse(BaseModel):
    id: int
    subject_id: int
    date: date
    status: str
    notes: Optional[str] = None

    model_config = {"from_attributes": True}


@router.get(
    "/subjects/{subject_id}/attendance",
    response_model=List[AttendanceResponse],
)
def get_subject_attendance(
    subject_id: int, request: Request, db: Session = Depends(get_db)
):
    return academic_service.list_attendance_logs(
        db=db, subject_id=subject_id, user_id=_get_current_user_id(request)
    )


@router.post(
    "/subjects/{subject_id}/attendance",
    response_model=AttendanceResponse,
    status_code=status.HTTP_201_CREATED,
)
def log_subject_attendance(
    subject_id: int,
    payload: AttendanceCreate,
    request: Request,
    db: Session = Depends(get_db),
):
    return academic_service.log_attendance(
        db=db,
        subject_id=subject_id,
        user_id=_get_current_user_id(request),
        status_code=payload.status,
        notes=payload.notes,
    )


# --- Assignment Schemas & Routes ---

AssignmentTypeLiteral = Literal["homework", "quiz", "project", "exam", "lab", "other"]
AssignmentStatusLiteral = Literal["Pending", "Submitted"]


class AssignmentCreate(BaseModel):
    subject_id: int = Field(..., description="Existing subject ID to link to")
    title: str
    assignment_type: AssignmentTypeLiteral = "homework"
    priority: int = Field(default=3, ge=1, le=5)
    description: Optional[str] = None
    due_date: datetime
    status: AssignmentStatusLiteral = "Pending"
    weight_pct: Optional[float] = None
    score: Optional[float] = None


class AssignmentUpdate(BaseModel):
    subject_id: Optional[int] = None
    title: Optional[str] = None
    assignment_type: Optional[AssignmentTypeLiteral] = None
    priority: Optional[int] = Field(default=None, ge=1, le=5)
    description: Optional[str] = None
    due_date: Optional[datetime] = None
    status: Optional[AssignmentStatusLiteral] = None
    weight_pct: Optional[float] = None
    score: Optional[float] = None


class AssignmentResponse(BaseModel):
    id: int
    subject_id: int
    title: str
    assignment_type: str
    priority: int
    description: Optional[str] = None
    due_date: datetime
    status: str
    weight_pct: Optional[float] = None
    score: Optional[float] = None

    model_config = {"from_attributes": True}


@router.post(
    "/assignments",
    response_model=AssignmentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_assignment(
    payload: AssignmentCreate,
    request: Request,
    db: Session = Depends(get_db),
):
    return academic_service.create_assignment(
        db=db,
        user_id=_get_current_user_id(request),
        subject_id=payload.subject_id,
        title=payload.title,
        due_date=payload.due_date,
        assignment_type=payload.assignment_type,
        priority=payload.priority,
        status_val=payload.status,
        description=payload.description,
        weight_pct=payload.weight_pct,
        score=payload.score,
    )


@router.get("/assignments", response_model=List[AssignmentResponse])
def list_assignments(
    request: Request,
    status_filter: Optional[AssignmentStatusLiteral] = Query(
        default=None, alias="status"
    ),
    subject_id: Optional[int] = Query(default=None),
    db: Session = Depends(get_db),
):
    return academic_service.list_assignments(
        db=db,
        user_id=_get_current_user_id(request),
        status_filter=status_filter,
        subject_id=subject_id,
    )


@router.get("/assignments/{assignment_id}", response_model=AssignmentResponse)
def get_assignment(
    assignment_id: int, request: Request, db: Session = Depends(get_db)
):
    return academic_service.get_assignment(
        db=db, assignment_id=assignment_id, user_id=_get_current_user_id(request)
    )


@router.put("/assignments/{assignment_id}", response_model=AssignmentResponse)
def update_assignment(
    assignment_id: int,
    payload: AssignmentUpdate,
    request: Request,
    db: Session = Depends(get_db),
):
    return academic_service.update_assignment(
        db=db,
        assignment_id=assignment_id,
        user_id=_get_current_user_id(request),
        subject_id=payload.subject_id,
        title=payload.title,
        assignment_type=payload.assignment_type,
        priority=payload.priority,
        description=payload.description,
        due_date=payload.due_date,
        status_val=payload.status,
        weight_pct=payload.weight_pct,
        score=payload.score,
    )


@router.delete(
    "/assignments/{assignment_id}", status_code=status.HTTP_204_NO_CONTENT
)
def delete_assignment(
    assignment_id: int, request: Request, db: Session = Depends(get_db)
):
    academic_service.delete_assignment(
        db=db, assignment_id=assignment_id, user_id=_get_current_user_id(request)
    )


# --- Attendance Risk Route ---


class AttendanceRiskResponse(BaseModel):
    subject_id: int
    subject_code: str
    subject_name: str
    attendance_pct: float
    threshold_pct: float
    present_count: int
    total_conducted: int
    risk_level: str


@router.get(
    "/semesters/{semester_id}/attendance-risks",
    response_model=List[AttendanceRiskResponse],
)
def get_semester_attendance_risks(
    semester_id: int, request: Request, db: Session = Depends(get_db)
):
    return academic_service.detect_attendance_risks(
        db=db, semester_id=semester_id, user_id=_get_current_user_id(request)
    )
