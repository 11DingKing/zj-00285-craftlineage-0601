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
