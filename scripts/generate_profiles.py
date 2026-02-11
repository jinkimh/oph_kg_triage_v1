#!/usr/bin/env python3
"""BACKGROUND.md 가중치 표 -> profiles.ttl 생성. NFR-505: hasReference 필수.
v1.1: negative polarity 추가, 빈약 프로파일 보강, RiskFactor 확장."""
from pathlib import Path

# RiskFactor 목록 — profiles.ttl 상단에 선언
RISK_FACTORS = [
    ("ContactLensRisk", "콘택트렌즈 위험", "Contact lens risk"),
    ("DiabetesRisk", "당뇨병 위험", "Diabetes risk"),
    ("AutoimmuneRisk", "자가면역질환 위험", "Autoimmune disease risk"),
    ("ThyroidRisk", "갑상선질환 위험", "Thyroid disease risk"),
    ("TraumaRisk", "외상력", "History of trauma"),
]

# disease_id -> slug, name_ko, name_en, triage, [(finding, weight, polarity, ref_id)]
# polarity: "positive" = 해당 소견이 있으면 이 질환 가능성 UP
#            "negative" = 해당 소견이 있으면 이 질환 가능성 DOWN (감별)
#            "required_absent" = 해당 소견이 없어야 이 질환 (weight 적용은 absent일 때)
DATA = {
    12: ("AACG", "급성 폐쇄각 녹내장", "AACG", "ER_NOW",
        [("PainSevere", 3, "positive", 1), ("Halo", 3, "positive", 1), ("NauseaVom", 3, "positive", 2),
         ("Blur", 2, "positive", 1), ("Redness", 1, "positive", 1), ("Photophobia", 1, "positive", 3)]),
    18: ("RD", "망막박리", "Retinal detachment", "ER_NOW",
        [("Curtain", 3, "positive", 4), ("Flashes", 2, "positive", 5), ("Floaters", 2, "positive", 5),
         ("Blur", 2, "positive", 4), ("PainSevere", 1, "negative", 4)]),
    7: ("Keratitis", "미생물 각막염/각막궤양", "Corneal ulcer", "SAME_DAY",
        [("ContactLensRisk", 3, "positive", 10), ("PainSevere", 2, "positive", 10), ("Photophobia", 2, "positive", 11),
         ("Blur", 2, "positive", 10), ("Discharge", 2, "positive", 10), ("Redness", 1, "positive", 11)]),
    9: ("Uveitis", "포도막염", "Uveitis", "SAME_DAY",
        [("Photophobia", 3, "positive", 12), ("PainSevere", 2, "positive", 13), ("Blur", 2, "positive", 12),
         ("Redness", 2, "positive", 14), ("Floaters", 1, "positive", 12),
         ("Discharge", 1, "negative", 12)]),
    21: ("RAO", "망막동맥폐쇄", "RAO/CRAO", "ER_NOW",
        [("SuddenVisionLoss", 3, "positive", 6), ("PainSevere", 2, "required_absent", 6),
         ("Curtain", 1, "positive", 7),
         ("Floaters", 1, "negative", 6), ("Flashes", 1, "negative", 6)]),
    19: ("PVD", "후유리체박리", "PVD", "URGENT",
        [("Floaters", 3, "positive", 5), ("Flashes", 2, "positive", 5), ("Curtain", 1, "positive", 9),
         ("PainSevere", 1, "negative", 9)]),
    11: ("Scleritis", "공막염", "Scleritis", "SAME_DAY",
        [("PainSevere", 3, "positive", 15), ("Redness", 2, "positive", 16), ("Photophobia", 1, "positive", 17),
         ("Blur", 1, "positive", 15), ("AutoimmuneRisk", 2, "positive", 15)]),
    5: ("Abrasion", "각막 찰과상", "Corneal abrasion", "SAME_DAY",
        [("PainSevere", 3, "positive", 18), ("ForeignBodySensation", 2, "positive", 18), ("Photophobia", 2, "positive", 18),
         ("Tearing", 2, "positive", 18), ("Blur", 1, "positive", 18), ("TraumaRisk", 2, "positive", 18)]),
    6: ("CornealFB", "각막 이물", "Corneal foreign body", "SAME_DAY",
        [("ForeignBodySensation", 3, "positive", 19), ("PainSevere", 2, "positive", 20), ("Photophobia", 2, "positive", 19),
         ("Tearing", 2, "positive", 19), ("Blur", 1, "positive", 21), ("TraumaRisk", 2, "positive", 19)]),
    8: ("HSV", "HSV 각막염", "Herpes simplex keratitis", "SAME_DAY",
        [("PainSevere", 2, "positive", 22), ("Photophobia", 2, "positive", 22), ("Redness", 2, "positive", 22), ("Blur", 2, "positive", 22)]),
    14: ("Cataract", "백내장", "Cataract", "ROUTINE",
        [("Blur", 3, "positive", 23), ("Glare", 3, "positive", 23), ("Halo", 2, "positive", 23), ("NightWorse", 2, "positive", 23),
         ("PainSevere", 2, "negative", 23)]),
    15: ("AMD", "AMD", "AMD", "URGENT",
        [("Distortion", 3, "positive", 24), ("CentralScotoma", 2, "positive", 24), ("Blur", 2, "positive", 24),
         ("PainSevere", 1, "negative", 24)]),
    17: ("DME", "당뇨황반부종", "DME", "URGENT",
        [("Blur", 3, "positive", 25), ("Distortion", 2, "positive", 26), ("DiabetesRisk", 3, "positive", 25)]),
    29: ("ERM", "황반주름/망막앞막", "ERM", "URGENT",
        [("Distortion", 3, "positive", 28), ("Blur", 2, "positive", 28),
         ("PainSevere", 1, "negative", 28)]),
    30: ("MH", "황반원공", "Macular hole", "URGENT",
        [("CentralScotoma", 3, "positive", 29), ("Distortion", 2, "positive", 29), ("Blur", 2, "positive", 30),
         ("PainSevere", 1, "negative", 29)]),
    16: ("DR", "당뇨망막병증", "Diabetic retinopathy", "URGENT",
        [("Floaters", 2, "positive", 31), ("Blur", 2, "positive", 32), ("DiabetesRisk", 3, "positive", 31)]),
    20: ("RVO", "망막정맥폐쇄", "RVO", "URGENT",
        [("Blur", 3, "positive", 33), ("Floaters", 1, "positive", 34), ("SuddenVisionLoss", 2, "positive", 33),
         ("PainSevere", 1, "negative", 33)]),
    22: ("ON", "시신경염", "Optic neuritis", "SAME_DAY",
        [("PainOnEyeMovement", 3, "positive", 35), ("Blur", 3, "positive", 35), ("ColorDesaturation", 2, "positive", 36)]),
    13: ("OAG", "개방각 녹내장", "OAG", "ROUTINE",
        [("PeripheralLoss", 3, "positive", 37), ("Blur", 1, "positive", 37),
         ("PainSevere", 2, "negative", 37), ("Halo", 1, "negative", 37)]),
    3: ("AllergicConj", "알레르기 결막염", "Allergic conjunctivitis", "ROUTINE",
        [("Itch", 3, "positive", 38), ("Tearing", 2, "positive", 38), ("Redness", 2, "positive", 38),
         ("Discharge", 1, "negative", 38), ("PainSevere", 1, "negative", 38)]),
    4: ("BacterialConj", "감염성 결막염", "Bacterial conjunctivitis", "ROUTINE",
        [("Discharge", 3, "positive", 39), ("Redness", 2, "positive", 39), ("ForeignBodySensation", 1, "positive", 39)]),
    1: ("DryEye", "건성안", "Dry eye", "ROUTINE",
        [("DryBurn", 3, "positive", 40), ("ForeignBodySensation", 2, "positive", 40), ("Blur", 1, "positive", 41), ("Tearing", 1, "positive", 40),
         ("PainSevere", 1, "negative", 40)]),
    2: ("Blepharitis", "안검염", "Blepharitis", "ROUTINE",
        [("LidCrust", 3, "positive", 42), ("Itch", 2, "positive", 42), ("ForeignBodySensation", 2, "positive", 43), ("Redness", 1, "positive", 42)]),
    10: ("Episcleritis", "상공막염", "Episcleritis", "ROUTINE",
        [("Redness", 3, "positive", 44), ("PainMild", 1, "positive", 45),
         ("PainSevere", 2, "negative", 44)]),
    23: ("TED", "갑상선안병증", "TED", "URGENT",
        [("Proptosis", 3, "positive", 46), ("Diplopia", 3, "positive", 47), ("DryBurn", 1, "positive", 48),
         ("ThyroidRisk", 3, "positive", 46)]),
    24: ("Keratoconus", "원추각막", "Keratoconus", "ROUTINE",
        [("Ghosting", 3, "positive", 49), ("Glare", 2, "positive", 49), ("Blur", 2, "positive", 49)]),
    25: ("Pterygium", "익상편", "Pterygium", "ROUTINE",
        [("ForeignBodySensation", 2, "positive", 50), ("Redness", 2, "positive", 50), ("DryBurn", 1, "positive", 50)]),
    26: ("Stye", "다래끼", "Hordeolum/Stye", "ROUTINE",
        [("LidPainNodule", 3, "positive", 51), ("Redness", 1, "positive", 52)]),
    27: ("Chalazion", "콩다래끼", "Chalazion", "ROUTINE",
        [("LidNodule", 3, "positive", 53), ("PainSevere", 1, "negative", 53)]),
    28: ("TearDuct", "눈물길 폐쇄", "Blocked tear duct", "ROUTINE",
        [("Epiphora", 3, "positive", 54), ("Discharge", 2, "positive", 54)]),
}

def main():
    root = Path(__file__).resolve().parent.parent
    out = root / "data" / "ttl" / "profiles.ttl"
    out.parent.mkdir(parents=True, exist_ok=True)
    buf = [
        "@prefix :   <http://example.org/oph#> .",
        "@prefix prov: <http://www.w3.org/ns/prov#> .",
        "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .",
        "",
    ]
    for rf_id, rf_ko, rf_en in RISK_FACTORS:
        buf.append(f":{rf_id} a :RiskFactor ; :labelKo \"{rf_ko}\" ; :labelEn \"{rf_en}\" .")
    buf.append("")
    for did, (slug, name_ko, name_en, triage, items) in sorted(DATA.items()):
        buf.append(f":Disease_{slug} a :Disease ; :labelKo \"{name_ko}\" ; :labelEn \"{name_en}\" ; :triageLevel :{triage} ; :hasProfile :Profile_{slug}_v1 .")
        buf.append(f":Profile_{slug}_v1 a :ScoringProfile ; :version \"v1.0\" ; :lastModified \"2026-02-10T00:00:00Z\"^^xsd:dateTime ; :modifiedBy \"script\" ; :hasEvidence " + ", ".join(f":EI_{slug}_{f[0]}" for f in items) + " .")
        for finding, weight, polarity, ref_id in items:
            buf.append(f":EI_{slug}_{finding} a :EvidenceItem ; :evidenceOf :{finding} ; :weight {weight} ; :polarity :{polarity} ; :hasReference :Ref_{ref_id} ; prov:wasDerivedFrom :Ref_{ref_id} .")
        buf.append("")
    out.write_text("\n".join(buf), encoding="utf-8")
    print("Wrote", out)

if __name__ == "__main__":
    main()
