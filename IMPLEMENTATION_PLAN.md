# 안과 트리아지 KG 시스템 — 구현 계획서

> **문서 버전**: v1.0
> **작성일**: 2026-02-10
> **기반 문서**: REQUIREMENTS.md v1.4, REQUIREMENTS_REFINED.md v1.3, BACKGROUND.md, DESIGN.md v1.0
> **목적**: Phase 1(지식 자산화) → Phase 2(MVP API) → Phase 3(Web UI)의 구현 순서, 산출물, 의존성, 검증 기준을 명세한다.

---

## 목차

1. [현재 상태 및 구현 범위](#1-현재-상태-및-구현-범위)
2. [기술 스택](#2-기술-스택)
3. [Phase 1: 지식 자산화 (데이터 레이어)](#3-phase-1-지식-자산화)
4. [Phase 2: MVP API (애플리케이션 레이어)](#4-phase-2-mvp-api)
5. [Phase 3: Web UI (프론트엔드)](#5-phase-3-web-ui)
6. [Phase 4~5: 고도화 (향후)](#6-phase-45-고도화)
7. [구현 순서 및 의존성 다이어그램](#7-구현-순서-및-의존성-다이어그램)
8. [검증 계획](#8-검증-계획)
9. [프로젝트 디렉토리 구조](#9-프로젝트-디렉토리-구조)

---

## 1. 현재 상태 및 구현 범위

### 1.1 현재 상태

| 항목 | 상태 |
|------|------|
| 요구사항 문서 (REQUIREMENTS.md v1.4) | 완료 |
| 도메인 지식 (BACKGROUND.md) | 완료 — 클러스터, 가중치 매트릭스, 참조문헌 54건 |
| 개정 제안 + 스켈레톤 (REQUIREMENTS_REFINED.md v1.3) | 완료 — ontology/profiles/queries/SHACL 초안 |
| 설계 문서 (DESIGN.md v1.0) | 완료 — 아키텍처, 모듈, API, UI 전체 설계 |
| 코드/데이터 파일 | **없음** — 모든 것을 새로 구현해야 함 |

### 1.2 이번 구현 범위

- **Phase 1**: 지식 자산화 (데이터 전체)
- **Phase 2**: MVP API (Python FastAPI 백엔드)
- **Phase 3**: Web UI (React + Cytoscape.js)
- **Phase 4~5**: 향후 고도화 (이번 범위 제외)

---

## 2. 기술 스택

| 레이어 | 기술 | 버전 |
|--------|------|------|
| 트리플스토어 | Apache Jena Fuseki + TDB2 | 4.x (4.10.0) |
| 백엔드 | Python, FastAPI, rdflib, SPARQLWrapper, pyshacl | 3.11+ |
| 프론트엔드 | React, TypeScript, Cytoscape.js | React 18+, Cytoscape 3.x |
| 컨테이너 | Docker Compose (fuseki + api + web) | - |
| 검증 | pyshacl (SHACL), pytest | - |
| 온톨로지 편집/검증 | Protege (선택) | 5.x |

---

## 3. Phase 1: 지식 자산화

> 모든 후속 Phase의 기반. 온톨로지 스키마와 정적 지식을 RDF/TTL + YAML/JSON으로 구축한다.

### 3.1 [1-1] ontology.ttl — TBox (스키마)

| 항목 | 내용 |
|------|------|
| **파일** | `data/ttl/ontology.ttl` |
| **의존** | 없음 |
| **근거** | REQUIREMENTS_REFINED.md PART A, DESIGN.md §2.2~2.4 |

**포함 내용**:

- **핵심 클래스 14개**: Disease, Finding, RiskFactor, RedFlag, SymptomCluster, SafetyGateQuestion, TemporalPattern, Laterality, ScoringProfile, EvidenceItem, Reference, PatientCase, Observation, SafetyGateResponse
- **Rule 계층**: Rule(추상) → OverrideRule, RoutingRule
- **Condition 클래스** + 속성: condOnset, condLaterality, condModifier, condFindingPresent, condRequiresAll
- **Finding 계층**:
  - Pain → PainSevere, PainMild, PainOnEyeMovement
  - VisualSymptom → Blur, CentralScotoma, PeripheralLoss, Distortion, ColorDesaturation, SuddenVisionLoss
  - RetinalSymptom → Floaters, Flashes, Curtain
  - OcularSurfaceSymptom → ForeignBodySensation, Tearing, Discharge, Itch, DryBurn
  - OpticalSymptom → Halo, Glare, Ghosting, NightWorse
  - LidSymptom → LidPainNodule, LidCrust
  - OcularMotility → Diplopia, Proptosis
- **열거형(NamedIndividual)**:
  - ObservationStatus: present, absent, unknown (FR-109)
  - Polarity: positive, negative, required_absent (FR-202)
  - TriageLevel: ER_NOW, SAME_DAY, URGENT, ROUTINE, SELF_CARE (OR-102)
  - TemporalPattern: Acute, Subacute, Chronic, Gradual, UnknownTemporal
  - Laterality: Unilateral, Bilateral, UnknownLaterality
- **ObjectProperty 17개**: hasProfile, hasEvidence, evidenceOf, hasReference, belongsToCluster, hasSubCluster, hasQuestion, ifYesRiskDisease, hasObservation, observedEntity, hasSafetyGateResponse, answeredQuestion, hasCondition, appliesToDisease, appliesWhen, polarity, status, onset, laterality, triageLevel, routingLevel
- **DataProperty 15개**: weight, severity, confidence, sourceText, questionText, answer, labelKo, labelEn, refNumber, refSource, refTitle, refURL, version, lastModified, modifiedBy, rulePriority
- **OWL 제약**: ScoringProfile → hasEvidence only EvidenceItem 등
- **PROV-O 훅**: prov:wasDerivedFrom

**검증**: Protege에서 로드 → Reasoner 실행 → 일관성 확인

---

### 3.2 [1-2] references.yaml + references.ttl — 참조문헌 54건

| 항목 | 내용 |
|------|------|
| **파일** | `data/references.yaml`, `data/ttl/references.ttl` |
| **의존** | 없음 |
| **근거** | BACKGROUND.md 참조문헌 목록 [1]~[54] |

**각 Reference 인스턴스 필드**:
- refNumber (xsd:integer)
- refSource (xsd:string) — 예: "AAO", "Mayo Clinic", "StatPearls"
- refTitle (xsd:string)
- refURL (xsd:anyURI)

**YAML은 관리용 소스**, TTL은 Fuseki 적재용 산출물.

---

### 3.3 [1-3a] lexicon.yaml — 토큰 사전 (~35 토큰)

| 항목 | 내용 |
|------|------|
| **파일** | `data/lexicon.yaml` |
| **의존** | 없음 |
| **근거** | DESIGN.md §3.1.2, BACKGROUND.md 가중치 테이블 |

**토큰별 구조** (DESIGN.md §3.1.2):

```yaml
tokens:
  Halo:
    label_ko: "빛 번짐(무지개)"
    label_en: "Halo"
    category: OpticalSymptom
    parent: OpticalSymptom
    cluster: [B3]
    synonyms: ["무지개", "무지개가 보여", "헤일로", "빛번짐", "달무리"]
    patterns: ["무지개\\s*(링|고리|테두리)?", "[Hh]alo"]
    negation_hint: "무지개 안 보여 → Halo absent"
```

**커버해야 할 전체 토큰 목록** (~35개):

| 카테고리 | 토큰 |
|----------|------|
| Pain | PainSevere, PainMild, PainMove (PainOnEyeMovement) |
| VisualSymptom | Blur, CentralScotoma, PeripheralLoss, Distortion, ColorDesat, SuddenVisionLoss |
| RetinalSymptom | Floaters, Flashes, Curtain |
| OcularSurfaceSymptom | ForeignBody, Tearing, Discharge, Itch, DryBurn |
| OpticalSymptom | Halo, Glare, Ghosting, NightWorse |
| LidSymptom | LidPainNodule, LidNodule, LidCrust |
| OcularMotility | Diplopia, Proptosis |
| General | Photophobia, Redness, NauseaVom, Epiphora |
| RiskFactor | ContactLensRisk |

---

### 3.4 [1-3b] clusters.yaml — 클러스터 정의

| 항목 | 내용 |
|------|------|
| **파일** | `data/clusters.yaml` |
| **의존** | 없음 |
| **근거** | REQUIREMENTS.md §1.3, BACKGROUND.md §1 |

**구조**: 5대 클러스터(A~E) + 12 서브클러스터

```yaml
clusters:
  A:
    label_ko: "시력 변화 계열"
    sub_clusters:
      A1:
        label_ko: "갑작 시력저하/시력소실"
        member_tokens: [SuddenVisionLoss, Blur]
        routing_if_any_yes: ER_NOW
      A2:
        label_ko: "커튼/가림/시야 일부 결손"
        member_tokens: [Curtain]
        routing_if_any_yes: ER_NOW
      # ... A3, A4, A5
  B:
    label_ko: "통증/광과민/두통-구토 계열"
    # ... B1, B2, B3
  C:
    label_ko: "비문증/광시증 계열"
    # ... C1, C2
  D:
    label_ko: "감염/각막 위험 계열"
    # ... D1, D2
  E:
    label_ko: "복시/안구돌출/신경학적 위험"
    # ... E1, E2
```

---

### 3.5 [1-3c] safety_gate_questions.yaml — 레드플래그 질문 ~30개

| 항목 | 내용 |
|------|------|
| **파일** | `data/safety_gate_questions.yaml` |
| **의존** | 없음 |
| **근거** | BACKGROUND.md §1 전체 레드플래그 질문 세트 |

**각 질문 구조**:

```yaml
questions:
  - q_id: A1_Q1
    cluster_id: A1
    text_ko: "몇 분~몇 시간 내에 갑자기 시력이 떨어졌나요?"
    if_yes_risk_diseases: [Disease_RAO, Disease_RD, Disease_AACG, Disease_ON]
    reference_ids: [6, 4, 1, 35]
```

---

### 3.6 [1-4] profiles.ttl — 30개 질환 프로파일 (핵심 산출물)

| 항목 | 내용 |
|------|------|
| **파일** | `data/ttl/profiles.ttl` |
| **의존** | 1-1 (ontology.ttl), 1-2 (references.ttl) |
| **근거** | BACKGROUND.md 가중치 테이블 + 참조번호 매핑, REQUIREMENTS_REFINED.md PART B |

**포함 인스턴스**:

| 유형 | 수량 | 예시 |
|------|------|------|
| Disease | 30 | :Disease_RD, :Disease_AACG, ... |
| ScoringProfile | 30 | :Profile_RD_v1, :Profile_AACG_v1, ... |
| EvidenceItem | ~180 | :EI_RD_Curtain (Curtain +3), :EI_AACG_Halo (Halo +3), ... |
| Finding/RiskFactor/RedFlag 인스턴스 | ~35 | :Curtain, :Halo, :ContactLensRisk, ... |
| SymptomCluster | 17 (5대+12서브) | :Cluster_A, :Cluster_A1, ... |
| SafetyGateQuestion | ~30 | :SGQ_A1_Q1, :SGQ_B3_Q1, ... |
| OverrideRule | ~5 | :Override_AACG_Top (Halo+NauseaVom+PainSevere → AACG 최우선) |
| RoutingRule | ~12 | :Routing_A2_ER (A2 Yes → ER_NOW) |
| Condition | ~10 | :Cond_BlurAcute, :Cond_AACG_TripleSign, ... |

**각 EvidenceItem에 필수로 포함되는 속성**:
- `evidenceOf` → Finding/RiskFactor/RedFlag
- `weight` → -5 ~ +5 정수
- `polarity` → positive / negative / required_absent
- `hasReference` → Reference (최소 1개, NFR-505 필수)
- `prov:wasDerivedFrom` → Reference (FR-507)
- `hasCondition` → Condition (선택, FR-203)

**검증**: SHACL 검증 통과 확인

---

### 3.7 [1-5] SHACL Shapes — 검증 게이트

| 항목 | 내용 |
|------|------|
| **파일** | `data/shacl/evidenceitem.shacl`, `data/shacl/safetyquestion.shacl`, `data/shacl/observation.shacl`, `data/shacl/rule.shacl` |
| **의존** | 1-1 (ontology.ttl) |
| **근거** | REQUIREMENTS_REFINED.md PART D, DESIGN.md §2.6 |

| Shape | 대상 클래스 | 검증 규칙 |
|-------|------------|----------|
| EvidenceItemShape | EvidenceItem | hasReference ≥ 1, weight [-5,+5] xsd:integer 필수, polarity 필수, evidenceOf 필수 |
| SGQuestionShape | SafetyGateQuestion | hasReference ≥ 1, questionText 필수 |
| ObservationShape | Observation | status 필수 (present/absent/unknown 중 1) |
| RuleShape | Rule | rulePriority xsd:integer 필수, appliesWhen 필수 |

---

### 3.8 [1-6] sample_cases.ttl — 테스트 케이스 10개

| 항목 | 내용 |
|------|------|
| **파일** | `data/ttl/sample_cases.ttl` |
| **의존** | 1-1 (ontology.ttl) |
| **근거** | BACKGROUND.md §2-4 조합 예시, IMPL-108 |

| 케이스 | 입력 토큰 | 기대 1위 | 기대 TriageLevel |
|--------|----------|----------|-----------------|
| S1 | Halo, PainSevere, NauseaVom, Blur | AACG | ER_NOW |
| S2 | Flashes, Floaters, Curtain | RD | ER_NOW |
| S3 | ContactLensRisk, PainSevere, Photophobia, Blur | 각막궤양 | SAME_DAY |
| S4 | Distortion, CentralScotoma, Blur | AMD | URGENT |
| S5 | Floaters(급증), Flashes | PVD | URGENT |
| S6 | DryBurn, ForeignBody, Blur | 건성안 | ROUTINE |
| S7 | Photophobia, PainSevere, Blur, Redness | 포도막염 | SAME_DAY |
| S8 | PainMove, Blur, ColorDesat | 시신경염(ON) | SAME_DAY |
| S9 | Proptosis, Diplopia | TED | URGENT |
| S10 | Itch, Tearing, Redness | 알레르기 결막염 | ROUTINE |

---

### 3.9 [1-7] CSV 파일

| 파일 | 내용 | 행 수 |
|------|------|-------|
| `data/disease_list_v1.csv` | id, name_ko, name_en, triage_level, references | 30행 |
| `data/token_list_v1.csv` | token_id, label_ko, label_en, category, parent | ~35행 |

---

### 3.10 [1-8] JSON 스키마

| 파일 | 내용 |
|------|------|
| `data/slot_schema.json` | Observation 슬롯 스키마: onset, laterality, severity, status, modifiers 허용값 |
| `data/explanation_schema.json` | OR-003 ExplanationTrace 출력 JSON 스키마 |

---

### 3.11 [1-9] queries.sparql — 핵심 질의 템플릿 9개

| 항목 | 내용 |
|------|------|
| **파일** | `data/sparql/queries.sparql` |
| **의존** | 1-1, 1-4 |
| **근거** | DESIGN.md §3.6, REQUIREMENTS_REFINED.md PART C |

| 질의 ID | 목적 | 요구사항 | 사용처 |
|---------|------|---------|--------|
| Q-SCORE | 점수 합산 (Case ⨝ Profile) | FR-601 | Ranker |
| Q-EVIDENCE | 근거 추출 + 참조문헌 | FR-602 | Ranker/API |
| Q-REVERSE-REF | 참조문헌 역추적 | FR-606 | API |
| Q-CLUSTER | 클러스터별 질환/질문 | FR-605 | SafetyGate/API |
| Q-SG-QUESTIONS | 클러스터의 질문 목록 | - | SafetyGate |
| Q-OVERRIDE | OverrideRule 조회 | FR-210 | Ranker |
| Q-ROUTING | RoutingRule 조회 | FR-210 | SafetyGate |
| Q-SUBGRAPH | 노드 중심 서브그래프 | UI-001 | GraphAPI |
| Q-PATH | 두 노드 간 경로 | UI-003 | GraphAPI |

---

## 4. Phase 2: MVP API

> Python FastAPI 서버로 핵심 트리아지 파이프라인을 구현한다.

### 4.1 [2-1] 인프라 기반

| 파일 | 내용 |
|------|------|
| `src/config.py` | 환경설정: FUSEKI_URL, FUSEKI_DATASET, LLM_API_KEY, LOG_LEVEL 등 |
| `src/sparql_client.py` | SPARQLWrapper 래퍼: query(), update(), Named Graph 지정, 에러 핸들링, 재시도 |

---

### 4.2 [2-2] extractor.py — 토큰 추출 엔진

| 항목 | 내용 |
|------|------|
| **파일** | `src/extractor.py` |
| **의존** | 1-3a (lexicon.yaml), 1-3b (clusters.yaml) |
| **근거** | DESIGN.md §3.1 |

**파이프라인 (7단계)**:

```
입력 텍스트
  → [1] 전처리 (NFC 정규화, 공백/특수문자 정리, 문장 분리)
  → [2] LexiconMatcher (정규식 + 동의어 매칭, span 기록)
  → [3] NegationDetector (한국어 부정 패턴, status=absent 판정)
  → [4] SlotExtractor (onset/laterality/severity 추출)
  → [5] LLMAssist (P1, 선택 — 규칙 미매칭 잔여분 처리)
  → [6] ClusterDetector (토큰 → 클러스터 분류)
  → [7] ObservationBuilder (토큰 → Observation 인스턴스 변환)
```

**출력**: `List[Observation]` + `List[activated_cluster_id]`

---

### 4.3 [2-3] safety_gate.py — SafetyGate 엔진

| 항목 | 내용 |
|------|------|
| **파일** | `src/safety_gate.py` |
| **의존** | 1-3c, 2-1 |
| **근거** | DESIGN.md §3.2 |

**컴포넌트**:
- **QuestionLoader**: SPARQL로 활성 클러스터별 SafetyGateQuestion 조회
- **ResponseHandler**: Yes/No 응답 처리 → ifYesRiskDisease 수집
- **RoutingEngine**: RoutingRule 조회 (rulePriority ASC) → 최고 긴급도 라우팅 결정

**우선순위 규칙** (OR-105): SafetyGate 라우팅 > Scoring 결과

---

### 4.4 [2-4] case_manager.py — 케이스 생성/저장

| 항목 | 내용 |
|------|------|
| **파일** | `src/case_manager.py` |
| **의존** | 2-1 |
| **근거** | DESIGN.md §3.5 |

- **CaseBuilder**: Observation[] → Case TTL 생성 (rdflib)
- **CasePersister**: Fuseki `graph/cases` Named Graph에 적재
- **케이스 ID**: `Case_YYYYMMDD_NNNN` (당일 시퀀스)

---

### 4.5 [2-5] shacl_validator.py — SHACL 검증 게이트

| 항목 | 내용 |
|------|------|
| **파일** | `src/shacl_validator.py` |
| **의존** | 1-5 |
| **근거** | DESIGN.md §2.6, FR-008 |

- `pyshacl.validate()` 호출
- `conforms=True` → 적재 허용
- `conforms=False` → HTTP 422 + 위반 상세 (어떤 Shape, 어떤 노드, 어떤 제약)

---

### 4.6 [2-6] ranker.py — 스코어링 엔진

| 항목 | 내용 |
|------|------|
| **파일** | `src/ranker.py` |
| **의존** | 2-1, 2-4 |
| **근거** | DESIGN.md §3.3 |

**컴포넌트**:

- **ScoreCalculator**: SPARQL 점수 합산 + Python 하이브리드 (ADR-002)
  - Polarity x Status 매트릭스 (FR-202 + FR-109/110):

  | Polarity \ Status | present | absent | unknown |
  |-------------------|---------|--------|---------|
  | positive | +weight | 0 | 0 |
  | negative | +weight(음수) | 0 | 0 |
  | required_absent | 0 | +weight | 0 |

  - Condition 충족 판정: `condition_satisfied()` (FR-203)

- **OverrideEngine**: KG에서 OverrideRule 조회, rulePriority ASC 순 적용
- **TieBreaker**: 동점 시 긴급도 기반 정렬 (ER_NOW=0 > ... > SELF_CARE=4)
- **ExplainBuilder**: contribution + missing_but_typical + disease_references 생성

---

### 4.7 [2-7] models.py — Pydantic 모델

| 항목 | 내용 |
|------|------|
| **파일** | `src/models.py` |
| **의존** | 없음 |
| **근거** | DESIGN.md §4.2 |

**핵심 모델**:
- `TriageRequest` / `TriageResponse`
- `SafetyGateRequest` / `SafetyGateResponse`
- `ObservationModel` (entity, status, onset, laterality, severity, confidence, source_text)
- `Contribution` (finding, weight, status, references)
- `ExplanationTrace` (disease, score, triage_level, contributions, missing_but_typical, disease_references)

---

### 4.8 [2-8] server.py — FastAPI 서버

| 항목 | 내용 |
|------|------|
| **파일** | `src/server.py` |
| **의존** | 2-2 ~ 2-7 |
| **근거** | DESIGN.md §1.3, §4 |

| 엔드포인트 | 메서드 | 설명 |
|-----------|--------|------|
| `/api/v1/triage` | POST | 전체 파이프라인 (Extraction → SafetyGate → Scoring → Explanation) |
| `/api/v1/safety-gate` | POST | SafetyGate 단독 (클러스터 감지 + 질문 반환) |
| `/api/v1/diseases` | GET | 정적 지식 조회 (질환 목록, 상세) |
| `/api/v1/health` | GET | 헬스체크 (Fuseki 연결 확인) |

| HTTP 에러 | code | 설명 |
|-----------|------|------|
| 400 | INVALID_INPUT | 입력 형식 오류 |
| 404 | ENTITY_NOT_FOUND | 엔티티 없음 |
| 422 | SHACL_VIOLATION | SHACL 검증 실패 |
| 500 | SPARQL_ERROR | Fuseki 질의 실패 |
| 503 | FUSEKI_UNAVAILABLE | Fuseki 연결 불가 |

---

### 4.9 [2-9] Docker + 초기 적재

| 파일 | 내용 |
|------|------|
| `Dockerfile` | Python FastAPI 서버 이미지 |
| `docker-compose.yml` | fuseki + api + web 3개 서비스 |
| `scripts/init_data.sh` | 4개 Named Graph 초기 적재 (tbox, profiles, references, cases) |
| `pyproject.toml` | Python 프로젝트 설정 + 의존성 |
| `.env.example` | 환경 변수 템플릿 |

**Named Graph 구조** (NFR-205):

| Named Graph | 내용 | 적재 파일 |
|-------------|------|----------|
| `graph/tbox` | 온톨로지 스키마 | ontology.ttl |
| `graph/profiles` | 정적 지식 (질환, 프로파일, 규칙) | profiles.ttl |
| `graph/references` | 참조문헌 | references.ttl |
| `graph/cases` | 환자 케이스 (동적) | sample_cases.ttl |

---

### 4.10 [2-10] tests/ — 핵심 테스트

| 파일 | 테스트 대상 |
|------|-----------|
| `tests/test_extractor.py` | 토큰 추출 정확도 (동의어, 부정, 슬롯) |
| `tests/test_ranker.py` | 스코어링 S1/S2/S3 기대값 검증 |
| `tests/test_safety_gate.py` | SafetyGate 라우팅 검증 |
| `tests/test_shacl.py` | SHACL 위반 탐지 (Reference 누락 등) |
| `tests/test_scenarios.py` | Gold Standard 10개 케이스 통합 테스트 |

---

## 5. Phase 3: Web UI

### 5.1 [3-1] graph_api.py — 시각화 API

| 파일 | 내용 |
|------|------|
| `src/graph_api.py` | 서브그래프/경로 API (Cytoscape.js 호환 JSON) |

| 엔드포인트 | 설명 |
|-----------|------|
| `GET /api/v1/graph/subgraph` | 노드 중심 서브그래프 (`?node_uri=...&depth=2`) |
| `GET /api/v1/graph/path` | 두 노드 간 경로 |
| `GET /api/v1/sparql` | SPARQL 프록시 (관리자용) |

### 5.2 [3-2~3-6] React + Cytoscape.js 프론트엔드

| 파일 | 컴포넌트 | 설명 |
|------|---------|------|
| `web/src/components/GraphViewer.tsx` | GraphViewer | Cytoscape.js 래퍼, 노드 타입별 색상/형태 |
| `web/src/components/SearchBar.tsx` | SearchBar | 검색/필터 |
| `web/src/components/NodeDetail.tsx` | NodeDetail | 노드 상세 패널 |
| `web/src/components/ProvenancePath.tsx` | ProvenancePath | 경로 하이라이트 |
| `web/src/components/CaseTraceView.tsx` | CaseTraceView | 케이스 트레이스 (바 차트) |
| `web/src/pages/KGExplorer.tsx` | KGExplorer | KG 탐색 메인 페이지 |
| `web/src/pages/TriageInput.tsx` | TriageInput | 증상 입력 + 결과 페이지 |
| `web/src/pages/CaseHistory.tsx` | CaseHistory | 케이스 이력 페이지 |

**그래프 노드 스타일** (DESIGN.md §5.2):

| 노드 타입 | 색상 | 형태 |
|-----------|------|------|
| Disease | 빨강 (#E74C3C) | 원 (50px) |
| Finding | 파랑 (#3498DB) | 원 (35px) |
| RiskFactor | 주황 (#E67E22) | 다이아몬드 |
| ScoringProfile | 회색 (#95A5A6) | 사각형 |
| EvidenceItem | 초록 (#2ECC71) | 사각형(둥근) |
| Reference | 보라 (#9B59B6) | 삼각형 |
| SymptomCluster | 노랑 (#F1C40F) | 팔각형 |
| PatientCase | 청록 (#1ABC9C) | 사각형 |

---

## 6. Phase 4~5: 고도화 (향후)

### Phase 4: 고도화

| 작업 | 내용 |
|------|------|
| 4-1 | Condition 모델 정교화 (복합 조건, SPARQL 확장) |
| 4-2 | OverrideRule/RoutingRule 인스턴스 확충 |
| 4-3 | LLM 보조 추출 통합 (LLMAssist, confidence 0.7~0.9) |
| 4-4 | 성능 최적화 (PERF 기준: 100만 케이스, 응답 2초 이내) |

### Phase 5: 자산화 고도화

| 작업 | 내용 |
|------|------|
| 5-1 | ICD-10/SNOMED CT 코드 매핑 |
| 5-2 | PROV-O 프로비넌스 체인 완성 |
| 5-3 | 버전 관리 체계 구현 |
| 5-4 | 추가 질환군 확장 |

---

## 7. 구현 순서 및 의존성 다이어그램

```
Phase 1 (데이터) ──────────────────────────────────────────────

  [1-1] ontology.ttl ────┐
  [1-2] references.ttl   │
  [1-3a] lexicon.yaml    │       [1-4] profiles.ttl       [1-9] queries.sparql
  [1-3b] clusters.yaml   ├──────→   (30 질환)       ──────→   (9개 질의)
  [1-3c] sg_questions    │        의존: 1-1, 1-2            의존: 1-1, 1-4
  [1-5] SHACL shapes     │
  [1-6] sample_cases     │
  [1-7] CSV 파일         │
  [1-8] JSON 스키마    ──┘

Phase 2 (API) ─────── Phase 1 완료 후 ────────────────────────

  [2-1] sparql_client + config ──┐
  [2-7] models.py (병렬)         │
                                 ├── [2-2] extractor ──────┐
                                 ├── [2-3] safety_gate ────┤
                                 ├── [2-4] case_manager ───┤
                                 ├── [2-5] shacl_validator ┤
                                 └── [2-6] ranker ─────────┤
                                                           │
                                        [2-8] server.py ◄──┘
                                              │
                                        [2-9] Docker + init_data.sh
                                              │
                                        [2-10] tests/

Phase 3 (Web UI) ─── Phase 2 완료 후 ─────────────────────────

  [3-1] graph_api.py ──→ [3-2~3-6] React + Cytoscape.js
```

---

## 8. 검증 계획

### 8.1 Phase 1 검증

| 검증 항목 | 방법 | 기대 결과 |
|----------|------|----------|
| TBox 일관성 | Protege에서 ontology.ttl 로드 → Reasoner 실행 | 에러 없음 |
| SHACL 검증 | `pyshacl` 로 profiles.ttl 검증 | conforms=True |
| SHACL 위반 탐지 | Reference 없는 EvidenceItem 투입 | conforms=False + 위반 메시지 |
| Fuseki 적재 | 4개 Named Graph 적재 → 기본 SPARQL 실행 | 결과 반환 |
| Q-SCORE 질의 | S1 케이스로 점수 합산 | AACG 최상위 |
| Q-EVIDENCE 질의 | Disease_RD 근거 추출 | EvidenceItem 4개 + Reference |

### 8.2 Phase 2 검증 — Gold Standard 시나리오

| 시나리오 | 입력 텍스트 | 기대 1위 | 기대 TriageLevel |
|---------|-----------|----------|-----------------|
| **S1** | "무지개 링, 눈이 터질 듯 아프고, 토할 것 같아요, 시야가 뿌옇게" | AACG (10점) | ER_NOW + SafetyGate |
| **S2** | "번쩍임이 있고 날파리가 갑자기 늘었고, 커튼처럼 가려져요" | RD (7점) | ER_NOW |
| **S3** | "렌즈 끼고 잤는데 통증+눈부심+시력저하" | 각막궤양 (9점) | SAME_DAY |

**추가 검증**:
- 부정 표현: "통증은 없고 갑자기 한쪽이 안 보여요" → PainSevere=absent, SuddenVisionLoss=present → RAO/CRAO 상위
- 동의어: "날파리가 확 늘었어요" → Floaters=present 매핑 확인
- SafetyGate 라우팅: B3 클러스터 Yes → ER_NOW, Scoring보다 우선

### 8.3 Phase 3 검증

| 검증 항목 | 방법 |
|----------|------|
| 서브그래프 렌더링 | Disease_RD 클릭 → depth=2 노드/엣지 표시 |
| 노드 스타일 | Disease=빨강 원, Finding=파랑 원, EvidenceItem=초록 사각형 |
| Case Trace | S1 결과 → AACG 기여 바 차트 (Halo +3, PainSevere +3, ...) |
| 검색 | "망막" 검색 → Disease_RD, Disease_DR 등 필터 |

---

## 9. 프로젝트 디렉토리 구조

```
KG/
├── REQUIREMENTS.md              ─ 요구사항 명세서 (v1.4)
├── REQUIREMENTS_REFINED.md      ─ v1.3 개정 제안 + 스켈레톤
├── BACKGROUND.md                ─ 도메인 지식 (클러스터, 가중치, 참조문헌)
├── DESIGN.md                    ─ 설계 문서 (v1.0)
├── IMPLEMENTATION_PLAN.md       ─ 구현 계획서 (본 문서)
│
├── data/                        ─ 데이터 자산
│   ├── ttl/                     ─ RDF/Turtle 파일
│   │   ├── ontology.ttl         ─ [1-1] TBox 스키마
│   │   ├── profiles.ttl         ─ [1-4] 30개 질환 프로파일
│   │   ├── references.ttl       ─ [1-2] 54건 참조문헌
│   │   └── sample_cases.ttl     ─ [1-6] 테스트 케이스 10개
│   ├── shacl/                   ─ [1-5] SHACL Shapes
│   │   ├── evidenceitem.shacl
│   │   ├── safetyquestion.shacl
│   │   ├── observation.shacl
│   │   └── rule.shacl
│   ├── sparql/                  ─ [1-9] SPARQL 질의 템플릿
│   │   └── queries.sparql
│   ├── lexicon.yaml             ─ [1-3a] 토큰 사전
│   ├── clusters.yaml            ─ [1-3b] 클러스터 정의
│   ├── safety_gate_questions.yaml ─ [1-3c] 레드플래그 질문
│   ├── references.yaml          ─ [1-2] 참조문헌 소스
│   ├── slot_schema.json         ─ [1-8] 슬롯 스키마
│   ├── explanation_schema.json  ─ [1-8] Explanation 출력 스키마
│   ├── disease_list_v1.csv      ─ [1-7] 질환 목록
│   └── token_list_v1.csv        ─ [1-7] 토큰 목록
│
├── src/                         ─ Python 소스 코드
│   ├── __init__.py
│   ├── server.py                ─ [2-8] FastAPI 서버
│   ├── extractor.py             ─ [2-2] 토큰 추출 엔진
│   ├── ranker.py                ─ [2-6] 스코어링 엔진
│   ├── safety_gate.py           ─ [2-3] SafetyGate 엔진
│   ├── graph_api.py             ─ [3-1] 그래프 시각화 API
│   ├── sparql_client.py         ─ [2-1] SPARQL 클라이언트
│   ├── case_manager.py          ─ [2-4] 케이스 생성/저장
│   ├── shacl_validator.py       ─ [2-5] SHACL 검증
│   ├── models.py                ─ [2-7] Pydantic 모델
│   └── config.py                ─ [2-1] 환경 설정
│
├── web/                         ─ [3-2~3-6] 프론트엔드
│   ├── src/
│   │   ├── App.tsx
│   │   ├── components/
│   │   │   ├── GraphViewer.tsx
│   │   │   ├── SearchBar.tsx
│   │   │   ├── NodeDetail.tsx
│   │   │   ├── ProvenancePath.tsx
│   │   │   └── CaseTraceView.tsx
│   │   ├── pages/
│   │   │   ├── KGExplorer.tsx
│   │   │   ├── TriageInput.tsx
│   │   │   └── CaseHistory.tsx
│   │   ├── hooks/
│   │   ├── lib/
│   │   └── types/
│   ├── package.json
│   └── Dockerfile
│
├── tests/                       ─ [2-10] 테스트
│   ├── test_extractor.py
│   ├── test_ranker.py
│   ├── test_safety_gate.py
│   ├── test_shacl.py
│   └── test_scenarios.py
│
├── scripts/                     ─ 유틸리티
│   ├── init_data.sh             ─ [2-9] Fuseki 초기 적재
│   ├── generate_profiles.py     ─ BACKGROUND.md → profiles.ttl 변환
│   └── validate_shacl.py        ─ 로컬 SHACL 검증
│
├── Dockerfile                   ─ [2-9] API 서버 이미지
├── docker-compose.yml           ─ [2-9] 전체 스택 (fuseki + api + web)
├── pyproject.toml               ─ Python 프로젝트 설정
└── .env.example                 ─ 환경 변수 템플릿
```

---

> **문서 끝** — 본 구현 계획서는 Phase 1~3의 모든 산출물, 의존성, 검증 기준을 포함한다. 구현 진행에 따라 업데이트한다.
