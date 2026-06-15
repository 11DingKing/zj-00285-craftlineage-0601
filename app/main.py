from typing import List, Optional
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session
from . import crud, models, schemas
from .database import SessionLocal, engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="传统修复技艺师徒传习服务端",
    description="登记传统修复技艺（锔瓷、金缮、古籍修复等）的传承人、师徒传习谱系、阶段进阶与作品评定；新增传承健康度评估、濒危预警、作品评级折算考核成绩等功能。",
    version="1.1.0",
)


@app.get("/", tags=["系统"])
def root():
    return {
        "name": "传统修复技艺师徒传习服务端",
        "version": "1.1.0",
        "docs": "/docs",
        "new_features": [
            "传承健康度评估（四维加权评分）",
            "濒危预警名单",
            "作品评级折算考核成绩，影响徒弟进阶",
            "阶段考核作品明细",
        ],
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


@app.get(
    "/crafts/endangered",
    response_model=schemas.EndangeredAlertList,
    tags=["传承健康度"],
    summary="全技艺濒危预警名单",
)
def get_endangered_alerts(
    threshold: Optional[float] = None,
    db: Session = Depends(get_db),
):
    t = threshold if threshold is not None else crud.WATCHLIST_THRESHOLD
    return crud.get_endangered_alert_list(db, threshold=t)


@app.get(
    "/crafts/{craft_id}/health",
    response_model=schemas.HeritageHealth,
    tags=["传承健康度"],
    summary="获取某技艺传承健康度评估详情",
)
def get_craft_health(craft_id: int, db: Session = Depends(get_db)):
    craft = crud.get_craft(db, craft_id=craft_id)
    if not craft:
        raise HTTPException(status_code=404, detail="技艺不存在")
    return crud.compute_heritage_health(db, craft_id=craft_id)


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
        raise HTTPException(status_code=400, detail="所属技艺不存在")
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
    if ship.master_id == ship.apprentice_id:
        raise HTTPException(status_code=400, detail="不能拜自己为师")
    if crud._would_create_cycle(db, ship.master_id, ship.apprentice_id, ship.craft_id):
        chain = crud.get_master_chain(db, ship.master_id, ship.craft_id)
        chain_names = " → ".join([a.name for a in reversed(chain)] + [master.name])
        raise HTTPException(
            status_code=400,
            detail=f"收徒将造成循环师承，禁止建立此关系。若{apprentice.name}成为{master.name}的师父，将形成环路："
                   f"{chain_names} → {apprentice.name} → ...（环路）",
        )
    reverse_existing = (
        db.query(models.Apprenticeship)
        .filter(
            models.Apprenticeship.master_id == ship.apprentice_id,
            models.Apprenticeship.apprentice_id == ship.master_id,
            models.Apprenticeship.craft_id == ship.craft_id,
        )
        .first()
    )
    if reverse_existing:
        raise HTTPException(
            status_code=400,
            detail=f"师承关系冲突：{apprentice.name} 已是 {master.name} 的师父，不能互为师徒",
        )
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


@app.get(
    "/apprenticeships/{apprenticeship_id}/assessment-detail",
    response_model=schemas.StageAssessmentDetail,
    tags=["阶段考核"],
    summary="获取当前阶段的作品考核明细（含作品提交/评级/折算成绩）",
)
def get_stage_assessment(apprenticeship_id: int, db: Session = Depends(get_db)):
    ship = crud.get_apprenticeship(db, apprenticeship_id=apprenticeship_id)
    if not ship:
        raise HTTPException(status_code=404, detail="师徒关系不存在")
    detail = crud.get_stage_assessment_detail(db, apprenticeship_id=apprenticeship_id)
    if not detail:
        raise HTTPException(status_code=400, detail="当前没有进行中的阶段")
    return detail


@app.post(
    "/apprenticeships/{apprenticeship_id}/assess-formal",
    response_model=schemas.ApprenticeProgress,
    tags=["阶段考核"],
    summary="正式综合考核（基于作品评级折算成绩，决定是否进阶）",
)
def assess_formal(
    apprenticeship_id: int,
    req: schemas.ExamAssessRequest,
    db: Session = Depends(get_db),
):
    ship = crud.get_apprenticeship(db, apprenticeship_id=apprenticeship_id)
    if not ship:
        raise HTTPException(status_code=404, detail="师徒关系不存在")
    assessor = crud.get_artisan(db, artisan_id=req.assessor_id)
    if not assessor:
        raise HTTPException(status_code=404, detail="评定人不存在")
    detail = crud.get_stage_assessment_detail(db, apprenticeship_id=apprenticeship_id)
    if not detail:
        raise HTTPException(status_code=400, detail="当前没有进行中的阶段")
    if not req.force_pass and not detail.can_advance:
        msgs = []
        if not detail.required_works_met:
            msgs.append(f"作品数量不足（需{detail.required_works}件，已提交{detail.submitted_works}件）")
        if detail.exam_score is None or detail.exam_score < crud.PASSING_EXAM_SCORE:
            msgs.append(f"考核成绩不达标（需≥{crud.PASSING_EXAM_SCORE}分，当前{detail.exam_score if detail.exam_score is not None else '无成绩'}分")
        raise HTTPException(
            status_code=400,
            detail="；".join(msgs) + "。或设置 force_pass=true 特批通过。",
        )
    progress = crud.assess_stage_with_works(
        db,
        apprenticeship_id=apprenticeship_id,
        assessor_id=req.assessor_id,
        force_pass=req.force_pass,
    )
    if not progress:
        raise HTTPException(status_code=400, detail="当前没有进行中的阶段")
    return progress


@app.post(
    "/apprenticeships/{apprenticeship_id}/assess",
    response_model=schemas.ApprenticeProgress,
    tags=["阶段考核"],
    summary="简易阶段考核（兼容旧接口，仍可用）",
)
def assess_current_stage(
    apprenticeship_id: int, passed: bool, db: Session = Depends(get_db)
):
    ship = crud.get_apprenticeship(db, apprenticeship_id=apprenticeship_id)
    if not ship:
        raise HTTPException(status_code=404, detail="师徒关系不存在")
    if passed:
        detail = crud.get_stage_assessment_detail(db, apprenticeship_id=apprenticeship_id)
        if not detail:
            raise HTTPException(status_code=400, detail="当前没有进行中的阶段")
        if not detail.can_advance:
            msgs = []
            if not detail.required_works_met:
                msgs.append(f"作品数量不足（需{detail.required_works}件，已提交{detail.submitted_works}件）")
            if detail.exam_score is None or detail.exam_score < crud.PASSING_EXAM_SCORE:
                msgs.append(f"考核成绩不达标（需≥{crud.PASSING_EXAM_SCORE}分，当前{detail.exam_score if detail.exam_score is not None else '无成绩'}分）")
            raise HTTPException(
                status_code=400,
                detail="；".join(msgs) + "。无法通过简易考核放行，请使用正式考核接口并设置 force_pass=true 特批通过。",
            )
    progress = crud.assess_stage(db, apprenticeship_id=apprenticeship_id, passed=passed)
    if not progress:
        raise HTTPException(status_code=400, detail="当前没有进行中的阶段或考核条件未满足")
    return progress


@app.get("/grade-rules", response_model=List[schemas.GradeScoreRule], tags=["作品评定"], summary="作品等级与评分折算分数对应规则")
def list_grade_rules():
    return crud.GRADE_SCORE_RULES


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


def _build_lineage_node(
    db: Session,
    artisan: models.Artisan,
    craft_id: int,
    visited: set = None,
) -> schemas.LineageNode:
    if visited is None:
        visited = set()
    node = schemas.LineageNode(
        artisan_id=artisan.id,
        name=artisan.name,
        title=artisan.title,
        generation=artisan.generation,
        is_representative=artisan.is_representative,
        apprentices=[],
    )
    if artisan.id in visited:
        node.status = "⚠️循环引用已阻断"
        return node
    visited.add(artisan.id)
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
            child = _build_lineage_node(db, apprentice, craft_id, visited.copy())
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
    max_generation = crud.compute_true_max_generation(db, craft_id=craft_id)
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
        max_generation = crud.compute_true_max_generation(db, craft_id=craft.id)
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
