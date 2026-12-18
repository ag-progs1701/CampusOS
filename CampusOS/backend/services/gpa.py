from typing import Dict, List, Optional, Tuple

from sqlalchemy.orm import Session

from models import Assignment, GradeMapping, Semester, Subject


def calculate_sgpa(subject_grades: List[Tuple[float, float]]) -> float:
    """
    Calculate SGPA using weighted average.
    Each item in `subject_grades` is a (credits, grade_points) tuple.
    """
    total_credits = sum(credits for credits, _ in subject_grades)
    if total_credits <= 0:
        return 0.0
    weighted_sum = sum(credits * gp for credits, gp in subject_grades)
    return round(weighted_sum / total_credits, 2)


def calculate_cgpa(semester_grades: List[List[Tuple[float, float]]]) -> float:
    """
    Calculate cumulative CGPA across multiple semesters using credit-weighted average.
    """
    all_subjects = [item for sem in semester_grades for item in sem]
    return calculate_sgpa(all_subjects)


def _compute_subject_percentage(assignments: List[Assignment]) -> Optional[float]:
    scored = [a for a in assignments if a.score is not None]
    if not scored:
        return None

    weighted = [a for a in scored if a.weight_pct is not None and a.weight_pct > 0]
    if weighted:
        total_weight = sum(a.weight_pct for a in weighted)
        return sum(a.score * a.weight_pct for a in weighted) / total_weight

    return sum(a.score for a in scored) / len(scored)


def _map_percentage_to_grade_points(
    db: Session, semester_id: int, percentage: float
) -> float:
    # Check semester-specific grade mappings first, then global (semester_id is None)
    mappings = (
        db.query(GradeMapping)
        .filter(GradeMapping.semester_id == semester_id)
        .all()
    )
    if not mappings:
        mappings = (
            db.query(GradeMapping)
            .filter(GradeMapping.semester_id.is_(None))
            .all()
        )

    for m in mappings:
        if m.min_percentage <= percentage <= m.max_percentage:
            return m.grade_points

    # Fallback 10-point scale if no GradeMapping rows are configured
    return round(min(max(percentage / 10.0, 0.0), 10.0), 2)


def get_gpa_summary(db: Session, user_id: int) -> Dict:
    """Compute per-semester SGPA and overall CGPA for the authenticated user."""
    semesters = (
        db.query(Semester)
        .filter(Semester.user_id == user_id)
        .order_by(Semester.start_date.asc())
        .all()
    )

    semester_summaries = []
    all_semester_tuples: List[List[Tuple[float, float]]] = []

    for sem in semesters:
        subjects = (
            db.query(Subject).filter(Subject.semester_id == sem.id).all()
        )
        sem_tuples: List[Tuple[float, float]] = []

        for subj in subjects:
            pct = _compute_subject_percentage(subj.assignments)
            if pct is None:
                continue
            gp = _map_percentage_to_grade_points(db, sem.id, pct)
            sem_tuples.append((subj.credits, gp))

        sgpa = calculate_sgpa(sem_tuples)
        total_credits = sum(c for c, _ in sem_tuples)
        all_semester_tuples.append(sem_tuples)

        semester_summaries.append(
            {
                "semester_id": sem.id,
                "semester_name": sem.name,
                "credits_counted": total_credits,
                "sgpa": sgpa,
            }
        )

    cgpa = calculate_cgpa(all_semester_tuples)
    total_credits_all = sum(s["credits_counted"] for s in semester_summaries)

    return {
        "cgpa": cgpa,
        "total_credits": total_credits_all,
        "semesters": semester_summaries,
    }


def simulate_target_cgpa(
    db: Session,
    user_id: int,
    target_cgpa: float,
    remaining_credits: float,
    max_grade_point: float = 10.0,
) -> Dict:
    """
    Calculate the minimum required average grade point across `remaining_credits`
    to achieve `target_cgpa`, based on current performance.
    """
    summary = get_gpa_summary(db=db, user_id=user_id)
    current_cgpa = summary["cgpa"]
    current_credits = summary["total_credits"]

    current_quality_points = current_cgpa * current_credits
    total_projected_credits = current_credits + remaining_credits
    required_total_quality_points = target_cgpa * total_projected_credits
    required_future_quality_points = (
        required_total_quality_points - current_quality_points
    )
    required_avg_grade_point = round(
        required_future_quality_points / remaining_credits, 2
    )

    return {
        "current_cgpa": current_cgpa,
        "current_credits": current_credits,
        "target_cgpa": target_cgpa,
        "remaining_credits": remaining_credits,
        "required_avg_grade_point": max(0.0, required_avg_grade_point),
        "is_achievable": required_avg_grade_point <= max_grade_point,
        "max_grade_point": max_grade_point,
    }
