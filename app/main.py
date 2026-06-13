from typing import List, Optional
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session
from . import crud, models, schemas
from .database import SessionLocal, engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="传统修复技艺师徒传习服务端",
    description="登记传统修复技艺（锔瓷、金缮、古籍修复等）的传承人、师徒传习谱系、阶段进阶与作品评定",
    version="1.0.0",
)


@app.get("/", tags=["系统"])
def root():
    return {
        "name": "传统修复技艺师徒传习服务端",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.post("/crafts/", response_model=schemas.Craft, tags=["技艺管理"])
def create_craft(craft: schemas.CraftCreate, db: Session = Depends(get_db)):
    db_craft = crud.get_craft_by_name(db, name=craft.name)
    if db_craft:
        raise HTTPException(status_code=400, detail="该技艺已存在")
    return crud.create_craft(db=db, craft=craft)


@app.get("/crafts/", response_model=List[schemas.Craft], tags=["技艺管理"])
def list_crafts(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_crafts(db, skip=skip, limit=limit)


@app.get("/crafts/{craft_id}", response_model=schemas.CraftDetail, tags=["技艺管理"])
def get_craft(craft_id: int, db: Session = Depends(get_db)):
    db_craft = crud.get_craft(db, craft_id=craft_id)
    if not db_craft:
        raise HTTPException(status_code=404, detail="技艺不存在")
    return db_craft


@app.post("/crafts/{craft_id}/stages/", response_model=schemas.Stage, tags=["技艺管理"])
def create_stage(
    craft_id: int, stage: schemas.StageCreate, db: Session = Depends(get_db)
):
    db_craft = crud.get_craft(db, craft_id=craft_id)
    if not db_craft:
        raise HTTPException(status_code=404, detail="技艺不存在")
    return crud.create_stage(db=db, stage=stage, craft_id=craft_id)


@app.get("/crafts/{craft_id}/stages/", response_model=List[schemas.Stage], tags=["技艺管理"])
def list_stages(craft_id: int, db: Session = Depends(get_db)):
    db_craft = crud.get_craft(db, craft_id=craft_id)
    if not db_craft:
        raise HTTPException(status_code=404, detail="技艺不存在")
    return crud.get_stages_by_craft(db, craft_id=craft_id)


@app.post("/artisans/", response_model=schemas.Artisan, tags=["传承人管理"])
def create_artisan(artisan: schemas.ArtisanCreate, db: Session = Depends(get_db)):
    db_craft = crud.get_craft(db, craft_id=artisan.craft_id)
    if not db_craft:
        raise HTTPException(status_code=404, detail="所属技艺不存在")
    return crud.create_artisan(db=db, artisan=artisan)


@app.get("/artisans/", response_model=List[schemas.Artisan], tags=["传承人管理"])
def list_artisans(
    skip: int = 0,
    limit: int = 100,
    craft_id: Optional[int] = None,
    db: Session = Depends(get_db),
):
    if craft_id:
        return crud.get_artisans_by_craft(db, craft_id=craft_id)
    return crud.get_artisans(db, skip=skip, limit=limit)


@app.get("/artisans/{artisan_id}", response_model=schemas.ArtisanDetail, tags=["传承人管理"])
def get_artisan(artisan_id: int, db: Session = Depends(get_db)):
    db_artisan = crud.get_artisan(db, artisan_id=artisan_id)
    if not db_artisan:
        raise HTTPException(status_code=404, detail="传承人不存在")
    return db_artisan


@app.post("/apprenticeships/", response_model=schemas.Apprenticeship, tags=["师徒传习"])
def create_apprenticeship(
    ship: schemas.ApprenticeshipCreate, db: Session = Depends(get_db)
):
    master = crud.get_artisan(db, artisan_id=ship.master_id)
    if not master:
        raise HTTPException(status_code=404, detail="师父不存在")
    apprentice = crud.get_artisan(db, artisan_id=ship.apprentice_id)
    if not apprentice:
        raise HTTPException(status_code=404, detail="徒弟不存在")
    craft = crud.get_craft(db, craft_id=ship.craft_id)
    if not craft:
        raise HTTPException(status_code=404, detail="技艺不存在")
    if master.craft_id != ship.craft_id or apprentice.craft_id != ship.craft_id:
        raise HTTPException(status_code=400, detail="师徒必须同门同艺")
    existing = (
        db.query(models.Apprenticeship)
        .filter(
            models.Apprenticeship.apprentice_id == ship.apprentice_id,
            models.Apprenticeship.craft_id == ship.craft_id,
            models.Apprenticeship.status == "active",
        )
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="该徒弟已在本门下学艺")
    return crud.create_apprenticeship(db=db, apprenticeship=ship)


@app.get("/apprenticeships/", response_model=List[schemas.ApprenticeshipDetail], tags=["师徒传习"])
def list_apprenticeships(
    master_id: Optional[int] = None,
    apprentice_id: Optional[int] = None,
    db: Session = Depends(get_db),
):
    if master_id:
        ships = crud.get_apprenticeships_by_master(db, master_id=master_id)
    elif apprentice_id:
        ships = crud.get_apprenticeships_by_apprentice(db, apprentice_id=apprentice_id)
    else:
        ships = db.query(models.Apprenticeship).all()
    return ships


@app.get(
    "/apprenticeships/{apprenticeship_id}",
    response_model=schemas.ApprenticeshipDetail,
    tags=["师徒传习"],
)
def get_apprenticeship(apprenticeship_id: int, db: Session = Depends(get_db)):
    ship = crud.get_apprenticeship(db, apprenticeship_id=apprenticeship_id)
    if not ship:
        raise HTTPException(status_code=404, detail="师徒关系不存在")
    return ship


@app.get(
    "/apprenticeships/{apprenticeship_id}/progress",
    response_model=List[schemas.ApprenticeProgressDetail],
    tags=["师徒传习"],
)
def get_progress(apprenticeship_id: int, db: Session = Depends(get_db)):
    ship = crud.get_apprenticeship(db, apprenticeship_id=apprenticeship_id)
    if not ship:
        raise HTTPException(status_code=404, detail="师徒关系不存在")
    return crud.get_all_progress(db, apprenticeship_id=apprenticeship_id)


@app.post(
    "/apprenticeships/{apprenticeship_id}/assess",
    response_model=schemas.ApprenticeProgress,
    tags=["阶段考核"],
)
def assess_current_stage(
    apprenticeship_id: int, passed: bool, db: Session = Depends(get_db)
):
    ship = crud.get_apprenticeship(db, apprenticeship_id=apprenticeship_id)
    if not ship:
        raise HTTPException(status_code=404, detail="师徒关系不存在")
    progress = crud.assess_stage(db, apprenticeship_id=apprenticeship_id, passed=passed)
    if not progress:
        raise HTTPException(status_code=400, detail="当前没有进行中的阶段")
    return progress


@app.post("/works/", response_model=schemas.Work, tags=["作品管理"])
def create_work(work: schemas.WorkCreate, db: Session = Depends(get_db)):
    artisan = crud.get_artisan(db, artisan_id=work.artisan_id)
    if not artisan:
        raise HTTPException(status_code=404, detail="作者不存在")
    craft = crud.get_craft(db, craft_id=work.craft_id)
    if not craft:
        raise HTTPException(status_code=404, detail="技艺不存在")
    return crud.create_work(db=db, work=work)


@app.get("/works/", response_model=List[schemas.WorkDetail], tags=["作品管理"])
def list_works(
    artisan_id: Optional[int] = None,
    craft_id: Optional[int] = None,
    db: Session = Depends(get_db),
):
    if artisan_id:
        works = crud.get_works_by_artisan(db, artisan_id=artisan_id)
    elif craft_id:
        works = crud.get_works_by_craft(db, craft_id=craft_id)
    else:
        works = db.query(models.Work).all()
    return works


@app.get("/works/{work_id}", response_model=schemas.WorkDetail, tags=["作品管理"])
def get_work(work_id: int, db: Session = Depends(get_db)):
    work = crud.get_work(db, work_id=work_id)
    if not work:
        raise HTTPException(status_code=404, detail="作品不存在")
    return work


@app.post(
    "/works/{work_id}/assessments/",
    response_model=schemas.WorkAssessment,
    tags=["作品评定"],
)
def create_work_assessment(
    work_id: int,
    assessment: schemas.WorkAssessmentCreate,
    db: Session = Depends(get_db),
):
    work = crud.get_work(db, work_id=work_id)
    if not work:
        raise HTTPException(status_code=404, detail="作品不存在")
    assessor = crud.get_artisan(db, artisan_id=assessment.assessor_id)
    if not assessor:
        raise HTTPException(status_code=404, detail="评定人不存在")
    assessment.work_id = work_id
    return crud.create_work_assessment(db=db, assessment=assessment)


@app.get(
    "/works/{work_id}/assessments/",
    response_model=List[schemas.WorkAssessment],
    tags=["作品评定"],
)
def list_work_assessments(work_id: int, db: Session = Depends(get_db)):
    work = crud.get_work(db, work_id=work_id)
    if not work:
        raise HTTPException(status_code=404, detail="作品不存在")
    return crud.get_work_assessments(db, work_id=work_id)


def _build_lineage_node(db: Session, artisan: models.Artisan, craft_id: int) -> schemas.LineageNode:
    node = schemas.LineageNode(
        artisan_id=artisan.id,
        name=artisan.name,
        title=artisan.title,
        generation=artisan.generation,
        is_representative=artisan.is_representative,
        apprentices=[],
    )
    ships = (
        db.query(models.Apprenticeship)
        .filter(
            models.Apprenticeship.master_id == artisan.id,
            models.Apprenticeship.craft_id == craft_id,
        )
        .all()
    )
    for ship in ships:
        apprentice = crud.get_artisan(db, artisan_id=ship.apprentice_id)
        if apprentice:
            child = _build_lineage_node(db, apprentice, craft_id)
            child.status = ship.status
            node.apprentices.append(child)
    return node


@app.get(
    "/crafts/{craft_id}/lineage",
    response_model=List[schemas.LineageNode],
    tags=["传承谱系"],
)
def get_craft_lineage(craft_id: int, db: Session = Depends(get_db)):
    craft = crud.get_craft(db, craft_id=craft_id)
    if not craft:
        raise HTTPException(status_code=404, detail="技艺不存在")
    roots = crud.get_root_artisans(db, craft_id=craft_id)
    return [_build_lineage_node(db, root, craft_id) for root in roots]


@app.get(
    "/crafts/{craft_id}/stats",
    response_model=schemas.CraftStats,
    tags=["统计分析"],
)
def get_craft_stats(craft_id: int, db: Session = Depends(get_db)):
    craft = crud.get_craft(db, craft_id=craft_id)
    if not craft:
        raise HTTPException(status_code=404, detail="技艺不存在")
    artisans = crud.get_artisans_by_craft(db, craft_id=craft_id)
    total_artisans = len(artisans)
    max_generation = max((a.generation for a in artisans), default=0)
    active_ships = (
        db.query(models.Apprenticeship)
        .filter(
            models.Apprenticeship.craft_id == craft_id,
            models.Apprenticeship.status == "active",
        )
        .all()
    )
    active_ids = set()
    for s in active_ships:
        active_ids.add(s.apprentice_id)
    active_apprentices = len(active_ids)
    graduated_ships = (
        db.query(models.Apprenticeship)
        .filter(
            models.Apprenticeship.craft_id == craft_id,
            models.Apprenticeship.status == "graduated",
        )
        .all()
    )
    graduated_ids = set()
    for s in graduated_ships:
        graduated_ids.add(s.apprentice_id)
    graduated_count = len(graduated_ids)
    return schemas.CraftStats(
        craft_id=craft.id,
        craft_name=craft.name,
        active_apprentices=active_apprentices,
        graduated_count=graduated_count,
        max_generation=max_generation,
        total_artisans=total_artisans,
    )


@app.get("/stats/", response_model=List[schemas.CraftStats], tags=["统计分析"])
def list_all_stats(db: Session = Depends(get_db)):
    crafts = crud.get_crafts(db)
    result = []
    for craft in crafts:
        artisans = crud.get_artisans_by_craft(db, craft_id=craft.id)
        total_artisans = len(artisans)
        max_generation = max((a.generation for a in artisans), default=0)
        active_ships = (
            db.query(models.Apprenticeship)
            .filter(
                models.Apprenticeship.craft_id == craft.id,
                models.Apprenticeship.status == "active",
            )
            .all()
        )
        active_ids = {s.apprentice_id for s in active_ships}
        graduated_ships = (
            db.query(models.Apprenticeship)
            .filter(
                models.Apprenticeship.craft_id == craft.id,
                models.Apprenticeship.status == "graduated",
            )
            .all()
        )
        graduated_ids = {s.apprentice_id for s in graduated_ships}
        result.append(
            schemas.CraftStats(
                craft_id=craft.id,
                craft_name=craft.name,
                active_apprentices=len(active_ids),
                graduated_count=len(graduated_ids),
                max_generation=max_generation,
                total_artisans=total_artisans,
            )
        )
    return result
