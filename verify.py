import json
import urllib.request
import urllib.error

BASE = "http://127.0.0.1:8000"


def http_get(path):
    try:
        with urllib.request.urlopen(BASE + path, timeout=5) as resp:
            data = resp.read().decode("utf-8")
            return resp.status, json.loads(data)
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8"))
    except Exception as e:
        return None, str(e)


def main():
    print("=" * 60)
    print("  传统修复技艺师徒传习服务端 - 接口验证")
    print("=" * 60)

    print("\n【1】根路径")
    code, data = http_get("/")
    print(f"  状态: {code}")
    print(f"  结果: {json.dumps(data, ensure_ascii=False)}")

    print("\n【2】技艺列表")
    code, data = http_get("/crafts/")
    print(f"  状态: {code}")
    print(f"  技艺数量: {len(data)}")
    for c in data:
        print(f"    - [{c['id']}] {c['name']} ({c['code']})")

    print("\n【3】锔瓷(技艺1)详情 - 含传习阶段")
    code, data = http_get("/crafts/1")
    print(f"  状态: {code}")
    print(f"  名称: {data['name']}")
    print(f"  源流简介: {data['origin_intro'][:60]}...")
    print(f"  传习阶段数: {len(data['stages'])}")
    for s in data["stages"]:
        reqs = ", ".join(r["subject_name"] for r in s["requirements"])
        print(f"    - 阶段{s['order_index']} [{s['name']}] 作品要求:{s['required_works']}件 课目: {reqs}")

    print("\n【4】传承人列表(按技艺筛选 - 锔瓷)")
    code, data = http_get("/artisans/?craft_id=1")
    print(f"  状态: {code}")
    print(f"  锔瓷传承人数量: {len(data)}")
    for a in data:
        rep = " ★代表性传承人" if a["is_representative"] else ""
        print(f"    - 第{a['generation']}代 {a['name']} [{a['title']}]{rep}")

    print("\n【5】师徒关系列表(师父ID=1 陈敬之)")
    code, data = http_get("/apprenticeships/?master_id=1")
    print(f"  状态: {code}")
    for s in data:
        print(f"    - 师父 {s['master']['name']} → 徒弟 {s['apprentice']['name']} [{s['status']}]")

    print("\n【6】锔瓷传承谱系树")
    code, data = http_get("/crafts/1/lineage")
    print(f"  状态: {code}")

    def print_tree(nodes, indent=0):
        for n in nodes:
            prefix = "  " * indent
            status = f" ({n['status']})" if n.get("status") else ""
            star = " ★" if n["is_representative"] else ""
            print(f"  {prefix}└─ 第{n['generation']}代 {n['name']}{star}{status}")
            if n["apprentices"]:
                print_tree(n["apprentices"], indent + 1)

    print_tree(data)

    print("\n【7】锔瓷统计数据")
    code, data = http_get("/crafts/1/stats")
    print(f"  状态: {code}")
    print(f"    技艺名称: {data['craft_name']}")
    print(f"    在传徒弟数: {data['active_apprentices']}")
    print(f"    出师人数: {data['graduated_count']}")
    print(f"    谱系代际深度: {data['max_generation']} 代")
    print(f"    传承人总数: {data['total_artisans']}")

    print("\n【8】金缮传承谱系树")
    code, data = http_get("/crafts/2/lineage")
    print(f"  状态: {code}")
    print_tree(data)

    print("\n【9】全门类统计概览")
    code, data = http_get("/stats/")
    print(f"  状态: {code}")
    for s in data:
        print(f"    {s['craft_name']}: 在传{s['active_apprentices']}人 / 出师{s['graduated_count']}人 / {s['max_generation']}代 / 共{s['total_artisans']}位传承人")

    print("\n【10】传习作品列表(锔瓷)")
    code, data = http_get("/works/?craft_id=1")
    print(f"  状态: {code}")
    for w in data:
        grades = ", ".join(a["grade"] for a in w["assessments"]) if w["assessments"] else "未评定"
        print(f"    - 《{w['title']}》作者:{w['artisan']['name']} 评定: {grades}")

    print("\n" + "=" * 60)
    print("  接口验证全部完成！")
    print("  文档地址: http://127.0.0.1:8000/docs")
    print("=" * 60)


if __name__ == "__main__":
    main()
