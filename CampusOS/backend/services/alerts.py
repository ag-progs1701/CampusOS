from datetime import datetime, timedelta, timezone
from typing import Dict, List

from sqlalchemy.orm import Session

from models import Assignment, Semester, Subject
from services.academic import detect_attendance_risks


def get_dashboard_alerts(db: Session, user_id: int) -> List[Dict]:
    """
    Combine actionable alerts from:
    1) Pending assignments due in < 24h or overdue.
    2) Attendance risk engine across the user's semesters.
    Returns a single list sorted by priority (highest first).
    """
    alerts: List[Dict] = []
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    upcoming_cutoff = now + timedelta(hours=24)

    # 1) Assignment alerts (Pending & due < 24h or overdue)
    urgent_assignments = (
        db.query(Assignment)
        .join(Subject, Assignment.subject_id == Subject.id)
        .join(Semester, Subject.semester_id == Semester.id)
        .filter(
            Semester.user_id == user_id,
            Assignment.status == "Pending",
            Assignment.due_date <= upcoming_cutoff,
        )
        .all()
    )

    for assignment in urgent_assignments:
        is_overdue = assignment.due_date < now
        alerts.append(
            {
                "id": f"assignment-{assignment.id}",
                "source": "assignment",
                "severity": "critical" if is_overdue else "high",
                "priority_score": 100 if is_overdue else 80,
                "title": (
                    f"Overdue: {assignment.title}"
                    if is_overdue
                    else f"Due soon: {assignment.title}"
                ),
                "message": (
                    f"Assignment '{assignment.title}' was due at {assignment.due_date.isoformat()}."
                    if is_overdue
                    else f"Assignment '{assignment.title}' is due within 24 hours ({assignment.due_date.isoformat()})."
                ),
                "metadata": {
                    "assignment_id": assignment.id,
                    "subject_id": assignment.subject_id,
                    "due_date": assignment.due_date.isoformat(),
                    "priority": assignment.priority,
                },
            }
        )

    # 2) Attendance risk alerts across user's semesters
    semesters = db.query(Semester).filter(Semester.user_id == user_id).all()
    for sem in semesters:
        risks = detect_attendance_risks(db=db, semester_id=sem.id, user_id=user_id)
        for risk in risks:
            is_critical = risk["risk_level"] == "critical"
            alerts.append(
                {
                    "id": f"attendance-{risk['subject_id']}",
                    "source": "attendance",
                    "severity": "critical" if is_critical else "medium",
                    "priority_score": 90 if is_critical else 60,
                    "title": f"Low Attendance: {risk['subject_code']} ({risk['attendance_pct']}%)",
                    "message": (
                        f"{risk['subject_name']} attendance is {risk['attendance_pct']}% "
                        f"(below {risk['threshold_pct']}% threshold)."
                    ),
                    "metadata": risk,
                }
            )

    alerts.sort(key=lambda a: a["priority_score"], reverse=True)
    return alerts
