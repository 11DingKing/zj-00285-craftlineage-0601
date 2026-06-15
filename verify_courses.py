import json
import urllib.request
import urllib.error

BASE = "http://127.0.0.1:8000"


def http_get(path):
    try:
        with urllib.request.urlopen(BASE + path, timeout=10) as resp:
            data = resp.read().decode("utf-8")
            return resp.status, json.loads(data)
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8"))
    except Exception as e:
        return None, str(e)


def http_post(path, data):
    try:
        req = urllib.request.Request(
            BASE + path,
            data=json.dumps(data).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = resp.read().decode("utf-8")
            return resp.status, json.loads(data)
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8"))
    except Exception as e:
        return None, str(e)


def main():
    print("=" * 70)
    print("  传统修复技艺师徒传习服务端 - 传习课目与出师认证验证")
    print("=" * 70)

    print("\n【1】根路径 - 检查版本和新功能")
    code, data = http_get("/")
    print(f"  状态: {code}")
    print(f"  版本: {data.get('version')}")
    print(f"  新功能:")
    for f in data.get("new_features", []):
        print(f"    - {f}")

    print("\n【2】创建锔瓷课目")
    courses = [
        {"name": "锔瓷工具认知与使用", "code": "JUCI-001", "craft_id": 1, "description": "认识锔瓷的各种工具及其使用方法", "course_type": "theory", "default_hours": 8},
        {"name": "瓷片拼接定位技法", "code": "JUCI-002", "craft_id": 1, "description": "碎瓷片对缝定位与捆扎固定", "course_type": "practical", "default_hours": 16},
        {"name": "金钢钻钻孔技艺", "code": "JUCI-003", "craft_id": 1, "description": "沿裂纹精准钻孔的技法", "course_type": "practical", "default_hours": 24},
        {"name": "锔钉制作与嵌入", "code": "JUCI-004", "craft_id": 1, "description": "锔钉制作与锤击嵌入技术", "course_type": "practical", "default_hours": 32},
        {"name": "补缝打磨工艺", "code": "JUCI-005", "craft_id": 1, "description": "油灰补缝与打磨抛光", "course_type": "practical", "default_hours": 16},
        {"name": "复杂器物修复", "code": "JUCI-006", "craft_id": 1, "description": "多碎片、贵重器物的综合修复", "course_type": "comprehensive", "default_hours": 40},
        {"name": "锔钉艺术化设计", "code": "JUCI-007", "craft_id": 1, "description": "锔钉排列成图案纹饰的艺术设计", "course_type": "artistic", "default_hours": 20},
    ]
    created_courses = []
    for c in courses:
        code, data = http_post("/courses/", c)
        if code == 200:
            created_courses.append(data)
            print(f"  ✓ 创建课目: [{data['code']}] {data['name']} ({data['default_hours']}课时)")
        else:
            print(f"  ✗ 失败: {data.get('detail', data)}")

    print("\n【3】查看锔瓷课目列表")
    code, data = http_get("/crafts/1/courses/")
    print(f"  状态: {code}")
    print(f"  锔瓷课目数量: {len(data)}")
    for c in data:
        print(f"    - [{c['code']}] {c['name']} ({c['default_hours']}课时, {c['course_type']})")

    print("\n【4】为入门阶段配置课目计划")
    stage_1_courses = [
        {"course_id": created_courses[0]["id"], "order_index": 1, "hours_required": 8, "practical_requirements": "能独立识别和正确使用所有基础工具", "is_required": True, "min_practical_works": 1},
        {"course_id": created_courses[1]["id"], "order_index": 2, "hours_required": 16, "practical_requirements": "完成5块以上碎瓷片的拼接定位", "is_required": True, "min_practical_works": 2},
    ]
    stage_course_ids = []
    for sc in stage_1_courses:
        code, data = http_post("/stages/1/courses/", sc)
        if code == 200:
            stage_course_ids.append(data["id"])
            print(f"  ✓ 入门阶段添加课目: {data['course']['name']} ({data['hours_required']}课时)")
        else:
            print(f"  ✗ 失败: {data.get('detail', data)}")

    print("\n【5】为学徒阶段配置课目计划")
    stage_2_courses = [
        {"course_id": created_courses[2]["id"], "order_index": 1, "hours_required": 24, "practical_requirements": "在不同器形上完成20个以上钻孔练习", "is_required": True, "min_practical_works": 3},
        {"course_id": created_courses[3]["id"], "order_index": 2, "hours_required": 32, "practical_requirements": "独立完成3件器物的锔钉嵌入", "is_required": True, "min_practical_works": 3},
        {"course_id": created_courses[4]["id"], "order_index": 3, "hours_required": 16, "practical_requirements": "掌握油灰调配和打磨抛光技法", "is_required": True, "min_practical_works": 2},
    ]
    for sc in stage_2_courses:
        code, data = http_post("/stages/2/courses/", sc)
        if code == 200:
            print(f"  ✓ 学徒阶段添加课目: {data['course']['name']} ({data['hours_required']}课时)")
        else:
            print(f"  ✗ 失败: {data.get('detail', data)}")

    print("\n【6】为出师阶段配置课目计划")
    stage_3_courses = [
        {"course_id": created_courses[5]["id"], "order_index": 1, "hours_required": 40, "practical_requirements": "独立完成3件以上复杂器物修复", "is_required": True, "min_practical_works": 3},
        {"course_id": created_courses[6]["id"], "order_index": 2, "hours_required": 20, "practical_requirements": "完成2件具有艺术设计的锔瓷作品", "is_required": True, "min_practical_works": 2},
    ]
    for sc in stage_3_courses:
        code, data = http_post("/stages/3/courses/", sc)
        if code == 200:
            print(f"  ✓ 出师阶段添加课目: {data['course']['name']} ({data['hours_required']}课时)")
        else:
            print(f"  ✗ 失败: {data.get('detail', data)}")

    print("\n【7】查看锔瓷全阶段课目计划")
    code, data = http_get("/crafts/1/stages-with-courses/")
    print(f"  状态: {code}")
    for s in data:
        print(f"  阶段{s['order_index']}: {s['name']} (需{s['required_works']}件作品)")
        print(f"    课目计划:")
        for sc in s["stage_courses"]:
            req_tag = "必修" if sc["is_required"] else "选修"
            print(f"      - [{req_tag}] {sc['course']['name']} ({sc['hours_required']}课时, 需{sc['min_practical_works']}件实操作品)")

    print("\n【8】张木匠(在传徒弟)入门阶段课目进度")
    code, data = http_get("/apprenticeships/5/course-progress/")
    print(f"  状态: {code}")
    print(f"  阶段: {data['stage_name']}")
    print(f"  课目进度: {data['completed_courses']}/{data['required_courses']} 必修完成")
    print(f"  课时进度: {data['total_hours_completed']}/{data['total_hours_required']} 课时")
    print(f"  全部必修完成: {data['all_required_completed']}")
    for item in data["progress_items"]:
        print(f"    - {item['course_name']}: {item['status']} (课时{item['hours_completed']}/{item['hours_required']}, 作品{item['completed_works']}/{item['min_practical_works']})")

    print("\n【9】张木匠入门考核明细（含课目进度检查）")
    code, data = http_get("/apprenticeships/5/assessment-detail/")
    print(f"  状态: {code}")
    print(f"  阶段: {data['stage_name']}")
    print(f"  作品数量: {data['submitted_works']}/{data['required_works']}")
    print(f"  考核成绩: {data['exam_score']}")
    print(f"  作品达标: {data['required_works_met']}")
    if data.get("course_progress"):
        cp = data["course_progress"]
        print(f"  课目完成: {cp['completed_courses']}/{cp['required_courses']} 必修")
        print(f"  课目全部达标: {cp['all_required_completed']}")
    print(f"  是否可进阶: {data['can_advance']}")
    if not data["can_advance"]:
        print("  ⚠️  因课目未修完，暂时卡住不能进阶")

    print("\n【10】师傅给张木匠记录教学 - 工具认知课")
    record1 = {
        "apprenticeship_id": 5,
        "stage_course_id": stage_course_ids[0],
        "teacher_id": 2,
        "content_summary": "讲解锔瓷工具的种类、用途和使用注意事项，演示金刚钻的握持方法",
        "hours_taught": 4,
        "apprentice_status": "taught",
        "performance_note": "徒弟接受良好，对工具很感兴趣",
    }
    code, data = http_post("/teaching-records/", record1)
    if code == 200:
        print(f"  ✓ 记录成功: 教学{data['hours_taught']}课时, 状态: {data['apprentice_status']}")
    else:
        print(f"  ✗ 失败: {data.get('detail', data)}")

    print("\n【11】师傅给张木匠记录教学 - 工具认知课（续）")
    record2 = {
        "apprenticeship_id": 5,
        "stage_course_id": stage_course_ids[0],
        "teacher_id": 2,
        "content_summary": "实践操作各种工具，练习金刚钻钻孔基本功",
        "hours_taught": 4,
        "apprentice_status": "mastered",
        "performance_note": "已能正确使用所有工具，钻孔手感初步建立",
    }
    code, data = http_post("/teaching-records/", record2)
    if code == 200:
        print(f"  ✓ 记录成功: 教学{data['hours_taught']}课时, 状态: {data['apprentice_status']}")
    else:
        print(f"  ✗ 失败: {data.get('detail', data)}")

    print("\n【12】师傅给张木匠记录教学 - 拼接定位课")
    record3 = {
        "apprenticeship_id": 5,
        "stage_course_id": stage_course_ids[1],
        "teacher_id": 2,
        "content_summary": "讲解碎瓷片拼接的基本原则和对缝技巧",
        "hours_taught": 8,
        "apprentice_status": "taught",
        "performance_note": "理解了拼接原理，动手能力还需加强",
    }
    code, data = http_post("/teaching-records/", record3)
    if code == 200:
        print(f"  ✓ 记录成功: 教学{data['hours_taught']}课时, 状态: {data['apprentice_status']}")
    else:
        print(f"  ✗ 失败: {data.get('detail', data)}")

    print("\n【13】再次查看张木匠的课目进度")
    code, data = http_get("/apprenticeships/5/course-progress/")
    print(f"  状态: {code}")
    print(f"  课目进度: {data['completed_courses']}/{data['required_courses']} 必修完成")
    print(f"  课时进度: {data['total_hours_completed']}/{data['total_hours_required']} 课时")
    print(f"  全部必修完成: {data['all_required_completed']}")
    for item in data["progress_items"]:
        status_icon = "✓" if item["can_advance"] else "○"
        print(f"    {status_icon} {item['course_name']}: {item['status']} (课时{item['hours_completed']}/{item['hours_required']}, 作品{item['completed_works']}/{item['min_practical_works']})")

    print("\n【14】查看张木匠的教学记录")
    code, data = http_get("/apprenticeships/5/teaching-records/")
    print(f"  状态: {code}")
    print(f"  教学记录数: {len(data)}")
    for r in data:
        print(f"    - {r['taught_date'][:10]} | {r['stage_course']['course']['name']} | {r['hours_taught']}课时 | {r['apprentice_status']}")
        print(f"      内容摘要: {r['content_summary'][:40]}...")

    print("\n【15】补完拼接定位课剩余课时，达到课目要求")
    record4 = {
        "apprenticeship_id": 5,
        "stage_course_id": stage_course_ids[1],
        "teacher_id": 2,
        "content_summary": "实操练习碎瓷片拼接，完成5件练习作品",
        "hours_taught": 8,
        "apprentice_status": "mastered",
        "performance_note": "拼接技术已过关，对缝平整，捆扎牢固",
    }
    code, data = http_post("/teaching-records/", record4)
    if code == 200:
        print(f"  ✓ 记录成功: 教学{data['hours_taught']}课时")

    print("\n【16】再次查看课目进度 - 应全部完成")
    code, data = http_get("/apprenticeships/5/course-progress/")
    print(f"  状态: {code}")
    print(f"  课目进度: {data['completed_courses']}/{data['required_courses']} 必修完成")
    print(f"  全部必修完成: {data['all_required_completed']}")
    for item in data["progress_items"]:
        status_icon = "✓" if item["can_advance"] else "○"
        print(f"    {status_icon} {item['course_name']}: {item['status']}")

    print("\n【17】再次检查考核明细 - 现在应该可以进阶了")
    code, data = http_get("/apprenticeships/5/assessment-detail/")
    print(f"  状态: {code}")
    print(f"  作品达标: {data['required_works_met']}")
    if data.get("course_progress"):
        print(f"  课目达标: {data['course_progress']['all_required_completed']}")
    print(f"  考核成绩: {data['exam_score']}")
    print(f"  是否可进阶: {'✓ 是' if data['can_advance'] else '✗ 否'}")

    print("\n【18】查看陈念祖(已出师)的出师认证")
    code, data = http_get("/apprenticeships/6/certificate/")
    print(f"  状态: {code}")
    if code == 200:
        print(f"  证书编号: {data['certificate_no']}")
        print(f"  传承人: {data['artisan_id']}")
        print(f"  代际: 第{data['generation']}代")
        print(f"  签发日期: {data['issued_at'][:10]}")
        print(f"  综合成绩: {data['overall_score']}")
        cert_no = data["certificate_no"]
    else:
        print(f"  暂无证书: {data.get('detail', data)}")
        cert_no = None

    if cert_no:
        print(f"\n【19】凭证书编号查询详情 - {cert_no}")
        code, data = http_get(f"/certificates/{cert_no}")
        print(f"  状态: {code}")
        if code == 200:
            print(f"  证书编号: {data['certificate_no']}")
            print(f"  传承人: {data['artisan_name']} ({data['artisan_title']})")
            print(f"  所属技艺: {data['craft_name']}")
            print(f"  授业恩师: {data['master_name']}")
            print(f"  传承代际: 第{data['generation']}代")
            print(f"  签发日期: {data['issued_at'][:10]}")
            print(f"  综合成绩: {data['overall_score']}")
            print(f"  传承谱系: {data['lineage_path']}")
            print(f"  谱系链:")
            for node in data["lineage_chain"]:
                star = " ★" if node["is_representative"] else ""
                print(f"    - 第{node['generation']}代 {node['name']}{star} ({node['title']})")
            print(f"  阶段考核记录:")
            for sr in data["stage_records"]:
                score = sr.get("exam_score", "无")
                print(f"    - {sr['stage_name']}: {sr['status']}, 成绩: {score}")
            print(f"  考核作品数: {len(data['assessed_works'])}件")
            for w in data["assessed_works"]:
                grades = ", ".join(a["grade"] for a in w["assessments"])
                print(f"    - 《{w['title']}》评定: {grades}")

    print("\n【20】测试课目未修完时的考核拦截")
    code, data = http_get("/apprenticeships/5/assessment-detail/")
    if not data["can_advance"]:
        print("  ⚠️  课目未修完已成功拦截进阶")
    else:
        print("  ✓ 课目修完后可正常进阶")

    print("\n" + "=" * 70)
    print("  传习课目与出师认证验证完成！")
    print("  文档地址: http://127.0.0.1:8000/docs")
    print("=" * 70)


if __name__ == "__main__":
    main()
