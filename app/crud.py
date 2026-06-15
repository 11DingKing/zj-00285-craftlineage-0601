from datetime import datetime, timedelta
from typing import List, Optional, Dict, Tuple
from sqlalchemy.orm import Session
from . import models, schemas

GRADE_SCORE_RULES = [
    schemas.GradeScoreRule(grade="甲上品", score_min=90, score_max=100, description="出神入化，传世佳作"),
    schemas.GradeScoreRule(grade="甲中品", score_min=80, score_max=89, description="技艺精湛，上乘之作"),
    schemas.GradeScoreRule(grade="甲下品", score_min=70, score_max=79, description="功底扎实，合格佳作"),
    schemas.GradeScoreRule(grade="乙上品", score_min=60, score_max=69, description="初具规模，尚可精进"),
    schemas.GradeScoreRule(grade="乙中品", score_min=50, score_max=59, description="有待打磨，基础尚欠"),
    schemas.GradeScoreRule(grade="乙下品", score_min=40, score_max=49, description="勉强成型，需多加练习"),
    schemas.GradeScoreRule(grade="丙级", score_min=0, score_max=39, description="未达合格，退回重制"),
]

GRADE_TO_SCORE_DEFAULT = {
    "甲上品": 95,
    "甲中品": 85,
    "甲下品": 75,
    "乙上品": 65,
    "乙中品": 55,
    "乙下品": 45,
    "丙级": 30,
}

ENDANGERED_THRESHOLD = 40.0
WATCHLIST_THRESHOLD = 60.0
PASSING_EXAM_SCORE = 60


def resolve_score_from_grade(grade: str, explicit_score: Optional[int] = None) -> int:
    if explicit_score is not None:
        return explicit_score
    return GRADE_TO_SCORE_DEFAULT.get(grade, 0)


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


def get_stage_works(
    db: Session, apprenticeship_id: int, stage_id: int
) -> Tuple[List[models.Work], int, int, Optional[float]]:
    ship = get_apprenticeship(db, apprenticeship_id)
    if not ship:
        return [], 0, 0, None
    works = (
        db.query(models.Work)
        .filter(
            models.Work.artisan_id == ship.apprentice_id,
            models.Work.craft_id == ship.craft_id,
            models.Work.stage_id == stage_id,
        )
        .all()
    )
    submitted = len(works)
    assessed_scores = []
    for w in works:
        if w.assessments:
            latest = w.assessments[-1]
            sc = resolve_score_from_grade(latest.grade, latest.score)
            assessed_scores.append(sc)
    assessed = len(assessed_scores)
    avg = round(sum(assessed_scores) / assessed, 2) if assessed > 0 else None
    return works, submitted, assessed, avg


def compute_exam_score(works_avg_score: Optional[float], stage_required: int, submitted: int) -> Optional[int]:
    if works_avg_score is None:
        return None
    work_ratio = min(1.0, submitted / max(1, stage_required))
    return round(works_avg_score * (0.6 + 0.4 * work_ratio))


def get_stage_assessment_detail(
    db: Session, apprenticeship_id: int
) -> Optional[schemas.StageAssessmentDetail]:
    progress = get_current_progress(db, apprenticeship_id)
    if not progress:
        return None
    stage = db.query(models.Stage).filter(models.Stage.id == progress.stage_id).first()
    if not stage:
        return None
    works, submitted, assessed, avg = get_stage_works(db, apprenticeship_id, stage.id)
    work_details = []
    for w in works:
        wd = schemas.WorkDetail(
            id=w.id,
            artisan_id=w.artisan_id,
            craft_id=w.craft_id,
            stage_id=w.stage_id,
            title=w.title,
            description=w.description,
            created_at=w.created_at,
            assessments=[
                schemas.WorkAssessment(
                    id=a.id,
                    work_id=a.work_id,
                    assessor_id=a.assessor_id,
                    grade=a.grade,
                    score=a.score,
                    comment=a.comment,
                    assessed_at=a.assessed_at,
                )
                for a in w.assessments
            ],
            artisan=get_artisan(db, w.artisan_id),
            craft=get_craft(db, w.craft_id),
            stage=stage,
        )
        work_details.append(wd)
    req_met = submitted >= stage.required_works
    exam = compute_exam_score(avg, stage.required_works, submitted)
    can_adv = req_met and (exam is not None and exam >= PASSING_EXAM_SCORE)
    return schemas.StageAssessmentDetail(
        stage_id=stage.id,
        stage_name=stage.name,
        required_works=stage.required_works,
        submitted_works=submitted,
        assessed_works=assessed,
        works_avg_score=avg,
        exam_score=exam,
        required_works_met=req_met,
        can_advance=can_adv,
        works=work_details,
    )


def assess_stage_with_works(
    db: Session,
    apprenticeship_id: int,
    assessor_id: int,
    force_pass: bool = False,
) -> Optional[models.ApprenticeProgress]:
    progress = get_current_progress(db, apprenticeship_id)
    if not progress:
        return None
    stage = db.query(models.Stage).filter(models.Stage.id == progress.stage_id).first()
    if not stage:
        return None
    detail = get_stage_assessment_detail(db, apprenticeship_id)
    if not detail:
        return None
    passed = force_pass or detail.can_advance
    progress.required_works_met = detail.required_works_met
    progress.exam_score = detail.exam_score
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
    db.commit()
    db.refresh(progress)
    return progress


def assess_stage(db: Session, apprenticeship_id: int, passed: bool) -> Optional[models.ApprenticeProgress]:
    if not passed:
        progress = get_current_progress(db, apprenticeship_id)
        if progress:
            progress.status = "in_progress"
            db.commit()
            db.refresh(progress)
        return progress
    detail = get_stage_assessment_detail(db, apprenticeship_id)
    if not detail:
        return None
    if not detail.can_advance:
        progress = get_current_progress(db, apprenticeship_id)
        if progress:
            progress.required_works_met = detail.required_works_met
            progress.exam_score = detail.exam_score
            db.commit()
            db.refresh(progress)
        return None
    return assess_stage_with_works(db, apprenticeship_id, assessor_id=0, force_pass=False)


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


def _compute_lineage_depth(
    db: Session,
    artisan_id: int,
    craft_id: int,
    visited: set = None,
    current_depth: int = 1,
) -> int:
    if visited is None:
        visited = set()
    if artisan_id in visited:
        return current_depth
    visited.add(artisan_id)
    ships = (
        db.query(models.Apprenticeship)
        .filter(
            models.Apprenticeship.master_id == artisan_id,
            models.Apprenticeship.craft_id == craft_id,
        )
        .all()
    )
    if not ships:
        return current_depth
    max_child_depth = current_depth
    for ship in ships:
        child_depth = _compute_lineage_depth(
            db, ship.apprentice_id, craft_id, visited.copy(), current_depth + 1
        )
        if child_depth > max_child_depth:
            max_child_depth = child_depth
    return max_child_depth


def compute_true_max_generation(db: Session, craft_id: int) -> int:
    roots = get_root_artisans(db, craft_id)
    if not roots:
        artisans = get_artisans_by_craft(db, craft_id)
        return 1 if artisans else 0
    max_depth = 0
    for root in roots:
        depth = _compute_lineage_depth(db, root.id, craft_id)
        if depth > max_depth:
            max_depth = depth
    return max_depth


def _would_create_cycle(
    db: Session,
    master_id: int,
    apprentice_id: int,
    craft_id: int,
) -> bool:
    if master_id == apprentice_id:
        return True
    visited = set()
    stack = [apprentice_id]
    while stack:
        current = stack.pop()
        if current in visited:
            continue
        visited.add(current)
        if current == master_id:
            return True
        ships_as_master = (
            db.query(models.Apprenticeship)
            .filter(
                models.Apprenticeship.master_id == current,
                models.Apprenticeship.craft_id == craft_id,
            )
            .all()
        )
        for ship in ships_as_master:
            if ship.apprentice_id not in visited:
                stack.append(ship.apprentice_id)
    return False


def get_master_chain(
    db: Session,
    apprentice_id: int,
    craft_id: int,
) -> List[models.Artisan]:
    chain = []
    visited = set()
    current_id = apprentice_id
    while current_id and current_id not in visited:
        visited.add(current_id)
        ship_as_app = (
            db.query(models.Apprenticeship)
            .filter(
                models.Apprenticeship.apprentice_id == current_id,
                models.Apprenticeship.craft_id == craft_id,
            )
            .first()
        )
        if not ship_as_app:
            break
        master = get_artisan(db, ship_as_app.master_id)
        if master:
            chain.append(master)
            current_id = master.id
        else:
            break
    return chain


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


def _count_active_apprentices(db: Session, craft_id: int) -> int:
    active_ships = (
        db.query(models.Apprenticeship)
        .filter(
            models.Apprenticeship.craft_id == craft_id,
            models.Apprenticeship.status == "active",
        )
        .all()
    )
    return len({s.apprentice_id for s in active_ships})


def _count_graduated_in_years(db: Session, craft_id: int, years: int) -> int:
    cutoff = datetime.utcnow() - timedelta(days=365 * years)
    ships = (
        db.query(models.Apprenticeship)
        .filter(
            models.Apprenticeship.craft_id == craft_id,
            models.Apprenticeship.status == "graduated",
            models.Apprenticeship.end_date >= cutoff,
        )
        .all()
    )
    return len({s.apprentice_id for s in ships})


def _lineage_info(db: Session, craft_id: int) -> Tuple[int, bool, int]:
    artisans = get_artisans_by_craft(db, craft_id)
    if not artisans:
        return 0, False, 0
    max_gen = compute_true_max_generation(db, craft_id)
    lineage_tree_artisans = set()

    def collect_artisans_at_depth(artisan_id: int, target_depth: int, visited: set, current_depth: int = 1):
        if artisan_id in visited:
            return
        visited.add(artisan_id)
        if current_depth == target_depth:
            lineage_tree_artisans.add(artisan_id)
            return
        if current_depth > target_depth:
            return
        ships = (
            db.query(models.Apprenticeship)
            .filter(
                models.Apprenticeship.master_id == artisan_id,
                models.Apprenticeship.craft_id == craft_id,
            )
            .all()
        )
        for ship in ships:
            collect_artisans_at_depth(ship.apprentice_id, target_depth, visited, current_depth + 1)

    roots = get_root_artisans(db, craft_id)
    for root in roots:
        collect_artisans_at_depth(root.id, max_gen, set(), 1)

    youngest_gen_artisans = [a for a in artisans if a.id in lineage_tree_artisans]
    if not youngest_gen_artisans:
        youngest_gen_artisans = artisans

    active_masters = 0
    has_next_gen = False
    for a in youngest_gen_artisans:
        ships_as_master = (
            db.query(models.Apprenticeship)
            .filter(
                models.Apprenticeship.master_id == a.id,
                models.Apprenticeship.craft_id == craft_id,
                models.Apprenticeship.status == "active",
            )
            .all()
        )
        if ships_as_master:
            active_masters += 1
            has_next_gen = True
    if not has_next_gen:
        for a in artisans:
            ships_as_master = (
                db.query(models.Apprenticeship)
                .filter(
                    models.Apprenticeship.master_id == a.id,
                    models.Apprenticeship.craft_id == craft_id,
                    models.Apprenticeship.status == "active",
                )
                .all()
            )
            if ships_as_master:
                has_next_gen = True
                break
    return max_gen, has_next_gen, active_masters


def _works_activity(db: Session, craft_id: int, years: int = 3) -> Tuple[int, int, Optional[float]]:
    cutoff = datetime.utcnow() - timedelta(days=365 * years)
    works = (
        db.query(models.Work)
        .filter(
            models.Work.craft_id == craft_id,
            models.Work.created_at >= cutoff,
        )
        .all()
    )
    total = len(works)
    assessed_count = 0
    scores = []
    for w in works:
        if w.assessments:
            assessed_count += 1
            latest = w.assessments[-1]
            sc = resolve_score_from_grade(latest.grade, latest.score)
            scores.append(sc)
    avg = round(sum(scores) / len(scores), 2) if scores else None
    return total, assessed_count, avg


def compute_heritage_health(db: Session, craft_id: int) -> schemas.HeritageHealth:
    craft = get_craft(db, craft_id)
    artisans = get_artisans_by_craft(db, craft_id)
    total_artisans = len(artisans)

    active_apps = _count_active_apprentices(db, craft_id)
    grad_5y = _count_graduated_in_years(db, craft_id, 5)
    grad_3y = _count_graduated_in_years(db, craft_id, 3)
    max_gen, has_next_gen, youngest_active = _lineage_info(db, craft_id)
    works_3y, assessed_3y, works_avg_3y = _works_activity(db, craft_id, 3)

    dims = []
    warning_reasons = []
    suggestions = []

    score_active = 0.0
    if active_apps >= 5:
        score_active = 30.0
    elif active_apps >= 3:
        score_active = 22.0
    elif active_apps >= 2:
        score_active = 15.0
    elif active_apps >= 1:
        score_active = 8.0
    else:
        score_active = 0.0
        warning_reasons.append(f"当前无在传徒弟（{active_apps}人），传承链面临断裂风险")
    dims.append(schemas.HeritageHealthDimension(
        dimension="active_apprentices",
        dimension_name="在传徒弟数",
        score=score_active,
        weight=0.30,
        weighted_score=round(score_active * 0.30, 2),
        detail=f"当前活跃徒弟 {active_apps} 人（基准：≥5人满分30）",
    ))
    if active_apps < 2:
        suggestions.append("尽快扩大收徒规模，至少保持2名以上在传徒弟")

    score_grad = 0.0
    if grad_5y >= 5:
        score_grad = 25.0
    elif grad_5y >= 3:
        score_grad = 18.0
    elif grad_5y >= 2:
        score_grad = 12.0
    elif grad_5y >= 1:
        score_grad = 6.0
    else:
        score_grad = 0.0
        warning_reasons.append(f"近5年出师人数为 {grad_5y}，新鲜血液补充不足")
    dims.append(schemas.HeritageHealthDimension(
        dimension="graduation_rate",
        dimension_name="近年出师人数",
        score=score_grad,
        weight=0.25,
        weighted_score=round(score_grad * 0.25, 2),
        detail=f"近5年出师 {grad_5y} 人，近3年 {grad_3y} 人（基准：≥5人满分25）",
    ))
    if grad_5y < 2:
        suggestions.append("加速在传徒弟的进阶考核，促成年青一代早日出师")

    score_lineage = 0.0
    if max_gen >= 5 and youngest_active >= 1:
        score_lineage = 25.0
    elif max_gen >= 3 and has_next_gen:
        score_lineage = 18.0
    elif max_gen >= 2 and has_next_gen:
        score_lineage = 12.0
    elif has_next_gen:
        score_lineage = 6.0
    else:
        score_lineage = 0.0
        warning_reasons.append(f"谱系代际仅 {max_gen} 代且无新一代收徒迹象，代际传承可能中断")
    dims.append(schemas.HeritageHealthDimension(
        dimension="lineage_continuity",
        dimension_name="谱系延续性",
        score=score_lineage,
        weight=0.25,
        weighted_score=round(score_lineage * 0.25, 2),
        detail=f"最末代为第 {max_gen} 代，末代在收徒的师傅 {youngest_active} 人，有后继传承：{'是' if has_next_gen else '否'}",
    ))
    if not has_next_gen:
        suggestions.append("鼓励最末代传承人收徒传艺，避免谱系断层")

    score_works = 0.0
    avg_factor = (works_avg_3y or 0) / 100.0
    assess_ratio = assessed_3y / works_3y if works_3y > 0 else 0.0
    if works_3y >= 10 and assess_ratio >= 0.7 and avg_factor >= 0.7:
        score_works = 20.0
    elif works_3y >= 5 and assess_ratio >= 0.5:
        score_works = 13.0
    elif works_3y >= 2:
        score_works = 7.0
    elif works_3y >= 1:
        score_works = 3.0
    else:
        score_works = 0.0
        warning_reasons.append("近3年无新作品产出，技艺实践活跃度极低")
    dims.append(schemas.HeritageHealthDimension(
        dimension="works_activity",
        dimension_name="作品实践活跃度",
        score=score_works,
        weight=0.20,
        weighted_score=round(score_works * 0.20, 2),
        detail=f"近3年作品 {works_3y} 件，已评定 {assessed_3y} 件，作品平均分 {works_avg_3y if works_avg_3y else 'N/A'}",
    ))
    if works_3y < 3:
        suggestions.append("组织师徒多做实操作品，定期开展作品评定交流")

    total = round(sum(d.weighted_score for d in dims), 2)

    if total >= 80:
        level = "兴盛"
    elif total >= WATCHLIST_THRESHOLD:
        level = "良好"
    elif total >= ENDANGERED_THRESHOLD:
        level = "关注"
    elif total >= 20:
        level = "濒危"
    else:
        level = "极度濒危"

    is_endangered = total < ENDANGERED_THRESHOLD

    if total_artisans <= 1:
        warning_reasons.insert(0, f"全技艺仅 {total_artisans} 名传承人，人丁单薄")
        suggestions.insert(0, "紧急招募新学徒，扩大传承人基数")

    if craft:
        craft_name = craft.name
    else:
        craft_name = "未知技艺"

    return schemas.HeritageHealth(
        craft_id=craft_id,
        craft_name=craft_name,
        total_score=total,
        health_level=level,
        is_endangered=is_endangered,
        dimensions=dims,
        warning_reasons=warning_reasons,
        suggestions=suggestions,
        active_apprentices=active_apps,
        recent_graduated_5y=grad_5y,
        recent_graduated_3y=grad_3y,
        lineage_has_next_gen=has_next_gen,
        youngest_generation=max_gen,
        youngest_gen_active_masters=youngest_active,
        assessed_at=datetime.utcnow(),
    )


def get_endangered_alert_list(db: Session, threshold: float = WATCHLIST_THRESHOLD) -> schemas.EndangeredAlertList:
    crafts = get_crafts(db)
    health_list = []
    for craft in crafts:
        h = compute_heritage_health(db, craft.id)
        health_list.append(h)

    sorted_list = sorted(health_list, key=lambda x: x.total_score)
    alerts = []
    rank = 1
    endangered_count = 0
    watchlist_count = 0
    healthy_count = 0
    for h in sorted_list:
        if h.total_score < threshold:
            if h.is_endangered:
                endangered_count += 1
            else:
                watchlist_count += 1
            artisans = get_artisans_by_craft(db, h.craft_id)
            alerts.append(schemas.EndangeredAlert(
                rank=rank,
                craft_id=h.craft_id,
                craft_name=h.craft_name,
                health_score=h.total_score,
                health_level=h.health_level,
                active_apprentices=h.active_apprentices,
                recent_graduated=h.recent_graduated_3y,
                total_artisans=len(artisans),
                max_generation=h.youngest_generation,
                warning_reasons=h.warning_reasons,
                suggestions=h.suggestions,
            ))
            rank += 1
        else:
            healthy_count += 1
    return schemas.EndangeredAlertList(
        generated_at=datetime.utcnow(),
        threshold=threshold,
        endangered_count=endangered_count,
        watchlist_count=watchlist_count,
        healthy_count=healthy_count,
        alerts=alerts,
    )
