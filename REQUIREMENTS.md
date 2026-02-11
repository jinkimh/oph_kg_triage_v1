# 안과 트리아지 온톨로지 기반 지식 그래프 시스템 — 요구사항 명세서

> **문서 버전**: v1.4
> **작성일**: 2026-02-10
> **최종 수정일**: 2026-02-10
> **기반 문서**: BACKGROUND.md + REQUIREMENTS_REFINED.md (v1.3 개정 제안)
> **변경 이력**:
> - v1.0 → v1.1: SafetyGate 클러스터 기반 레드플래그 질문 체계, 참조문헌 54건 매핑, 영문 병명, Top-5 산출 룰셋 반영
> - v1.1 → v1.2: Per-EvidenceItem 참조문헌 연결 강화 — OR-003 per-contribution references, FR-504 3단계 연결, NFR-505 P0 승격, FR-507 Provenance Chain 신규
> - v1.2 → v1.3: **RDF/OWL 실장 보완** — (A) Observation 3값 논리 확정(FR-109/110), (B) Reasoner 범위 명확화(계층추론/일관성 전용), (C) SHACL 검증 게이트 도입(FR-008), (D) Override/Routing 규칙 KG 엔티티화(FR-210), (E) Named Graph 분리 필수화(NFR-205)
> - v1.3 → v1.4: **Web UI 요구사항 추가** — (A) KG 그래프 뷰어(UI-001~UI-005), (B) 프론트엔드 기술 스택(IMPL-009/010), (C) 그래프 API 엔드포인트, (D) 구현 로드맵에 Web UI Phase 반영

---

## 목차

1. [시스템 개요](#1-시스템-개요)
2. [입력 요구사항 (IR)](#2-입력-요구사항-ir)
3. [출력 요구사항 (OR)](#3-출력-요구사항-or)
4. [기능 요구사항 (FR)](#4-기능-요구사항-fr)
5. [비기능 요구사항 (NFR)](#5-비기능-요구사항-nfr)
6. [구현 요구사항 (IMPL)](#6-구현-요구사항-impl)
7. [성능 요구사항 (PERF)](#7-성능-요구사항-perf)
8. [용어 정의](#8-용어-정의)

---

## 1. 시스템 개요

### 1.1 목적

안과 환자의 증상 입력을 받아 온톨로지 기반 지식 그래프(KG)를 활용하여 **의심 질환을 점수 기반으로 랭킹**하고, 각 질환의 **근거(기여 증상 및 가중치)를 설명 가능하게 제공**하며, **클러스터 기반 레드플래그 질문(SafetyGate)을 통해 FN을 최소화하고 즉각적인 트리아지 액션을 권고**하는 시스템을 구축한다.

### 1.2 핵심 목표

| 목표 | 설명 |
|------|------|
| **설명 가능한 트리아지 랭킹** | 환자 증상 → 질환 후보 점수 산출 → 근거(어떤 증상이 몇 점 기여) 설명 |
| **SafetyGate: 레드플래그 FN 최소화** | 증세 클러스터(A~E)별 레드플래그 질문을 통해 응급 질환을 놓치지 않도록 안전망 구축. "Yes"면 즉시 상위 위험 라우팅 |
| **표준화된 의학 지식 자산화** | 증상, 질환, 위험요인, 경과, 측성, 레드플래그, 참조문헌 등을 구조화하여 검색 및 재사용 가능하게 |

### 1.3 증세 클러스터 체계 (v1)

시스템은 다음 5개 대 클러스터, 12개 서브 클러스터를 기반으로 레드플래그를 탐지한다:

| 대 클러스터 | 서브 클러스터 | 위험 우선 질환(예시) |
|-------------|--------------|----------------------|
| **A. 시력 변화 계열** | 갑작 시력저하/시력소실 | RAO/CRAO, RD, AACG, ON |
| | 커튼/가림/시야 일부 결손 | RD |
| | 중심 암점/중심이 비는 느낌 | MH, AMD, ON |
| | 왜곡시(직선 휘어짐) | AMD, DME, ERM, MH |
| | 주변시야 감소/터널시야 | OAG |
| **B. 통증/광과민/두통-구토 계열** | 심한 안통(깊은 통증) | 공막염, AACG, 각막궤양, 포도막염 |
| | 광과민(빛 보면 아픔) | 각막궤양, 포도막염, 각막/HSV |
| | 두통/오심/구토 + 눈 통증 | AACG |
| **C. 비문증/광시증 계열** | 비문증 급증 | RD, PVD(+tear), DR(출혈) |
| | 광시증(번쩍임) | RD, PVD(+tear) |
| **D. 감염/각막 위험 계열** | 콘택트렌즈 사용자 | 미생물 각막염/궤양 |
| | 분비물/고름 + 통증/시력저하 | 각막궤양, 결막염(중증) |
| **E. 복시/안구돌출/신경학적 위험** | 복시(겹쳐 보임) | TED + 신경학적 감별 |
| | 안구돌출/압박 | TED |

### 1.4 대상 질환군 (v1 스코프)

30개 안과 질환을 v1 범위로 고정한다 (참조문헌 [1]~[54]에 의해 근거 확보):

| ID | 한글명 | 영문명 | 참조 |
|----|--------|--------|------|
| (1) | 건성안 | Dry eye | [40],[41] |
| (2) | 안검염 | Blepharitis | [42],[43] |
| (3) | 알레르기 결막염 | Allergic conjunctivitis | [38] |
| (4) | 감염성 결막염 | Infectious conjunctivitis (Pink eye) | [39] |
| (5) | 각막찰과상 | Corneal abrasion | [18] |
| (6) | 각막이물 | Corneal foreign body | [19],[20],[21] |
| (7) | 미생물 각막염/각막궤양 | Microbial keratitis / Corneal ulcer | [10],[11] |
| (8) | HSV 각막염 | Herpes simplex keratitis | [22] |
| (9) | 포도막염 | Uveitis | [12],[13],[14] |
| (10) | 상공막염 | Episcleritis | [44],[45] |
| (11) | 공막염 | Scleritis | [15],[16],[17] |
| (12) | 급성 폐쇄각 녹내장 | Acute angle-closure glaucoma (AACG) | [1],[2],[3] |
| (13) | 개방각 녹내장 | Open-angle glaucoma (OAG) | [37] |
| (14) | 백내장 | Cataract | [23] |
| (15) | AMD | Age-related macular degeneration | [24] |
| (16) | 당뇨망막병증 | Diabetic retinopathy (DR) | [31],[32] |
| (17) | 당뇨황반부종 | Diabetic macular edema (DME) | [25],[26],[27] |
| (18) | 망막박리 | Retinal detachment (RD) | [4],[5] |
| (19) | 후유리체박리 | Posterior vitreous detachment (PVD) | [5],[9] |
| (20) | 망막정맥폐쇄 | Retinal vein occlusion (RVO) | [33],[34] |
| (21) | 망막동맥폐쇄 | Retinal artery occlusion (RAO/CRAO) | [6],[7],[8] |
| (22) | 시신경염 | Optic neuritis (ON) | [35],[36] |
| (23) | 갑상선안병증 | Thyroid eye disease (TED) | [46],[47],[48] |
| (24) | 원추각막 | Keratoconus | [49] |
| (25) | 익상편 | Pterygium | [50] |
| (26) | 다래끼 | Hordeolum / Stye | [51],[52] |
| (27) | 콩다래끼 | Chalazion | [51],[53] |
| (28) | 눈물길 폐쇄 | Blocked tear duct | [54] |
| (29) | 황반주름/망막앞막 | Epiretinal membrane (ERM) | [28] |
| (30) | 황반원공 | Macular hole (MH) | [29],[30] |

---

## 2. 입력 요구사항 (IR)

### 2.1 환자 증상 입력

| ID | 요구사항 | 설명 | 우선순위 |
|----|----------|------|----------|
| **IR-001** | 자연어 텍스트 입력 | 환자가 자유 형식의 한국어/영어 텍스트로 증상을 기술할 수 있어야 한다. | P0 |
| **IR-002** | 구조화된 입력 | 사전 정의된 증상 토큰 목록(체크리스트)에서 선택하는 구조화된 입력을 지원해야 한다. | P0 |
| **IR-003** | 슬롯(속성) 입력 | 각 증상에 대해 다음 문맥 속성(슬롯)을 입력/추출할 수 있어야 한다: | P0 |
| | | - **경과(onset)**: acute / subacute / chronic / gradual / unknown | |
| | | - **측성(laterality)**: unilateral / bilateral / unknown | |
| | | - **강도(severity)**: mild / moderate / severe / unknown | |
| | | - **상태(status)**: present / absent / unknown (3값 필수, 기본값=unknown) *(v1.3: FR-109)* | |
| | | - **수식어(modifiers)**: improves_with_blink, pain_on_eye_movement, night_worse 등 | |
| **IR-004** | 위험요인 입력 | 콘택트렌즈 사용(수면착용 여부 포함), 당뇨, 갑상선 질환 등 위험요인 정보를 입력할 수 있어야 한다. | P0 |
| **IR-005** | 입력 유효성 검증 | 입력된 증상/위험요인이 시스템이 인식 가능한 토큰으로 매핑 가능한지 실시간 검증해야 한다. | P1 |
| **IR-006** | 다중 증상 입력 | 한 번의 케이스에 여러 개의 증상과 위험요인을 동시에 입력할 수 있어야 한다. | P0 |
| **IR-007** | 동의어/구어체 인식 | "무지개가 보여요", "빛에 동그란 테두리", "눈이 빡빡해요", "날파리가 보여요" 등 구어체/동의어 표현을 표준 토큰으로 정규화할 수 있어야 한다. | P0 |
| **IR-008** | 입력 신뢰도 표시 | 자연어 추출 시, 각 추출된 토큰에 대한 신뢰도(confidence: 0.0~1.0)를 부여해야 한다. | P1 |
| **IR-009** | SafetyGate 레드플래그 응답 입력 | 클러스터별 레드플래그 질문에 대한 환자/간호사의 Yes/No 응답을 입력할 수 있어야 한다. 각 클러스터(A~E)의 서브 클러스터별로 복수의 질문에 대해 개별 응답을 받는다. | P0 |
| **IR-010** | 레드플래그 질문 트리거 | 초기 증상 입력에서 특정 클러스터 토큰이 감지되면, 해당 클러스터의 레드플래그 질문 세트를 자동으로 활성화해야 한다. | P0 |

### 2.2 지식 입력 (관리자/전문가)

| ID | 요구사항 | 설명 | 우선순위 |
|----|----------|------|----------|
| **IR-101** | 질환-증상 가중치 표 입력 | 질환별 ScoringProfile(증상 토큰, 가중치, 극성, 조건)을 TTL/JSON-LD 형식으로 적재할 수 있어야 한다. | P0 |
| **IR-102** | 토큰 사전(Lexicon) 관리 | 토큰별 동의어, 표현 패턴, 표준 코드 매핑을 YAML/JSON 형식으로 관리할 수 있어야 한다. | P0 |
| **IR-103** | 온톨로지 스키마 입력 | OWL/TTL 형식의 온톨로지 스키마(TBox)를 업로드하고 적용할 수 있어야 한다. | P0 |
| **IR-104** | 표준 코드 매핑 입력 | ICD-10/KCD(질환), SNOMED CT(증상) 코드를 각 엔티티에 매핑할 수 있어야 한다. | P2 |
| **IR-105** | 프로파일 버전 관리 | ScoringProfile 변경 시 이전 버전을 보존하고 버전 태그(v1, v2 등)를 부여할 수 있어야 한다. | P1 |
| **IR-106** | 참조문헌(Reference) 입력 | 각 질환 및 EvidenceItem에 대해 근거 참조문헌(번호, 출처 기관, URL, 설명)을 등록할 수 있어야 한다. v1 기준 54건의 참조문헌을 초기 적재한다. | P0 |
| **IR-107** | 레드플래그 질문 세트 관리 | 클러스터별 레드플래그 질문(한글 텍스트, 대상 클러스터, 연결 위험 질환)을 등록/수정할 수 있어야 한다. | P0 |
| **IR-108** | 클러스터 정의 관리 | 증세 클러스터(대 클러스터, 서브 클러스터)와 소속 토큰의 매핑을 정의하고 관리할 수 있어야 한다. | P0 |

---

## 3. 출력 요구사항 (OR)

### 3.1 트리아지 랭킹 결과

| ID | 요구사항 | 설명 | 우선순위 |
|----|----------|------|----------|
| **OR-001** | 질환 랭킹 목록 | 입력된 증상에 대해 의심 질환을 점수(가중치 합산) 내림차순으로 정렬하여 Top-k(기본 k=5) 목록을 반환해야 한다. | P0 |
| **OR-002** | 질환별 총점 | 각 질환의 총 점수(score)를 수치로 표시해야 한다. | P0 |
| **OR-003** | 기여도 상세(Explanation Trace) | 각 질환에 대해 어떤 증상이 몇 점 기여했는지 상세 항목을 제공하며, **각 기여 항목(contribution)마다 해당 근거의 출처 참조문헌을 개별 연결**해야 한다. 질환 수준의 참조문헌도 병기한다. 형식: | P0 |
| | | ```json | |
| | | { | |
| | |   "disease": "망막박리(RD)", | |
| | |   "disease_en": "Retinal detachment", | |
| | |   "disease_id": 18, | |
| | |   "score": 7, | |
| | |   "triage_level": "ER_NOW", | |
| | |   "contributions": [ | |
| | |     { | |
| | |       "finding": "Curtain", "weight": 3, "status": "present", | |
| | |       "references": [ | |
| | |         {"ref": 4, "source": "AAO", "title": "Detached Retina"} | |
| | |       ] | |
| | |     }, | |
| | |     { | |
| | |       "finding": "Flashes", "weight": 2, "status": "present", | |
| | |       "references": [ | |
| | |         {"ref": 5, "source": "AAO", "title": "Floaters and Flashes"} | |
| | |       ] | |
| | |     }, | |
| | |     { | |
| | |       "finding": "Floaters", "weight": 2, "status": "present", | |
| | |       "references": [ | |
| | |         {"ref": 5, "source": "AAO", "title": "Floaters and Flashes"}, | |
| | |         {"ref": 9, "source": "EyeWiki", "title": "Posterior Vitreous Detachment"} | |
| | |       ] | |
| | |     } | |
| | |   ], | |
| | |   "missing_but_typical": [ | |
| | |     { | |
| | |       "finding": "Blur", "weight": 2, "status": "not_mentioned", | |
| | |       "references": [ | |
| | |         {"ref": 4, "source": "AAO", "title": "Detached Retina"} | |
| | |       ] | |
| | |     } | |
| | |   ], | |
| | |   "disease_references": [ | |
| | |     {"ref": 4, "source": "AAO", "title": "Detached Retina", "url": "https://..."}, | |
| | |     {"ref": 5, "source": "AAO", "title": "Floaters and Flashes", "url": "https://..."} | |
| | |   ], | |
| | |   "provenance_chain": "Observation → EvidenceItem → Reference → URL" | |
| | | } | |
| | | ``` | |
| | | **참조문헌 연결 규칙**: 각 contribution의 `references`는 해당 EvidenceItem에 직접 연결된 참조문헌이다. `disease_references`는 질환 수준의 전체 참조문헌 목록이다. `provenance_chain`은 근거 추적 경로를 명시한다. | |

### 3.2 SafetyGate 레드플래그 질문 및 라우팅

| ID | 요구사항 | 설명 | 우선순위 |
|----|----------|------|----------|
| **OR-101** | 레드플래그 경고 | 레드플래그 증상/질환 조합이 감지되면 즉각적으로 경고를 출력해야 한다. | P0 |
| **OR-102** | 트리아지 액션 권고 | 각 질환/상황에 대해 권고 액션을 제공해야 한다: | P0 |
| | | - **ER_NOW**: 즉시 응급실 (예: AACG, CRAO, RD) | |
| | | - **SAME_DAY_OPHTHALMOLOGY**: 당일 안과 진료 (예: 미생물 각막염, 포도막염) | |
| | | - **URGENT_REFERRAL**: 긴급 의뢰 (예: 시신경염) | |
| | | - **ROUTINE_REFERRAL**: 일반 의뢰 (예: 백내장, OAG) | |
| | | - **SELF_CARE**: 경과 관찰/자가 관리 (예: 건성안, 상공막염) | |
| **OR-103** | 최고 긴급도 강조 | Top-k 결과 중 가장 높은 긴급도의 트리아지 액션을 별도로 강조 표시해야 한다. | P0 |
| **OR-104** | SafetyGate 질문 출력 | 초기 증상 클러스터 감지 후, 해당 클러스터의 레드플래그 질문을 순서대로 출력해야 한다. 형식: | P0 |
| | | ```json | |
| | | { | |
| | |   "activated_cluster": "A_sudden_vision_loss", | |
| | |   "cluster_label": "갑작 시력저하/시력소실", | |
| | |   "questions": [ | |
| | |     {"q_id": "A1_Q1", "text": "몇 분~몇 시간 내에 갑자기 시력이 떨어졌나요?", "if_yes_risk": ["RAO/CRAO", "RD", "AACG", "ON"]}, | |
| | |     {"q_id": "A1_Q2", "text": "통증 없이 한쪽이 갑자기 안 보이나요?", "if_yes_risk": ["RAO/CRAO"]}, | |
| | |     {"q_id": "A1_Q3", "text": "시야가 검게 꺼지거나 가려졌나요?", "if_yes_risk": ["RAO/CRAO", "RD"]} | |
| | |   ], | |
| | |   "routing_if_any_yes": "ER_NOW" | |
| | | } | |
| | | ``` | |
| **OR-105** | SafetyGate 라우팅 결정 | 레드플래그 질문에 대한 "Yes" 응답이 하나라도 있으면, 해당 클러스터의 위험 우선 질환으로 **즉시 상위 위험 라우팅**해야 한다. 스코어링 결과보다 SafetyGate 라우팅이 우선한다. | P0 |
| **OR-106** | SafetyGate 결과 통합 | SafetyGate 응답 결과를 최종 트리아지 결과에 포함하여, 어떤 레드플래그 질문에 "Yes"가 있었는지 트레이스를 제공해야 한다. | P0 |

### 3.3 지식 자산 출력

| ID | 요구사항 | 설명 | 우선순위 |
|----|----------|------|----------|
| **OR-201** | 질환 상세 조회 | 특정 질환에 대해 관련 증상, 위험요인, 전형적 경과, 전형적 측성, ScoringProfile 전체, 참조문헌 목록을 조회할 수 있어야 한다. | P1 |
| **OR-202** | 증상 역추적 | 특정 증상을 선택하면 해당 증상이 관련된 모든 질환 목록과 각각의 가중치를 조회할 수 있어야 한다. | P1 |
| **OR-203** | 클러스터별 질환 그룹 조회 | 특정 증세 클러스터를 선택하면 소속된 질환, 레드플래그 질문, 토큰 목록을 조회할 수 있어야 한다. | P1 |
| **OR-204** | 온톨로지 시각화 | 질환-증상-위험요인-클러스터 간의 관계를 그래프 형태로 시각화할 수 있어야 한다. | P2 |
| **OR-205** | 케이스 이력 조회 | 저장된 환자 케이스의 이력, 입력 증상, SafetyGate 응답, 산출된 결과를 조회할 수 있어야 한다. | P2 |
| **OR-206** | RDF/TTL 내보내기 | 전체 KG 데이터를 RDF/TTL, JSON-LD, N-Triples 형식으로 내보낼 수 있어야 한다. | P1 |
| **OR-207** | 참조문헌 조회 | 특정 질환/EvidenceItem에 연결된 참조문헌(출처 기관, URL, 설명)을 조회할 수 있어야 한다. | P1 |

---

## 4. 기능 요구사항 (FR)

### 4.1 온톨로지 관리

| ID | 요구사항 | 설명 | 우선순위 |
|----|----------|------|----------|
| **FR-001** | TBox(스키마) 관리 | 다음 핵심 클래스를 정의하고 관리할 수 있어야 한다: | P0 |
| | | - `Disease` (질환) | |
| | | - `Finding` (증상/소견, Symptom/Sign 통합) | |
| | | - `RiskFactor` (위험요인) | |
| | | - `RedFlag` (레드플래그) | |
| | | - `SymptomCluster` (증세 클러스터: 대 클러스터 + 서브 클러스터) | |
| | | - `SafetyGateQuestion` (클러스터별 레드플래그 질문) | |
| | | - `TemporalPattern` (Acute / Subacute / Chronic / Gradual) | |
| | | - `Laterality` (Unilateral / Bilateral) | |
| | | - `ScoringProfile` (질환별 점수 규칙 집합) | |
| | | - `EvidenceItem` (개별 증거 항목: 토큰+가중치+극성) | |
| | | - `Reference` (참조문헌: 번호, 출처기관, URL, 설명) | |
| | | - `PatientCase` (환자 케이스/인카운터) | |
| | | - `Observation` (케이스에서 관찰된 소견+슬롯) | |
| | | - `SafetyGateResponse` (레드플래그 질문 응답 기록) | |
| | | - `ObservationStatus` (present / absent / unknown 3값) *(v1.3 NEW: FR-109)* | |
| | | - `Polarity` (positive / negative / required_absent) *(v1.3 명시)* | |
| | | - `TriageLevel` (ER_NOW / SAME_DAY / URGENT / ROUTINE / SELF_CARE) *(v1.3 명시)* | |
| | | - `Condition` (조건 표현: onset/laterality/modifier 조합) *(v1.3 NEW: FR-210)* | |
| | | - `Rule` (규칙 상위 클래스) *(v1.3 NEW: FR-210)* | |
| | | - `OverrideRule` (질환 간 우선순위 override 규칙, Rule의 하위) *(v1.3 NEW: FR-210)* | |
| | | - `RoutingRule` (SafetyGate 라우팅 규칙, Rule의 하위) *(v1.3 NEW: FR-210)* | |
| **FR-002** | 관계(ObjectProperty) 관리 | 다음 핵심 관계를 정의하고 관리할 수 있어야 한다: | P0 |
| | | - `hasProfile`: Disease → ScoringProfile | |
| | | - `hasEvidence`: ScoringProfile → EvidenceItem | |
| | | - `evidenceOf`: EvidenceItem → Finding / RiskFactor / RedFlag | |
| | | - `hasReference`: EvidenceItem / Disease / SafetyGateQuestion / Rule → Reference | |
| | | - `belongsToCluster`: Finding / RiskFactor → SymptomCluster | |
| | | - `hasSubCluster`: SymptomCluster → SymptomCluster | |
| | | - `hasQuestion`: SymptomCluster → SafetyGateQuestion | |
| | | - `ifYesRiskDisease`: SafetyGateQuestion → Disease | |
| | | - `hasObservation`: PatientCase → Observation | |
| | | - `observedEntity`: Observation → Finding / RiskFactor / RedFlag | |
| | | - `hasSafetyGateResponse`: PatientCase → SafetyGateResponse | |
| | | - `answeredQuestion`: SafetyGateResponse → SafetyGateQuestion | |
| | | - `hasCondition`: EvidenceItem → Condition *(v1.3 NEW: FR-210)* | |
| | | - `appliesToDisease`: Rule → Disease *(v1.3 NEW: FR-210)* | |
| | | - `appliesWhen`: Rule → Condition *(v1.3 NEW: FR-210)* | |
| **FR-003** | 데이터 속성(DataProperty) 관리 | 다음 데이터 속성을 정의하고 관리할 수 있어야 한다: | P0 |
| | | - `weight`: EvidenceItem → xsd:integer (가중치, -5 ~ +5 범위) | |
| | | - `polarity`: EvidenceItem → {positive, negative, required_absent} | |
| | | - `status`: Observation → ObservationStatus {present, absent, unknown} *(v1.3: FR-109)* | |
| | | - `onset`: Observation → TemporalPattern | |
| | | - `laterality`: Observation → Laterality | |
| | | - `severity`: Observation → {mild, moderate, severe} | |
| | | - `confidence`: Observation → xsd:float (0.0~1.0) | |
| | | - `questionText`: SafetyGateQuestion → xsd:string | |
| | | - `answer`: SafetyGateResponse → xsd:boolean (Yes/No) | |
| | | - `routingLevel`: SymptomCluster → xsd:string (라우팅 시 트리아지 레벨) | |
| | | - `refNumber`: Reference → xsd:integer | |
| | | - `refSource`: Reference → xsd:string (출처 기관) | |
| | | - `refURL`: Reference → xsd:anyURI | |
| | | - `labelKo`: Disease / Finding → xsd:string (한글 라벨) | |
| | | - `labelEn`: Disease / Finding → xsd:string (영문 라벨) | |
| | | - `rulePriority`: Rule → xsd:integer (규칙 적용 우선순위) *(v1.3 NEW: FR-210)* | |
| | | - `triageLevel`: Disease → TriageLevel (질환의 트리아지 레벨) *(v1.3 명시)* | |
| **FR-004** | 증상 계층(Hierarchy) 관리 | Finding 클래스 내에 상위-하위 계층을 정의하고 관리할 수 있어야 한다: | P0 |
| | | - `Pain` ⊃ {PainSevere, PainMild, PainOnEyeMovement} | |
| | | - `VisualSymptom` ⊃ {Blur, CentralScotoma, PeripheralLoss, Distortion, ColorDesaturation, SuddenVisionLoss} | |
| | | - `OcularSurfaceSymptom` ⊃ {ForeignBodySensation, Tearing, Discharge, Itch, DryBurn} | |
| | | - `RetinalSymptom` ⊃ {Floaters, Flashes, Curtain} | |
| | | - `LidSymptom` ⊃ {LidPainNodule, LidNodule, LidCrust} | |
| | | - `OcularMotility` ⊃ {Diplopia, Proptosis} | |
| | | - `OpticalSymptom` ⊃ {Halo, Glare, Ghosting, NightWorse} | |
| | | - 계층적 추론: PainSevere가 관찰되면 Pain의 증거로도 매칭 가능해야 한다 | |
| **FR-005** | 도메인/레인지 제약 | 각 관계의 도메인(Domain)과 레인지(Range)를 정의하여 잘못된 트리플 생성을 방지해야 한다. | P1 |
| **FR-006** | 일관성 검증 | OWL Reasoner를 통해 온톨로지의 논리적 일관성을 검증할 수 있어야 한다. | P1 |
| **FR-007** | 이중 언어 라벨 | 모든 Disease, Finding, RiskFactor 엔티티에 한글(labelKo)과 영문(labelEn) 라벨을 필수로 부여해야 한다. | P0 |
| **FR-008** | SHACL 검증 게이트 *(v1.3 NEW)* | 모든 정적 지식 적재(ScoringProfile, EvidenceItem, SafetyGateQuestion, Reference)는 **SHACL Shapes 검증을 통과**해야 한다. 검증 실패 시 적재를 거부(오류)한다. OWL 제약만으로는 운영 레벨의 "적재 거부"를 안정적으로 구현하기 어려우므로, SHACL을 공식 검증 게이트로 채택한다. 검증 항목: (1) EvidenceItem은 hasReference 최소 1개 필수(NFR-505), (2) EvidenceItem은 weight(-5~+5), polarity, evidenceOf 필수, (3) SafetyGateQuestion은 hasReference 최소 1개 + questionText 필수. | P0 |

### 4.2 토큰 정규화 및 추출

| ID | 요구사항 | 설명 | 우선순위 |
|----|----------|------|----------|
| **FR-101** | 토큰 사전(Lexicon) 구축 | 각 증상 토큰에 대해 다음을 관리해야 한다: | P0 |
| | | - 표준 라벨 (한글 + 영문) | |
| | | - 동의어/표현 변형 목록 | |
| | | - 정규식 패턴 (규칙 기반 매칭용) | |
| | | - 소속 클러스터(SymptomCluster) | |
| | | - 표준 코드 매핑 (SNOMED CT, ICD-10 등) | |
| **FR-102** | 규칙 기반 토큰 추출 | 사전/정규식 기반으로 환자 텍스트에서 증상 토큰을 추출해야 한다. 핵심 레드플래그 토큰은 반드시 규칙 기반으로 안정적으로 추출해야 한다. | P0 |
| **FR-103** | LLM 보조 토큰 추출 | 규칙 기반으로 매칭되지 않는 구어체, 복합 표현, 문맥 의존적 표현에 대해 LLM을 활용하여 정규화해야 한다. | P1 |
| **FR-104** | 부정 표현 처리 | "아프지 않다", "통증은 없어요" 등의 부정 표현을 감지하여 해당 토큰의 negation을 `absent`으로 설정해야 한다. | P0 |
| **FR-105** | 경과/강도 추출 | "갑자기", "서서히", "아주 심하게", "몇 분~몇 시간 내에" 등의 수식 표현에서 onset, severity 슬롯 값을 추출해야 한다. | P0 |
| **FR-106** | 측성 추출 | "한쪽 눈", "양쪽 다", "왼쪽 눈" 등에서 laterality 슬롯 값을 추출해야 한다. | P0 |
| **FR-107** | 수식어(Modifier) 추출 | "깜빡이면 나아져요", "눈을 움직이면 아파요", "밤에 더 심해요", "렌즈를 낀 채로 잠" 등의 조건부 수식어를 추출해야 한다. | P1 |
| **FR-108** | 클러스터 자동 분류 | 추출된 토큰들을 기반으로 해당 케이스가 어떤 증세 클러스터(A~E)에 속하는지 자동 분류해야 한다. 하나의 케이스가 복수 클러스터에 속할 수 있다. | P0 |
| **FR-109** | Observation 3값 상태 의무화 *(v1.3 NEW)* | Observation은 `status` 필드를 **필수**로 기록해야 하며, 허용 값은 `present`, `absent`, `unknown`의 3값이다. 기본값은 `unknown`이다. 기존 boolean `present` 필드를 대체한다. 이를 통해 `required_absent`(FR-202) 극성의 의미론을 정확히 구현할 수 있다. | P0 |
| **FR-110** | required_absent 적용 조건 *(v1.3 NEW)* | `required_absent` 극성의 EvidenceItem은 Observation.status=`absent`일 때**만** 가중치를 적용한다. status=`unknown`이면 미적용(0점)으로 처리한다. 이는 "환자가 해당 증상이 없다고 명시적으로 보고한 경우"와 "언급하지 않은 경우"를 구별하기 위함이다. | P0 |

### 4.3 스코어링 및 추론

| ID | 요구사항 | 설명 | 우선순위 |
|----|----------|------|----------|
| **FR-201** | 가중치 합산 점수 계산 | 환자 케이스의 Observation과 질환의 EvidenceItem을 조인하여 가중치 합산 점수를 산출해야 한다: | P0 |
| | | `score(disease, case) = Σ weight(evidenceItem)` | |
| | | where evidenceItem.entity matches observation.entity AND conditions satisfied | |
| **FR-202** | 극성(Polarity) 처리 | EvidenceItem의 극성과 Observation의 **3값 status(present/absent/unknown)** 에 따라 다음과 같이 처리해야 한다: | P0 |
| | | - `positive`: status=**present**일 때 가중치 합산, 그 외(absent/unknown) 0 | |
| | | - `negative`: status=**present**일 때 감점(음수 가중치 적용), 그 외 0 | |
| | | - `required_absent`: status=**absent**일 때만 가점 적용. **status=unknown이면 미적용(0)** *(v1.3: FR-110 반영)* | |
| **FR-203** | 조건부 가중치 처리 | EvidenceItem에 조건(Condition)이 있을 경우, 해당 조건이 충족될 때만 가중치를 적용해야 한다. | P0 |
| | | 예: Blur의 onset=acute인 경우에만 CRAO에 +3 적용 | |
| | | 예: Blur의 onset=gradual인 경우 백내장에 +3 적용 | |
| | | 예: Blur에 improves_with_blink 수식어가 있으면 건성안에 +1 적용 | |
| **FR-204** | 질환 간 우선순위 규칙 *(v1.3: KG 데이터화)* | 특정 증상 조합이 있을 때 질환 간 우선순위를 조정하는 규칙을 적용해야 한다. **규칙은 OverrideRule 인스턴스로 KG에 저장하고, 앱은 rulePriority 순서에 따라 결정론적으로 적용한다** (하드코딩 금지). | P0 |
| | | 예: `OverrideRule_RD_over_PVD`: "Curtain present이면 PVD보다 RD를 우선" (rulePriority=1) | |
| | | 예: `OverrideRule_AACG_top`: "Halo+NauseaVom+PainSevere 동시 present이면 AACG 최우선" (rulePriority=1) | |
| **FR-205** | 계층적 매칭 추론 | 하위 개념의 Observation이 상위 개념의 EvidenceItem에도 매칭되도록 계층적 추론을 지원해야 한다. | P1 |
| | | 예: PainSevere 관찰 → Pain과 연결된 EvidenceItem에도 매칭 | |
| **FR-206** | Top-k 랭킹 반환 | 점수가 0 이상인 질환을 내림차순 정렬하여 상위 k개(기본 k=5, 설정 가능)를 반환해야 한다. | P0 |
| **FR-207** | 동점 처리 | 동일 점수 질환이 있을 경우, 긴급도(triage level)가 높은 질환을 우선 배치해야 한다. 응급 플래그 포함 질환이 항상 상위로 올라가야 한다. | P0 |
| **FR-208** | Missing-but-Typical 표시 | 질환의 EvidenceItem 중 환자에게 보고되지 않은(not mentioned) 항목을 별도로 표시하여 추가 문진 단서로 제공해야 한다. | P1 |
| **FR-209** | 레드플래그 토큰 가산/즉시 라우팅 | 다음 레드플래그 토큰/조합이 감지되면 가산 또는 즉시 응급 라우팅해야 한다: | P0 |
| | | - `Curtain` → RD 즉시 라우팅 | |
| | | - `SuddenVisionLoss` / Blackout → RAO/CRAO 즉시 라우팅 | |
| | | - `Halo + NauseaVom + PainSevere` → AACG 즉시 라우팅 | |
| | | - `ContactLensRisk + PainSevere + Photophobia` → 각막궤양 즉시 라우팅 | |
| **FR-210** | Override/Routing 규칙 엔티티 정의 *(v1.3 NEW)* | 질환 간 우선순위 규칙(OverrideRule)과 SafetyGate 라우팅 규칙(RoutingRule)을 **온톨로지 엔티티(Rule 하위 클래스)**로 정의하고 KG에 데이터로 저장해야 한다. 각 규칙은 다음을 포함한다: | P0 |
| | | - `rulePriority`: 적용 순서를 결정하는 정수 (낮을수록 우선) | |
| | | - `appliesWhen`: 규칙 적용 조건 (Condition 인스턴스) | |
| | | - `appliesToDisease`: 규칙이 적용되는 대상 질환 | |
| | | - `hasReference`: 규칙의 임상적 근거 참조문헌 | |
| | | **앱은 규칙을 KG에서 SPARQL로 조회한 뒤, rulePriority 순서대로 결정론적으로 적용한다.** 규칙 변경 시 코드 수정 없이 KG 데이터만 업데이트하면 된다. | |

### 4.4 SafetyGate: 클러스터 기반 레드플래그 질문

| ID | 요구사항 | 설명 | 우선순위 |
|----|----------|------|----------|
| **FR-301** | 클러스터 감지 및 질문 트리거 | 환자의 초기 증상 토큰에서 해당하는 증세 클러스터(A~E)를 감지하고, 해당 클러스터의 레드플래그 질문 세트를 자동 활성화해야 한다. 복수 클러스터가 동시에 활성화될 수 있다. | P0 |
| **FR-302** | 클러스터 A: 시력 변화 계열 질문 | 시력 관련 토큰(Blur, SuddenVisionLoss, Curtain, CentralScotoma, Distortion, PeripheralLoss) 감지 시, 다음 서브 클러스터별 질문을 수행해야 한다: | P0 |
| | | **A1. 갑작 시력저하/시력소실**: | |
| | | - "몇 분~몇 시간 내에 갑자기 시력이 떨어졌나요?" | |
| | | - "통증 없이 한쪽이 갑자기 안 보이나요?" | |
| | | - "시야가 검게 꺼지거나 가려졌나요?" | |
| | | **A2. 커튼/가림/시야 일부 결손**: | |
| | | - "시야에 커튼/그늘이 내려오는 느낌이 있나요?" | |
| | | - "가려진 범위가 점점 커지나요?" | |
| | | **A3. 중심 암점**: | |
| | | - "가운데에 검은 점/빈칸이 생겼나요?" | |
| | | - "글자 중앙이 뚫리거나 사라져 보이나요?" | |
| | | **A4. 왜곡시**: | |
| | | - "직선이 물결처럼 휘어 보이나요?" | |
| | | - "최근 며칠~몇 주 사이에 급격히 심해졌나요?" | |
| | | **A5. 주변시야 감소**: | |
| | | - "최근 부딪힘/계단 실수가 늘었나요?" | |
| | | - "옆이 점점 좁아지는 느낌이 있나요?" | |
| **FR-303** | 클러스터 B: 통증/광과민/두통-구토 계열 질문 | 통증 관련 토큰(PainSevere, Photophobia, NauseaVom, Halo) 감지 시, 다음 서브 클러스터별 질문을 수행해야 한다: | P0 |
| | | **B1. 심한 안통**: | |
| | | - "통증이 매우 심해서 눈을 뜨기 어렵나요?" | |
| | | - "통증이 머리/턱/얼굴로 퍼지나요?" | |
| | | - "통증과 함께 시력저하가 동반되나요?" | |
| | | **B2. 광과민**: | |
| | | - "빛을 보면 통증이 악화되나요?" | |
| | | - "눈을 뜨기 힘들 정도로 눈부심이 심한가요?" | |
| | | **B3. 두통/오심/구토 + 눈 통증**: | |
| | | - "두통과 함께 속이 메스껍거나 토하나요?" | |
| | | - "불빛 주변에 무지개 링(halo)이 보이나요?" | |
| **FR-304** | 클러스터 C: 비문증/광시증 계열 질문 | Floaters/Flashes 토큰 감지 시, 다음 질문을 수행해야 한다: | P0 |
| | | **C1. 비문증 급증**: | |
| | | - "비문이 갑자기 확 늘었나요?" | |
| | | - "새로 검은 점/그을음(soot)처럼 보이나요?" | |
| | | - "동시에 시야 가림/커튼이 있나요?" | |
| | | **C2. 광시증**: | |
| | | - "어두운 곳/눈 돌릴 때 번쩍임이 있나요?" | |
| | | - "번쩍임과 함께 비문 증가가 있나요?" | |
| **FR-305** | 클러스터 D: 감염/각막 위험 질문 | ContactLensRisk, Discharge 토큰 감지 시, 다음 질문을 수행해야 한다: | P0 |
| | | **D1. 콘택트렌즈 사용자**: | |
| | | - "렌즈를 낀 채로 잠을 잤나요?" | |
| | | - "렌즈 착용 중 통증+광과민+시력저하가 있나요?" | |
| | | - "눈에 하얀 점/혼탁이 보이나요?" | |
| | | **D2. 분비물/고름 + 통증/시력저하**: | |
| | | - "분비물이 고름처럼 나오나요?" | |
| | | - "동시에 시력이 떨어지거나 빛이 너무 아픈가요?" | |
| **FR-306** | 클러스터 E: 복시/안구돌출/신경학적 위험 질문 | Diplopia, Proptosis 토큰 감지 시, 다음 질문을 수행해야 한다: | P0 |
| | | **E1. 복시**: | |
| | | - "한쪽 눈을 가리면 겹침이 사라지나요?(양안 복시)" | |
| | | - "복시가 갑자기 시작했나요?" | |
| | | - "동시에 심한 두통/신경증상이 있나요?" | |
| | | **E2. 안구돌출/압박**: | |
| | | - "눈이 튀어나온 것 같나요?" | |
| | | - "통증/시력저하/복시가 함께 있나요?" | |
| **FR-307** | SafetyGate 라우팅 로직 *(v1.3: RoutingRule 기반)* | 레드플래그 질문에 "Yes" 응답 시 다음 로직을 수행해야 한다: | P0 |
| | | 1. 해당 질문에 연결된 위험 우선 질환(ifYesRiskDisease)을 식별 | |
| | | 2. 해당 질환의 트리아지 레벨이 ER_NOW/SAME_DAY이면 **즉시 라우팅** | |
| | | 3. SafetyGate 라우팅은 스코어링 결과보다 **우선** 적용 | |
| | | 4. 라우팅 결정과 근거(어떤 질문에 Yes)를 Trace에 기록 | |
| | | **라우팅 규칙은 RoutingRule 인스턴스로 KG에 저장하고, 앱은 rulePriority 순서에 따라 결정론적으로 적용한다** *(v1.3: FR-210)* | |
| **FR-308** | SafetyGate 응답의 스코어 반영 | SafetyGate 질문에 대한 "Yes" 응답은 해당 질환의 스코어에 가산점(+2~+3)을 부여하여 Top-k 랭킹에도 영향을 줘야 한다. | P1 |
| **FR-309** | 레드플래그 질문 FN 최소화 | SafetyGate 질문 세트는 응급 질환의 FN(False Negative)을 최소화하도록 설계해야 한다. 질문이 누락되어 응급 질환을 놓치는 경우가 없어야 한다. | P0 |

### 4.5 케이스 관리

| ID | 요구사항 | 설명 | 우선순위 |
|----|----------|------|----------|
| **FR-401** | 케이스 생성 | 환자 입력에서 Observation을 추출하여 PatientCase 인스턴스(ABox)를 자동 생성해야 한다. | P0 |
| **FR-402** | 케이스 저장 | 생성된 PatientCase를 KG에 영구 저장하여 이력/학습 자산으로 관리할 수 있어야 한다. | P1 |
| **FR-403** | 케이스 원문 연결 | PatientCase에 원본 텍스트(provenance)를 연결하여 추출 결과를 검증할 수 있어야 한다. | P1 |
| **FR-404** | 케이스 ID 체계 | 각 케이스에 고유 ID를 부여해야 한다. 형식: `Case_YYYYMMDD_NNNN` | P0 |
| **FR-405** | SafetyGate 응답 저장 | 케이스별로 SafetyGate 질문 응답 이력(질문ID, 응답, 활성화된 클러스터, 라우팅 결정)을 저장해야 한다. | P0 |

### 4.6 지식 자산화 및 확장

| ID | 요구사항 | 설명 | 우선순위 |
|----|----------|------|----------|
| **FR-501** | 표준 코드 연결 | Disease ↔ ICD-10/KCD, Finding ↔ SNOMED CT 코드를 URI로 연결할 수 있어야 한다. | P2 |
| **FR-502** | 진료 의사결정 요소 확장 | 질환별 권장 조치(recommendedAction), 금기(contraindication), 레드플래그 에스컬레이션 정보를 추가할 수 있어야 한다. | P2 |
| **FR-503** | 검사/소견 확장 | 질환별 관련 검사(exam), 소견(sign), 영상(imaging) 정보를 추가 연결할 수 있어야 한다. | P2 |
| **FR-504** | 참조문헌(Reference) 관리 및 per-EvidenceItem 연결 | 참조문헌은 다음 **3단계 연결**을 모두 지원해야 한다: | P0 |
| | | 1. **Disease 수준**: 각 질환에 연결된 참조문헌(질환 개요/가이드라인) | |
| | | 2. **EvidenceItem 수준**: 각 개별 증거 항목(증상-가중치 매핑)의 근거가 되는 참조문헌. 가중치가 해당 값으로 설정된 이유를 추적할 수 있어야 한다 | |
| | | 3. **SafetyGateQuestion 수준**: 각 레드플래그 질문의 임상적 근거가 되는 참조문헌 | |
| | | v1 기준 54건의 참조문헌(AAO, Mayo Clinic, Cleveland Clinic, EyeWiki, StatPearls, NEI, ASRS 등)을 초기 적재하며, 추가/수정이 가능해야 한다. PROV-O 패턴을 활용하여 `prov:wasDerivedFrom` 관계로 출처를 명시한다. | |
| **FR-505** | 질환군 확장 | v1 범위(30개) 외 질환을 온톨로지 수정 없이 새로운 Disease + ScoringProfile 추가만으로 확장할 수 있어야 한다. | P1 |
| **FR-506** | 클러스터 확장 | 새로운 증세 클러스터를 온톨로지 수정 없이 SymptomCluster 인스턴스 추가만으로 확장할 수 있어야 한다. | P1 |
| **FR-507** | 근거 추적 체인(Provenance Chain) | 시스템의 모든 판단 근거에 대해 **End-to-End 출처 추적 체인**을 제공해야 한다. 추적 체인은 다음 경로를 완전히 지원해야 한다: | P0 |
| | | **스코어링 근거 추적**: `Patient Input → Observation → EvidenceItem → Reference → URL` | |
| | | **SafetyGate 근거 추적**: `Patient Input → Cluster Detection → SafetyGateQuestion → Reference → URL` | |
| | | **역방향 추적**: `Reference → linked_evidence_items / linked_safety_gate_questions → Disease` | |
| | | 이 추적 체인은 API 응답(OR-003)에서 `provenance_chain`으로 명시되며, SPARQL 질의(FR-602)를 통해 프로그래밍적으로 탐색 가능해야 한다. W3C PROV-O 패턴(`prov:wasDerivedFrom`, `prov:wasGeneratedBy`)을 활용한다. | |

### 4.7 SPARQL 질의 지원

| ID | 요구사항 | 설명 | 우선순위 |
|----|----------|------|----------|
| **FR-601** | 점수 합산 질의 | 환자 케이스에 대한 질환별 점수 합산을 SPARQL로 수행할 수 있어야 한다. | P0 |
| **FR-602** | 근거 추출 + 참조문헌 추적 질의 | 특정 질환에 대해 매칭된 EvidenceItem 목록과 **각 EvidenceItem에 개별 연결된 참조문헌**을 SPARQL로 추출할 수 있어야 한다. 질의 결과는 `EvidenceItem → finding, weight, polarity → Reference(ref_number, source_org, title, url)` 형태의 조인 결과를 반환해야 한다. 예시 SPARQL 패턴: | P0 |
| | | ```sparql | |
| | | SELECT ?finding ?weight ?polarity ?refNum ?refSource ?refTitle ?refURL | |
| | | WHERE { | |
| | |   :Disease_RD :hasProfile ?profile . | |
| | |   ?profile :hasEvidence ?ei . | |
| | |   ?ei :evidenceOf ?finding ; | |
| | |       :weight ?weight ; | |
| | |       :polarity ?polarity ; | |
| | |       :hasReference ?ref . | |
| | |   ?ref :refNumber ?refNum ; | |
| | |        :refSource ?refSource ; | |
| | |        :refTitle ?refTitle ; | |
| | |        :refURL ?refURL . | |
| | | } ORDER BY DESC(?weight) | |
| | | ``` | |
| **FR-603** | 증상 역추적 질의 | 특정 증상이 관련된 모든 질환과 가중치를 SPARQL로 조회할 수 있어야 한다. | P1 |
| **FR-604** | 탐색적 질의 | "광과민이 있는 급성 단안 시력저하에서 위험 질환 후보"와 같은 복합 조건 질의를 지원해야 한다. | P1 |
| **FR-605** | 클러스터별 질환 질의 | 특정 클러스터에 소속된 질환, 토큰, 레드플래그 질문을 SPARQL로 조회할 수 있어야 한다. | P1 |
| **FR-606** | 참조문헌별 질환 질의 | 특정 참조문헌에 연결된 모든 질환과 EvidenceItem을 SPARQL로 조회할 수 있어야 한다. | P1 |

### 4.8 Web UI (KG 시각화) *(v1.4 NEW)*

| ID | 요구사항 | 설명 | 우선순위 |
|----|----------|------|----------|
| **UI-001** | 웹 그래프 뷰어 | Disease, Finding, SymptomCluster, Reference, ScoringProfile 등 KG 엔티티를 **노드**로 렌더링하고, 관계(hasProfile, hasEvidence, evidenceOf, hasReference, belongsToCluster 등)를 **엣지**로 시각화해야 한다. 노드 타입별 색상/아이콘 구분, 엣지에 관계명 라벨 표시를 지원한다. | P1 |
| **UI-002** | 검색/필터 | 질환명(한글/영문), 증상 토큰, 클러스터명으로 **실시간 검색**하고, 검색 결과 노드를 중심으로 서브그래프를 강조(highlight) 표시해야 한다. Top-k 랭킹 결과의 질환을 클릭하면 해당 질환의 ScoringProfile → EvidenceItem → Finding 서브그래프가 펼쳐져야 한다. | P1 |
| **UI-003** | Provenance 오버레이 | EvidenceItem 노드를 선택하면, 해당 항목에서 Reference(출처)까지의 **추적 경로를 하이라이트**해야 한다 (FR-507 Provenance Chain의 시각적 구현). 경로: `EvidenceItem → hasReference → Reference → refURL`. SafetyGateQuestion에서도 동일한 Reference 추적 경로를 지원한다. | P1 |
| **UI-004** | Case trace 뷰어 | 환자 케이스(PatientCase) 입력 결과를 시각화해야 한다: (1) Case → Observation 목록, (2) 매칭된 EvidenceItem별 기여 점수(contribution), (3) per-contribution 참조문헌 표시 (OR-003), (4) SafetyGate 응답 및 라우팅 결과 표시 (OR-106). 스코어 바 차트 또는 기여도 분해 뷰를 제공한다. | P1 |
| **UI-005** | TBox/ABox 그래프 분리 토글 | 온톨로지 스키마(TBox: 클래스 계층, 관계 정의)와 인스턴스 데이터(ABox: 질환/프로파일/케이스)를 **토글로 전환**하여 볼 수 있어야 한다 (NFR-203 Named Graph 분리에 대응). TBox 뷰에서는 클래스 계층(Finding → Pain → PainSevere 등)과 관계 구조를 표시하고, ABox 뷰에서는 실제 질환/프로파일/케이스 인스턴스를 표시한다. | P2 |

> **구현 방식(권장)**: 커스텀 웹앱 방식을 채택한다. 백엔드는 기존 FastAPI 서버에 그래프 조회 API(`/api/v1/graph/subgraph`, `/api/v1/graph/path`)를 추가하고, 프론트엔드는 **Cytoscape.js**(또는 Sigma.js/D3)를 사용하여 인터랙티브 그래프를 렌더링한다. 이 방식은 OR-003(설명 trace), FR-507(provenance chain)를 UX로 정확히 구현할 수 있다. (대안: GraphDB Workbench / WebVOWL 플러그인은 "바로 보기"는 쉬우나 커스터마이즈 제한)

---

## 5. 비기능 요구사항 (NFR)

### 5.1 확장성

| ID | 요구사항 | 설명 | 우선순위 |
|----|----------|------|----------|
| **NFR-001** | 질환 수 확장 | v1의 30개 질환에서 최소 200개 이상의 안과 질환으로 확장 가능해야 한다. 온톨로지 스키마 변경 없이 인스턴스(ABox) 추가만으로 확장 가능해야 한다. | P1 |
| **NFR-002** | 토큰 수 확장 | 현재 약 30개 증상 토큰에서 최소 500개 이상으로 확장 가능해야 한다. | P1 |
| **NFR-003** | 동의어 수 확장 | 토큰당 동의어/표현 변형을 최소 20개 이상 등록할 수 있어야 한다. | P1 |
| **NFR-004** | 다국어 확장 | 현재 한국어/영어 외 추가 언어의 라벨/동의어를 추가할 수 있는 구조여야 한다. | P2 |
| **NFR-005** | 도메인 확장 | 안과 외 다른 진료과(이비인후과, 피부과 등)의 질환군으로 온톨로지 프레임워크(클러스터+SafetyGate+스코어링 패턴)를 재사용할 수 있도록 범용적으로 설계해야 한다. | P2 |
| **NFR-006** | 클러스터 확장 | 5개 대 클러스터, 12개 서브 클러스터에서 추가 클러스터를 자유롭게 확장할 수 있어야 한다. | P1 |
| **NFR-007** | 참조문헌 확장 | 54건의 초기 참조문헌에서 무제한 추가 가능해야 한다. | P1 |

### 5.2 상호운용성

| ID | 요구사항 | 설명 | 우선순위 |
|----|----------|------|----------|
| **NFR-101** | RDF/OWL 표준 준수 | W3C RDF 1.1, OWL 2 DL 표준을 준수해야 한다. | P0 |
| **NFR-102** | 데이터 직렬화 | TTL(Turtle), JSON-LD, N-Triples, RDF/XML 형식의 직렬화를 지원해야 한다. | P1 |
| **NFR-103** | SPARQL 1.1 호환 | SPARQL 1.1 Query/Update 표준을 완전히 지원해야 한다. | P0 |
| **NFR-104** | 외부 온톨로지 연결 | SNOMED CT, ICD-10, PROV-O 등 외부 온톨로지/보캐블러리와의 연결(owl:sameAs, skos:exactMatch 등)을 지원해야 한다. | P2 |
| **NFR-105** | API 표준 | RESTful API(OpenAPI 3.0 스펙)를 제공해야 한다. | P0 |

### 5.3 유지보수성

| ID | 요구사항 | 설명 | 우선순위 |
|----|----------|------|----------|
| **NFR-201** | 버전 관리 | 온톨로지(TBox), ScoringProfile, Lexicon, SafetyGate 질문 세트 각각에 대해 독립적인 버전 관리가 가능해야 한다. | P1 |
| **NFR-202** | 변경 이력 | 모든 지식 자산(프로파일, 토큰 사전, 온톨로지, 레드플래그 질문)의 변경 이력(who, when, what)을 추적할 수 있어야 한다. | P1 |
| **NFR-203** | 모듈화 (Named Graph) *(v1.3: P1→P0 승격)* | 온톨로지(TBox), 정적 지식(ABox/Profiles), 클러스터/SafetyGate, 참조문헌, 케이스 데이터를 별도 Named Graph로 분리하여 독립적으로 관리/백업/롤백할 수 있어야 한다. **권장 Named Graph 구조**: `graph/tbox`, `graph/profiles`, `graph/references`, `graph/cases` | P0 |
| **NFR-204** | 테스트 가능성 | 온톨로지 일관성, 추출 정확도, 스코어링 정확도, SafetyGate 라우팅 정확도를 자동화된 테스트로 검증할 수 있어야 한다. | P1 |

### 5.4 보안 및 개인정보

| ID | 요구사항 | 설명 | 우선순위 |
|----|----------|------|----------|
| **NFR-301** | 개인정보 비식별화 | PatientCase에는 환자 개인 식별 정보를 저장하지 않아야 한다. 케이스 ID는 비식별 고유키를 사용한다. | P0 |
| **NFR-302** | 접근 제어 | 지식 관리(온톨로지/프로파일/SafetyGate 수정)와 질의(읽기) 권한을 분리해야 한다. | P1 |
| **NFR-303** | 감사 로그 | 지식 변경 작업(추가/수정/삭제)에 대한 감사 로그를 기록해야 한다. | P1 |
| **NFR-304** | 의료 데이터 규정 준수 | 의료 데이터 관련 규정(개인정보보호법, 의료법)을 준수하는 데이터 처리 정책을 적용해야 한다. | P0 |

### 5.5 사용성

| ID | 요구사항 | 설명 | 우선순위 |
|----|----------|------|----------|
| **NFR-401** | 설명 가능성 | 모든 랭킹 결과에는 인간이 이해 가능한 근거 설명이 동반되어야 한다. "블랙박스" 점수는 허용하지 않는다. | P0 |
| **NFR-402** | 응답 해석 용이성 | API 응답은 비전문가(간호사, 일반 의사)도 이해할 수 있는 한글 라벨을 포함해야 한다. 영문 라벨도 병기한다. | P0 |
| **NFR-403** | 오류 메시지 명확성 | 입력 오류, 매핑 실패 등의 경우 원인과 해결 방법을 명확히 안내하는 오류 메시지를 제공해야 한다. | P1 |
| **NFR-404** | SafetyGate 질문 가독성 | 레드플래그 질문은 환자/보호자가 이해할 수 있는 쉬운 한국어로 작성되어야 한다. 의학 용어는 괄호 내 부연 설명을 포함한다. | P0 |

### 5.6 신뢰성

| ID | 요구사항 | 설명 | 우선순위 |
|----|----------|------|----------|
| **NFR-501** | 결정론적 결과 *(v1.3 강화)* | 동일한 입력에 대해 항상 동일한 랭킹 결과를 반환해야 한다(결정론적 스코어링). **점수 합산, override 규칙 적용, 라우팅 결정은 모두 SPARQL 집계 + 애플리케이션 로직에서 수행하며, OWL Reasoner의 비결정론적 추론에 의존하지 않는다.** LLM은 토큰 후보 생성에만 사용하고, 최종 매핑은 Lexicon/규칙 기반으로 확정한다. | P0 |
| **NFR-502** | Graceful Degradation | LLM 보조 추출이 실패하더라도 규칙 기반 추출만으로 기본적인 스코어링이 동작해야 한다. | P0 |
| **NFR-503** | 데이터 백업/복구 | Triplestore 데이터의 정기 백업 및 특정 시점 복구(Point-in-Time Recovery)를 지원해야 한다. | P1 |
| **NFR-504** | SafetyGate Fail-Safe | SafetyGate 모듈 장애 시에도 스코어링 기반 트리아지는 정상 동작해야 한다. SafetyGate 비활성 상태에서는 스코어링 결과만으로 랭킹을 제공하되, 사용자에게 "SafetyGate 비활성" 경고를 표시한다. | P0 |
| **NFR-505** | 근거 추적 가능성 (Per-Item 필수) *(v1.3: SHACL 강제)* | 모든 EvidenceItem은 최소 1건의 참조문헌과 **개별적으로** 연결되어야 한다(질환 수준 연결만으로는 부족). 참조문헌 없는 EvidenceItem은 시스템 적재 시 **오류**(경고가 아닌)를 발생시키며, 적재를 거부한다. SafetyGateQuestion도 동일한 기준을 적용한다. **적재 거부는 SHACL Shapes(FR-008)로 구현한다.** | P0 |

---

## 6. 구현 요구사항 (IMPL)

### 6.1 기술 스택

| ID | 요구사항 | 설명 | 우선순위 |
|----|----------|------|----------|
| **IMPL-001** | 온톨로지 형식 | OWL 2 DL / Turtle(.ttl) 형식으로 온톨로지를 작성한다. | P0 |
| **IMPL-002** | Triplestore | Apache Jena Fuseki를 기본 Triplestore으로 사용한다. (대안: GraphDB, Blazegraph) | P0 |
| **IMPL-003** | Reasoner (범위 한정) *(v1.3 보완)* | Apache Jena 내장 Reasoner를 기본으로 사용한다. 필요 시 Pellet/HermiT로 교체 가능해야 한다. **단, Reasoner는 계층 추론(Finding hierarchy)과 일관성 검증에만 사용한다. 점수 합산/override/라우팅 결정은 SPARQL 집계 + 애플리케이션 로직에서 결정론적으로 수행한다.** | P1 |
| **IMPL-004** | 서비스 프레임워크 | Python FastAPI로 REST API 서버를 구현한다. | P0 |
| **IMPL-005** | RDF 라이브러리 | Python rdflib을 사용하여 RDF 데이터를 프로그래밍적으로 생성/조작한다. | P0 |
| **IMPL-006** | SPARQL 클라이언트 | SPARQLWrapper 또는 rdflib의 SPARQL 기능을 사용하여 Fuseki와 통신한다. | P0 |
| **IMPL-007** | LLM 통합 | 토큰 추출 보조를 위해 Claude API(또는 동급 LLM)를 통합한다. | P1 |
| **IMPL-008** | 컨테이너화 | 전체 시스템(Fuseki + API 서버)을 Docker Compose로 배포 가능하게 패키징한다. | P1 |
| **IMPL-009** | 프론트엔드 프레임워크 *(v1.4 NEW)* | React(또는 Vue) + **Cytoscape.js**를 사용하여 KG 그래프 뷰어 웹앱을 구현한다. Cytoscape.js는 대규모 그래프 렌더링, 레이아웃 알고리즘(force-directed, hierarchical 등), 이벤트 핸들링을 기본 지원한다. (대안: Sigma.js, D3.js) | P1 |
| **IMPL-010** | 그래프 API *(v1.4 NEW)* | FastAPI에 그래프 시각화 전용 엔드포인트를 추가한다. SPARQL 결과를 Cytoscape.js 호환 JSON(nodes/edges 배열) 형태로 변환하여 반환한다. | P1 |

### 6.2 산출물(Artifacts)

| ID | 산출물 | 파일명 / 형식 | 설명 | 우선순위 |
|----|--------|---------------|------|----------|
| **IMPL-101** | 질환 목록 | `disease_list_v1.csv` | 30개 질환의 ID, 한글명, 영문명, ICD-10 코드, 트리아지 레벨, 참조번호 | P0 |
| **IMPL-102** | 토큰 목록 | `token_list_v1.csv` | 증상/위험요인 토큰의 ID, 한글명, 영문명, 카테고리, 상위 개념, 소속 클러스터 | P0 |
| **IMPL-103** | 토큰 사전 | `lexicon.yaml` | 토큰별 동의어, 표현 패턴, 정규식, LLM 힌트 | P0 |
| **IMPL-104** | 슬롯 스키마 | `slot_schema.json` | onset, laterality, severity, negation, modifiers의 허용 값과 기본값 | P0 |
| **IMPL-105** | 온톨로지 TBox | `ontology.ttl` | 클래스, 관계, 속성, 제약 정의 (SymptomCluster, SafetyGateQuestion, Reference 포함) | P0 |
| **IMPL-106** | 스코어링 프로파일 | `profiles.ttl` | 30개 질환의 ScoringProfile + EvidenceItem + 참조문헌 연결 전체 | P0 |
| **IMPL-107** | 정규화 가이드 | `normalization_guideline.md` | 토큰화/슬롯화 작성 규칙 문서 | P0 |
| **IMPL-108** | 샘플 케이스 | `sample_cases.ttl` | 테스트용 환자 케이스 10개 (레드플래그 포함, SafetyGate 응답 포함) | P0 |
| **IMPL-109** | SPARQL 질의 | `queries.sparql` | 랭킹, 근거 추출, 역추적, 클러스터 질의 등 핵심 질의 템플릿 | P0 |
| **IMPL-110** | 설명 출력 스키마 | `explanation_schema.json` | API 응답의 JSON 스키마 (OpenAPI 호환, 참조문헌/SafetyGate 결과 포함) | P0 |
| **IMPL-111** | 스코어링 엔진 | `ranker.py` | 점수 산출 + 근거 설명 생성 로직 | P0 |
| **IMPL-112** | API 서버 | `server.py` | FastAPI 기반 REST API 서버 | P0 |
| **IMPL-113** | 추출 엔진 | `extractor.py` | 텍스트 → Observation 변환 (규칙 + LLM) | P0 |
| **IMPL-114** | 참조문헌 데이터 | `references.yaml` | 54건 참조문헌(번호, 출처기관, URL, 설명, 연결 질환 ID) | P0 |
| **IMPL-115** | 클러스터 정의 | `clusters.yaml` | 5개 대 클러스터, 12개 서브 클러스터 정의 + 소속 토큰 매핑 | P0 |
| **IMPL-116** | SafetyGate 질문 세트 | `safety_gate_questions.yaml` | 클러스터별 레드플래그 질문(텍스트, 연결 질환, 라우팅 레벨) | P0 |
| **IMPL-117** | SafetyGate 엔진 | `safety_gate.py` | 클러스터 감지 → 질문 활성화 → 응답 수집 → 라우팅 결정 로직 | P0 |
| **IMPL-118** | Docker 구성 | `docker-compose.yml` | Fuseki + API 서버 컨테이너 구성 | P1 |
| **IMPL-119** | EvidenceItem SHACL *(v1.3 NEW)* | `evidenceitem_min_reference.shacl` | EvidenceItem 적재 검증: hasReference ≥1, weight(-5~+5), polarity, evidenceOf 필수 (FR-008, NFR-505) | P0 |
| **IMPL-120** | SafetyGateQuestion SHACL *(v1.3 NEW)* | `safetyquestion_min_reference.shacl` | SafetyGateQuestion 적재 검증: hasReference ≥1, questionText 필수 (FR-008, NFR-505) | P0 |
| **IMPL-121** | KG 뷰어 프론트엔드 *(v1.4 NEW)* | `web/` 디렉토리 | React + Cytoscape.js 기반 KG 그래프 뷰어 웹앱. 그래프 렌더링, 검색/필터, Provenance 하이라이트, Case trace 뷰 포함 (UI-001~UI-005) | P1 |

### 6.3 데이터 모델 상세

#### 6.3.1 Observation (환자 입력에서 추출하는 단위)

```
Observation:
  entity: URI (Finding / RiskFactor / RedFlag)
  status: enum (present / absent / unknown → default: unknown)  ← v1.3: 3값 필수 (FR-109)
  onset: enum (acute / subacute / chronic / gradual / unknown → default: unknown)
  laterality: enum (unilateral / bilateral / unknown → default: unknown)
  severity: enum (mild / moderate / severe / unknown → default: unknown)
  confidence: float (0.0 ~ 1.0 → default: 1.0 for structured, variable for NLP)
  source_text: string (원문 발췌, provenance용)
```

> **v1.3 변경**: 기존 `present: boolean`을 `status: enum(present/absent/unknown)` 3값으로 교체. `required_absent` 극성(FR-110)은 status=absent일 때만 적용되며, unknown은 미적용(0점)으로 처리.

#### 6.3.2 EvidenceItem (질환 프로파일 구성 단위)

```
EvidenceItem:
  entity: URI (Finding / RiskFactor / RedFlag)
  weight: integer (-5 ~ +5)
  polarity: enum (positive / negative / required_absent)
  condition: Condition (optional, 예: onset=acute)
  note: string (설명 문구, 예: "Curtain은 RD 강력 시사")
  references: list[URI] (참조문헌 URI 목록)
```

#### 6.3.3 ScoringProfile (질환별 프로파일)

```
ScoringProfile:
  disease: URI (Disease)
  evidence_items: list[EvidenceItem]
  triage_level: enum (ER_NOW / SAME_DAY / URGENT / ROUTINE / SELF_CARE)
  references: list[URI] (질환 수준의 참조문헌)
  version: string (예: "v1.0")
  last_modified: datetime
  modified_by: string
```

#### 6.3.4 SymptomCluster (증세 클러스터)

```
SymptomCluster:
  cluster_id: string (예: "A", "A1", "B3")
  label_ko: string (한글 라벨)
  label_en: string (영문 라벨)
  parent_cluster: URI (대 클러스터, 서브 클러스터인 경우)
  member_tokens: list[URI] (소속 Finding/RiskFactor)
  routing_level: enum (ER_NOW / SAME_DAY / URGENT / ROUTINE)
  questions: list[SafetyGateQuestion]
```

#### 6.3.5 SafetyGateQuestion (레드플래그 질문)

```
SafetyGateQuestion:
  q_id: string (예: "A1_Q1")
  cluster: URI (소속 SymptomCluster)
  question_text: string (한글 질문 텍스트)
  if_yes_risk_diseases: list[URI] (Yes 시 위험 질환 목록)
  routing_if_yes: enum (ER_NOW / SAME_DAY / URGENT)
  references: list[URI] (이 질문의 임상적 근거가 되는 참조문헌 URI 목록)
```

> **참조문헌 연결 의무**: 각 SafetyGateQuestion은 해당 레드플래그 질문의 임상적 근거가 되는 참조문헌과 반드시 연결되어야 한다. 예: "A1_Q2: 통증 없이 한쪽이 갑자기 안 보이나요?" → `[6] AAO. Central Retinal Artery Occlusion`, `[7] Mayo Clinic. Central Retinal Artery Occlusion`.

#### 6.3.6 SafetyGateResponse (질문 응답 기록)

```
SafetyGateResponse:
  case: URI (PatientCase)
  question: URI (SafetyGateQuestion)
  answer: boolean (Yes=true / No=false)
  timestamp: datetime
```

#### 6.3.7 Reference (참조문헌)

```
Reference:
  ref_number: integer (1~54, v1 기준)
  source_org: string (출처 기관: AAO, Mayo Clinic, etc.)
  title: string (문헌 제목)
  url: anyURI (원문 URL)
  linked_diseases: list[URI] (연결 질환)
  linked_evidence_items: list[URI] (이 참조문헌을 근거로 하는 EvidenceItem URI 목록)
  linked_safety_gate_questions: list[URI] (이 참조문헌을 근거로 하는 SafetyGateQuestion URI 목록)
```

> **양방향 추적**: Reference는 `linked_diseases`(질환 수준), `linked_evidence_items`(개별 근거 항목 수준), `linked_safety_gate_questions`(레드플래그 질문 수준)의 3단계 양방향 연결을 지원한다. 이를 통해 특정 참조문헌이 시스템의 어떤 판단 근거에 사용되는지 역추적할 수 있다.

### 6.4 API 엔드포인트

| 메서드 | 경로 | 설명 | 요청 Body | 응답 |
|--------|------|------|-----------|------|
| POST | `/api/v1/triage` | 증상 입력 → 랭킹 결과 (SafetyGate 포함) | `{ text?, observations?, risk_factors?, safety_gate_responses?, top_k? }` | 질환 랭킹 + 근거 + 트리아지 액션 + SafetyGate 결과 + 참조문헌 |
| POST | `/api/v1/safety-gate` | 클러스터 감지 → 레드플래그 질문 반환 | `{ observations, risk_factors }` | 활성화된 클러스터 + 질문 세트 |
| POST | `/api/v1/safety-gate/respond` | SafetyGate 질문 응답 → 라우팅 결정 | `{ case_id, responses: [{q_id, answer}] }` | 라우팅 결정 + 위험 질환 + 트리아지 액션 |
| GET | `/api/v1/diseases/{id}` | 질환 상세 조회 | - | 질환 정보 + ScoringProfile + 참조문헌 |
| GET | `/api/v1/findings/{id}` | 증상 역추적 | - | 관련 질환 목록 + 가중치 |
| GET | `/api/v1/diseases` | 전체 질환 목록 | - | 질환 ID/한글명/영문명/트리아지 레벨 목록 |
| GET | `/api/v1/findings` | 전체 증상 토큰 목록 | - | 토큰 ID/명칭/카테고리/클러스터 목록 |
| GET | `/api/v1/clusters` | 전체 클러스터 목록 | - | 클러스터 계층 + 소속 토큰 + 질문 수 |
| GET | `/api/v1/clusters/{id}` | 클러스터 상세 | - | 클러스터 정보 + 질문 세트 + 위험 질환 |
| GET | `/api/v1/references` | 전체 참조문헌 목록 | - | 참조문헌 번호/출처/URL/연결 질환 |
| GET | `/api/v1/references/{ref_number}` | 참조문헌 상세 | - | 참조문헌 정보 + 연결 질환/EvidenceItem |
| POST | `/api/v1/extract` | 텍스트 → 토큰 추출만 | `{ text }` | 추출된 Observation 목록 + 신뢰도 + 클러스터 분류 |
| POST | `/api/v1/sparql` | 자유 SPARQL 질의 | `{ query }` | SPARQL 결과 (관리자 전용) |
| GET | `/api/v1/cases/{id}` | 케이스 이력 조회 | - | 케이스 상세 + SafetyGate 응답 이력 |
| GET | `/api/v1/health` | 헬스 체크 | - | 시스템 상태 |
| GET | `/api/v1/graph/subgraph` *(v1.4 NEW)* | 노드 중심 서브그래프 조회 (UI-001) | `?node_uri=...&depth=2&node_types=Disease,Finding` | Cytoscape.js 호환 JSON `{ nodes: [...], edges: [...] }`. 지정 노드에서 depth 홉 이내의 서브그래프를 반환한다. 노드 타입/관계 타입 필터 지원 |
| GET | `/api/v1/graph/path` *(v1.4 NEW)* | 두 노드 간 경로 조회 (UI-003) | `?source=...&target=...&max_depth=5` | 두 노드 사이의 최단 경로(노드/엣지 목록)를 반환한다. Provenance 경로 추적(EvidenceItem → Reference)에 사용 |
| GET | `/api/v1/graph/overview` *(v1.4 NEW)* | KG 전체 요약 통계 (UI-005) | `?graph=tbox\|abox\|all` | Named Graph별 노드/엣지 수, 클래스별 인스턴스 수, 관계별 트리플 수 등 요약 통계 반환 |

### 6.5 구현 로드맵 (단계별)

| 단계 | 내용 | 산출물 | 선행 조건 |
|------|------|--------|-----------|
| **Phase 1** | 온톨로지 + 토큰 사전 + 표→프로파일 변환 + 참조문헌 적재 + 클러스터/SafetyGate 질문 정의 (1차 자산화) | ontology.ttl, profiles.ttl, lexicon.yaml, references.yaml, clusters.yaml, safety_gate_questions.yaml, token/disease CSVs | - |
| **Phase 2** | 케이스 추출기(규칙+LLM) + SafetyGate 엔진 + 랭커 + 설명 트레이스 (MVP API) | extractor.py, safety_gate.py, ranker.py, server.py, queries.sparql | Phase 1 |
| **Phase 3** | Web UI — KG 그래프 뷰어 + 검색/필터 + Provenance 시각화 + Case trace 뷰 *(v1.4 NEW)* | `web/` 디렉토리 (React + Cytoscape.js), 그래프 API 엔드포인트 | Phase 2 |
| **Phase 4** | SafetyGate 라우팅 고도화 + 조건부 가중치 + override 규칙 + 참조문헌 연결 완성 | 규칙 확장, 테스트 케이스 검증 | Phase 2 |
| **Phase 5** | 표준 코드/근거 추적/버전 관리/확장 질환군 → 자산화 고도화 | 표준 코드 매핑, provenance, versioning | Phase 4 |

### 6.6 검증용 샘플 시나리오 (BACKGROUND.md 기반)

시스템 검증 시 다음 3가지 시나리오를 Gold Standard로 사용한다:

| 시나리오 | 입력 텍스트 | 기대 토큰 | 기대 Top-5 (1위 강조) | SafetyGate 트리거 |
|----------|------------|-----------|----------------------|-------------------|
| S1 | "무지개 링, 눈이 터질 듯 아프고, 토할 것 같아요, 시야가 뿌옇게" | Halo, PainSevere, NauseaVom, Blur | **(12) AACG** ≫ 백내장 ≫ 공막염 ≫ 포도막염 ≫ 각막궤양 | B3 (두통/오심/구토 + 눈 통증) → ER_NOW |
| S2 | "번쩍임이 있고 날파리가 갑자기 늘었고, 커튼처럼 가려져요" | Flashes, Floaters, Curtain | **(18) RD** ≫ PVD ≫ DR ≫ RVO ≫ 포도막염 | A2 (커튼/가림) + C1 (비문증 급증) → ER_NOW |
| S3 | "렌즈 끼고 잤는데 통증+눈부심(빛 아픔)+시력저하" | ContactLensRisk, PainSevere, Photophobia, Blur | **(7) 각막궤양** ≫ 각막찰과상 ≫ 각막이물 ≫ HSV ≫ 포도막염 | D1 (콘택트렌즈 사용자) → SAME_DAY/ER_NOW |

---

## 7. 성능 요구사항 (PERF)

### 7.1 응답 시간

| ID | 요구사항 | 기준값 | 측정 조건 | 우선순위 |
|----|----------|--------|-----------|----------|
| **PERF-001** | 트리아지 API 전체 응답 시간 | ≤ 3초 (P95) | 텍스트 입력 → 랭킹 결과 반환 전체 파이프라인 (SafetyGate 미포함) | P0 |
| **PERF-002** | 토큰 추출 시간 (규칙 기반) | ≤ 100ms (P95) | 규칙/사전 기반 추출만 수행 시 | P0 |
| **PERF-003** | 토큰 추출 시간 (LLM 보조 포함) | ≤ 2초 (P95) | LLM API 호출 포함 시 | P1 |
| **PERF-004** | SPARQL 점수 합산 질의 시간 | ≤ 500ms (P95) | 30개 질환 전체에 대한 점수 합산 질의 | P0 |
| **PERF-005** | SPARQL 근거 추출 질의 시간 | ≤ 200ms (P95) | 단일 질환에 대한 기여도 상세 + 참조문헌 질의 | P0 |
| **PERF-006** | 헬스체크 응답 시간 | ≤ 50ms (P95) | GET /health | P0 |
| **PERF-007** | SafetyGate 질문 생성 시간 | ≤ 200ms (P95) | 토큰 → 클러스터 분류 → 질문 세트 반환 | P0 |
| **PERF-008** | SafetyGate 라우팅 결정 시간 | ≤ 100ms (P95) | 응답 수집 → 라우팅 결정 반환 | P0 |

### 7.2 처리량 (Throughput)

| ID | 요구사항 | 기준값 | 측정 조건 | 우선순위 |
|----|----------|--------|-----------|----------|
| **PERF-101** | 동시 트리아지 요청 | ≥ 50 req/s | 구조화된 입력 (LLM 미사용) | P0 |
| **PERF-102** | 동시 트리아지 요청 (LLM 포함) | ≥ 10 req/s | 자연어 입력 (LLM 보조 포함) | P1 |
| **PERF-103** | SPARQL 질의 동시 처리 | ≥ 100 query/s | 단순 조회 질의 | P1 |
| **PERF-104** | SafetyGate 동시 요청 | ≥ 100 req/s | 질문 생성 + 라우팅 결정 | P0 |

### 7.3 데이터 용량

| ID | 요구사항 | 기준값 | 설명 | 우선순위 |
|----|----------|--------|------|----------|
| **PERF-201** | 정적 지식 용량 | 30개 질환 × 평균 6개 EvidenceItem + 54 참조문헌 + 12 클러스터 + ~30 질문 = ~300 트리플 (v1) | 정적 지식 Layer는 KB 수준으로 경량 | P0 |
| **PERF-202** | 케이스 데이터 누적 | ≥ 100만 케이스 저장 | 1건당 약 15~25 트리플(SafetyGate 응답 포함), 총 1,500만~2,500만 트리플 수용 | P1 |
| **PERF-203** | 질의 성능 유지 | PERF-004/005 기준 유지 | 케이스 100만 건 누적 상태에서도 정적 지식 질의 성능이 저하되지 않아야 한다 (Named Graph 분리로 달성) | P1 |

### 7.4 정확도

| ID | 요구사항 | 기준값 | 측정 방법 | 우선순위 |
|----|----------|--------|-----------|----------|
| **PERF-301** | 토큰 추출 정밀도(Precision) | ≥ 0.90 | 표준 테스트 셋(100문장) 대비 정밀도 | P0 |
| **PERF-302** | 토큰 추출 재현율(Recall) | ≥ 0.85 | 표준 테스트 셋(100문장) 대비 재현율 | P0 |
| **PERF-303** | 레드플래그 추출 재현율 | ≥ 0.95 | 레드플래그 토큰(SuddenVisionLoss, PainSevere+NauseaVom, Curtain, Flashes+Floaters, ContactLensRisk+PainSevere+Photophobia) 재현율. 레드플래그 놓침은 치명적이므로 높은 기준 적용 | P0 |
| **PERF-304** | 부정 표현 정확도 | ≥ 0.90 | "없다/않다/아니다" 등 부정 표현의 정확한 감지율 | P0 |
| **PERF-305** | Top-1 정확도 | ≥ 0.70 | 전문의 진단 Gold Standard 대비, 1순위 질환 일치율 | P1 |
| **PERF-306** | Top-3 적중률 | ≥ 0.85 | 전문의 진단이 상위 3개 질환 내에 포함되는 비율 | P1 |
| **PERF-307** | Top-5 적중률 | ≥ 0.92 | 전문의 진단이 상위 5개 질환 내에 포함되는 비율 | P1 |
| **PERF-308** | 응급 질환 FN율 | ≤ 0.03 (3%) | AACG, RD, CRAO 등 응급 질환의 False Negative 비율. Top-5 내에 포함되지 않은 비율 | P0 |
| **PERF-309** | SafetyGate 클러스터 분류 정확도 | ≥ 0.95 | 토큰 → 클러스터 자동 분류 정확도. 올바른 클러스터가 활성화되는 비율 | P0 |
| **PERF-310** | SafetyGate 라우팅 정확도 | ≥ 0.98 | "Yes" 응답 시 올바른 위험 질환/트리아지 레벨로 라우팅되는 비율 | P0 |
| **PERF-311** | 검증 시나리오 통과율 | 100% (3/3) | 6.6절 Gold Standard 시나리오(S1, S2, S3) 전체 통과 | P0 |

### 7.5 가용성

| ID | 요구사항 | 기준값 | 설명 | 우선순위 |
|----|----------|--------|------|----------|
| **PERF-401** | 서비스 가용성 | ≥ 99.5% (월간) | 계획된 유지보수 제외 | P1 |
| **PERF-402** | Triplestore 가용성 | ≥ 99.9% (월간) | 데이터 무결성 최우선 | P1 |
| **PERF-403** | 시스템 복구 시간 (RTO) | ≤ 30분 | 장애 발생 시 서비스 복구까지 소요 시간 | P1 |
| **PERF-404** | 데이터 복구 시점 (RPO) | ≤ 1시간 | 장애 발생 시 최대 데이터 손실 허용 범위 | P1 |

### 7.6 리소스 사용량

| ID | 요구사항 | 기준값 | 설명 | 우선순위 |
|----|----------|--------|------|----------|
| **PERF-501** | API 서버 메모리 | ≤ 2GB | FastAPI 서버 프로세스 기준 | P1 |
| **PERF-502** | Triplestore 메모리 | ≤ 4GB | Fuseki 프로세스 기준 (v1 데이터셋) | P1 |
| **PERF-503** | 디스크 사용량 | ≤ 10GB | 정적 지식 + 100만 케이스 누적 기준 | P1 |
| **PERF-504** | CPU 사용률 | ≤ 70% (평균) | 정상 부하 시 (peak 제외) | P1 |

---

## 8. 용어 정의

| 용어 | 정의 |
|------|------|
| **TBox (Terminological Box)** | 온톨로지 스키마 — 클래스, 관계, 제약 등 지식의 구조/규칙을 정의하는 부분 |
| **ABox (Assertional Box)** | 인스턴스 데이터 — 실제 질환, 증상, 환자 케이스 등 구체적 개체를 기술하는 부분 |
| **Named Graph** | RDF 데이터셋 내에서 트리플을 논리적으로 분리하는 단위. 스키마/정적 지식/클러스터/케이스 데이터를 분리 관리하는 데 사용 |
| **ScoringProfile** | 특정 질환에 대한 증상-가중치 매핑의 집합. 질환당 하나의 프로파일을 가진다 |
| **EvidenceItem** | ScoringProfile을 구성하는 개별 항목. 하나의 증상/위험요인과 그에 대한 가중치, 극성, 조건을 포함하며, 반드시 최소 1건의 참조문헌(Reference)과 개별 연결되어야 한다 |
| **Observation** | 환자 케이스에서 관찰/보고된 개별 소견. 증상 엔티티와 그에 대한 문맥 속성(경과, 측성, 강도, 부정)을 포함한다 |
| **SymptomCluster** | 증상 토큰들을 임상적 유사성/관련성 기준으로 그룹화한 단위. 대 클러스터(A~E)와 서브 클러스터로 계층화된다 |
| **SafetyGate** | 클러스터 기반 레드플래그 질문 체계. 환자 증상에서 특정 클러스터가 감지되면 해당 질문 세트를 활성화하여 응급 질환 FN을 최소화하는 안전망 |
| **SafetyGateQuestion** | SafetyGate에서 사용하는 개별 레드플래그 질문. "Yes" 응답 시 연결된 위험 질환으로 즉시 라우팅 |
| **Reference** | EvidenceItem, Disease, SafetyGateQuestion의 근거가 되는 학술 문헌/가이드라인. AAO, Mayo Clinic, EyeWiki, StatPearls 등의 출처를 포함하며, 3단계(질환/개별근거/레드플래그질문) 양방향 연결을 지원한다 |
| **Reification** | RDF에서 트리플(주어-술어-목적어) 자체에 메타데이터(가중치 등)를 부여하기 위해 트리플을 하나의 리소스로 표현하는 기법 |
| **Polarity** | EvidenceItem의 극성. positive(있으면 기여), negative(있으면 감점), required_absent(없음이 명시되면 기여) |
| **Red Flag** | 즉각적인 의료 개입이 필요한 위험 신호. 이를 놓치면 비가역적 손상(실명 등)의 위험이 있다 |
| **FN (False Negative)** | 실제로 양성(응급)인 케이스를 음성(비응급)으로 판단하는 오류. 트리아지 시스템에서 가장 위험한 오류 유형 |
| **Top-k** | 점수가 높은 상위 k개(기본 5개)의 질환 후보를 반환하는 방식 |
| **Provenance** | 지식의 출처와 생성/변경 이력. W3C PROV-O 온톨로지를 활용하여 표현 |
| **Triplestore** | RDF 트리플을 저장하고 SPARQL로 질의할 수 있는 전용 데이터베이스 |
| **P0~P2 우선순위** | P0: MVP 필수(Phase 1-2), P1: 핵심 확장(Phase 3), P2: 고도화(Phase 4) |

---

> **문서 끝** — 이 요구사항 명세서는 BACKGROUND.md의 도메인 지식(증세 클러스터별 레드플래그 질문, 질환-증상 가중치 매트릭스, 54건 참조문헌, KG 구축 프로세스)을 기반으로 작성되었으며, 구현 진행에 따라 지속적으로 업데이트한다.
