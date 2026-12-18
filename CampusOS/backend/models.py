from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )

    semesters = relationship(
        "Semester", back_populates="user", cascade="all, delete-orphan"
    )


class Semester(Base):
    __tablename__ = "semesters"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name = Column(String(100), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    is_current = Column(Boolean, default=False, nullable=False)

    user = relationship("User", back_populates="semesters")
    subjects = relationship(
        "Subject", back_populates="semester", cascade="all, delete-orphan"
    )
    grade_mappings = relationship(
        "GradeMapping", back_populates="semester", cascade="all, delete-orphan"
    )


class Subject(Base):
    __tablename__ = "subjects"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    semester_id = Column(
        Integer,
        ForeignKey("semesters.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    code = Column(String(50), nullable=False)
    name = Column(String(255), nullable=False)
    credits = Column(Float, nullable=False, default=3.0)
    target_attendance_pct = Column(Float, nullable=False, default=75.0)

    semester = relationship("Semester", back_populates="subjects")
    attendance_logs = relationship(
        "AttendanceLog", back_populates="subject", cascade="all, delete-orphan"
    )
    assignments = relationship(
        "Assignment", back_populates="subject", cascade="all, delete-orphan"
    )


class AttendanceLog(Base):
    __tablename__ = "attendance_logs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    subject_id = Column(
        Integer,
        ForeignKey("subjects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    date = Column(Date, nullable=False, index=True)
    status = Column(
        Enum("present", "absent", "cancelled", name="attendance_status"),
        nullable=False,
    )
    notes = Column(String(500), nullable=True)

    subject = relationship("Subject", back_populates="attendance_logs")


class Assignment(Base):
    __tablename__ = "assignments"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    subject_id = Column(
        Integer,
        ForeignKey("subjects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title = Column(String(255), nullable=False)
    assignment_type = Column(
        "type",
        Enum("homework", "quiz", "project", "exam", "lab", "other", name="assignment_type"),
        nullable=False,
        default="homework",
    )
    priority = Column(Integer, nullable=False, default=3)
    description = Column(Text, nullable=True)
    due_date = Column(DateTime, nullable=False, index=True)
    status = Column(
        Enum("Pending", "Submitted", name="assignment_status"),
        nullable=False,
        default="Pending",
    )
    weight_pct = Column(Float, nullable=True)
    score = Column(Float, nullable=True)

    subject = relationship("Subject", back_populates="assignments")


class GradeMapping(Base):
    __tablename__ = "grade_mappings"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    semester_id = Column(
        Integer,
        ForeignKey("semesters.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    grade_letter = Column(String(10), nullable=False)
    min_percentage = Column(Float, nullable=False)
    max_percentage = Column(Float, nullable=False)
    grade_points = Column(Float, nullable=False)

    semester = relationship("Semester", back_populates="grade_mappings")
