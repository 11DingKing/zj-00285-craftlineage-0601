from datetime import datetime
from typing import List, Optional
from sqlalchemy.orm import Session
from . import models, schemas


def get_craft(db: Session, craft_id: int) -> Optional[models.Craft]:
    return db.query(models.Craft).filter(models.Craft.id == craft_id).first()


def get_craft_by_name(db: Session, name: str) -> Optional[models.Craft]:
    return db.query(models.Craft).filter(models.Craft.name == name).first()


def get_crafts(db: Session, skip: int = 0, limit: int = 100) -> List[models.Craft]:
    return db.query(models.Craft).offset(skip).limit(limit).all()


def create_craft(db: Session, craft: schemas.CraftCreate) -> models.Craft:
    db_craft = models.Craft(**craft.model_dump())
    db.add(db_craft)
    db.commit()
    db.refresh(db_craft)
    return db_craft


def create_stage(db: Session, stage: schemas.StageCreate, craft_id: int) -> models.Stage:
    db_stage = models.Stage(
        craft_id=craft_id,
        name=stage.name,
        order_index=stage.order_index,
        description=stage.description,
        required_works=stage.required_works,
    )
    db.add(db_stage)
    db.commit()
    db.refresh(db_stage)
    for req in stage.requirements:
        db_req = models.StageRequirement(
            stage_id=db_stage.id,
            subject_name=req.subject_name,
            description=req.description,
        )
        db.add(db_req)
    db.commit()
    db.refresh(db_stage)
    return db_stage


def get_stages_by_craft(db: Session, craft_id: int) -> List[models.Stage]:
    return (
        db.query(models.Stage)
        .filter(models.Stage.craft_id == craft_id)
        .order_by(models.Stage.order_index)
        .all()
    )


def get_artisan(db: Session, artisan_id: int) -> Optional[models.Artisan]:
    return db.query(models.Artisan).filter(models.Artisan.id == artisan_id).first()


def get_artisans(db: Session, skip: int = 0, limit: int = 100) -> List[models.Artisan]:
    return db.query(models.Artisan).offset(skip).limit(limit).all()


def get_artisans_by_craft(db: Session, craft_id: int) -> List[models.Artisan]:
    return db.query(models.Artisan).filter(models.Artisan.craft_id == craft_id).all()


def create_artisan(db: Session, artisan: schemas.ArtisanCreate) -> models.Artisan:
    db_artisan = models.Artisan(**artisan.model_dump())
    db.add(db_artisan)
    db.commit()
    db.refresh(db_artisan)
    return db_artisan


def get_apprenticeship(
    db: Session, apprenticeship_id: int
) -> Optional[models.Apprenticeship]:
    return (
        db.query(models.Apprenticeship)
        .filter(models.Apprenticeship.id == apprenticeship_id)
        .first()
    )


def get_apprenticeships_by_master(db: Session, master_id: int) -> List[models.Apprenticeship]:
    return (
        db.query(models.Apprenticeship)
        .filter(models.Apprenticeship.master_id == master_id)
        .all()
    )


def get_apprenticeships_by_apprentice(db: Session, apprentice_id: int) -> List[models.Apprenticeship]:
    return (
        db.query(models.Apprenticeship)
        .filter(models.Apprenticeship.apprentice_id == apprentice_id)
        .all()
    )


def create_apprenticeship(
    db: Session, apprenticeship: schemas.ApprenticeshipCreate
) -> models.Apprenticeship:
    db_ship = models.Apprenticeship(**apprenticeship.model_dump())
    db.add(db_ship)
    db.commit()
    db.refresh(db_ship)
    stages = get_stages_by_craft(db, apprenticeship.craft_id)
    if stages:
        first_stage = stages[0]
        db_progress = models.ApprenticeProgress(
            apprenticeship_id=db_ship.id,
            stage_id=first_stage.id,
            status="in_progress",
        )
        db.add(db_progress)
        db.commit()
    return db_ship


def get_current_progress(
    db: Session, apprenticeship_id: int
) -> Optional[models.ApprenticeProgress]:
    return (
        db.query(models.ApprenticeProgress)
        .filter(
            models.ApprenticeProgress.apprenticeship_id == apprenticeship_id,
            models.ApprenticeProgress.status == "in_progress",
        )
        .first()
    )


def get_all_progress(
    db: Session, apprenticeship_id: int
) -> List[models.ApprenticeProgress]:
    return (
        db.query(models.ApprenticeProgress)
        .filter(models.ApprenticeProgress.apprenticeship_id == apprenticeship_id)
        .order_by(models.ApprenticeProgress.id)
        .all()
    )


def assess_stage(db: Session, apprenticeship_id: int, passed: bool) -> Optional[models.ApprenticeProgress]:
    progress = get_current_progress(db, apprenticeship_id)
    if not progress:
        return None
    if passed:
        progress.status = "completed"
        progress.completed_at = datetime.utcnow()
        db.commit()
        db.refresh(progress)
        ship = get_apprenticeship(db, apprenticeship_id)
        stages = get_stages_by_craft(db, ship.craft_id)
        current_stage_order = None
        for s in stages:
            if s.id == progress.stage_id:
                current_stage_order = s.order_index
                break
        if current_stage_order is not None:
            next_stage = None
            for s in stages:
                if s.order_index == current_stage_order + 1:
                    next_stage = s
                    break
            if next_stage:
                new_progress = models.ApprenticeProgress(
                    apprenticeship_id=apprenticeship_id,
                    stage_id=next_stage.id,
                    status="in_progress",
                )
                db.add(new_progress)
                db.commit()
                db.refresh(new_progress)
            else:
                ship.status = "graduated"
                ship.end_date = datetime.utcnow()
                apprentice = get_artisan(db, ship.apprentice_id)
                if apprentice and apprentice.generation <= 0:
                    master = get_artisan(db, ship.master_id)
                    if master:
                        apprentice.generation = master.generation + 1
                db.commit()
        return progress
    return progress


def get_work(db: Session, work_id: int) -> Optional[models.Work]:
    return db.query(models.Work).filter(models.Work.id == work_id).first()


def get_works_by_artisan(db: Session, artisan_id: int) -> List[models.Work]:
    return db.query(models.Work).filter(models.Work.artisan_id == artisan_id).all()


def get_works_by_craft(db: Session, craft_id: int) -> List[models.Work]:
    return db.query(models.Work).filter(models.Work.craft_id == craft_id).all()


def create_work(db: Session, work: schemas.WorkCreate) -> models.Work:
    db_work = models.Work(**work.model_dump())
    db.add(db_work)
    db.commit()
    db.refresh(db_work)
    return db_work


def create_work_assessment(
    db: Session, assessment: schemas.WorkAssessmentCreate
) -> models.WorkAssessment:
    db_assess = models.WorkAssessment(**assessment.model_dump())
    db.add(db_assess)
    db.commit()
    db.refresh(db_assess)
    return db_assess


def get_work_assessments(db: Session, work_id: int) -> List[models.WorkAssessment]:
    return (
        db.query(models.WorkAssessment)
        .filter(models.WorkAssessment.work_id == work_id)
        .all()
    )


def get_root_artisans(db: Session, craft_id: int) -> List[models.Artisan]:
    roots = []
    artisans = get_artisans_by_craft(db, craft_id)
    for a in artisans:
        as_app = (
            db.query(models.Apprenticeship)
            .filter(
                models.Apprenticeship.apprentice_id == a.id,
                models.Apprenticeship.craft_id == craft_id,
            )
            .first()
        )
        if not as_app:
            roots.append(a)
    return roots


def get_apprentices_of(db: Session, master_id: int, craft_id: int) -> List[tuple]:
    ships = (
        db.query(models.Apprenticeship)
        .filter(
            models.Apprenticeship.master_id == master_id,
            models.Apprenticeship.craft_id == craft_id,
        )
        .all()
    )
    result = []
    for ship in ships:
        apprentice = get_artisan(db, ship.apprentice_id)
        if apprentice:
            result.append((apprentice, ship.status))
    return result
