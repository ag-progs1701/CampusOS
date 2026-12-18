from datetime import date, datetime
from typing import Dict, List, Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from models import Assignment, AttendanceLog, Semester, Subject


# --- Semester Services ---


def create_semester(
    db: Session,
    user_id: int,
    name: str,
    start_date: date,
    end_date: date,
    is_current: bool = False,
) -> Semester:
    semester = Semester(
        user_id=user_id,
        name=name,
        start_date=start_date,
        end_date=end_date,
        is_current=is_current,
    )
    db.add(semester)
    db.commit()
    db.refresh(semester)
    return semester


def list_semesters(db: Session, user_id: int) -> List[Semester]:
    return db.query(Semester).filter(Semester.user_id == user_id).all()


def get_semester(db: Session, semester_id: int, user_id: int) -> Semester:
    semester = (
        db.query(Semester)
        .filter(Semester.id == semester_id, Semester.user_id == user_id)
        .first()
    )
    if not semester:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Semester with id {semester_id} not found.",
        )
    return semester


def update_semester(
    db: Session,
    semester_id: int,
    user_id: int,
    name: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    is_current: Optional[bool] = None,
) -> Semester:
    semester = get_semester(db, semester_id, user_id)
    if name is not None:
        semester.name = name
    if start_date is not None:
        semester.start_date = start_date
    if end_date is not None:
        semester.end_date = end_date
    if is_current is not None:
        semester.is_current = is_current
    db.commit()
    db.refresh(semester)
    return semester


def delete_semester(db: Session, semester_id: int, user_id: int) -> None:
    semester = get_semester(db, semester_id, user_id)
    db.delete(semester)
    db.commit()


# --- Subject Services ---


def create_subject(
    db: Session,
    user_id: int,
    semester_id: int,
    code: str,
    name: str,
    credits: float = 3.0,
    target_attendance_pct: float = 75.0,
) -> Subject:
    # Mandatory check: semester must exist and belong to the user
    get_semester(db, semester_id, user_id)

    subject = Subject(
        semester_id=semester_id,
        code=code,
        name=name,
        credits=credits,
        target_attendance_pct=target_attendance_pct,
    )
    db.add(subject)
    db.commit()
    db.refresh(subject)
    return subject


def list_subjects(
    db: Session, user_id: int, semester_id: Optional[int] = None
) -> List[Subject]:
    query = (
        db.query(Subject)
        .join(Semester, Subject.semester_id == Semester.id)
        .filter(Semester.user_id == user_id)
    )
    if semester_id is not None:
        query = query.filter(Subject.semester_id == semester_id)
    return query.all()


def get_subject(db: Session, subject_id: int, user_id: int) -> Subject:
    subject = (
        db.query(Subject)
        .join(Semester, Subject.semester_id == Semester.id)
        .filter(Subject.id == subject_id, Semester.user_id == user_id)
        .first()
    )
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Subject with id {subject_id} not found.",
        )
    return subject


def update_subject(
    db: Session,
    subject_id: int,
    user_id: int,
    semester_id: Optional[int] = None,
    code: Optional[str] = None,
    name: Optional[str] = None,
    credits: Optional[float] = None,
    target_attendance_pct: Optional[float] = None,
) -> Subject:
    subject = get_subject(db, subject_id, user_id)
    if semester_id is not None:
        get_semester(db, semester_id, user_id)
        subject.semester_id = semester_id
    if code is not None:
        subject.code = code
    if name is not None:
        subject.name = name
    if credits is not None:
        subject.credits = credits
    if target_attendance_pct is not None:
        subject.target_attendance_pct = target_attendance_pct
    db.commit()
    db.refresh(subject)
    return subject


def delete_subject(db: Session, subject_id: int, user_id: int) -> None:
    subject = get_subject(db, subject_id, user_id)
    db.delete(subject)
    db.commit()


# --- Attendance Services ---

ATTENDANCE_STATUS_MAP: Dict[str, str] = {
    "P": "present",
    "A": "absent",
    "C": "cancelled",
}


def list_attendance_logs(
    db: Session, subject_id: int, user_id: int
) -> List[AttendanceLog]:
    get_subject(db, subject_id, user_id)
    return (
        db.query(AttendanceLog)
        .filter(AttendanceLog.subject_id == subject_id)
        .order_by(AttendanceLog.date.desc())
        .all()
    )


def log_attendance(
    db: Session,
    subject_id: int,
    user_id: int,
    status_code: str,
    notes: Optional[str] = None,
) -> AttendanceLog:
    get_subject(db, subject_id, user_id)

    mapped_status = ATTENDANCE_STATUS_MAP.get(status_code.upper())
    if not mapped_status:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid status. Must be one of 'P', 'A', or 'C'.",
        )

    today = date.today()
    existing_log = (
        db.query(AttendanceLog)
        .filter(
            AttendanceLog.subject_id == subject_id,
            AttendanceLog.date == today,
        )
        .first()
    )
    if existing_log:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Attendance already logged for subject {subject_id} on {today}.",
        )

    log = AttendanceLog(
        subject_id=subject_id,
        date=today,
        status=mapped_status,
        notes=notes,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


# --- Assignment Services ---


def create_assignment(
    db: Session,
    user_id: int,
    subject_id: int,
    title: str,
    due_date: datetime,
    assignment_type: str = "homework",
    priority: int = 3,
    status_val: str = "Pending",
    description: Optional[str] = None,
    weight_pct: Optional[float] = None,
    score: Optional[float] = None,
) -> Assignment:
    get_subject(db, subject_id, user_id)

    assignment = Assignment(
        subject_id=subject_id,
        title=title,
        assignment_type=assignment_type,
        priority=priority,
        description=description,
        due_date=due_date,
        status=status_val,
        weight_pct=weight_pct,
        score=score,
    )
    db.add(assignment)
    db.commit()
    db.refresh(assignment)
    return assignment


def list_assignments(
    db: Session,
    user_id: int,
    status_filter: Optional[str] = None,
    subject_id: Optional[int] = None,
) -> List[Assignment]:
    query = (
        db.query(Assignment)
        .join(Subject, Assignment.subject_id == Subject.id)
        .join(Semester, Subject.semester_id == Semester.id)
        .filter(Semester.user_id == user_id)
    )
    if status_filter is not None:
        query = query.filter(Assignment.status == status_filter)
    if subject_id is not None:
        query = query.filter(Assignment.subject_id == subject_id)
    return query.order_by(Assignment.due_date.asc()).all()


def get_assignment(db: Session, assignment_id: int, user_id: int) -> Assignment:
    assignment = (
        db.query(Assignment)
        .join(Subject, Assignment.subject_id == Subject.id)
        .join(Semester, Subject.semester_id == Semester.id)
        .filter(Assignment.id == assignment_id, Semester.user_id == user_id)
        .first()
    )
    if not assignment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Assignment with id {assignment_id} not found.",
        )
    return assignment


def update_assignment(
    db: Session,
    assignment_id: int,
    user_id: int,
    subject_id: Optional[int] = None,
    title: Optional[str] = None,
    assignment_type: Optional[str] = None,
    priority: Optional[int] = None,
    description: Optional[str] = None,
    due_date: Optional[datetime] = None,
    status_val: Optional[str] = None,
    weight_pct: Optional[float] = None,
    score: Optional[float] = None,
) -> Assignment:
    assignment = get_assignment(db, assignment_id, user_id)
    if subject_id is not None:
        get_subject(db, subject_id, user_id)
        assignment.subject_id = subject_id
    if title is not None:
        assignment.title = title
    if assignment_type is not None:
        assignment.assignment_type = assignment_type
    if priority is not None:
        assignment.priority = priority
    if description is not None:
        assignment.description = description
    if due_date is not None:
        assignment.due_date = due_date
    if status_val is not None:
        assignment.status = status_val
    if weight_pct is not None:
        assignment.weight_pct = weight_pct
    if score is not None:
        assignment.score = score
    db.commit()
    db.refresh(assignment)
    return assignment


def delete_assignment(db: Session, assignment_id: int, user_id: int) -> None:
    assignment = get_assignment(db, assignment_id, user_id)
    db.delete(assignment)
    db.commit()


# --- Attendance Risk Detection ---


def detect_attendance_risks(
    db: Session,
    semester_id: int,
    user_id: int,
    threshold_pct: float = 75.0,
) -> List[Dict]:
    """
    Iterate through all subjects in a semester, calculate Attendance %,
    and return Risk objects for any subject falling below `threshold_pct` (default 75%).
    """
    get_semester(db, semester_id, user_id)
    subjects = db.query(Subject).filter(Subject.semester_id == semester_id).all()

    risks: List[Dict] = []
    critical_threshold = (0.75 - 0.05) * 100  # 70.0%

    for subj in subjects:
        conducted_logs = [
            log
            for log in subj.attendance_logs
            if log.status in ("present", "absent")
        ]
        total_conducted = len(conducted_logs)
        if total_conducted == 0:
            continue

        present_count = sum(1 for log in conducted_logs if log.status == "present")
        attendance_pct = round((present_count / total_conducted) * 100.0, 2)

        if attendance_pct < threshold_pct:
            risk_level = (
                "critical" if attendance_pct < critical_threshold else "warning"
            )
            risks.append(
                {
                    "subject_id": subj.id,
                    "subject_code": subj.code,
                    "subject_name": subj.name,
                    "attendance_pct": attendance_pct,
                    "threshold_pct": threshold_pct,
                    "present_count": present_count,
                    "total_conducted": total_conducted,
                    "risk_level": risk_level,
                }
            )

    return risks
