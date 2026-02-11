# 안과 트리아지 KG 시스템 — 설계 문서

> **문서 버전**: v1.5
> **작성일**: 2026-02-10
> **기반 문서**: REQUIREMENTS.md v1.4, REQUIREMENTS_ADAPTIVE_QUESTIONING.md (Draft v0.5)
> **목적**: 요구사항(IR/OR/FR/NFR/IMPL/PERF/UI)을 구현 가능한 아키텍처·모듈·데이터 구조·인터페이스로 구체화한다.

---

## 목차

1. [시스템 아키텍처](#1-시스템-아키텍처)
2. [데이터 아키텍처](#2-데이터-아키텍처)
3. [기능 설계](#3-기능-설계)
4. [API 설계](#4-api-설계)
5. [Web UI 설계](#5-web-ui-설계)
6. [배포 아키텍처](#6-배포-아키텍처)
7. [프로젝트 디렉토리 구조](#7-프로젝트-디렉토리-구조)
8. [구현 순서 및 의존성](#8-구현-순서-및-의존성)
9. [설계 결정 기록 (ADR)](#9-설계-결정-기록-adr)
10. [Adaptive Questioning 설계](#10-adaptive-questioning-설계)

---

## 1. 시스템 아키텍처

### 1.1 전체 아키텍처 개요

시스템은 **3계층 아키텍처**(Client → Application → Data)를 따른다.

```
┌─────────────────────────────────────────────────────────┐
│                    CLIENT LAYER                         │
│                                                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │  Web UI      │  │  REST Client │  │  Protégé     │  │
│  │  (React +    │  │  (curl/      │  │  (TBox 편집) │  │
│  │  Cytoscape)  │  │   Postman)   │  │              │  │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘  │
└─────────┼─────────────────┼─────────────────┼──────────┘
          │ HTTP/JSON       │ HTTP/JSON       │ TTL/OWL
          ▼                 ▼                 ▼
┌─────────────────────────────────────────────────────────┐
│                  APPLICATION LAYER                       │
│                  (FastAPI Server)                        │
│                                                         │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌───────────┐  │
│  │Extractor │ │ Ranker   │ │SafetyGate│ │ Graph API │  │
│  │(토큰추출)│ │(스코어링)│ │(레드플래그)│ │(시각화)   │  │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └─────┬─────┘  │
│       │            │            │              │         │
│       ▼            ▼            ▼              ▼         │
│  ┌──────────────────────────────────────────────────┐   │
│  │           SPARQL Client (SPARQLWrapper)           │   │
│  │         + RDF Builder (rdflib)                    │   │
│  └──────────────────────┬───────────────────────────┘   │
└─────────────────────────┼───────────────────────────────┘
                          │ SPARQL 1.1 / HTTP
                          ▼
┌─────────────────────────────────────────────────────────┐
│                     DATA LAYER                          │
│               (Apache Jena Fuseki)                      │
│                                                         │
│  ┌─────────┐ ┌──────────┐ ┌──────────┐ ┌───────────┐  │
│  │ graph/  │ │ graph/   │ │ graph/   │ │ graph/    │  │
│  │ tbox    │ │ profiles │ │ refs     │ │ cases     │  │
│  │(스키마) │ │(정적지식)│ │(참조문헌)│ │(환자케이스)│  │
│  └─────────┘ └──────────┘ └──────────┘ └───────────┘  │
│                                                         │
│  ┌──────────────────────────────────────────────────┐   │
│  │  Jena TDB2 (Persistent Storage)                  │   │
│  └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

### 1.2 계층별 책임

| 계층 | 책임 | 기술 스택 | 요구사항 근거 |
|------|------|-----------|--------------|
| **Client** | 사용자 인터랙션, 그래프 시각화, 케이스 입력 | React, Cytoscape.js | UI-001~005 |
| **Application** | 토큰 추출, 스코어링, SafetyGate 라우팅, API 제공 | Python 3.11+, FastAPI, rdflib, SPARQLWrapper | IMPL-004~006 |
| **Data** | RDF 트리플 저장, SPARQL 질의, 추론(계층) | Apache Jena Fuseki 4.x, TDB2 | IMPL-002~003 |

### 1.3 Application Layer 컴포넌트 상세

```
FastAPI Server (server.py)
│
├── /api/v1/triage          → Orchestrator
│   │
│   ├── 1. Extractor        → 텍스트 → Observation 변환
│   │   ├── LexiconMatcher  → 규칙/사전 기반 토큰 매칭
│   │   ├── SlotExtractor   → onset/laterality/severity/negation 추출
│   │   ├── LLMAssist       → 구어체/복합표현 정규화 (선택)
│   │   └── ClusterDetector → 토큰 → 클러스터 분류
│   │
│   ├── 2. SafetyGate       → 레드플래그 질문/라우팅
│   │   ├── QuestionLoader  → KG에서 클러스터별 질문 조회
│   │   ├── ResponseHandler → Yes/No 응답 처리
│   │   └── RoutingEngine   → RoutingRule 기반 결정
│   │
│   ├── 3. Ranker           → 점수 산출 + 근거 설명
│   │   ├── ScoreCalculator → SPARQL 점수 합산 질의
│   │   ├── OverrideEngine  → OverrideRule 적용
│   │   ├── TieBreaker      → 동점 시 긴급도 기반 정렬
│   │   └── ExplainBuilder  → contribution/missing 생성
│   │
│   └── 4. CaseManager      → 케이스 생성/저장
│       ├── CaseBuilder     → Observation → TTL 변환
│       └── CasePersister   → Fuseki 케이스 그래프 적재
│
├── /api/v1/safety-gate     → SafetyGate (단독)
├── /api/v1/graph/*         → GraphAPI (시각화용)
├── /api/v1/diseases        → KnowledgeAPI (정적 지식 조회)
├── /api/v1/sparql          → SPARQLProxy (관리자)
└── /api/v1/health          → HealthCheck
```

### 1.4 핵심 데이터 흐름

#### Flow 1: 트리아지 파이프라인 (POST /api/v1/triage)

```
환자 텍스트
  │
  ▼
[Extractor] ─── lexicon.yaml ──→ Observation[] + 클러스터 분류
  │
  ├──(클러스터 감지됨)──→ [SafetyGate]
  │                         │
  │                         ├── 질문 세트 반환 (응답 대기)
  │                         ├── Yes 응답 수신
  │                         └── RoutingRule 적용 → 즉시 라우팅 결정
  │
  ▼
[CaseManager] ──→ Case TTL 생성 → Fuseki graph/cases 적재
  │
  ▼
[Ranker]
  ├── SPARQL: Case.Observation ⨝ Profile.EvidenceItem → score 합산
  ├── OverrideRule 적용 (KG에서 조회)
  ├── 동점 처리 (긴급도 우선)
  ├── SafetyGate 라우팅 결과 병합 (SafetyGate > Scoring)
  └── Top-k + Explanation Trace 생성
  │
  ▼
JSON 응답 (OR-003 형식)
```

#### Flow 2: 지식 적재 파이프라인

```
TTL/YAML 파일
  │
  ▼
[SHACL Validator] ─── pyshacl ──→ 통과/거부
  │                                  │
  │ (통과)                           │ (거부: NFR-505 위반 등)
  ▼                                  ▼
Fuseki Named Graph 적재          에러 응답 + 위반 상세
```

---

## 2. 데이터 아키텍처

### 2.1 Named Graph 구조 (NFR-203, NFR-205)

```
Dataset: /oph
│
├── <http://example.org/graph/tbox>        ─ 온톨로지 스키마 (TBox)
│   └── ontology.ttl
│
├── <http://example.org/graph/profiles>    ─ 정적 지식 (ABox)
│   ├── 30개 Disease 인스턴스
│   ├── 30개 ScoringProfile
│   ├── ~180개 EvidenceItem
│   ├── SymptomCluster 인스턴스 (5대 + 12서브)
│   ├── SafetyGateQuestion 인스턴스 (~30개)
│   ├── Finding/RiskFactor/RedFlag 인스턴스
│   ├── OverrideRule/RoutingRule 인스턴스
│   └── Condition 인스턴스
│
├── <http://example.org/graph/references>  ─ 참조문헌
│   └── 54개 Reference 인스턴스
│
└── <http://example.org/graph/cases>       ─ 환자 케이스 (동적)
    ├── PatientCase 인스턴스
    ├── Observation 인스턴스
    └── SafetyGateResponse 인스턴스
```

**분리 원칙**:
- 정적 지식(profiles/references)과 동적 데이터(cases)를 분리하여, 케이스 누적(100만+)이 정적 질의 성능에 영향 미치지 않도록 한다 (PERF-203).
- 케이스 관련 SPARQL은 반드시 `GRAPH <.../cases>` 블록 내에서 case_id로 범위 제한한다 (NFR-205).

### 2.2 온톨로지 설계 (TBox) — 클래스 다이어그램

```
                         ┌──────────┐
                         │  owl:    │
                         │  Thing   │
                         └────┬─────┘
           ┌──────┬──────┬────┴────┬──────┬──────┬──────┐
           ▼      ▼      ▼        ▼      ▼      ▼      ▼
      ┌────────┐┌────┐┌──────┐┌───────┐┌────┐┌─────┐┌─────────┐
      │Disease ││Find││Risk  ││RedFlag││Ref ││Rule ││Patient  │
      │        ││ing ││Factor││       ││    ││     ││Case     │
      └───┬────┘└─┬──┘└──────┘└───────┘└────┘└──┬──┘└────┬────┘
          │       │                              │        │
  hasProfile    (계층)                    ┌──────┴──┐  hasObservation
          │       │                      │         │      │
          ▼       ▼                      ▼         ▼      ▼
   ┌──────────┐ ┌────────────┐   ┌──────────┐┌────────┐┌──────────┐
   │Scoring   │ │Pain        │   │Override  ││Routing ││Observa-  │
   │Profile   │ │├─PainSevere│   │Rule      ││Rule    ││tion      │
   └───┬──────┘ │├─PainMild  │   └──────────┘└────────┘└──────────┘
       │        │└─PainOnMove│
   hasEvidence  │            │
       │        │VisualSymp  │
       ▼        │├─Blur      │
   ┌──────────┐ │├─Distortion│           ┌──────────────┐
   │Evidence  │ │├─Central.. │           │Symptom       │
   │Item      │ │└─Sudden... │           │Cluster       │
   └──────────┘ │            │           ├──────────────┤
                │RetinalSymp │           │hasSubCluster │
                │├─Floaters  │           │hasQuestion   │
                │├─Flashes   │           └──────┬───────┘
                │└─Curtain   │                  │
                │            │                  ▼
                │OcularSurf  │           ┌──────────────┐
                │├─FBSensat  │           │SafetyGate    │
                │├─Tearing   │           │Question      │
                │├─Discharge │           └──────────────┘
                │├─Itch      │
                │└─DryBurn   │
                │            │           Enumerations:
                │OpticalSymp │           ┌──────────────┐
                │├─Halo      │           │Observation   │
                │├─Glare     │           │Status        │
                │├─Ghosting  │           │{present,     │
                │└─NightWorse│           │ absent,      │
                │            │           │ unknown}     │
                │LidSymptom  │           ├──────────────┤
                │├─LidPain.. │           │Polarity      │
                │└─LidCrust  │           │{positive,    │
                │            │           │ negative,    │
                │OcularMotil │           │ req_absent}  │
                │├─Diplopia  │           ├──────────────┤
                │└─Proptosis │           │TriageLevel   │
                └────────────┘           │{ER_NOW,      │
                                         │ SAME_DAY,    │
                                         │ URGENT,      │
                                         │ ROUTINE,     │
                                         │ SELF_CARE}   │
                                         ├──────────────┤
                                         │Temporal      │
                                         │Pattern       │
                                         │{Acute,       │
                                         │ Subacute,    │
                                         │ Chronic,     │
                                         │ Gradual,     │
                                         │ Unknown}     │
                                         ├──────────────┤
                                         │Laterality    │
                                         │{Unilateral,  │
                                         │ Bilateral,   │
                                         │ Unknown}     │
                                         └──────────────┘
```

### 2.3 핵심 관계(ObjectProperty) 매트릭스

| Property | Domain | Range | Cardinality | 요구사항 |
|----------|--------|-------|-------------|---------|
| `hasProfile` | Disease | ScoringProfile | 1..1 | FR-002 |
| `hasEvidence` | ScoringProfile | EvidenceItem | 1..* | FR-002 |
| `evidenceOf` | EvidenceItem | Finding∪RiskFactor∪RedFlag | 1..1 | FR-002 |
| `hasReference` | EvidenceItem∪Disease∪SGQuestion∪Rule | Reference | 1..* (EI/SGQ 필수) | FR-504, NFR-505 |
| `belongsToCluster` | Finding∪RiskFactor | SymptomCluster | 0..* | FR-002 |
| `hasSubCluster` | SymptomCluster | SymptomCluster | 0..* | FR-002 |
| `hasQuestion` | SymptomCluster | SafetyGateQuestion | 0..* | FR-002 |
| `ifYesRiskDisease` | SafetyGateQuestion | Disease | 1..* | OR-104 |
| `hasObservation` | PatientCase | Observation | 1..* | FR-002 |
| `observedEntity` | Observation | Finding∪RiskFactor∪RedFlag | 1..1 | FR-002 |
| `status` | Observation | ObservationStatus | 1..1 | FR-109 |
| `onset` | Observation | TemporalPattern | 0..1 | IR-003 |
| `laterality` | Observation | Laterality | 0..1 | IR-003 |
| `hasSGResponse` | PatientCase | SafetyGateResponse | 0..* | FR-405 |
| `answeredQuestion` | SafetyGateResponse | SafetyGateQuestion | 1..1 | FR-002 |
| `hasCondition` | EvidenceItem | Condition | 0..1 | FR-203 |
| `appliesToDisease` | Rule | Disease | 1..* | FR-210 |
| `appliesWhen` | Rule | Condition | 1..1 | FR-210 |
| `polarity` | EvidenceItem | Polarity | 1..1 | FR-202 |
| `triageLevel` | Disease | TriageLevel | 1..1 | OR-102 |
| `routingLevel` | SymptomCluster | TriageLevel | 0..1 | FR-307 |

### 2.4 Condition 모델 설계

`Condition`은 EvidenceItem의 조건부 가중치(FR-203)와 Rule의 적용 조건(FR-210)을 표현한다.

```ttl
# Condition 스키마
:Condition a owl:Class .

# Condition 속성 — 단순 키-값 구조 (MVP)
:condOnset       a owl:ObjectProperty ; rdfs:domain :Condition ; rdfs:range :TemporalPattern .
:condLaterality  a owl:ObjectProperty ; rdfs:domain :Condition ; rdfs:range :Laterality .
:condModifier    a owl:DatatypeProperty ; rdfs:domain :Condition ; rdfs:range xsd:string .
:condFindingPresent a owl:ObjectProperty ; rdfs:domain :Condition ;
    rdfs:range [ a owl:Class ; owl:unionOf ( :Finding :RiskFactor :RedFlag ) ] .

# 복합 조건 — 여러 Finding이 동시에 present여야 하는 경우 (FR-209)
:condRequiresAll a owl:ObjectProperty ; rdfs:domain :Condition ;
    rdfs:range [ a owl:Class ; owl:unionOf ( :Finding :RiskFactor :RedFlag ) ] .
    # 여러 개 지정 시 AND 의미
```

**인스턴스 예시**:

```ttl
# FR-203: Blur + onset=acute → CRAO에 +3
:Cond_BlurAcute a :Condition ;
    :condOnset :Acute .

:EI_CRAO_BlurAcute a :EvidenceItem ;
    :evidenceOf :Blur ;
    :weight 3 ;
    :polarity :positive ;
    :hasCondition :Cond_BlurAcute ;
    :hasReference :Ref_6 .

# FR-209: Halo + NauseaVom + PainSevere → AACG 최우선
:Cond_AACG_TripleSign a :Condition ;
    :condRequiresAll :Halo, :NauseaVom, :PainSevere .

:OverrideRule_AACG_Top a :OverrideRule ;
    :appliesWhen :Cond_AACG_TripleSign ;
    :appliesToDisease :Disease_AACG ;
    :rulePriority 1 ;
    :hasReference :Ref_1 .
```

### 2.5 OverrideRule / RoutingRule 설계 (FR-210)

```
Rule (추상)
├── OverrideRule    ← 질환 간 우선순위 조정
│   예: "Curtain present이면 PVD보다 RD 우선"
│   적용: Ranker에서 Top-k 재정렬 시
│
└── RoutingRule     ← SafetyGate 라우팅 결정
    예: "클러스터 A2 Yes → ER_NOW"
    적용: SafetyGate 응답 처리 시
```

**OverrideRule 처리 로직**:
1. Ranker가 Top-k 산출 후, KG에서 `OverrideRule`을 `rulePriority ASC` 순서로 조회
2. 각 Rule의 `appliesWhen` Condition을 현재 Case의 Observation과 대조
3. 조건 충족 시 `appliesToDisease`의 순위를 강제 조정 (최상위로 끌어올림 등)
4. 결정론적: 동일 입력 → 동일 결과 (NFR-501)

**RoutingRule 처리 로직**:
1. SafetyGate 질문에 "Yes" 응답 수신
2. KG에서 해당 클러스터의 `RoutingRule`을 `rulePriority ASC` 순서로 조회
3. 조건 충족 시 즉시 라우팅 결정 (스코어링보다 우선: OR-105)

### 2.6 SHACL 검증 파이프라인 (FR-008)

```
적재 요청 (TTL/JSON-LD)
    │
    ▼
┌──────────────────────────┐
│  pyshacl.validate()      │
│                          │
│  Shapes:                 │
│  ├─ EvidenceItemShape    │ ← hasReference ≥1, weight [-5,+5],
│  │                       │   polarity 필수, evidenceOf 필수
│  ├─ SGQuestionShape      │ ← hasReference ≥1, questionText 필수
│  ├─ ObservationShape     │ ← status 필수 (3값 중 1)
│  └─ RuleShape            │ ← rulePriority 필수, appliesWhen 필수
│                          │
│  conforms = True/False   │
└───────────┬──────────────┘
            │
     ┌──────┴──────┐
     │             │
  conforms      violation
     │             │
     ▼             ▼
  Fuseki 적재   HTTP 422 +
               violation 상세
               (어떤 Shape, 어떤 노드, 어떤 제약 위반)
```

---

## 3. 기능 설계

### 3.1 Extractor (토큰 추출 엔진)

**모듈**: `extractor.py`
**입력**: 환자 텍스트 (한국어/영어)
**출력**: `List[Observation]` + 클러스터 분류 결과

#### 3.1.1 파이프라인

```
입력 텍스트
    │
    ▼
[1. 전처리]
    ├── 유니코드 정규화 (NFC)
    ├── 공백/특수문자 정리
    └── 문장 분리
    │
    ▼
[2. LexiconMatcher] ─── lexicon.yaml
    ├── 정규식 패턴 매칭 (각 토큰별 patterns)
    ├── 동의어 사전 매칭 (각 토큰별 synonyms)
    ├── 매칭된 토큰에 span(시작/끝 위치) 기록
    └── 출력: List[(token_id, span, match_type)]
    │
    ▼
[3. NegationDetector] ─── negation_patterns
    ├── "않다/없다/아니다/안 ~" 등 한국어 부정 패턴
    ├── 부정 범위(scope) 결정 (부정어 ~ 토큰 거리)
    ├── 부정 감지된 토큰 → status = absent
    └── 미감지 토큰 → status = present (명시적 언급)
    │
    ▼
[4. SlotExtractor] ─── slot_patterns
    ├── onset: "갑자기/급격히" → acute, "서서히/점점" → gradual
    ├── laterality: "한쪽/왼쪽/오른쪽" → unilateral, "양쪽/두 눈" → bilateral
    ├── severity: "매우/심하게/극심" → severe, "약간/조금" → mild
    └── modifiers: "깜빡이면 나아져" → improves_with_blink 등
    │
    ▼
[5. LLMAssist (선택, P1)]
    ├── 규칙 미매칭 텍스트 잔여분을 LLM에 전송
    ├── 프롬프트: "다음 텍스트에서 안과 증상 토큰을 추출하세요: ..."
    ├── LLM 결과를 lexicon 토큰으로 매핑 (존재하는 토큰만 허용)
    └── confidence 부여 (LLM 추출은 0.7~0.9 범위)
    │
    ▼
[6. ClusterDetector] ─── clusters.yaml
    ├── 추출된 토큰들 → 소속 클러스터 분류
    ├── 복수 클러스터 동시 활성화 가능
    └── 출력: List[activated_cluster_id]
    │
    ▼
[7. ObservationBuilder]
    ├── 각 토큰을 Observation 인스턴스로 변환
    │   entity: Finding/RiskFactor URI
    │   status: present | absent | unknown
    │   onset: TemporalPattern | unknown
    │   laterality: Laterality | unknown
    │   severity: mild | moderate | severe | unknown
    │   confidence: float (규칙=1.0, LLM=0.7~0.9)
    │   source_text: 매칭된 원문 발췌
    └── 언급되지 않은 토큰은 Observation 생성하지 않음
        (unknown은 "언급했으나 불명확한 경우"에만 사용)
```

#### 3.1.2 lexicon.yaml 구조

```yaml
tokens:
  Halo:
    label_ko: "빛 번짐(무지개)"
    label_en: "Halo"
    category: OpticalSymptom          # Finding 계층
    parent: OpticalSymptom
    cluster: [B3]                     # 소속 서브클러스터
    synonyms:
      - "무지개"
      - "무지개가 보여"
      - "빛 둘레에 동그란 테두리"
      - "헤일로"
      - "빛번짐"
      - "달무리"
    patterns:
      - "무지개\\s*(링|고리|테두리|원)?"
      - "빛\\s*(번짐|둘레|주변).*?(동그|원|링)"
      - "[Hh]alo"
    snomed_ct: "246636008"            # P2: 표준코드

  PainSevere:
    label_ko: "심한 안통"
    label_en: "Severe eye pain"
    category: Pain
    parent: Pain
    cluster: [B1]
    synonyms:
      - "눈이 터질 듯"
      - "매우 아파"
      - "극심한 통증"
      - "눈알이 빠질 것 같"
    patterns:
      - "(매우|극심|심하|몹시|엄청).*?(아프|통증|아파)"
      - "눈.{0,5}(터질|빠질|찢어질)"
      - "눈.{0,3}(못\\s*뜨|뜨기\\s*힘)"
    negation_hint: "통증 없이 → PainSevere absent"
```

#### 3.1.3 부정(Negation) 처리 설계 (FR-104, FR-109)

```python
# 부정 패턴 (한국어)
NEGATION_PATTERNS = [
    # 선행 부정: "통증은 없어요"
    r'(?P<token_vicinity>.{0,15})(없|않|아니|안\s)',
    # 후행 부정: "아프지 않다"
    r'(?P<negated_token>\S+)(지|는|은)\s*(않|안|없)',
    # 명시적 부재: "통증 없음", "시력저하 없이"
    r'(?P<finding>\S+)\s*(없음|없이|없고|없는)',
]

# 적용 규칙:
# 1. 토큰 span 전후 15자 이내에 부정 패턴이 있으면 → status = absent
# 2. 부정 패턴 없이 매칭된 토큰 → status = present
# 3. "잘 모르겠" / "확실하지 않" → status = unknown
```

### 3.2 SafetyGate 엔진

**모듈**: `safety_gate.py`
**근거**: FR-301~309, OR-104~106

#### 3.2.1 동작 흐름

```
[Input] activated_clusters: List[str]
    │
    ▼
[QuestionLoader]
    │  SPARQL: 클러스터별 SafetyGateQuestion 조회
    │  FROM graph/profiles
    │
    ▼
[Output 1] 질문 세트 (OR-104 형식)
    {
      "activated_clusters": [
        {
          "cluster_id": "B3",
          "cluster_label": "두통/오심/구토 + 눈 통증",
          "questions": [
            {"q_id": "B3_Q1", "text": "두통과 함께 속이 메스껍거나 토하나요?",
             "if_yes_risk": ["Disease_AACG"]},
            ...
          ],
          "routing_if_any_yes": "ER_NOW"
        }
      ]
    }

    ────── (사용자 응답 수신) ──────

[Input] responses: List[{q_id, answer: bool}]
    │
    ▼
[ResponseHandler]
    ├── Yes 응답이 있는 질문 → ifYesRiskDisease 수집
    ├── 해당 질환의 triageLevel 확인
    └── RoutingRule 조회 (KG) → rulePriority 순 적용
    │
    ▼
[RoutingEngine]
    ├── 최고 긴급도 라우팅 결정
    ├── 라우팅 근거 트레이스 (어떤 질문에 Yes)
    └── SafetyGate 결과 객체 생성
    │
    ▼
[Output 2] 라우팅 결정
    {
      "safety_gate_triggered": true,
      "routing_decision": "ER_NOW",
      "triggered_questions": [
        {"q_id": "B3_Q1", "answer": true,
         "risk_diseases": ["Disease_AACG"],
         "triage_level": "ER_NOW"}
      ],
      "overrides_scoring": true  ← OR-105: SafetyGate > Scoring
    }
```

#### 3.2.2 SafetyGate ↔ Ranker 우선순위

```
IF safety_gate.routing_decision exists:
    final_triage_level = max(safety_gate.routing, scoring.top1_triage)
    # SafetyGate가 ER_NOW인데 Scoring이 ROUTINE이면 → ER_NOW 적용
    # SafetyGate 트리거된 질환을 Top-k 최상위에 강제 배치
ELSE:
    final_triage_level = scoring.top1_triage
```

### 3.3 Ranker (스코어링 엔진)

**모듈**: `ranker.py`
**근거**: FR-201~210

#### 3.3.1 점수 산출 알고리즘

```python
def calculate_score(case_id: str, disease_id: str) -> ScoringResult:
    """
    FR-201: score = Σ applied_weight
    FR-202: polarity + 3값 status 기반 applied_weight 결정
    FR-203: condition 충족 여부 확인
    """
    # 1. SPARQL로 Case의 Observation들과 Disease의 EvidenceItem들을 조인
    # 2. 각 매칭 쌍에 대해:
    for obs, ei in matched_pairs:
        applied_weight = 0

        # FR-202: polarity × status 매트릭스
        if ei.polarity == POSITIVE:
            if obs.status == PRESENT:
                applied_weight = ei.weight
            # absent/unknown → 0
        elif ei.polarity == NEGATIVE:
            if obs.status == PRESENT:
                applied_weight = ei.weight  # weight는 음수로 저장됨
        elif ei.polarity == REQUIRED_ABSENT:
            if obs.status == ABSENT:      # FR-110: absent일 때만
                applied_weight = ei.weight
            # unknown → 0 (미적용)

        # FR-203: 조건부 가중치
        if ei.has_condition:
            if not condition_satisfied(ei.condition, obs):
                applied_weight = 0

        total_score += applied_weight
        contributions.append(Contribution(obs, ei, applied_weight))

    return ScoringResult(disease_id, total_score, contributions)
```

#### 3.3.2 Polarity × Status 매트릭스 (FR-202 + FR-109/110)

| Polarity \ Status | **present** | **absent** | **unknown** |
|-------------------|:-----------:|:----------:|:-----------:|
| **positive**      | +weight     | 0          | 0           |
| **negative**      | +weight (음수) | 0       | 0           |
| **required_absent**| 0          | +weight    | 0           |

#### 3.3.3 Top-k 산출 및 정렬 (FR-206, FR-207)

```python
def rank_diseases(scores: List[ScoringResult], top_k: int = 5) -> List:
    # 1. score > 0 인 질환만 필터
    positive = [s for s in scores if s.total_score > 0]

    # 2. 정렬 키: (-score, triage_priority, disease_id)
    #    triage_priority: ER_NOW=0, SAME_DAY=1, URGENT=2, ROUTINE=3, SELF_CARE=4
    positive.sort(key=lambda s: (-s.total_score, TRIAGE_ORDER[s.triage_level]))

    # 3. OverrideRule 적용 (FR-204, FR-210)
    overrides = query_override_rules()  # KG에서 rulePriority ASC 순 조회
    for rule in overrides:
        if rule.condition_satisfied(case_observations):
            # 대상 질환을 최상위로 이동
            move_to_top(positive, rule.applies_to_disease)

    # 4. Top-k 반환
    return positive[:top_k]
```

#### 3.3.4 Explanation Trace 구조 (OR-003)

```python
@dataclass
class ExplanationTrace:
    disease: str                  # "망막박리(RD)"
    disease_en: str               # "Retinal detachment"
    disease_id: int               # 18
    score: int                    # 7
    triage_level: str             # "ER_NOW"
    contributions: List[dict]     # 매칭된 항목별 상세
    # [{ finding, weight, status, references: [{ref, source, title}] }]
    missing_but_typical: List[dict]  # 미보고 전형 항목
    disease_references: List[dict]   # 질환 수준 참조문헌
    provenance_chain: str         # "Observation → EvidenceItem → Reference → URL"
    safety_gate: Optional[dict]   # SafetyGate 트리거 정보 (있는 경우)
```

### 3.4 Condition 충족 판정 로직 (FR-203)

```python
def condition_satisfied(condition: Condition, observation: Observation) -> bool:
    """
    Condition의 각 필드를 Observation과 대조한다.
    모든 지정된 필드가 일치해야 True (AND 의미).
    """
    # onset 조건
    if condition.onset and observation.onset != condition.onset:
        return False

    # laterality 조건
    if condition.laterality and observation.laterality != condition.laterality:
        return False

    # modifier 조건
    if condition.modifier and condition.modifier not in observation.modifiers:
        return False

    # 복합 조건 (condRequiresAll): 여러 Finding이 모두 present여야 함
    if condition.requires_all:
        for required_finding in condition.requires_all:
            if not case_has_finding_present(required_finding):
                return False

    return True
```

### 3.5 케이스 관리

**모듈**: `ranker.py` 내 `CaseManager` 클래스

#### 3.5.1 케이스 ID 생성 (FR-404)

```python
def generate_case_id() -> str:
    today = datetime.now().strftime("%Y%m%d")
    # 당일 시퀀스 번호 (Fuseki에서 당일 최대값 조회 + 1)
    seq = get_next_sequence(today)
    return f"Case_{today}_{seq:04d}"
    # 예: Case_20260210_0001
```

#### 3.5.2 케이스 TTL 생성

```python
def build_case_ttl(case_id: str, observations: List[Observation],
                   sg_responses: List[SGResponse]) -> str:
    """
    Case → Named Graph <graph/cases>에 적재할 TTL 생성
    """
    # :Case_20260210_0001 a :PatientCase ;
    #   :hasObservation :Obs_Case_20260210_0001_1, ... ;
    #   :hasSafetyGateResponse :SGR_Case_20260210_0001_1, ... .
    #
    # :Obs_Case_20260210_0001_1 a :Observation ;
    #   :observedEntity :Curtain ;
    #   :status :present ;
    #   :onset :Acute ;
    #   :confidence 1.0 ;
    #   :sourceText "커튼처럼 가려져요" .
```

### 3.6 SPARQL 질의 설계

#### 3.6.1 핵심 질의 목록

| 질의 ID | 목적 | 사용처 | Named Graph |
|---------|------|--------|-------------|
| Q-SCORE | 점수 합산 (FR-601) | Ranker | cases ⨝ profiles |
| Q-EVIDENCE | 근거 추출 + 참조문헌 (FR-602) | Ranker/API | profiles ⨝ references |
| Q-REVERSE-REF | 참조문헌 역추적 (FR-606) | API | profiles ⨝ references |
| Q-CLUSTER | 클러스터별 질환/질문 (FR-605) | SafetyGate/API | profiles |
| Q-SG-QUESTIONS | 클러스터의 질문 목록 | SafetyGate | profiles |
| Q-OVERRIDE | OverrideRule 조회 | Ranker | profiles |
| Q-ROUTING | RoutingRule 조회 | SafetyGate | profiles |
| Q-SUBGRAPH | 노드 중심 서브그래프 | GraphAPI | all |
| Q-PATH | 두 노드 간 경로 | GraphAPI | all |

#### 3.6.2 Q-SCORE: 점수 합산 질의 (핵심)

```sparql
PREFIX : <http://example.org/oph#>

SELECT ?disease ?diseaseKo ?diseaseEn ?triageLevel
       (SUM(?appliedW) AS ?score)
WHERE {
  # Case scope (NFR-205)
  GRAPH <http://example.org/graph/cases> {
    VALUES ?case { :Case_20260210_0001 }
    ?case :hasObservation ?obs .
    ?obs :observedEntity ?entity ;
         :status ?status .
    OPTIONAL { ?obs :onset ?onset }
    OPTIONAL { ?obs :laterality ?lat }
  }

  # Profiles
  GRAPH <http://example.org/graph/profiles> {
    ?disease a :Disease ;
             :labelKo ?diseaseKo ;
             :labelEn ?diseaseEn ;
             :triageLevel ?triageLevel ;
             :hasProfile ?profile .
    ?profile :hasEvidence ?ei .
    ?ei :evidenceOf ?entity ;
        :weight ?w ;
        :polarity ?pol .
    OPTIONAL { ?ei :hasCondition ?cond }
  }

  # Polarity × Status 매트릭스 (FR-202, FR-110)
  BIND(
    IF(?pol = :required_absent,
       IF(?status = :absent, ?w, 0),
       IF(?status = :present, ?w, 0)
    ) AS ?appliedW
  )

  # 조건부 필터 (FR-203) — MVP: 조건 없는 EI만 또는 앱에서 전처리
  FILTER(!BOUND(?cond) || ?cond = :Cond_None)
}
GROUP BY ?disease ?diseaseKo ?diseaseEn ?triageLevel
HAVING (SUM(?appliedW) > 0)
ORDER BY DESC(?score)
LIMIT 10
```

> **주의**: 조건부 가중치(FR-203)가 있는 EvidenceItem은 SPARQL만으로 완전히 처리하기 어려우므로, MVP에서는 앱(Python)에서 `condition_satisfied()` 판정 후 매칭 대상을 필터링하는 **하이브리드 방식**을 사용한다.

#### 3.6.3 Q-SUBGRAPH: 서브그래프 질의 (UI-001)

```sparql
PREFIX : <http://example.org/oph#>

# 지정 노드에서 depth=2 이내의 서브그래프
SELECT ?s ?p ?o ?sType ?oType
WHERE {
  {
    VALUES ?center { :Disease_RD }
    ?center ?p1 ?mid .
    OPTIONAL { ?mid ?p2 ?leaf }
    BIND(?center AS ?s) BIND(?p1 AS ?p) BIND(?mid AS ?o)
  }
  UNION
  {
    VALUES ?center { :Disease_RD }
    ?center ?p1 ?mid .
    ?mid ?p2 ?leaf .
    BIND(?mid AS ?s) BIND(?p2 AS ?p) BIND(?leaf AS ?o)
  }
  OPTIONAL { ?s a ?sType }
  OPTIONAL { ?o a ?oType }
}
```

---

## 4. API 설계

### 4.1 공통 규약

| 항목 | 규약 |
|------|------|
| Base URL | `/api/v1` |
| Content-Type | `application/json` |
| 인코딩 | UTF-8 |
| 에러 형식 | `{ "error": { "code": "...", "message": "...", "details": [...] } }` |
| 페이지네이션 | `?offset=0&limit=20` (기본) |
| 버전 | URL path versioning (`/v1/`) |

### 4.2 핵심 엔드포인트 상세

#### POST /api/v1/triage

트리아지 파이프라인 전체 실행 (Extraction → SafetyGate → Scoring → Explanation).

**Request**:
```json
{
  "text": "무지개 링, 눈이 터질 듯 아프고, 토할 것 같아요, 시야가 뿌옇게",
  "observations": null,
  "risk_factors": null,
  "safety_gate_responses": [
    {"q_id": "B3_Q1", "answer": true},
    {"q_id": "B3_Q2", "answer": true}
  ],
  "top_k": 5,
  "include_missing": true,
  "use_llm": false
}
```

> `text`와 `observations`는 둘 중 하나 필수. `text` 제공 시 Extractor가 자동 추출.
> `observations` 제공 시 구조화 입력 (IR-002).
> `safety_gate_responses`는 선택. 미제공 시 SafetyGate 질문만 반환.

**Response** (200):
```json
{
  "case_id": "Case_20260210_0001",
  "extracted_observations": [
    {
      "entity": "Halo",
      "entity_uri": "http://example.org/oph#Halo",
      "label_ko": "빛 번짐(무지개)",
      "status": "present",
      "onset": "unknown",
      "laterality": "unknown",
      "severity": "unknown",
      "confidence": 1.0,
      "source_text": "무지개 링"
    },
    {
      "entity": "PainSevere",
      "status": "present",
      "confidence": 1.0,
      "source_text": "눈이 터질 듯 아프고"
    },
    {
      "entity": "NauseaVom",
      "status": "present",
      "confidence": 1.0,
      "source_text": "토할 것 같아요"
    },
    {
      "entity": "Blur",
      "status": "present",
      "confidence": 1.0,
      "source_text": "시야가 뿌옇게"
    }
  ],
  "activated_clusters": ["B1", "B3"],
  "safety_gate": {
    "triggered": true,
    "routing_decision": "ER_NOW",
    "triggered_questions": [
      {
        "q_id": "B3_Q1",
        "text": "두통과 함께 속이 메스껍거나 토하나요?",
        "answer": true,
        "risk_diseases": [
          {"id": 12, "name_ko": "급성 폐쇄각 녹내장", "name_en": "AACG"}
        ],
        "triage_level": "ER_NOW"
      }
    ],
    "overrides_scoring": true
  },
  "ranking": [
    {
      "rank": 1,
      "disease": "급성 폐쇄각 녹내장(AACG)",
      "disease_en": "Acute angle-closure glaucoma",
      "disease_id": 12,
      "score": 10,
      "triage_level": "ER_NOW",
      "contributions": [
        {
          "finding": "Halo",
          "finding_ko": "빛 번짐(무지개)",
          "weight": 3,
          "status": "present",
          "references": [
            {"ref": 1, "source": "AAO", "title": "What Is Glaucoma?"}
          ]
        },
        {
          "finding": "PainSevere",
          "finding_ko": "심한 안통",
          "weight": 3,
          "status": "present",
          "references": [
            {"ref": 2, "source": "Cleveland Clinic", "title": "Angle-Closure Glaucoma"}
          ]
        },
        {
          "finding": "NauseaVom",
          "finding_ko": "오심/구토",
          "weight": 3,
          "status": "present",
          "references": [
            {"ref": 3, "source": "StatPearls", "title": "Acute Angle-Closure Glaucoma"}
          ]
        },
        {
          "finding": "Blur",
          "finding_ko": "시야 흐림",
          "weight": 2,
          "status": "present",
          "references": [
            {"ref": 1, "source": "AAO", "title": "What Is Glaucoma?"}
          ]
        }
      ],
      "missing_but_typical": [
        {
          "finding": "Redness",
          "finding_ko": "충혈",
          "weight": 1,
          "status": "not_mentioned",
          "references": [{"ref": 1, "source": "AAO", "title": "What Is Glaucoma?"}]
        }
      ],
      "disease_references": [
        {"ref": 1, "source": "AAO", "title": "What Is Glaucoma?",
         "url": "https://www.aao.org/eye-health/diseases/what-is-glaucoma"},
        {"ref": 2, "source": "Cleveland Clinic", "title": "Angle-Closure Glaucoma",
         "url": "https://my.clevelandclinic.org/health/diseases/angle-closure-glaucoma"},
        {"ref": 3, "source": "StatPearls", "title": "Acute Angle-Closure Glaucoma",
         "url": "https://www.ncbi.nlm.nih.gov/books/NBK430857/"}
      ],
      "provenance_chain": "Observation → EvidenceItem → Reference → URL"
    }
    // ... rank 2~5
  ],
  "final_triage": {
    "level": "ER_NOW",
    "label_ko": "즉시 응급실",
    "source": "safety_gate + scoring",
    "primary_concern": "급성 폐쇄각 녹내장(AACG)"
  }
}
```

#### POST /api/v1/safety-gate

클러스터 감지 + 레드플래그 질문 반환 (트리아지 전 단독 호출).

**Request**:
```json
{
  "observations": [
    {"entity": "Floaters", "status": "present"},
    {"entity": "Flashes", "status": "present"},
    {"entity": "Curtain", "status": "present"}
  ]
}
```

**Response** (200):
```json
{
  "activated_clusters": [
    {
      "cluster_id": "A2",
      "cluster_label_ko": "커튼/가림/시야 일부 결손",
      "cluster_label_en": "Curtain / visual field defect",
      "routing_if_any_yes": "ER_NOW",
      "questions": [
        {
          "q_id": "A2_Q1",
          "text": "시야에 커튼/그늘이 내려오는 느낌이 있나요?",
          "if_yes_risk": [
            {"id": 18, "name_ko": "망막박리", "name_en": "RD"}
          ]
        },
        {
          "q_id": "A2_Q2",
          "text": "가려진 범위가 점점 커지나요?",
          "if_yes_risk": [
            {"id": 18, "name_ko": "망막박리", "name_en": "RD"}
          ]
        }
      ]
    },
    {
      "cluster_id": "C1",
      "cluster_label_ko": "비문증 급증",
      "routing_if_any_yes": "ER_NOW",
      "questions": [...]
    }
  ]
}
```

#### GET /api/v1/graph/subgraph

노드 중심 서브그래프 (Cytoscape.js 호환 JSON).

**Parameters**: `?node_uri=oph:Disease_RD&depth=2&node_types=Disease,Finding,EvidenceItem`

**Response** (200):
```json
{
  "elements": {
    "nodes": [
      {
        "data": {
          "id": "Disease_RD",
          "label": "망막박리(RD)",
          "label_en": "Retinal detachment",
          "type": "Disease",
          "triage_level": "ER_NOW"
        }
      },
      {
        "data": {
          "id": "Profile_RD_v1",
          "label": "RD Profile v1",
          "type": "ScoringProfile"
        }
      },
      {
        "data": {
          "id": "EI_RD_Curtain",
          "label": "Curtain +3",
          "type": "EvidenceItem",
          "weight": 3,
          "polarity": "positive"
        }
      },
      {
        "data": {
          "id": "Curtain",
          "label": "커튼/시야가림",
          "type": "Finding"
        }
      }
    ],
    "edges": [
      {"data": {"source": "Disease_RD", "target": "Profile_RD_v1", "label": "hasProfile"}},
      {"data": {"source": "Profile_RD_v1", "target": "EI_RD_Curtain", "label": "hasEvidence"}},
      {"data": {"source": "EI_RD_Curtain", "target": "Curtain", "label": "evidenceOf"}}
    ]
  },
  "meta": {
    "center_node": "Disease_RD",
    "depth": 2,
    "node_count": 15,
    "edge_count": 18
  }
}
```

#### GET /api/v1/graph/trace/symptom-disease

증세(`finding`)에서 질병(`disease`)으로 이어지는 근거 경로를 반환한다.  
URI/영문 ID/한글/영문 라벨 입력을 모두 허용한다.

**Parameters**: `?finding=눈부심&disease=백내장&limit=30`

**Response** (200):
```json
{
  "query": {
    "finding_input": "눈부심",
    "finding": "http://example.org/oph#Glare",
    "disease_input": "백내장",
    "disease": "http://example.org/oph#Disease_Cataract",
    "limit": 30
  },
  "count": 3,
  "traces": [
    {
      "disease_uri": "http://example.org/oph#Disease_Cataract",
      "disease": "백내장",
      "profile_uri": "http://example.org/oph#Profile_Cataract_v1",
      "evidence_item_uri": "http://example.org/oph#EI_Cataract_Glare",
      "finding_uri": "http://example.org/oph#Glare",
      "weight": 3,
      "path": [
        {"start": "...#Disease_Cataract", "predicate": "...#hasProfile", "end": "...#Profile_Cataract_v1"},
        {"start": "...#Profile_Cataract_v1", "predicate": "...#hasEvidence", "end": "...#EI_Cataract_Glare"},
        {"start": "...#EI_Cataract_Glare", "predicate": "...#evidenceOf", "end": "...#Glare"}
      ]
    }
  ],
  "graph": {
    "nodes": [{"id": "...#Disease_Cataract", "uri": "...#Disease_Cataract", "type": "Disease"}],
    "edges": [{"id": "edge-id", "source": "...", "target": "...", "predicate": "...#hasProfile"}]
  }
}
```

#### GET /api/v1/graph/mapping/coverage

증세/질병 한영 매핑 정합성 리포트 API.

**점검 범위**:
- `lexicon.yaml`: token별 `label_ko/label_en` 누락
- `disease_list_v1.csv`: 질병별 `name_ko/name_en` 누락
- `graph/profiles`와 로컬 매핑의 교차 정합성(누락/불일치)

**Response** (200) 핵심 필드:
```json
{
  "lexicon": {"total_tokens": 35, "missing_label_ko": [], "missing_label_en": []},
  "disease_catalog": {"total_rows": 30, "missing_name_ko": [], "missing_name_en": []},
  "cross_check": {
    "profiles_disease_missing_in_csv": [],
    "profiles_disease_en_mismatch_vs_csv": [],
    "profiles_finding_missing_in_lexicon": [],
    "lexicon_tokens_unused_in_profiles": []
  }
}
```

### 4.3 에러 코드

| HTTP | code | 설명 |
|------|------|------|
| 400 | `INVALID_INPUT` | 입력 형식 오류 (text와 observations 둘 다 없음 등) |
| 404 | `ENTITY_NOT_FOUND` | 질환/증상/참조문헌 ID 없음 |
| 422 | `SHACL_VIOLATION` | SHACL 검증 실패 (적재 거부) |
| 422 | `UNKNOWN_TOKEN` | 인식 불가 토큰 (매핑 실패) |
| 500 | `SPARQL_ERROR` | Fuseki 질의 실패 |
| 503 | `FUSEKI_UNAVAILABLE` | Triplestore 연결 불가 |

---

## 5. Web UI 설계

### 5.1 프론트엔드 아키텍처

```
web/
├── src/
│   ├── App.tsx                 ─ 라우터 + 레이아웃
│   ├── components/
│   │   ├── GraphViewer.tsx     ─ Cytoscape.js 래퍼 (UI-001)
│   │   ├── SearchBar.tsx       ─ 검색/필터 (UI-002)
│   │   ├── NodeDetail.tsx      ─ 노드 상세 패널
│   │   ├── ProvenancePath.tsx  ─ 경로 하이라이트 (UI-003)
│   │   └── CaseTraceView.tsx   ─ 케이스 트레이스 (UI-004)
│   ├── pages/
│   │   ├── KGExplorer.tsx      ─ KG 탐색 메인
│   │   ├── TriageInput.tsx     ─ 증상 입력 + 결과
│   │   └── CaseHistory.tsx     ─ 케이스 이력
│   ├── hooks/
│   │   ├── useGraphData.ts     ─ 서브그래프 API 호출
│   │   └── useTriageResult.ts  ─ 트리아지 API 호출
│   ├── lib/
│   │   ├── cytoscape-config.ts ─ 노드 스타일/레이아웃 설정
│   │   └── api-client.ts       ─ FastAPI 클라이언트
│   └── types/
│       └── graph.ts            ─ 타입 정의
└── package.json
```

### 5.2 그래프 뷰어 설계 (UI-001)

**노드 스타일 (타입별 색상)**:

| 노드 타입 | 색상 | 형태 | 크기 |
|-----------|------|------|------|
| Disease | 빨강 (#E74C3C) | 원 | 큰 (50px) |
| Finding | 파랑 (#3498DB) | 원 | 중간 (35px) |
| RiskFactor | 주황 (#E67E22) | 다이아몬드 | 중간 |
| ScoringProfile | 회색 (#95A5A6) | 사각형 | 중간 |
| EvidenceItem | 초록 (#2ECC71) | 사각형(둥근) | 작은 (25px) |
| Reference | 보라 (#9B59B6) | 삼각형 | 작은 |
| SymptomCluster | 노랑 (#F1C40F) | 팔각형 | 큰 |
| PatientCase | 청록 (#1ABC9C) | 사각형 | 큰 |

**레이아웃**:
- 기본: `cose` (force-directed) — 자유 탐색 시
- 계층: `dagre` — TBox(클래스 계층) 표시 시 (UI-005)
- 동심원: `concentric` — 특정 질환 중심 탐색 시

### 5.3 Case Trace 뷰어 설계 (UI-004)

```

### 5.4 KG 추적/매핑 UI (UI-006)

- `KGExplorer`에 `증세 → 질병 추적` 패널을 배치한다.
- 추적 실행 시:
  - 상단에는 테이블형 trace 리스트(질병, finding, weight, polarity, reference)
  - 하단 Cytoscape 그래프에는 trace API의 `graph.nodes/edges`를 즉시 반영
- `한/영 매핑 점검` 버튼으로 `/api/v1/graph/mapping/coverage`를 호출한다.
- 점검 결과는 누락/불일치 건수와 항목 목록 링크(노드 ID 기준)로 제공한다.
┌─────────────────────────────────────────────────────────┐
│ Case: Case_20260210_0001                                │
│ 입력: "무지개 링, 눈이 터질 듯 아프고, 토할 것 같아요"     │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ⚠ SafetyGate: ER_NOW (B3 클러스터 트리거)               │
│  └─ B3_Q1: "두통과 함께 속이 메스껍거나 토하나요?" → Yes   │
│                                                         │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  #1 급성 폐쇄각 녹내장 (AACG) — 10점 — ER_NOW            │
│  ┌─────────────────────────────────────────────┐        │
│  │ ██████████████████████████████ Halo      +3 │ [1]    │
│  │ ██████████████████████████████ PainSevere +3│ [2]    │
│  │ ██████████████████████████████ NauseaVom +3 │ [3]    │
│  │ ████████████████████          Blur       +2 │ [1]    │
│  │ ░░░░░░░                       Redness   (+1)│ [1]    │
│  │                               (미보고)       │        │
│  └─────────────────────────────────────────────┘        │
│  참조: [1] AAO, [2] Cleveland Clinic, [3] StatPearls     │
│                                                         │
│  #2 백내장 — 5점 — ROUTINE                               │
│  ┌─────────────────────────────────────────────┐        │
│  │ ██████████████████████████████ Blur      +3 │        │
│  │ ████████████████████          Halo       +2 │        │
│  └─────────────────────────────────────────────┘        │
│  ...                                                    │
└─────────────────────────────────────────────────────────┘
```

---

## 6. 배포 아키텍처

### 6.1 Docker Compose 구성

```yaml
# docker-compose.yml
version: '3.8'

services:
  fuseki:
    image: stain/jena-fuseki:4.10.0
    container_name: oph-fuseki
    ports:
      - "3030:3030"
    environment:
      - ADMIN_PASSWORD=${FUSEKI_ADMIN_PASSWORD}
      - FUSEKI_DATASET_1=oph
    volumes:
      - fuseki-data:/fuseki/databases
      - ./data/ttl:/staging:ro          # 초기 적재용 TTL
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:3030/$/ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  api:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: oph-api
    ports:
      - "8000:8000"
    environment:
      - FUSEKI_URL=http://fuseki:3030
      - FUSEKI_DATASET=oph
      - LLM_API_KEY=${LLM_API_KEY:-}
      - LOG_LEVEL=info
    depends_on:
      fuseki:
        condition: service_healthy
    volumes:
      - ./data:/app/data:ro             # lexicon, clusters 등
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/api/v1/health"]
      interval: 10s

  web:
    build:
      context: ./web
      dockerfile: Dockerfile
    container_name: oph-web
    ports:
      - "3000:80"
    depends_on:
      - api
    environment:
      - API_BASE_URL=http://api:8000

volumes:
  fuseki-data:
```

### 6.2 초기 데이터 적재 스크립트

```bash
#!/bin/bash
# scripts/init_data.sh

FUSEKI_URL="http://localhost:3030/oph"

echo "=== Loading TBox ==="
curl -X POST "$FUSEKI_URL/data?graph=http://example.org/graph/tbox" \
  -H "Content-Type: text/turtle" \
  --data-binary @data/ttl/ontology.ttl

echo "=== Loading Profiles ==="
curl -X POST "$FUSEKI_URL/data?graph=http://example.org/graph/profiles" \
  -H "Content-Type: text/turtle" \
  --data-binary @data/ttl/profiles.ttl

echo "=== Loading References ==="
curl -X POST "$FUSEKI_URL/data?graph=http://example.org/graph/references" \
  -H "Content-Type: text/turtle" \
  --data-binary @data/ttl/references.ttl

echo "=== Loading Sample Cases ==="
curl -X POST "$FUSEKI_URL/data?graph=http://example.org/graph/cases" \
  -H "Content-Type: text/turtle" \
  --data-binary @data/ttl/sample_cases.ttl

echo "=== Done ==="
```

---

## 7. 프로젝트 디렉토리 구조

```
KG/
│
├── REQUIREMENTS.md              ─ 요구사항 명세서 (v1.4)
├── REQUIREMENTS_REFINED.md      ─ v1.3 개정 제안 + 스켈레톤
├── BACKGROUND.md                ─ 도메인 지식 (클러스터, 가중치, 참조문헌)
├── DESIGN.md                    ─ 설계 문서 (본 문서)
│
├── data/                        ─ 데이터 자산
│   ├── ttl/                     ─ RDF/Turtle 파일
│   │   ├── ontology.ttl         ─ TBox (IMPL-105)
│   │   ├── profiles.ttl         ─ 30개 질환 프로파일 (IMPL-106)
│   │   ├── references.ttl       ─ 54건 참조문헌 (IMPL-114 → TTL)
│   │   └── sample_cases.ttl     ─ 테스트 케이스 10개 (IMPL-108)
│   ├── shacl/                   ─ SHACL Shapes
│   │   ├── evidenceitem.shacl   ─ EvidenceItem 검증 (IMPL-119)
│   │   └── safetyquestion.shacl ─ SGQuestion 검증 (IMPL-120)
│   ├── sparql/                  ─ SPARQL 질의 템플릿
│   │   └── queries.sparql       ─ 핵심 질의 모음 (IMPL-109)
│   ├── lexicon.yaml             ─ 토큰 사전 (IMPL-103)
│   ├── clusters.yaml            ─ 클러스터 정의 (IMPL-115)
│   ├── safety_gate_questions.yaml ─ 레드플래그 질문 (IMPL-116)
│   ├── references.yaml          ─ 참조문헌 소스 (IMPL-114)
│   ├── slot_schema.json         ─ 슬롯 스키마 (IMPL-104)
│   ├── disease_list_v1.csv      ─ 질환 목록 (IMPL-101)
│   └── token_list_v1.csv        ─ 토큰 목록 (IMPL-102)
│
├── src/                         ─ Python 소스 코드
│   ├── __init__.py
│   ├── server.py                ─ FastAPI 서버 (IMPL-112)
│   ├── extractor.py             ─ 토큰 추출 엔진 (IMPL-113)
│   ├── ranker.py                ─ 스코어링 엔진 (IMPL-111)
│   ├── safety_gate.py           ─ SafetyGate 엔진 (IMPL-117)
│   ├── graph_api.py             ─ 그래프 시각화 API (IMPL-010)
│   ├── sparql_client.py         ─ SPARQL 클라이언트 래퍼
│   ├── case_manager.py          ─ 케이스 생성/저장
│   ├── shacl_validator.py       ─ SHACL 검증 게이트
│   ├── models.py                ─ Pydantic 모델 (요청/응답)
│   └── config.py                ─ 환경 설정
│
├── web/                         ─ 프론트엔드 (IMPL-121)
│   ├── src/
│   │   ├── App.tsx
│   │   ├── components/
│   │   ├── pages/
│   │   ├── hooks/
│   │   ├── lib/
│   │   └── types/
│   ├── package.json
│   └── Dockerfile
│
├── tests/                       ─ 테스트
│   ├── test_extractor.py        ─ 토큰 추출 테스트
│   ├── test_ranker.py           ─ 스코어링 테스트 (S1/S2/S3 시나리오)
│   ├── test_safety_gate.py      ─ SafetyGate 테스트
│   ├── test_shacl.py            ─ SHACL 검증 테스트
│   └── test_scenarios.py        ─ Gold Standard 시나리오 통합 테스트
│
├── scripts/                     ─ 유틸리티 스크립트
│   ├── init_data.sh             ─ Fuseki 초기 데이터 적재
│   ├── generate_profiles.py     ─ BACKGROUND.md 가중치 표 → profiles.ttl 변환
│   └── validate_shacl.py        ─ 로컬 SHACL 검증 실행
│
├── Dockerfile                   ─ API 서버 이미지
├── docker-compose.yml           ─ 전체 스택 구성
├── pyproject.toml               ─ Python 프로젝트 설정
└── .env.example                 ─ 환경 변수 템플릿
```

---

## 8. 구현 순서 및 의존성

### 8.1 Phase 의존성 다이어그램

```
Phase 1: 지식 자산화
├── [1-1] ontology.ttl (TBox)
├── [1-2] references.yaml → references.ttl
├── [1-3] lexicon.yaml + clusters.yaml + safety_gate_questions.yaml
├── [1-4] profiles.ttl (30개 질환) ── depends on: 1-1, 1-2
├── [1-5] SHACL shapes
├── [1-6] sample_cases.ttl ── depends on: 1-1
├── [1-7] disease_list_v1.csv + token_list_v1.csv
├── [1-8] slot_schema.json + explanation_schema.json
└── [1-9] queries.sparql ── depends on: 1-1, 1-4

Phase 2: MVP API
├── [2-1] sparql_client.py + config.py
├── [2-2] extractor.py ── depends on: 1-3
├── [2-3] safety_gate.py ── depends on: 1-3, 2-1
├── [2-4] case_manager.py ── depends on: 2-1
├── [2-5] shacl_validator.py ── depends on: 1-5
├── [2-6] ranker.py ── depends on: 2-1, 2-4
├── [2-7] models.py (Pydantic)
├── [2-8] server.py ── depends on: 2-2~2-7
├── [2-9] docker-compose.yml + scripts/init_data.sh
└── [2-10] tests/ (S1/S2/S3 시나리오 검증)

Phase 3: Web UI
├── [3-1] graph_api.py (서브그래프/경로 API) ── depends on: 2-1
├── [3-2] web/ 프론트엔드 셋업 (React + Cytoscape.js)
├── [3-3] GraphViewer + SearchBar 구현
├── [3-4] CaseTraceView 구현
├── [3-5] ProvenancePath 구현
└── [3-6] web Dockerfile + docker-compose 통합

Phase 4: 고도화
├── [4-1] 조건부 가중치 정교화 (Condition 모델 확장)
├── [4-2] OverrideRule/RoutingRule 인스턴스 확충
├── [4-3] LLM 보조 추출 통합 (IMPL-007)
└── [4-4] 성능 최적화 (PERF 기준 검증)

Phase 5: 자산화 고도화
├── [5-1] ICD-10/SNOMED CT 코드 매핑
├── [5-2] PROV-O 프로비넌스 체인 완성
├── [5-3] 버전 관리 체계 구현
└── [5-4] 추가 질환군 확장
```

### 8.2 Phase 1 세부 산출물 목록

| 순서 | 산출물 | 의존 | 예상 크기 |
|------|--------|------|-----------|
| 1-1 | `ontology.ttl` | - | ~400 트리플 |
| 1-2 | `references.yaml` → `references.ttl` | - | 54 인스턴스 |
| 1-3a | `lexicon.yaml` | - | ~35 토큰 × 평균 10 동의어 |
| 1-3b | `clusters.yaml` | - | 5대 + 12서브 클러스터 |
| 1-3c | `safety_gate_questions.yaml` | - | ~30 질문 |
| 1-4 | `profiles.ttl` | 1-1, 1-2 | 30 질환 × ~6 EI = ~180 EI |
| 1-5 | `*.shacl` | 1-1 | 4 Shapes |
| 1-6 | `sample_cases.ttl` | 1-1 | 10 케이스 |
| 1-7 | CSV 파일들 | - | 질환 30행, 토큰 ~35행 |
| 1-8 | JSON 스키마들 | - | 2 파일 |
| 1-9 | `queries.sparql` | 1-1, 1-4 | ~10 질의 |

---

## 9. 설계 결정 기록 (ADR)

### ADR-001: Reasoner 범위 한정

- **결정**: OWL Reasoner는 계층 추론(Finding hierarchy)과 일관성 검증에만 사용한다. 점수 합산, override 규칙, 라우팅 결정은 SPARQL + 앱 로직으로 구현한다.
- **근거**: OWL DL Reasoner는 수치 집계(SUM, COUNT)를 지원하지 않으며, 비결정론적 추론 결과가 나올 수 있다 (NFR-501 위반 위험).
- **영향**: Ranker는 SPARQL 집계 + Python 로직으로 구현. Reasoner는 ontology.ttl 로딩 시 일관성 체크와, 계층적 매칭(PainSevere → Pain)에만 사용.

### ADR-002: 조건부 가중치 하이브리드 처리

- **결정**: 조건부 가중치(FR-203)는 "SPARQL + Python" 하이브리드 방식으로 처리한다.
- **근거**: 순수 SPARQL로 Condition의 onset/laterality/modifier 매칭을 처리하면 질의 복잡도가 급증하고 유지보수가 어렵다. 앱에서 `condition_satisfied()` 판정 후 매칭 후보를 필터링하는 방식이 더 명확하고 테스트 가능하다.
- **구현**: Ranker가 SPARQL로 후보를 넓게 가져온 후, Python에서 Condition 필터링 적용.

### ADR-003: Named Graph 분리 전략

- **결정**: 4개 Named Graph (tbox, profiles, references, cases)로 분리한다.
- **근거**: 케이스 누적(100만+)이 정적 지식 질의에 영향을 주지 않도록 물리적 분리 필요 (PERF-203). Named Graph별 독립 백업/롤백 지원 (NFR-203).
- **운영 규칙**: 케이스 관련 SPARQL은 반드시 `GRAPH <.../cases>` 블록 + case_id 필터 사용.

### ADR-004: SafetyGate와 Scoring의 우선순위

- **결정**: SafetyGate 라우팅이 Scoring 결과보다 항상 우선한다 (OR-105).
- **근거**: SafetyGate는 FN 최소화를 목적으로 설계된 안전망. 레드플래그 "Yes" 응답은 임상적으로 즉시 조치가 필요한 신호이므로, 점수 기반 랭킹보다 우선 적용해야 한다.
- **구현**: `final_triage_level = max(safety_gate.routing, scoring.top1_triage)`. SafetyGate 트리거 질환을 Top-k 최상위에 강제 배치.

### ADR-005: SHACL을 적재 게이트로 사용

- **결정**: OWL 제약 대신 SHACL Shapes를 적재 시 검증 게이트로 사용한다 (FR-008).
- **근거**: OWL 제약은 open-world assumption으로 인해 "데이터 누락"을 위반으로 탐지하지 못한다. SHACL은 closed-world validation을 지원하므로 "hasReference 없는 EvidenceItem"을 명확히 거부할 수 있다.
- **구현**: `pyshacl.validate()` 호출 → `conforms=False`이면 HTTP 422 반환.

### ADR-006: 프론트엔드 그래프 라이브러리 선택

- **결정**: Cytoscape.js를 KG 시각화 라이브러리로 사용한다.
- **근거**: (1) 대규모 그래프 렌더링 성능 우수 (수천 노드), (2) 다양한 레이아웃 알고리즘 내장 (force-directed, hierarchical, concentric), (3) 이벤트 핸들링/스타일링 API 풍부, (4) React 래퍼 존재. D3는 자유도가 높으나 그래프 전용이 아니고 구현 비용이 큼. Sigma.js는 대규모에 유리하나 레이아웃 옵션이 제한적.

---

## 10. Adaptive Questioning 설계

본 섹션은 `REQUIREMENTS_ADAPTIVE_QUESTIONING.md`의 FR-AQ-001~018, AC-AQ-001~014를 현재 아키텍처에 반영한 설계안이다.

### 10.1 통합 아키텍처

기존 파이프라인(Extractor → SafetyGate → Ranker) 위에 `AdaptiveQuestioner`를 오케스트레이션 레이어로 추가한다.

```
/api/v1/triage/start
    │
    ├─ Extractor (초기 Observation)
    ├─ SafetyGate (응급 분기 선확인)
    ├─ Ranker (초기 score, top-k)
    ├─ EvidenceModeClassifier
    │    ├─ convergent_evidence (증세가 top1으로 수렴)
    │    └─ divergent_evidence (증세가 top1/top2로 분기)
    ├─ LowInfoDetector
    │    ├─ low_info_mode = (추출 증세 수 < LOW_INFO_THRESHOLD)
    │    └─ low_info이면 progressive refinement 질문체인 활성화
    ├─ SingleSymptomGuard
    │    ├─ single_symptom_mode = (초기 추출 증세 수 == 1)
    │    └─ 최소 후속질문 수(MIN_SINGLE_SYMPTOM_Q) 전 조기종료 금지
    └─ AdaptiveQuestioner.start()
         ├─ HypothesisManager (top1 가설 지정)
         ├─ QuestionSelector
         │    ├─ top1_nonoverlap_support
         │    └─ pairwise_nonoverlap_disambiguation
         └─ SessionStore (session 생성 + snapshot 저장)

/api/v1/triage/answer
    │
    ├─ SessionStore.load(session_id)
    ├─ AnswerApplier (yes/no/unknown → Observation 업데이트)
    ├─ Ranker (재계산)
    ├─ EvidenceModeClassifier (라운드별 재판정)
    ├─ HypothesisManager (가설 유지/전환 판단)
    ├─ QuestionSelector (다음 질문 선택)
    └─ SessionStore.append(round snapshot, hypothesis_change)
```

### 10.2 핵심 컴포넌트 설계

#### 10.2.1 AdaptiveQuestioner

- 역할:
  - 세션 시작/진행 제어
  - 증거 모드(`convergent_evidence | divergent_evidence`) 판정
  - 저정보 입력 탐지(`low_info_mode`) 및 단계적 세분화 질문 보장
  - 단독 입력 보호(`single_symptom_mode`) 및 최소 후속질문 강제
  - 질문 전략(`top1_nonoverlap_support`, `pairwise_nonoverlap_disambiguation`) 선택
  - 중단 조건 판단(FR-AQ-006)

#### 10.2.2 HypothesisManager

- 입력: 최신 랭킹 분포(`top1`, `top2`, `top3`), 최근 답변 결과
- 출력: `hypothesis_disease`, `hypothesis_changed`
- 전환 규칙(FR-AQ-013):
  - `top1_nonoverlap_support` 질문의 `no`가 누적되고 `top1_prob` 하락 시 전환 후보 평가
  - `top2/top3` 중 예상 정보 이득이 큰 질환을 새 가설로 선택
  - 전환 로그 저장: `from`, `to`, `reason`, `step`

#### 10.2.3 QuestionSelector

- 후보군:
  - `top1`의 미확인 고가중치 증세(EvidenceItem 기반)
  - `top1` vs `top2/top3` 감별 증세
  - SafetyGate 미질문 항목
- 분기 규칙(FR-AQ-014):
  - `convergent_evidence`:
    - `top1`의 고가중치 미확인 증세 중 기존 입력/기질문과 비중복 항목 우선
  - `divergent_evidence`:
    - `top1` vs `top2` 질환쌍의 비중복 감별 증세 우선
- 질환쌍 감별 규칙(FR-AQ-015):
  - `|w(A,f)-w(B,f)| >= TAU_DIFF`를 만족하는 finding 우선
  - 동일 질환쌍에서 `unknown`이 연속되면 다음 라운드에서 다른 증상 축으로 전환
- 저정보 입력 세분화(FR-AQ-016):
  - 입력 증세 축과 같은 하위 감별 축의 질문 후보에 가중치를 부여해 우선 선택
  - 예: `눈부심` 입력 시 `halo`/`blur` 관련 질문 우선
- 선택 스코어:
  - `score = w_ig*InfoGain + w_urgency*UrgencyBias + w_disamb*GapGain - w_repeat*AskedPenalty`
- 우선순위:
  - 응급 분기 가능 질문 > `top1_nonoverlap_support` > `pairwise_nonoverlap_disambiguation`
- 로그 메타데이터:
  - `evidence_mode`, `selection_reason`, `target_disease_pair?`

### 10.3 확률 모델 설계

현재 Ranker의 정수 점수를 확률로 변환해 질문 전략에 사용한다.

```python
def to_probability(scores: dict[str, float], tau: float = 1.0) -> dict[str, float]:
    # softmax(score/tau), epsilon floor 적용
    exp = {d: math.exp(s / tau) for d, s in scores.items()}
    z = sum(exp.values()) or 1.0
    return {d: v / z for d, v in exp.items()}
```

- `top1_prob`, `top2_prob`, `gap = top1_prob - top2_prob` 계산
- 중단/전환 임계값은 환경변수로 관리:
  - `AQ_P_STOP` (default 0.75)
  - `AQ_DELTA_STOP` (default 0.20)
  - `AQ_MAX_Q` (default 7)
  - `AQ_SWITCH_NO_COUNT` (default 2)
  - `AQ_TAU_DIFF` (default 1.0, 비중복 감별 finding 최소 차이)
  - `AQ_LOW_INFO_THRESHOLD` (default 2, 저정보 입력 임계 증세 수)
  - `AQ_MIN_REFINEMENT_Q` (default 2, 저정보 입력 시 최소 세분화 질문 수)
  - `AQ_MIN_SINGLE_SYMPTOM_Q` (default 2, 단독 증세 입력 시 최소 후속질문 수)

### 10.4 데이터 모델 설계

세션 데이터는 `graph/cases` 내에 저장(Phase 1), 트래픽 증가 시 `graph/sessions`로 분리(Phase 2)한다.

#### 10.4.1 엔티티

- `:TriageSession`
  - `:sessionId`, `:createdAt`, `:status`
  - `:hasRoundSnapshot*`, `:hasAQAnswer*`, `:currentHypothesis`
  - `:lowInfoMode`, `:preferredAxes`
- `:AQQuestion`
  - `:qId`, `:questionText`, `:strategy`, `:targetDisease`
  - `:evidenceMode`, `:selectionReason`, `:targetDiseasePair`
- `:AQAnswer`
  - `:answersQuestion`, `:answerValue(yes/no/unknown)`, `:answeredAt`
- `:AQRoundSnapshot`
  - `:roundNo`, `:top1Prob`, `:top2Prob`, `:rankingJson`
- `:HypothesisChange`
  - `:fromDisease`, `:toDisease`, `:reason`, `:atRound`

#### 10.4.2 저장 규칙

- 질문/답변/스냅샷은 append-only
- 최종 결정은 `session.status = finalized`
- "새 입력 시작" 시 새 `session_id` 발급 (기존 세션 보존)

### 10.5 API 설계 반영

#### POST `/api/v1/triage/start`

- Request:
  - `text | observations`
- Response:
  - `session_id`
  - `initial_ranking`
  - `hypothesis_disease`
  - `evidence_mode`
  - `next_question`

#### POST `/api/v1/triage/answer`

- Request:
  - `session_id`, `q_id`, `answer(yes|no|unknown)`
- Response:
  - `updated_ranking`
  - `hypothesis_disease`
  - `hypothesis_changed`
  - `evidence_mode`
  - `selection_reason`
  - `target_disease_pair?`
  - `next_question | null`
  - `stop_reason`

#### GET `/api/v1/triage/session/{id}`

- Response:
  - 질문/답변 이력
  - 라운드별 확률 변화
  - 가설 전환 이력
  - `evidence_mode`, `selection_reason`, `target_disease_pair` 로그

#### POST `/api/v1/triage/finalize`

- Response:
  - 최종 트리아지
  - 질환별 근거 + 문헌 링크
  - 확률 상승 기여 질문 요약

### 10.6 UI 설계 반영

- `TriageInput`에 `AdaptiveQuestionCard` 컴포넌트 추가:
  - 질문 텍스트, 전략 라벨, 답변 버튼(예/아니오/모름)
  - 질문 선택 근거 라벨(`evidence_mode`, `selection_reason`)
- `ProbabilityPanel`:
  - top-k 확률 막대 + 라운드별 변화
- `HypothesisBadge`:
  - 현재 가설 질환 + 전환 여부 표시
- `SessionTracePanel`:
  - 질문/답변 로그, 전환 로그 표시
  - 질환쌍 감별 메타(`target_disease_pair`) 표시
- 기존 정책 유지:
  - 메뉴 이동 시 세션 유지
  - `새 입력 시작` 클릭 시에만 초기화

### 10.7 중단/안전 규칙

- 중단 조건(FR-AQ-006):
  - `top1_prob >= P_STOP`
  - `top1_prob - top2_prob >= DELTA_STOP`
  - `asked_count >= MAX_Q`
  - SafetyGate `ER_NOW`
- 저정보/단독 입력 예외(FR-AQ-016/017/018):
  - `low_info_mode=true`인 세션은 `asked_count < AQ_MIN_REFINEMENT_Q` 구간에서 confidence/gap 조기종료를 유예
  - `single_symptom_mode=true`인 세션은 `asked_count < AQ_MIN_SINGLE_SYMPTOM_Q` 구간에서 confidence/gap 조기종료를 유예
  - 일반 후보가 비어도 `single_symptom_refinement` fallback 질문을 생성해 `next_question` 반환을 우선 시도
  - `stop_reason`이 없으면 `next_question`을 반드시 반환
- 안전 우선:
  - SafetyGate red-flag `yes` 시 즉시 `ER_NOW` 라우팅
  - Adaptive 질문은 중단하고 결과 확정

### 10.8 테스트 설계

- 단위 테스트:
  - `HypothesisManager` 전환 규칙
  - `QuestionSelector` 수렴/분기 분기 규칙, 우선순위/중복 방지
  - `TAU_DIFF` 임계값 및 `unknown` 연속 시 증상 축 전환
  - 저정보 입력에서 최소 세분화 질문 수 보장(`AQ_MIN_REFINEMENT_Q`)
  - 단독 증세 입력에서 최소 후속질문 수 보장(`AQ_MIN_SINGLE_SYMPTOM_Q`)
  - 확률 계산(softmax, 임계값 판정)
  - 증세/질병 한영 입력 리졸버(URI/한글/영문) 검증
- 통합 테스트:
  - `start → answer* → finalize` 세션 플로우
  - `top1_nonoverlap_support no` 누적 시 `top2/top3` 전환 검증
  - 초기 2증세 수렴 케이스에서 `top1_nonoverlap_support` 질문 제시
  - 초기 2증세 분기 케이스에서 `pairwise_nonoverlap_disambiguation` 질문 제시
  - 단일 입력(예: `눈부심`)에서 `halo`/`blur` 등 하위 감별 축 질문이 연속 제시되는지 검증
  - 단독 입력에서 `confidence_reached`/`gap_reached` 조기종료가 `AQ_MIN_SINGLE_SYMPTOM_Q` 이전에는 발생하지 않는지 검증
  - 응답/세션 로그에 `evidence_mode`, `selection_reason`, `target_disease_pair` 기록 검증
  - SafetyGate 우선권 검증
  - `/api/v1/graph/trace/symptom-disease`의 `graph.nodes/edges` 동시 반환 검증
  - `/api/v1/graph/mapping/coverage` 교차 정합성 리포트 검증
- 회귀 테스트:
  - 기존 `/api/v1/triage` 단일 호출 경로와 호환성 유지

### 10.9 구현 단계 반영

Phase 6를 추가한다.

- [6-1] `adaptive_questioner.py` (HypothesisManager, QuestionSelector, EvidenceModeClassifier)
- [6-2] AQ 세션 모델 + 저장 계층(SessionStore)
- [6-3] `/triage/start`, `/triage/answer`, `/triage/session`, `/triage/finalize`
- [6-4] Web 질문 카드 + 확률 패널 + 전환 로그 UI
- [6-5] AQ 전용 테스트 세트 및 기준치 검증(AC-AQ-001~014)

---

> **문서 끝** — 본 설계 문서는 REQUIREMENTS.md v1.4와 REQUIREMENTS_ADAPTIVE_QUESTIONING.md(Draft v0.5)의 요구사항을 구현 가능한 수준으로 구체화하였다. 구현 진행에 따라 지속적으로 업데이트한다.
