from typing import List, Optional
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session
from . import crud, models, schemas
from .database import SessionLocal, engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="传统修复技艺师徒传习服务端",
    description="登记传统修复技艺（锔瓷、金缮、古籍修复等）的传承人、师徒传习谱系、阶段进阶与作品评定；新增传习课目计划、教学记录、出师认证凭证、传承谱系追溯等功能。",
    version="1.2.0",
)


@app.get("/", tags=["系统"])
def root():
    return {
        "name": "传统修复技艺师徒传习服务端",
        "version": "1.2.0",
        "docs": "/docs",
        "new_features": [
            "传习课目管理（可定制课目库，含课时、实操要求）",
            "阶段课目计划（入门/学徒/出师各阶段配课）",
            "教学记录（师傅按计划记录每次教学情况）",
            "课目进度联动进阶（必修课时未修完卡住进阶）",
            "出师认证凭证（唯一编号，追溯至祖师的传承谱系）",
            "凭证书编号查询全谱系与历次考核作品",
            "技艺、阶段课目、考核、谱系联动扩展",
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
            msgs.append(f"考核成绩不达标（需≥{crud.PASSING_EXAM_SCORE}分，当前{detail.exam_score if detail.exam_score is not None else '无成绩'}分）")
        if detail.course_progress and not detail.course_progress.all_required_completed:
            cp = detail.course_progress
            msgs.append(f"必修课时未修完（需{cp.required_courses}门，已完成{cp.completed_courses}门；共需{cp.total_hours_required}课时，已完成{cp.total_hours_completed}课时）")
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
            if detail.course_progress and not detail.course_progress.all_required_completed:
                cp = detail.course_progress
                msgs.append(f"必修课时未修完（需{cp.required_courses}门，已完成{cp.completed_courses}门；共需{cp.total_hours_required}课时，已完成{cp.total_hours_completed}课时）")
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


@app.post("/courses/", response_model=schemas.Course, tags=["传习课目"])
def create_course(course: schemas.CourseCreate, db: Session = Depends(get_db)):
    craft = crud.get_craft(db, craft_id=course.craft_id)
    if not craft:
        raise HTTPException(status_code=404, detail="所属技艺不存在")
    existing = crud.get_course_by_code(db, craft_id=course.craft_id, code=course.code)
    if existing:
        raise HTTPException(status_code=400, detail="该课目编号已存在")
    return crud.create_course(db=db, course=course)


@app.get("/crafts/{craft_id}/courses/", response_model=List[schemas.Course], tags=["传习课目"])
def list_courses_by_craft(craft_id: int, db: Session = Depends(get_db)):
    craft = crud.get_craft(db, craft_id=craft_id)
    if not craft:
        raise HTTPException(status_code=404, detail="技艺不存在")
    return crud.get_courses_by_craft(db, craft_id=craft_id)


@app.get("/courses/{course_id}", response_model=schemas.CourseDetail, tags=["传习课目"])
def get_course(course_id: int, db: Session = Depends(get_db)):
    course = crud.get_course(db, course_id=course_id)
    if not course:
        raise HTTPException(status_code=404, detail="课目不存在")
    return course


@app.put("/courses/{course_id}", response_model=schemas.Course, tags=["传习课目"])
def update_course(course_id: int, course: schemas.CourseCreate, db: Session = Depends(get_db)):
    db_course = crud.get_course(db, course_id=course_id)
    if not db_course:
        raise HTTPException(status_code=404, detail="课目不存在")
    updated = crud.update_course(db, course_id=course_id, course_data=course.model_dump())
    return updated


@app.delete("/courses/{course_id}", tags=["传习课目"])
def delete_course(course_id: int, db: Session = Depends(get_db)):
    course = crud.get_course(db, course_id=course_id)
    if not course:
        raise HTTPException(status_code=404, detail="课目不存在")
    success = crud.delete_course(db, course_id=course_id)
    if not success:
        raise HTTPException(status_code=500, detail="删除失败")
    return {"message": "删除成功"}


@app.post("/stages/{stage_id}/courses/", response_model=schemas.StageCourseDetail, tags=["阶段课目计划"])
def add_course_to_stage(
    stage_id: int, stage_course: schemas.StageCourseCreate, db: Session = Depends(get_db)
):
    stage = db.query(models.Stage).filter(models.Stage.id == stage_id).first()
    if not stage:
        raise HTTPException(status_code=404, detail="阶段不存在")
    course = crud.get_course(db, course_id=stage_course.course_id)
    if not course:
        raise HTTPException(status_code=404, detail="课目不存在")
    if course.craft_id != stage.craft_id:
        raise HTTPException(status_code=400, detail="课目与阶段不属于同一技艺")
    db_sc = crud.add_course_to_stage(db, stage_id=stage_id, stage_course=stage_course)
    return db_sc


@app.get("/stages/{stage_id}/courses/", response_model=List[schemas.StageCourseDetail], tags=["阶段课目计划"])
def list_stage_courses(stage_id: int, db: Session = Depends(get_db)):
    stage = db.query(models.Stage).filter(models.Stage.id == stage_id).first()
    if not stage:
        raise HTTPException(status_code=404, detail="阶段不存在")
    return crud.get_stage_courses(db, stage_id=stage_id)


@app.put("/stage-courses/{stage_course_id}", response_model=schemas.StageCourseDetail, tags=["阶段课目计划"])
def update_stage_course(
    stage_course_id: int, stage_course: schemas.StageCourseCreate, db: Session = Depends(get_db)
):
    sc = crud.get_stage_course(db, stage_course_id=stage_course_id)
    if not sc:
        raise HTTPException(status_code=404, detail="阶段课目不存在")
    updated = crud.update_stage_course(db, stage_course_id=stage_course_id, data=stage_course.model_dump())
    return updated


@app.delete("/stage-courses/{stage_course_id}", tags=["阶段课目计划"])
def remove_course_from_stage(stage_course_id: int, db: Session = Depends(get_db)):
    sc = crud.get_stage_course(db, stage_course_id=stage_course_id)
    if not sc:
        raise HTTPException(status_code=404, detail="阶段课目不存在")
    success = crud.remove_course_from_stage(db, stage_course_id=stage_course_id)
    if not success:
        raise HTTPException(status_code=500, detail="删除失败")
    return {"message": "删除成功"}


@app.get("/crafts/{craft_id}/stages-with-courses/", response_model=List[schemas.StageWithCourses], tags=["阶段课目计划"])
def list_stages_with_courses(craft_id: int, db: Session = Depends(get_db)):
    craft = crud.get_craft(db, craft_id=craft_id)
    if not craft:
        raise HTTPException(status_code=404, detail="技艺不存在")
    stages = crud.get_stages_by_craft(db, craft_id=craft_id)
    result = []
    for stage in stages:
        stage_courses = crud.get_stage_courses(db, stage_id=stage.id)
        sc_details = []
        for sc in stage_courses:
            course = crud.get_course(db, course_id=sc.course_id)
            scd = schemas.StageCourseDetail(
                id=sc.id,
                stage_id=sc.stage_id,
                course_id=sc.course_id,
                order_index=sc.order_index,
                hours_required=sc.hours_required,
                practical_requirements=sc.practical_requirements,
                is_required=sc.is_required,
                min_practical_works=sc.min_practical_works,
                created_at=sc.created_at,
                course=course,
            )
            sc_details.append(scd)
        s = schemas.StageWithCourses(
            id=stage.id,
            craft_id=stage.craft_id,
            name=stage.name,
            order_index=stage.order_index,
            description=stage.description,
            required_works=stage.required_works,
            requirements=stage.requirements,
            created_at=stage.created_at,
            stage_courses=sc_details,
        )
        result.append(s)
    return result


@app.post("/teaching-records/", response_model=schemas.TeachingRecord, tags=["教学记录"])
def create_teaching_record(record: schemas.TeachingRecordCreate, db: Session = Depends(get_db)):
    ship = crud.get_apprenticeship(db, apprenticeship_id=record.apprenticeship_id)
    if not ship:
        raise HTTPException(status_code=404, detail="师徒关系不存在")
    sc = crud.get_stage_course(db, stage_course_id=record.stage_course_id)
    if not sc:
        raise HTTPException(status_code=404, detail="阶段课目不存在")
    teacher = crud.get_artisan(db, artisan_id=record.teacher_id)
    if not teacher:
        raise HTTPException(status_code=404, detail="授课师傅不存在")
    if record.teacher_id != ship.master_id:
        raise HTTPException(status_code=400, detail="授课人必须是该徒弟的师父")
    return crud.create_teaching_record(db=db, record=record)


@app.get("/apprenticeships/{apprenticeship_id}/teaching-records/", response_model=List[schemas.TeachingRecordDetail], tags=["教学记录"])
def list_teaching_records(
    apprenticeship_id: int, stage_course_id: Optional[int] = None, db: Session = Depends(get_db)
):
    ship = crud.get_apprenticeship(db, apprenticeship_id=apprenticeship_id)
    if not ship:
        raise HTTPException(status_code=404, detail="师徒关系不存在")
    records = crud.get_teaching_records_by_apprenticeship(db, apprenticeship_id=apprenticeship_id, stage_course_id=stage_course_id)
    result = []
    for r in records:
        teacher = crud.get_artisan(db, artisan_id=r.teacher_id)
        sc = crud.get_stage_course(db, stage_course_id=r.stage_course_id)
        course = crud.get_course(db, course_id=sc.course_id) if sc else None
        sc_detail = schemas.StageCourseDetail(
            id=sc.id,
            stage_id=sc.stage_id,
            course_id=sc.course_id,
            order_index=sc.order_index,
            hours_required=sc.hours_required,
            practical_requirements=sc.practical_requirements,
            is_required=sc.is_required,
            min_practical_works=sc.min_practical_works,
            created_at=sc.created_at,
            course=course,
        ) if sc else None
        rd = schemas.TeachingRecordDetail(
            id=r.id,
            apprenticeship_id=r.apprenticeship_id,
            stage_course_id=r.stage_course_id,
            teacher_id=r.teacher_id,
            content_summary=r.content_summary,
            hours_taught=r.hours_taught,
            apprentice_status=r.apprentice_status,
            performance_note=r.performance_note,
            taught_date=r.taught_date,
            created_at=r.created_at,
            teacher=teacher,
            stage_course=sc_detail,
        )
        result.append(rd)
    return result


@app.get("/apprenticeships/{apprenticeship_id}/course-progress/", response_model=schemas.StageCourseProgress, tags=["课目进度"])
def get_apprentice_course_progress(apprenticeship_id: int, db: Session = Depends(get_db)):
    ship = crud.get_apprenticeship(db, apprenticeship_id=apprenticeship_id)
    if not ship:
        raise HTTPException(status_code=404, detail="师徒关系不存在")
    progress = crud.get_current_progress(db, apprenticeship_id=apprenticeship_id)
    if not progress:
        raise HTTPException(status_code=400, detail="当前没有进行中的阶段")
    return crud.get_stage_course_progress(db, apprenticeship_id=apprenticeship_id, stage_id=progress.stage_id)


@app.get("/apprenticeships/{apprenticeship_id}/certificate/", response_model=schemas.GraduationCertificate, tags=["出师认证"])
def get_apprenticeship_certificate(apprenticeship_id: int, db: Session = Depends(get_db)):
    ship = crud.get_apprenticeship(db, apprenticeship_id=apprenticeship_id)
    if not ship:
        raise HTTPException(status_code=404, detail="师徒关系不存在")
    cert = crud.get_certificate_by_apprenticeship(db, apprenticeship_id=apprenticeship_id)
    if not cert:
        raise HTTPException(status_code=404, detail="尚未生成出师认证")
    return cert


@app.get("/certificates/{certificate_no}", response_model=schemas.CertificateDetail, tags=["出师认证"])
def get_certificate_by_no(certificate_no: str, db: Session = Depends(get_db)):
    detail = crud.get_certificate_detail(db, certificate_no=certificate_no)
    if not detail:
        raise HTTPException(status_code=404, detail="出师认证不存在")
    return detail


@app.post("/apprenticeships/{apprenticeship_id}/generate-certificate/", response_model=schemas.GraduationCertificate, tags=["出师认证"])
def generate_certificate(apprenticeship_id: int, db: Session = Depends(get_db)):
    ship = crud.get_apprenticeship(db, apprenticeship_id=apprenticeship_id)
    if not ship:
        raise HTTPException(status_code=404, detail="师徒关系不存在")
    if ship.status != "graduated":
        raise HTTPException(status_code=400, detail="徒弟尚未出师，不能生成认证")
    cert = crud.generate_graduation_certificate(db, apprenticeship_id=apprenticeship_id)
    if not cert:
        raise HTTPException(status_code=500, detail="生成认证失败")
    return cert
