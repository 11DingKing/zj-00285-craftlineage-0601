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
    print("  出师认证自动生成 - 完整流程验证")
    print("=" * 70)

    ship_id = 5  # 张木匠的师徒关系
    master_id = 2  # 陈守仁（师傅）
    apprentice_name = "张木匠"

    print(f"\n徒弟: {apprentice_name} (师徒关系ID: {ship_id})")
    print(f"师傅: 陈守仁 (ID: {master_id})")

    print("\n【1】当前进度状态")
    code, progress_list = http_get(f"/apprenticeships/{ship_id}/progress")
    for p in progress_list:
        print(f"  - 阶段{p['stage_id']}: {p['status']} (成绩: {p.get('exam_score', '无')})")

    print("\n【2】当前阶段考核明细")
    code, detail = http_get(f"/apprenticeships/{ship_id}/assessment-detail")
    print(f"  阶段: {detail['stage_name']}")
    print(f"  作品达标: {detail['required_works_met']}")
    print(f"  课目达标: {detail['course_progress']['all_required_completed'] if detail.get('course_progress') else 'N/A'}")
    print(f"  考核成绩: {detail['exam_score']}")
    print(f"  可进阶: {detail['can_advance']}")

    if not detail["can_advance"]:
        print("\n【3】因条件不满足，直接使用 force_pass 特批通过入门阶段")
        req_data = {
            "apprenticeship_id": ship_id,
            "assessor_id": master_id,
            "force_pass": True,
            "comment": "特批通过入门考核"
        }
        code, result = http_post(f"/apprenticeships/{ship_id}/assess-formal", req_data)
        print(f"  状态: {code}")
        if code == 200:
            print(f"  ✓ 入门阶段考核完成，状态: {result['status']}")
        else:
            print(f"  ✗ 失败: {result.get('detail', result)}")
            return
    else:
        print("\n【3】正式考核通过入门阶段")
        req_data = {
            "apprenticeship_id": ship_id,
            "assessor_id": master_id,
            "force_pass": False,
        }
        code, result = http_post(f"/apprenticeships/{ship_id}/assess-formal", req_data)
        print(f"  状态: {code}")
        if code == 200:
            print(f"  ✓ 入门阶段考核完成，状态: {result['status']}")
        else:
            print(f"  ✗ 失败: {result.get('detail', result)}")
            return

    print("\n【4】查看当前进度（应进入学徒阶段）")
    code, progress_list = http_get(f"/apprenticeships/{ship_id}/progress")
    for p in progress_list:
        stage_name = "入门" if "入门" in str(p.get("stage_id", "")) else f"阶段{p['stage_id']}"
        print(f"  - 阶段{p['stage_id']}: {p['status']} (成绩: {p.get('exam_score', '无')})")

    print("\n【5】快速通过学徒和出师阶段（force_pass），直达出师")
    for i in range(2):
        code, detail = http_get(f"/apprenticeships/{ship_id}/assessment-detail")
        if detail:
            print(f"  当前阶段: {detail['stage_name']}")
        req_data = {
            "apprenticeship_id": ship_id,
            "assessor_id": master_id,
            "force_pass": True,
            "comment": "快速验证流程 - 特批通过"
        }
        code, result = http_post(f"/apprenticeships/{ship_id}/assess-formal", req_data)
        if code == 200:
            print(f"  ✓ 完成阶段考核")
        else:
            print(f"  ✗ 失败: {result.get('detail', result)}")

    print("\n【6】查看师徒关系状态（应为 graduated）")
    code, ship = http_get(f"/apprenticeships/{ship_id}")
    print(f"  状态: {ship['status']}")
    print(f"  结束日期: {ship.get('end_date', 'N/A')}")

    print("\n【7】查看是否自动生成出师认证")
    code, cert = http_get(f"/apprenticeships/{ship_id}/certificate")
    if code == 200:
        print(f"  ✓ 出师认证已自动生成！")
        print(f"  证书编号: {cert['certificate_no']}")
        print(f"  代际: 第{cert['generation']}代")
        print(f"  综合成绩: {cert.get('overall_score', 'N/A')}")
        print(f"  签发日期: {cert['issued_at'][:10]}")
        cert_no = cert["certificate_no"]
    else:
        print(f"  ✗ 未生成证书: {cert.get('detail', cert)}")
        cert_no = None

    if cert_no:
        print(f"\n【8】凭证书编号查询完整信息 - {cert_no}")
        code, detail = http_get(f"/certificates/{cert_no}")
        if code == 200:
            print(f"  ✓ 查询成功")
            print(f"  传承人: {detail['artisan_name']} ({detail['artisan_title']})")
            print(f"  技艺: {detail['craft_name']}")
            print(f"  恩师: {detail['master_name']}")
            print(f"  代际: 第{detail['generation']}代")
            print(f"  传承谱系:")
            for node in detail["lineage_chain"]:
                star = " ★" if node["is_representative"] else ""
                print(f"    第{node['generation']}代 {node['name']}{star}")
            print(f"  阶段考核记录:")
            for sr in detail["stage_records"]:
                score = sr.get("exam_score", "无")
                print(f"    - {sr['stage_name']}: {sr['status']}, 成绩: {score}")
            print(f"  考核作品数: {len(detail['assessed_works'])}件")
            for w in detail["assessed_works"]:
                grades = ", ".join(a["grade"] for a in w["assessments"])
                print(f"    - 《{w['title']}》评定: {grades}")
        else:
            print(f"  ✗ 查询失败: {detail.get('detail', detail)}")

    print("\n【9】确认谱系可追溯到祖师")
    if cert_no:
        code, detail = http_get(f"/certificates/{cert_no}")
        if code == 200 and detail.get("lineage_chain"):
            first_gen = detail["lineage_chain"][0]
            last_gen = detail["lineage_chain"][-1]
            print(f"  ✓ 谱系完整，从第{first_gen['generation']}代{first_gen['name']}祖师")
            print(f"    一直到第{last_gen['generation']}代{last_gen['name']}")
            print(f"    共 {len(detail['lineage_chain'])} 代传承")

    print("\n" + "=" * 70)
    print("  出师认证自动生成验证完成！")
    print("=" * 70)


if __name__ == "__main__":
    main()
