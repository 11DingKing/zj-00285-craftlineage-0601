from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from .database import Base


class Craft(Base):
    __tablename__ = "crafts"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    code = Column(String(50), unique=True, nullable=False)
    origin_intro = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    artisans = relationship("Artisan", back_populates="craft")
    stages = relationship("Stage", back_populates="craft", order_by="Stage.order_index")


class Artisan(Base):
    __tablename__ = "artisans"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    title = Column(String(100))
    craft_id = Column(Integer, ForeignKey("crafts.id"), nullable=False)
    biography = Column(Text)
    is_representative = Column(Boolean, default=False)
    generation = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)

    craft = relationship("Craft", back_populates="artisans")
    as_master = relationship(
        "Apprenticeship",
        foreign_keys="Apprenticeship.master_id",
        back_populates="master",
    )
    as_apprentice = relationship(
        "Apprenticeship",
        foreign_keys="Apprenticeship.apprentice_id",
        back_populates="apprentice",
    )
    works = relationship("Work", back_populates="artisan")


class Apprenticeship(Base):
    __tablename__ = "apprenticeships"

    id = Column(Integer, primary_key=True, index=True)
    master_id = Column(Integer, ForeignKey("artisans.id"), nullable=False)
    apprentice_id = Column(Integer, ForeignKey("artisans.id"), nullable=False)
    craft_id = Column(Integer, ForeignKey("crafts.id"), nullable=False)
    start_date = Column(DateTime, default=datetime.utcnow)
    end_date = Column(DateTime)
    status = Column(String(20), default="active")

    master = relationship(
        "Artisan", foreign_keys=[master_id], back_populates="as_master"
    )
    apprentice = relationship(
        "Artisan", foreign_keys=[apprentice_id], back_populates="as_apprentice"
    )
    progress_records = relationship(
        "ApprenticeProgress", back_populates="apprenticeship"
    )


class Stage(Base):
    __tablename__ = "stages"

    id = Column(Integer, primary_key=True, index=True)
    craft_id = Column(Integer, ForeignKey("crafts.id"), nullable=False)
    name = Column(String(50), nullable=False)
    order_index = Column(Integer, nullable=False)
    description = Column(Text)
    required_works = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)

    craft = relationship("Craft", back_populates="stages")
    requirements = relationship(
        "StageRequirement", back_populates="stage", cascade="all, delete-orphan"
    )
    stage_courses = relationship(
        "StageCourse", back_populates="stage", cascade="all, delete-orphan",
        order_by="StageCourse.order_index"
    )


class StageRequirement(Base):
    __tablename__ = "stage_requirements"

    id = Column(Integer, primary_key=True, index=True)
    stage_id = Column(Integer, ForeignKey("stages.id"), nullable=False)
    subject_name = Column(String(200), nullable=False)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    stage = relationship("Stage", back_populates="requirements")


class ApprenticeProgress(Base):
    __tablename__ = "apprentice_progress"

    id = Column(Integer, primary_key=True, index=True)
    apprenticeship_id = Column(
        Integer, ForeignKey("apprenticeships.id"), nullable=False
    )
    stage_id = Column(Integer, ForeignKey("stages.id"), nullable=False)
    status = Column(String(20), default="in_progress")
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
    exam_score = Column(Integer)
    required_works_met = Column(Boolean, default=False)

    apprenticeship = relationship("Apprenticeship", back_populates="progress_records")
    stage = relationship("Stage")


class Work(Base):
    __tablename__ = "works"

    id = Column(Integer, primary_key=True, index=True)
    artisan_id = Column(Integer, ForeignKey("artisans.id"), nullable=False)
    craft_id = Column(Integer, ForeignKey("crafts.id"), nullable=False)
    stage_id = Column(Integer, ForeignKey("stages.id"))
    title = Column(String(200), nullable=False)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    artisan = relationship("Artisan", back_populates="works")
    craft = relationship("Craft")
    stage = relationship("Stage")
    assessments = relationship(
        "WorkAssessment", back_populates="work", cascade="all, delete-orphan"
    )


class WorkAssessment(Base):
    __tablename__ = "work_assessments"

    id = Column(Integer, primary_key=True, index=True)
    work_id = Column(Integer, ForeignKey("works.id"), nullable=False)
    assessor_id = Column(Integer, ForeignKey("artisans.id"), nullable=False)
    grade = Column(String(20), nullable=False)
    score = Column(Integer)
    comment = Column(Text)
    assessed_at = Column(DateTime, default=datetime.utcnow)

    work = relationship("Work", back_populates="assessments")
    assessor = relationship("Artisan", foreign_keys=[assessor_id])


class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    craft_id = Column(Integer, ForeignKey("crafts.id"), nullable=False)
    name = Column(String(200), nullable=False)
    code = Column(String(50), nullable=False)
    description = Column(Text)
    course_type = Column(String(20), default="practical")
    default_hours = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    craft = relationship("Craft")
    stage_courses = relationship("StageCourse", back_populates="course")


class StageCourse(Base):
    __tablename__ = "stage_courses"

    id = Column(Integer, primary_key=True, index=True)
    stage_id = Column(Integer, ForeignKey("stages.id"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    order_index = Column(Integer, default=0)
    hours_required = Column(Integer, default=0)
    practical_requirements = Column(Text)
    is_required = Column(Boolean, default=True)
    min_practical_works = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    stage = relationship("Stage", back_populates="stage_courses")
    course = relationship("Course", back_populates="stage_courses")
    teaching_records = relationship(
        "TeachingRecord", back_populates="stage_course"
    )


class TeachingRecord(Base):
    __tablename__ = "teaching_records"

    id = Column(Integer, primary_key=True, index=True)
    apprenticeship_id = Column(
        Integer, ForeignKey("apprenticeships.id"), nullable=False
    )
    stage_course_id = Column(
        Integer, ForeignKey("stage_courses.id"), nullable=False
    )
    teacher_id = Column(Integer, ForeignKey("artisans.id"), nullable=False)
    taught_date = Column(DateTime, default=datetime.utcnow)
    content_summary = Column(Text)
    hours_taught = Column(Integer, default=0)
    apprentice_status = Column(String(20), default="taught")
    performance_note = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    apprenticeship = relationship("Apprenticeship")
    stage_course = relationship("StageCourse", back_populates="teaching_records")
    teacher = relationship("Artisan", foreign_keys=[teacher_id])


class GraduationCertificate(Base):
    __tablename__ = "graduation_certificates"

    id = Column(Integer, primary_key=True, index=True)
    certificate_no = Column(String(50), unique=True, nullable=False, index=True)
    apprenticeship_id = Column(
        Integer, ForeignKey("apprenticeships.id"), nullable=False
    )
    artisan_id = Column(Integer, ForeignKey("artisans.id"), nullable=False)
    craft_id = Column(Integer, ForeignKey("crafts.id"), nullable=False)
    master_id = Column(Integer, ForeignKey("artisans.id"), nullable=False)
    generation = Column(Integer, default=1)
    issued_at = Column(DateTime, default=datetime.utcnow)
    lineage_path = Column(Text)
    overall_score = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)

    apprenticeship = relationship("Apprenticeship")
    artisan = relationship("Artisan", foreign_keys=[artisan_id])
    master = relationship("Artisan", foreign_keys=[master_id])
    craft = relationship("Craft")
