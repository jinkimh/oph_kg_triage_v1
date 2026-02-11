
> **사용 방법(로컬 실행 전제)**
>
> * `ontology.ttl` → Protégé에서 열어 TBox 검증
> * `profiles.ttl`/`cases.ttl` → Fuseki dataset에 업로드
> * `queries.sparql` → Fuseki Query 탭에서 실행
> * `*.shacl` → 적재 파이프라인에서 `pyshacl`로 검증(또는 SHACL 지원 트리플스토어 사용)

---

````md
# 안과 트리아지 온톨로지 기반 지식 그래프 시스템 — 요구사항 개정본 + RDF/OWL 스켈레톤 패키지
- 문서 버전: v1.3 (개정 제안)
- 작성일: 2026-02-10
- 기반: v1.2 요구사항 명세서
- 목적: (1) v1.2 비평점 보완 반영, (2) RDF/OWL + SPARQL + SHACL로 즉시 구현 가능한 스켈레톤 제시

---

## 0. 개정 요약(핵심 보완점)
본 v1.3 개정은 v1.2의 목표(설명 가능한 트리아지 + 지식 자산화)를 유지하되, RDF/OWL 실장 시 발생 가능한 불일치/모호성을 제거하고 **결정론·근거추적·대용량 운영**을 보장하도록 다음을 보완한다.

### 0.1 보완점 A — 부정/결측/불확실성(3값 논리) 고정
- 기존: Observation.present = boolean
- 개정: Observation.status = { `present`, `absent`, `unknown` } 3값을 **필수**로 채택  
  - (근거) required_absent(FR-202)는 “absent가 명시된 경우만 가점”이므로 unknown과 absent 구분이 필수
- 영향 요구사항:
  - IR-003(negation), FR-202(required_absent), PERF-304(부정 정확도)

> **추가 요구사항**:  
> - **FR-109 (NEW, P0)** Observation은 status(3값)를 반드시 기록해야 하며, unknown이 기본값이다.  
> - **FR-110 (NEW, P0)** required_absent는 Observation.status=absent일 때만 적용한다(unknown이면 미적용).

### 0.2 보완점 B — “점수 계산/라우팅”은 OWL Reasoner가 아니라 규칙/쿼리 레이어로 명시
- OWL DL Reasoner는 계층 추론/일관성 검증에 사용하고,
- 점수 합산/override/라우팅은 SPARQL 집계 + 애플리케이션(또는 룰 엔진)에서 결정론적으로 수행한다.
- 영향 요구사항:
  - FR-201~209, FR-307, FR-601~606, NFR-501

> **명문화**:
> - **IMPL-003 보완**: Reasoner는 계층추론/일관성 용도. 점수/라우팅은 SPARQL/앱 로직으로 구현한다.

### 0.3 보완점 C — per-EvidenceItem Reference 강제는 SHACL로 “적재 거부” 구현
- NFR-505(P0): EvidenceItem/SafetyGateQuestion은 reference가 없으면 **적재 거부**
- OWL 제약만으로 운영 레벨 “적재 거부”를 안정적으로 구현하기 어렵기 때문에,
  - SHACL Shapes를 공식 검증 게이트로 채택한다.
- 영향 요구사항:
  - NFR-505, FR-504, FR-507, IMPL-106/114/116

> **추가 요구사항**:
> - **FR-008 (NEW, P0)** 모든 정적 지식 적재(Profiles/Questions)는 SHACL 검증을 통과해야 한다.

### 0.4 보완점 D — Override/Routing 규칙은 KG에 “데이터로 저장” + 앱이 적용
- FR-204(override) 및 FR-307(SafetyGate 우선)은 KG에 Rule 인스턴스로 저장하고,
- 적용 순서/우선순위는 앱에서 결정론적으로 수행한다.
- 영향 요구사항:
  - FR-204, OR-105, FR-307, NFR-501

> **추가 요구사항**:
> - **FR-210 (NEW, P0)** OverrideRule, RoutingRule를 온톨로지 엔티티로 정의하고, 앱은 rulePriority에 따라 순서대로 적용한다.

### 0.5 보완점 E — 대용량 케이스 운영은 Named Graph 분리 + 질의 범위 제한을 “필수 운영 규칙”으로 명시
- PERF-202(100만 케이스) 요구를 달성하려면 정적지식/케이스 그래프 분리가 필수
- 영향 요구사항:
  - NFR-203, PERF-203

> **추가 요구사항**:
> - **NFR-205 (NEW, P0)** 정적 지식 그래프와 케이스 그래프는 Named Graph로 분리해야 하며, 케이스 관련 SPARQL은 반드시 case_id로 범위를 제한한다.

---

## 1. 개정 요구사항(요약 형태)
> v1.2 전체를 재인쇄하지 않고, 변경/추가된 항목만 명시한다.

### 1.1 추가 기능 요구사항
- FR-008 (NEW, P0) SHACL 검증 게이트: Profiles/Questions 적재 시 SHACL 통과 필수 (적재 실패=오류)
- FR-109 (NEW, P0) Observation.status 3값 의무화(present/absent/unknown)
- FR-110 (NEW, P0) required_absent는 absent일 때만 적용, unknown이면 미적용
- FR-210 (NEW, P0) OverrideRule/RoutingRule 엔티티 정의 + rulePriority 적용 순서 결정론화
- NFR-205 (NEW, P0) Named Graph 분리 + 케이스 질의 범위 제한 규칙(필수)

---

## 2. RDF/OWL 패키지 파일 구성(권장)
- `ontology.ttl` : TBox 스켈레톤 (클래스/관계/속성/기본 제약)
- `profiles.ttl` : 정적 지식(ABox) 예시(질환/프로파일/근거항목/참조문헌 연결)
- `queries.sparql` : FR-601/602/606 포함 핵심 질의 템플릿
- `evidenceitem_min_reference.shacl` : NFR-505/FR-504 검증 Shapes
- (옵션) `safetyquestion_min_reference.shacl` : SafetyGateQuestion에도 동일 규칙 적용

---

# PART A) ontology.ttl (TBox) — 스켈레톤 제안
> 주석에 요구사항 ID를 달아 매핑한다.

```ttl
@prefix : <http://example.org/oph#> .
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix prov: <http://www.w3.org/ns/prov#> .

#################################################################
# Ontology header
#################################################################
:OphTriageOntology a owl:Ontology ;
  rdfs:label "Ophthalmic Triage Ontology (v1.3 skeleton)"@en ;
  rdfs:comment "TBox skeleton aligned to requirements v1.3."@en .

#################################################################
# Core Classes (FR-001)
#################################################################
:Disease             a owl:Class .   # FR-001
:Finding             a owl:Class .   # FR-001
:RiskFactor          a owl:Class .   # FR-001
:RedFlag             a owl:Class .   # FR-001
:SymptomCluster      a owl:Class .   # FR-001
:SafetyGateQuestion  a owl:Class .   # FR-001
:TemporalPattern     a owl:Class .   # FR-001
:Laterality          a owl:Class .   # FR-001
:ScoringProfile      a owl:Class .   # FR-001
:EvidenceItem        a owl:Class .   # FR-001
:Reference           a owl:Class .   # FR-001
:PatientCase         a owl:Class .   # FR-001
:Observation         a owl:Class .   # FR-001
:SafetyGateResponse  a owl:Class .   # FR-001

# Rule layer (FR-210 NEW)
:Rule                a owl:Class .   # FR-210
:OverrideRule        a owl:Class ; rdfs:subClassOf :Rule .  # FR-210
:RoutingRule         a owl:Class ; rdfs:subClassOf :Rule .  # FR-210
:Condition           a owl:Class .   # FR-203, FR-210 (조건 표현을 데이터로 저장)

#################################################################
# Enumerations / Controlled Vocabularies
#################################################################

# TemporalPattern instances (FR-001, IR-003)
:Acute    a owl:NamedIndividual, :TemporalPattern .
:Subacute a owl:NamedIndividual, :TemporalPattern .
:Chronic  a owl:NamedIndividual, :TemporalPattern .
:Gradual  a owl:NamedIndividual, :TemporalPattern .
:UnknownTemporal a owl:NamedIndividual, :TemporalPattern .  # FR-109/IR-003

# Laterality instances (FR-001, IR-003)
:Unilateral a owl:NamedIndividual, :Laterality .
:Bilateral  a owl:NamedIndividual, :Laterality .
:UnknownLaterality a owl:NamedIndividual, :Laterality .     # FR-109/IR-003

# ObservationStatus (FR-109 NEW) — 3-valued
:ObservationStatus a owl:Class .
:present a owl:NamedIndividual, :ObservationStatus .
:absent  a owl:NamedIndividual, :ObservationStatus .
:unknown a owl:NamedIndividual, :ObservationStatus .

# Polarity (FR-003, FR-202)
:Polarity a owl:Class .
:positive        a owl:NamedIndividual, :Polarity .
:negative        a owl:NamedIndividual, :Polarity .
:required_absent a owl:NamedIndividual, :Polarity .

# TriageLevel (OR-102, FR-207)
:TriageLevel a owl:Class .
:ER_NOW        a owl:NamedIndividual, :TriageLevel .
:SAME_DAY      a owl:NamedIndividual, :TriageLevel .
:URGENT        a owl:NamedIndividual, :TriageLevel .
:ROUTINE       a owl:NamedIndividual, :TriageLevel .
:SELF_CARE     a owl:NamedIndividual, :TriageLevel .

#################################################################
# Object Properties (FR-002)
#################################################################

:hasProfile a owl:ObjectProperty ;
  rdfs:domain :Disease ; rdfs:range :ScoringProfile .        # FR-002

:hasEvidence a owl:ObjectProperty ;
  rdfs:domain :ScoringProfile ; rdfs:range :EvidenceItem .   # FR-002

:evidenceOf a owl:ObjectProperty ;
  rdfs:domain :EvidenceItem ;
  rdfs:range  [ a owl:Class ; owl:unionOf ( :Finding :RiskFactor :RedFlag ) ] .  # FR-002

:hasReference a owl:ObjectProperty ;
  rdfs:domain [ a owl:Class ; owl:unionOf ( :Disease :EvidenceItem :SafetyGateQuestion :Rule ) ] ;
  rdfs:range :Reference .                                    # FR-002, FR-504

:belongsToCluster a owl:ObjectProperty ;
  rdfs:domain [ a owl:Class ; owl:unionOf ( :Finding :RiskFactor ) ] ;
  rdfs:range :SymptomCluster .                               # FR-002

:hasSubCluster a owl:ObjectProperty ;
  rdfs:domain :SymptomCluster ; rdfs:range :SymptomCluster . # FR-002

:hasQuestion a owl:ObjectProperty ;
  rdfs:domain :SymptomCluster ; rdfs:range :SafetyGateQuestion . # FR-002

:ifYesRiskDisease a owl:ObjectProperty ;
  rdfs:domain :SafetyGateQuestion ; rdfs:range :Disease .    # FR-002, OR-104

:hasObservation a owl:ObjectProperty ;
  rdfs:domain :PatientCase ; rdfs:range :Observation .       # FR-002, FR-401

:observedEntity a owl:ObjectProperty ;
  rdfs:domain :Observation ;
  rdfs:range  [ a owl:Class ; owl:unionOf ( :Finding :RiskFactor :RedFlag ) ] . # FR-002

:hasSafetyGateResponse a owl:ObjectProperty ;
  rdfs:domain :PatientCase ; rdfs:range :SafetyGateResponse . # FR-002, FR-405

:answeredQuestion a owl:ObjectProperty ;
  rdfs:domain :SafetyGateResponse ; rdfs:range :SafetyGateQuestion . # FR-002

# Condition association (FR-203)
:hasCondition a owl:ObjectProperty ;
  rdfs:domain :EvidenceItem ; rdfs:range :Condition .        # FR-203

# Rules linkage (FR-210 NEW)
:appliesToDisease a owl:ObjectProperty ;
  rdfs:domain :Rule ; rdfs:range :Disease .                  # FR-210

:appliesWhen a owl:ObjectProperty ;
  rdfs:domain :Rule ; rdfs:range :Condition .                # FR-210

#################################################################
# Data Properties (FR-003)
#################################################################

# EvidenceItem numeric weight (-5..+5) (FR-003)
:weight a owl:DatatypeProperty ;
  rdfs:domain :EvidenceItem ; rdfs:range xsd:integer .        # FR-003

:polarity a owl:ObjectProperty ;
  rdfs:domain :EvidenceItem ; rdfs:range :Polarity .          # FR-003, FR-202

# Observation slots (IR-003, FR-105/106/104, FR-109 NEW)
:status a owl:ObjectProperty ;
  rdfs:domain :Observation ; rdfs:range :ObservationStatus .  # FR-109 (NEW)

:onset a owl:ObjectProperty ;
  rdfs:domain :Observation ; rdfs:range :TemporalPattern .    # IR-003, FR-105

:laterality a owl:ObjectProperty ;
  rdfs:domain :Observation ; rdfs:range :Laterality .         # IR-003, FR-106

:severity a owl:DatatypeProperty ;
  rdfs:domain :Observation ; rdfs:range xsd:string .          # IR-003 (mild/moderate/severe/unknown)

:confidence a owl:DatatypeProperty ;
  rdfs:domain :Observation ; rdfs:range xsd:float .           # IR-008

:sourceText a owl:DatatypeProperty ;
  rdfs:domain :Observation ; rdfs:range xsd:string .          # FR-403

# SafetyGateQuestion text and response (FR-003)
:questionText a owl:DatatypeProperty ;
  rdfs:domain :SafetyGateQuestion ; rdfs:range xsd:string .   # FR-003

:answer a owl:DatatypeProperty ;
  rdfs:domain :SafetyGateResponse ; rdfs:range xsd:boolean .  # FR-003

# Cluster routing default (OR-104 routing_if_any_yes, FR-307)
:routingLevel a owl:ObjectProperty ;
  rdfs:domain :SymptomCluster ; rdfs:range :TriageLevel .      # FR-003

# Disease labels (FR-007)
:labelKo a owl:DatatypeProperty ;
  rdfs:domain [ a owl:Class ; owl:unionOf ( :Disease :Finding :RiskFactor :RedFlag :SymptomCluster ) ] ;
  rdfs:range xsd:string .                                     # FR-007

:labelEn a owl:DatatypeProperty ;
  rdfs:domain [ a owl:Class ; owl:unionOf ( :Disease :Finding :RiskFactor :RedFlag :SymptomCluster ) ] ;
  rdfs:range xsd:string .                                     # FR-007

# Reference fields (FR-003)
:refNumber a owl:DatatypeProperty ;
  rdfs:domain :Reference ; rdfs:range xsd:integer .           # FR-003

:refSource a owl:DatatypeProperty ;
  rdfs:domain :Reference ; rdfs:range xsd:string .            # FR-003

:refTitle a owl:DatatypeProperty ;
  rdfs:domain :Reference ; rdfs:range xsd:string .            # FR-602 needs it

:refURL a owl:DatatypeProperty ;
  rdfs:domain :Reference ; rdfs:range xsd:anyURI .            # FR-003

# Profile metadata (NFR-201, IMPL-105/106)
:version a owl:DatatypeProperty ;
  rdfs:domain :ScoringProfile ; rdfs:range xsd:string .       # IR-105, NFR-201

:lastModified a owl:DatatypeProperty ;
  rdfs:domain :ScoringProfile ; rdfs:range xsd:dateTime .     # NFR-201

:modifiedBy a owl:DatatypeProperty ;
  rdfs:domain :ScoringProfile ; rdfs:range xsd:string .       # NFR-202

# Disease triage level (OR-102)
:triageLevel a owl:ObjectProperty ;
  rdfs:domain :Disease ; rdfs:range :TriageLevel .            # OR-102

# Rule priority (FR-210 NEW)
:rulePriority a owl:DatatypeProperty ;
  rdfs:domain :Rule ; rdfs:range xsd:integer .                # FR-210

#################################################################
# Finding hierarchy (FR-004)
#################################################################
:Pain a owl:Class ; rdfs:subClassOf :Finding .                # FR-004
:PainSevere a owl:Class ; rdfs:subClassOf :Pain .             # FR-004
:PainMild a owl:Class ; rdfs:subClassOf :Pain .               # FR-004
:PainOnEyeMovement a owl:Class ; rdfs:subClassOf :Pain .      # FR-004

:VisualSymptom a owl:Class ; rdfs:subClassOf :Finding .       # FR-004
:Blur a owl:Class ; rdfs:subClassOf :VisualSymptom .          # FR-004
:CentralScotoma a owl:Class ; rdfs:subClassOf :VisualSymptom .
:PeripheralLoss a owl:Class ; rdfs:subClassOf :VisualSymptom .
:Distortion a owl:Class ; rdfs:subClassOf :VisualSymptom .
:ColorDesaturation a owl:Class ; rdfs:subClassOf :VisualSymptom .
:SuddenVisionLoss a owl:Class ; rdfs:subClassOf :VisualSymptom .

:RetinalSymptom a owl:Class ; rdfs:subClassOf :Finding .      # FR-004
:Floaters a owl:Class ; rdfs:subClassOf :RetinalSymptom .
:Flashes a owl:Class ; rdfs:subClassOf :RetinalSymptom .
:Curtain a owl:Class ; rdfs:subClassOf :RetinalSymptom .

:OcularSurfaceSymptom a owl:Class ; rdfs:subClassOf :Finding . # FR-004
:ForeignBodySensation a owl:Class ; rdfs:subClassOf :OcularSurfaceSymptom .
:Tearing a owl:Class ; rdfs:subClassOf :OcularSurfaceSymptom .
:Discharge a owl:Class ; rdfs:subClassOf :OcularSurfaceSymptom .
:Itch a owl:Class ; rdfs:subClassOf :OcularSurfaceSymptom .
:DryBurn a owl:Class ; rdfs:subClassOf :OcularSurfaceSymptom .

:OpticalSymptom a owl:Class ; rdfs:subClassOf :Finding .      # FR-004
:Halo a owl:Class ; rdfs:subClassOf :OpticalSymptom .
:Glare a owl:Class ; rdfs:subClassOf :OpticalSymptom .
:Ghosting a owl:Class ; rdfs:subClassOf :OpticalSymptom .
:NightWorse a owl:Class ; rdfs:subClassOf :OpticalSymptom .

#################################################################
# Minimal OWL constraints (FR-005/006)
#################################################################

# Example: ScoringProfile hasEvidence only EvidenceItem (FR-005)
:ScoringProfile rdfs:subClassOf [
  a owl:Restriction ;
  owl:onProperty :hasEvidence ;
  owl:allValuesFrom :EvidenceItem
] .

# NOTE: "EvidenceItem must have at least 1 Reference" is enforced via SHACL (NFR-505),
# not solely OWL, to guarantee ingestion-time rejection. (FR-008 NEW, NFR-505)

#################################################################
# PROV-O hooks (FR-507)
#################################################################
# Use prov:wasDerivedFrom between EvidenceItem/Question and Reference,
# and prov:wasGeneratedBy for extraction processes (optional).
````

---

# PART B) profiles.ttl (ABox) — EvidenceItem 모델(Reference 강제 포함)

> 아래는 “형태(모델)” 예시입니다. v1의 30개 질환 전체는 동일 패턴으로 확장합니다.
> **중요**: NFR-505(P0) 때문에 EvidenceItem/SafetyGateQuestion은 `:hasReference`가 최소 1개 있어야 하며, SHACL에서 이를 강제합니다.

```ttl
@prefix : <http://example.org/oph#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .

#################################################################
# Example References (FR-504, IR-106)
#################################################################
:Ref_4 a :Reference ;
  :refNumber 4 ;
  :refSource "AAO" ;
  :refTitle "Detached Retina" ;
  :refURL <https://example.org/ref/4> .  # FR-504/602

:Ref_5 a :Reference ;
  :refNumber 5 ;
  :refSource "AAO" ;
  :refTitle "Floaters and Flashes" ;
  :refURL <https://example.org/ref/5> .

#################################################################
# Disease instance (IR-101, IMPL-101)
#################################################################
:Disease_RD a :Disease ;
  :labelKo "망막박리" ;
  :labelEn "Retinal detachment" ;
  :triageLevel :ER_NOW ;                  # OR-102
  :hasReference :Ref_4, :Ref_5 ;          # FR-504: disease-level refs
  :hasProfile :Profile_RD_v1 .            # FR-002

#################################################################
# ScoringProfile (FR-001, FR-002, NFR-201)
#################################################################
:Profile_RD_v1 a :ScoringProfile ;
  :version "v1.0" ;                        # IR-105, NFR-201
  :lastModified "2026-02-10T00:00:00Z"^^xsd:dateTime ;
  :modifiedBy "expert_01" ;
  :hasEvidence :EI_RD_Curtain,
              :EI_RD_Flashes,
              :EI_RD_Floaters,
              :EI_RD_Blur .

#################################################################
# EvidenceItem (FR-003, FR-202, FR-504, NFR-505)
#################################################################

# Curtain +3
:EI_RD_Curtain a :EvidenceItem ;
  :evidenceOf :Curtain ;                   # FR-002
  :weight 3 ;                              # FR-003
  :polarity :positive ;                    # FR-202
  :hasReference :Ref_4 ;                   # NFR-505 (필수), FR-504 (per-item)
  prov:wasDerivedFrom :Ref_4 .             # FR-507

# Flashes +2
:EI_RD_Flashes a :EvidenceItem ;
  :evidenceOf :Flashes ;
  :weight 2 ;
  :polarity :positive ;
  :hasReference :Ref_5 ;                   # NFR-505
  prov:wasDerivedFrom :Ref_5 .

# Floaters +2
:EI_RD_Floaters a :EvidenceItem ;
  :evidenceOf :Floaters ;
  :weight 2 ;
  :polarity :positive ;
  :hasReference :Ref_5 ;                   # NFR-505
  prov:wasDerivedFrom :Ref_5 .

# Blur +2 (no condition example here)
:EI_RD_Blur a :EvidenceItem ;
  :evidenceOf :Blur ;
  :weight 2 ;
  :polarity :positive ;
  :hasReference :Ref_4 ;                   # NFR-505
  prov:wasDerivedFrom :Ref_4 .

#################################################################
# OPTIONAL: Conditioned EvidenceItem pattern (FR-203)
#################################################################
:Cond_BlurAcute a :Condition ;
  :labelEn "onset=acute" .                  # Condition 표현은 확장 가능

:EI_CRAO_BlurAcute a :EvidenceItem ;
  :evidenceOf :Blur ;
  :weight 3 ;
  :polarity :positive ;
  :hasCondition :Cond_BlurAcute ;           # FR-203
  :hasReference :Ref_6 ;                    # NFR-505
  prov:wasDerivedFrom :Ref_6 .
```

---

# PART C) queries.sparql — FR-601/602/606 포함

> 아래 질의들은 **Named Graph 분리(NFR-203, NFR-205 NEW)** 를 전제로 `FROM NAMED` / `GRAPH` 사용 형태로 작성했습니다.
> 환경에 맞춰 graph IRI는 조정하세요.

## 공통 전제(권장 Named Graph)

* [http://example.org/graph/tbox](http://example.org/graph/tbox)
* [http://example.org/graph/profiles](http://example.org/graph/profiles)
* [http://example.org/graph/references](http://example.org/graph/references)
* [http://example.org/graph/cases](http://example.org/graph/cases)

---

## Q1) FR-601 — 점수 합산 질의 (Case → Disease score)

* 목적: 환자 케이스의 Observation과 각 질환의 EvidenceItem을 조인하여 score 합산
* 핵심: Observation.status=present/absent/unknown 3값 처리 (FR-109/110 NEW, FR-202)

```sparql
PREFIX : <http://example.org/oph#>

# FR-601: score aggregation
# NFR-205 (NEW): case_id로 범위를 제한해야 함

SELECT ?disease ?diseaseKo ?diseaseEn ?triageLevel (SUM(?appliedW) AS ?score)
WHERE {
  # --- Case scope ---
  GRAPH <http://example.org/graph/cases> {
    VALUES ?case { :Case_20260210_0001 }  # FR-404 / NFR-205(NEW)
    ?case a :PatientCase ;
          :hasObservation ?obs .
    ?obs :observedEntity ?entity ;
         :status ?status .
    OPTIONAL { ?obs :onset ?onset . }
    OPTIONAL { ?obs :laterality ?lat . }
  }

  # --- Profiles/knowledge ---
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
    OPTIONAL { ?ei :hasCondition ?cond . }
  }

  # --- Apply polarity logic (FR-202, FR-110 NEW) ---
  # appliedW 정의:
  # positive: status=present -> +w
  # negative: status=present -> +w (w는 음수로 저장하거나, 별도 처리; 여기서는 w 자체에 음수 허용)
  # required_absent: status=absent -> +w, else 0  (FR-110 NEW)

  BIND(
    IF(?pol = :required_absent,
       IF(?status = :absent, ?w, 0),
       IF(?status = :present, ?w, 0)
    ) AS ?appliedW
  )

  # --- Condition check placeholder (FR-203) ---
  # 실제로는 ?cond를 onset/laterality/modifier에 맞춰 필터링해야 함.
  # MVP에서는 cond가 없거나, cond가 있을 경우 앱에서 전처리 후 GRAPH에 "conditionSatisfied true"로 적재하는 방식 권장.
}
GROUP BY ?disease ?diseaseKo ?diseaseEn ?triageLevel
HAVING (SUM(?appliedW) >= 0)  # FR-206
ORDER BY DESC(?score)
LIMIT 5  # FR-206 (Top-k)
```

> **조건부 가중치(FR-203)**는 순수 SPARQL로도 가능하지만(조건 표현을 RDF로 정교화 필요), MVP에서는
>
> * (권장) 앱에서 conditionSatisfied를 판정해 EvidenceItem 매칭 후보를 좁힌 뒤 질의하거나,
> * Condition을 “단순 키-값” 구조로 모델링하고 SPARQL 필터를 확장하는 방식을 권장합니다.

---

## Q2) FR-602 — 근거 추출 + 참조문헌 추적 질의 (Disease → EvidenceItem → Reference)

* 목적: 특정 질환에서 EvidenceItem과 각 EvidenceItem에 연결된 reference를 조인해 반환
* OR-003의 per-contribution references를 지원하는 핵심 질의

```sparql
PREFIX : <http://example.org/oph#>

# FR-602: evidence + per-item references
SELECT ?finding ?weight ?polarity ?refNum ?refSource ?refTitle ?refURL
WHERE {
  GRAPH <http://example.org/graph/profiles> {
    VALUES ?disease { :Disease_RD }             # 예시
    ?disease :hasProfile ?profile .
    ?profile :hasEvidence ?ei .
    ?ei :evidenceOf ?finding ;
        :weight ?weight ;
        :polarity ?polarity ;
        :hasReference ?ref .                    # NFR-505: 반드시 존재해야 함
  }
  GRAPH <http://example.org/graph/references> {
    ?ref :refNumber ?refNum ;
         :refSource ?refSource ;
         :refTitle ?refTitle ;
         :refURL ?refURL .
  }
}
ORDER BY DESC(?weight)
```

---

## Q3) FR-606 — 참조문헌별 역추적 (Reference → EvidenceItem/Question → Disease)

* 목적: 특정 Reference가 어떤 질환/근거항목/질문에 쓰였는지 역추적

```sparql
PREFIX : <http://example.org/oph#>

# FR-606: reverse trace from Reference
SELECT ?ref ?refNum ?disease ?diseaseKo ?ei ?finding ?q ?qText
WHERE {
  GRAPH <http://example.org/graph/references> {
    VALUES ?ref { :Ref_5 }                      # 예시
    ?ref :refNumber ?refNum .
  }

  # EvidenceItem-level linkage
  OPTIONAL {
    GRAPH <http://example.org/graph/profiles> {
      ?ei a :EvidenceItem ;
          :hasReference ?ref ;
          :evidenceOf ?finding .
      ?disease a :Disease ;
              :labelKo ?diseaseKo ;
              :hasProfile ?profile .
      ?profile :hasEvidence ?ei .
    }
  }

  # SafetyGateQuestion-level linkage
  OPTIONAL {
    GRAPH <http://example.org/graph/profiles> {
      ?q a :SafetyGateQuestion ;
         :hasReference ?ref ;
         :questionText ?qText .
      OPTIONAL { ?q :ifYesRiskDisease ?disease . }
    }
  }
}
```

---

# PART D) evidenceitem_min_reference.shacl — SHACL Shapes (NFR-505/FR-504/FR-008 NEW)

> 목적: EvidenceItem과 SafetyGateQuestion에 대해 **Reference 최소 1개**를 강제하고, 없으면 적재 거부.

## 1) EvidenceItem 최소 1개 reference 강제

```ttl
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix :  <http://example.org/oph#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

#################################################################
# SHACL: EvidenceItem must have at least 1 Reference
# - NFR-505 (P0): per-item reference is mandatory; reject ingestion if missing
# - FR-504 (P0): per-EvidenceItem linking
# - FR-008 (NEW, P0): SHACL gate required for ingestion
#################################################################

:EvidenceItemMinReferenceShape
  a sh:NodeShape ;
  sh:targetClass :EvidenceItem ;
  sh:property [
    sh:path :hasReference ;
    sh:minCount 1 ;
    sh:message "NFR-505: EvidenceItem must have at least one :hasReference. Ingestion must be rejected." ;
  ] ;
  sh:property [
    sh:path :evidenceOf ;
    sh:minCount 1 ;
    sh:message "FR-002: EvidenceItem must have :evidenceOf (Finding/RiskFactor/RedFlag)." ;
  ] ;
  sh:property [
    sh:path :weight ;
    sh:datatype xsd:integer ;
    sh:minInclusive -5 ;
    sh:maxInclusive 5 ;
    sh:minCount 1 ;
    sh:message "FR-003: EvidenceItem weight must be an integer in [-5, +5]." ;
  ] ;
  sh:property [
    sh:path :polarity ;
    sh:minCount 1 ;
    sh:message "FR-202: EvidenceItem must have polarity (positive/negative/required_absent)." ;
  ] .
```

## 2) (권장) SafetyGateQuestion 최소 1개 reference 강제

> v1.2 NFR-505는 SafetyGateQuestion에도 동일 기준 적용을 명시했습니다. 이를 Shapes로 강제합니다.

```ttl
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix :  <http://example.org/oph#> .

#################################################################
# SHACL: SafetyGateQuestion must have at least 1 Reference
# - NFR-505 (P0): apply same rule to SafetyGateQuestion
#################################################################

:SafetyGateQuestionMinReferenceShape
  a sh:NodeShape ;
  sh:targetClass :SafetyGateQuestion ;
  sh:property [
    sh:path :hasReference ;
    sh:minCount 1 ;
    sh:message "NFR-505: SafetyGateQuestion must have at least one :hasReference. Ingestion must be rejected." ;
  ] ;
  sh:property [
    sh:path :questionText ;
    sh:minCount 1 ;
    sh:message "FR-003: SafetyGateQuestion must have questionText." ;
  ] .
```

---

# 3) 운영 구현 메모(결정론/성능/품질 게이트)

* (NFR-501) 결정론 보장:

  * LLM은 후보 생성만, 최종 매핑은 Lexicon/규칙 기반으로 확정
* (NFR-205 NEW) 대용량 성능:

  * 케이스 그래프는 case_id로 scope 제한 후 조인
* (FR-203 조건부 가중치) MVP 구현 전략:

  * Option A(추천): 앱에서 conditionSatisfied를 계산 → 질의 범위를 줄임
  * Option B: Condition을 RDF로 정교화(SHACL/SPARQL 규칙 포함) 후 pure SPARQL 처리

---

# 4) 다음 단계(당장 채워야 할 것)

1. `Condition` 모델 구체화(온셋/측성/수식어를 RDF로 표현하는 최소 스키마)
2. `OverrideRule/RoutingRule` 인스턴스 정의(우선순위, 조건, 설명, 참조문헌)
3. `Case_YYYYMMDD_NNNN` 샘플 10개를 `sample_cases.ttl`로 작성(요구사항 IMPL-108)
4. Lexicon/정규식/동의어 자산(lexicon.yaml)와 extractor 구현(extractor.py)

---

(끝)

```

---

## 빠르게 체크할 포인트
- **NFR-505(P0)** “Reference 없는 EvidenceItem은 적재 거부”를 **SHACL로 공식화**했습니다.  
- **FR-109/110(NEW, P0)** 로 `present/absent/unknown` 3값 논리를 확정해서 `required_absent` 의미론을 안정화했습니다.  
- **FR-210(NEW, P0)** 로 override/routing을 “KG에 데이터로 저장 + 앱이 결정론 적용”으로 명확히 했습니다.  
- SPARQL은 **FR-601/602/606**를 요구사항에 맞게 포함했고, **Named Graph 운영 규칙(NFR-205 NEW)**을 반영했습니다.
