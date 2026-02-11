#!/usr/bin/env python3
"""clusters.yaml + safety_gate_questions.yaml → safety_gate.ttl 생성.

온톨로지의 SymptomCluster/SafetyGateQuestion 클래스 인스턴스를 RDF로 생성.
"""
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
CLUSTERS_PATH = ROOT / "data" / "clusters.yaml"
QUESTIONS_PATH = ROOT / "data" / "safety_gate_questions.yaml"
OUT_PATH = ROOT / "data" / "ttl" / "safety_gate.ttl"

# disease_id → slug (generate_profiles.py DATA 기준)
ID_TO_SLUG = {
    1: "DryEye", 2: "Blepharitis", 3: "AllergicConj", 4: "BacterialConj",
    5: "Abrasion", 6: "CornealFB", 7: "Keratitis", 8: "HSV", 9: "Uveitis",
    10: "Episcleritis", 11: "Scleritis", 12: "AACG", 13: "OAG", 14: "Cataract",
    15: "AMD", 16: "DR", 17: "DME", 18: "RD", 19: "PVD", 20: "RVO",
    21: "RAO", 22: "ON", 23: "TED", 24: "Keratoconus", 25: "Pterygium",
    26: "Stye", 27: "Chalazion", 28: "TearDuct", 29: "ERM", 30: "MH",
}


def main():
    clusters_data = yaml.safe_load(CLUSTERS_PATH.read_text(encoding="utf-8"))
    questions_data = yaml.safe_load(QUESTIONS_PATH.read_text(encoding="utf-8"))

    buf = [
        "@prefix :    <http://example.org/oph#> .",
        "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .",
        "",
        "###############################################################",
        "# SymptomCluster instances (5 top-level + 12 sub-clusters)",
        "###############################################################",
        "",
    ]

    # question_id → cluster_id 역매핑 (나중에 hasQuestion 연결용)
    cluster_questions: dict[str, list[str]] = {}
    for q in questions_data.get("questions", []):
        cid = q["cluster_id"]
        cluster_questions.setdefault(cid, []).append(q["q_id"])

    # 클러스터 생성
    for top_key, top in clusters_data.get("clusters", {}).items():
        top_id = top["id"]
        label_ko = top["label_ko"]
        label_en = top["label_en"]
        routing = top.get("routing_if_any_yes", "ROUTINE")
        sub_ids = list(top.get("sub_clusters", {}).keys())

        sub_links = ", ".join(f":Cluster_{s}" for s in sub_ids)
        buf.append(
            f":Cluster_{top_id} a :SymptomCluster ;"
        )
        buf.append(f'    :labelKo "{label_ko}" ;')
        buf.append(f'    :labelEn "{label_en}" ;')
        buf.append(f"    :routingLevel :{routing} ;")
        if sub_links:
            buf.append(f"    :hasSubCluster {sub_links} ;")
        # top-level에 직접 연결된 질문은 없고 sub에 연결
        buf.append("    .")
        buf.append("")

        for sub_key, sub in top.get("sub_clusters", {}).items():
            sub_id = sub["id"]
            sub_label_ko = sub["label_ko"]
            sub_label_en = sub["label_en"]
            sub_routing = sub.get("routing_if_any_yes", "ROUTINE")
            member_tokens = sub.get("member_tokens", [])
            q_ids = cluster_questions.get(sub_id, [])

            buf.append(f":Cluster_{sub_id} a :SymptomCluster ;")
            buf.append(f'    :labelKo "{sub_label_ko}" ;')
            buf.append(f'    :labelEn "{sub_label_en}" ;')
            buf.append(f"    :routingLevel :{sub_routing} ;")
            if q_ids:
                q_links = ", ".join(f":SGQ_{qid}" for qid in q_ids)
                buf.append(f"    :hasQuestion {q_links} ;")
            buf.append("    .")
            buf.append("")

    buf.append("###############################################################")
    buf.append("# SafetyGateQuestion instances")
    buf.append("###############################################################")
    buf.append("")

    for q in questions_data.get("questions", []):
        q_id = q["q_id"]
        text = q["text_ko"]
        disease_ids = q.get("if_yes_risk_diseases", [])
        ref_ids = q.get("reference_ids", [])

        disease_links = ", ".join(
            f":Disease_{ID_TO_SLUG[d]}" for d in disease_ids if d in ID_TO_SLUG
        )
        ref_links = ", ".join(f":Ref_{r}" for r in ref_ids)

        buf.append(f":SGQ_{q_id} a :SafetyGateQuestion ;")
        buf.append(f'    :questionText "{text}" ;')
        if disease_links:
            buf.append(f"    :ifYesRiskDisease {disease_links} ;")
        if ref_links:
            buf.append(f"    :hasReference {ref_links} ;")
        buf.append("    .")
        buf.append("")

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text("\n".join(buf), encoding="utf-8")
    print("Wrote", OUT_PATH)


if __name__ == "__main__":
    main()
