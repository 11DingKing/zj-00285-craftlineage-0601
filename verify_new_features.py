import requests, json

BASE = "http://localhost:8000"
P = lambda d: print(json.dumps(d, ensure_ascii=False, indent=2))

sep = "=" * 60
print(sep)
print("TEST 1: 濒危预警名单（含3门技艺的排名）")
print(sep)
r = requests.get(f"{BASE}/crafts/endangered").json()
print(f"阈值: {r['threshold']}  濒危: {r['endangered_count']}  关注: {r['watchlist_count']}  健康: {r['healthy_count']}")
for a in r['alerts']:
    print(f"  #{a['rank']} {a['craft_name']:8s} 分数={a['health_score']:6.2f} 等级={a['health_level']:6s} 在传徒={a['active_apprentices']} 近3年出师={a['recent_graduated']} 总人数={a['total_artisans']}")
    if a['warning_reasons']:
        for w in a['warning_reasons'][:2]:
            print(f"       ⚠ {w}")

print("\n" + sep)
print("TEST 2: 传承健康度 4维详情 （锔瓷1、金缮2、古籍修复3）")
print(sep)
for cid in (1, 2, 3):
    h = requests.get(f"{BASE}/crafts/{cid}/health").json()
    print(f"\n【{h['craft_name']}】 总分 {h['total_score']}  等级：{h['health_level']}  濒危：{h['is_endangered']}")
    for d in h['dimensions']:
        bar = "█" * int(d['weighted_score'] / d['weight']) if d['weight'] > 0 else ""
        print(f"   {d['dimension_name']:10s}: {d['score']:5.1f}×{d['weight']} = {d['weighted_score']:5.2f}  {bar}")
        print(f"              {d['detail']}")

print("\n" + sep)
print("TEST 3: 等级评分规则")
print(sep)
for r in requests.get(f"{BASE}/grade-rules").json():
    print(f"   {r['grade']:>6s}  {r['score_min']:3d} ~ {r['score_max']:<3d}分  {r['description']}")

print("\n" + sep)
print("TEST 4a: 张木匠（ship_id=5） 入门考核明细 → 预期已达标")
print(sep)
d = requests.get(f"{BASE}/apprenticeships/5/assessment-detail").json()
print(f"   阶段: {d['stage_name']}   需作品数: {d['required_works']}  已提交: {d['submitted_works']}  已评定: {d['assessed_works']}")
print(f"   作品平均分: {d['works_avg_score']}   折算考核成绩: {d['exam_score']}   作品数达标: {d['required_works_met']}   可进阶: {d['can_advance']}")
for w in d['works']:
    g = w['assessments'][0]
    print(f"     - {w['title']}  [{g['grade']} {g['score']}分]  {g['comment'][:30]}")

print("\n" + sep)
print("TEST 4b: 张木匠 正式进阶考核（预期通过→进入学徒阶段）")
print(sep)
payload = {"apprenticeship_id": 5, "assessor_id": 2}
r = requests.post(f"{BASE}/apprenticeships/5/assess-formal", json=payload)
p = r.json()
print(f"   HTTP {r.status_code}")
print(f"   考核结果 stage_id={p['stage_id']} status={p['status']} exam_score={p['exam_score']} req_met={p['required_works_met']} completed_at={p['completed_at']}")
ps = requests.get(f"{BASE}/apprenticeships/5/progress").json()
print(f"   完整进度:")
for pr in ps:
    print(f"      stage_id={pr['stage_id']} status={pr['status']:11s} exam={pr['exam_score']} req_met={pr['required_works_met']} completed_at={pr['completed_at']}")
d2 = requests.get(f"{BASE}/apprenticeships/5/assessment-detail").json()
print(f"   进阶后当前阶段: {d2['stage_name']} 需作品数: {d2['required_works']} 提交: {d2['submitted_works']}")

print("\n" + sep)
print("TEST 5a: 苏浣砂（ship_id=12） 入门考核明细 → 预期已达标")
print(sep)
d = requests.get(f"{BASE}/apprenticeships/12/assessment-detail").json()
print(f"   阶段: {d['stage_name']}   需作品数: {d['required_works']}  已提交: {d['submitted_works']}  已评定: {d['assessed_works']}")
print(f"   作品平均分: {d['works_avg_score']}   折算考核成绩: {d['exam_score']}   作品数达标: {d['required_works_met']}   可进阶: {d['can_advance']}")

print("\n" + sep)
print("TEST 5b: 赵青瓷（ship_id=7） 入门考核明细 → 预期未达标（0件作品）")
print(sep)
d = requests.get(f"{BASE}/apprenticeships/7/assessment-detail").json()
print(f"   阶段: {d['stage_name']}   需作品数: {d['required_works']}  已提交: {d['submitted_works']}")
print(f"   折算考核成绩: {d['exam_score']}   作品数达标: {d['required_works_met']}   可进阶: {d['can_advance']}")
payload = {"apprenticeship_id": 7, "assessor_id": 2}
r = requests.post(f"{BASE}/apprenticeships/7/assess-formal", json=payload)
print(f"   正式考核(预期失败) HTTP {r.status_code} {r.json().get('detail','')}")
print(f"   force_pass=true 特批通过: ", end="")
payload["force_pass"] = True
r = requests.post(f"{BASE}/apprenticeships/7/assess-formal", json=payload)
p = r.json()
print(f"HTTP {r.status_code} stage_id={p['stage_id']} status={p['status']} exam_score={p['exam_score']} req_met={p['required_works_met']}")

print("\n" + sep)
print("TEST 6: 联动统计 - 每门技艺 stats + health 对照")
print(sep)
for cid in (1, 2, 3):
    s = requests.get(f"{BASE}/crafts/{cid}/stats").json()
    h = requests.get(f"{BASE}/crafts/{cid}/health").json()
    print(f"【{s['craft_name']}】 stats→总人数{s['total_artisans']}活跃徒{s['active_apprentices']}出师{s['graduated_count']}代际{s['max_generation']}  health→{h['total_score']}分 {h['health_level']}")

print("\n" + sep)
print("✅ 全部测试完成")
print(sep)
