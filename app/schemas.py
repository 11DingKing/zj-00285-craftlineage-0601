from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class CraftBase(BaseModel):
    name: str
    code: str
    origin_intro: str


class CraftCreate(CraftBase):
    pass


class Craft(CraftBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class StageRequirementBase(BaseModel):
    subject_name: str
    description: Optional[str] = None


class StageRequirementCreate(StageRequirementBase):
    pass


class StageRequirement(StageRequirementBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class StageBase(BaseModel):
    name: str
    order_index: int
    description: Optional[str] = None
    required_works: int = 1


class StageCreate(StageBase):
    requirements: List[StageRequirementCreate] = []


class Stage(StageBase):
    id: int
    craft_id: int
    requirements: List[StageRequirement] = []
    created_at: datetime

    class Config:
        from_attributes = True


class CraftDetail(Craft):
    stages: List[Stage] = []


class ArtisanBase(BaseModel):
    name: str
    title: Optional[str] = None
    biography: Optional[str] = None
    is_representative: bool = False
    generation: int = 1


class ArtisanCreate(ArtisanBase):
    craft_id: int


class Artisan(ArtisanBase):
    id: int
    craft_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class ArtisanDetail(Artisan):
    craft: Optional[Craft] = None


class ApprenticeshipBase(BaseModel):
    master_id: int
    apprentice_id: int
    craft_id: int


class ApprenticeshipCreate(ApprenticeshipBase):
    pass


class Apprenticeship(ApprenticeshipBase):
    id: int
    start_date: datetime
    end_date: Optional[datetime] = None
    status: str

    class Config:
        from_attributes = True


class ApprenticeshipDetail(Apprenticeship):
    master: Optional[Artisan] = None
    apprentice: Optional[Artisan] = None


class ApprenticeProgressBase(BaseModel):
    apprenticeship_id: int
    stage_id: int


class ApprenticeProgressCreate(ApprenticeProgressBase):
    pass


class ApprenticeProgress(ApprenticeProgressBase):
    id: int
    status: str
    started_at: datetime
    completed_at: Optional[datetime] = None
    exam_score: Optional[int] = None
    required_works_met: bool = False

    class Config:
        from_attributes = True


class ApprenticeProgressDetail(ApprenticeProgress):
    stage: Optional[Stage] = None


class WorkAssessmentBase(BaseModel):
    work_id: int
    assessor_id: int
    grade: str
    score: Optional[int] = None
    comment: Optional[str] = None


class WorkAssessmentCreate(WorkAssessmentBase):
    pass


class WorkAssessment(WorkAssessmentBase):
    id: int
    assessed_at: datetime

    class Config:
        from_attributes = True


class WorkBase(BaseModel):
    artisan_id: int
    craft_id: int
    stage_id: Optional[int] = None
    title: str
    description: Optional[str] = None


class WorkCreate(WorkBase):
    pass


class Work(WorkBase):
    id: int
    created_at: datetime
    assessments: List[WorkAssessment] = []

    class Config:
        from_attributes = True


class WorkDetail(Work):
    artisan: Optional[Artisan] = None
    craft: Optional[Craft] = None
    stage: Optional[Stage] = None


class LineageNode(BaseModel):
    artisan_id: int
    name: str
    title: Optional[str] = None
    generation: int
    is_representative: bool
    status: Optional[str] = None
    apprentices: List["LineageNode"] = []


LineageNode.model_rebuild()


class CraftStats(BaseModel):
    craft_id: int
    craft_name: str
    active_apprentices: int
    graduated_count: int
    max_generation: int
    total_artisans: int


class GradeScoreRule(BaseModel):
    grade: str
    score_min: int
    score_max: int
    description: str


class CourseProgressItem(BaseModel):
    stage_course_id: int
    course_name: str
    course_code: str
    is_required: bool
    hours_required: int
    hours_completed: int
    practical_requirements: Optional[str] = None
    min_practical_works: int
    completed_works: int
    status: str
    can_advance: bool


class StageCourseProgress(BaseModel):
    stage_id: int
    stage_name: str
    total_courses: int
    required_courses: int
    completed_courses: int
    total_hours_required: int
    total_hours_completed: int
    all_required_completed: bool
    progress_items: List[CourseProgressItem] = []


class StageAssessmentDetail(BaseModel):
    stage_id: int
    stage_name: str
    required_works: int
    submitted_works: int
    assessed_works: int
    works_avg_score: Optional[float] = None
    exam_score: Optional[int] = None
    required_works_met: bool
    can_advance: bool
    works: List[WorkDetail] = []
    course_progress: Optional[StageCourseProgress] = None


class HeritageHealthDimension(BaseModel):
    dimension: str
    dimension_name: str
    score: float
    weight: float
    weighted_score: float
    detail: str


class HeritageHealth(BaseModel):
    craft_id: int
    craft_name: str
    total_score: float
    health_level: str
    is_endangered: bool
    dimensions: List[HeritageHealthDimension]
    warning_reasons: List[str]
    suggestions: List[str]
    active_apprentices: int
    recent_graduated_5y: int
    recent_graduated_3y: int
    lineage_has_next_gen: bool
    youngest_generation: int
    youngest_gen_active_masters: int
    assessed_at: datetime


class EndangeredAlert(BaseModel):
    rank: int
    craft_id: int
    craft_name: str
    health_score: float
    health_level: str
    active_apprentices: int
    recent_graduated: int
    total_artisans: int
    max_generation: int
    warning_reasons: List[str]
    suggestions: List[str]


class EndangeredAlertList(BaseModel):
    generated_at: datetime
    threshold: float
    endangered_count: int
    watchlist_count: int
    healthy_count: int
    alerts: List[EndangeredAlert]


class ExamAssessRequest(BaseModel):
    apprenticeship_id: int
    assessor_id: int
    force_pass: Optional[bool] = False
    comment: Optional[str] = None


class CourseBase(BaseModel):
    name: str
    code: str
    description: Optional[str] = None
    course_type: str = "practical"
    default_hours: int = 0


class CourseCreate(CourseBase):
    craft_id: int


class Course(CourseBase):
    id: int
    craft_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class CourseDetail(Course):
    craft: Optional[Craft] = None


class StageCourseBase(BaseModel):
    course_id: int
    order_index: int = 0
    hours_required: int = 0
    practical_requirements: Optional[str] = None
    is_required: bool = True
    min_practical_works: int = 0


class StageCourseCreate(StageCourseBase):
    pass


class StageCourse(StageCourseBase):
    id: int
    stage_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class StageCourseDetail(StageCourse):
    course: Optional[Course] = None


class StageWithCourses(Stage):
    stage_courses: List[StageCourseDetail] = []


class TeachingRecordBase(BaseModel):
    apprenticeship_id: int
    stage_course_id: int
    teacher_id: int
    content_summary: Optional[str] = None
    hours_taught: int = 0
    apprentice_status: str = "taught"
    performance_note: Optional[str] = None


class TeachingRecordCreate(TeachingRecordBase):
    pass


class TeachingRecord(TeachingRecordBase):
    id: int
    taught_date: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class TeachingRecordDetail(TeachingRecord):
    teacher: Optional[Artisan] = None
    stage_course: Optional[StageCourseDetail] = None


class GraduationCertificateBase(BaseModel):
    pass


class GraduationCertificateCreate(GraduationCertificateBase):
    apprenticeship_id: int


class GraduationCertificate(GraduationCertificateBase):
    id: int
    certificate_no: str
    apprenticeship_id: int
    artisan_id: int
    craft_id: int
    master_id: int
    generation: int
    issued_at: datetime
    lineage_path: Optional[str] = None
    overall_score: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True


class CertificateLineageNode(BaseModel):
    artisan_id: int
    name: str
    title: Optional[str] = None
    generation: int
    is_representative: bool


class CertificateWorkItem(BaseModel):
    work_id: int
    title: str
    stage_name: Optional[str] = None
    created_at: datetime
    assessments: List[WorkAssessment] = []


class CertificateDetail(BaseModel):
    certificate_no: str
    artisan_name: str
    artisan_title: Optional[str] = None
    craft_name: str
    master_name: str
    generation: int
    issued_at: datetime
    overall_score: Optional[int] = None
    lineage_path: str
    lineage_chain: List[CertificateLineageNode] = []
    stage_records: List[dict] = []
    assessed_works: List[CertificateWorkItem] = []
