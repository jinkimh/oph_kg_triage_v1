# 추가 질문 기반 확률 고도화 요구사항 (Draft v0.5)

> 작성일: 2026-02-10  
> 대상 시스템: 안과 트리아지 KG (`/api/v1/triage`, SafetyGate, Web UI)

## 1) 목적
- 환자 자유 서술만으로 불확실한 경우, 시스템이 후속 질문을 동적으로 제시해 질환 후보 확률의 분리도를 높인다.
- 최종 출력은 "확정 진단"이 아니라 "트리아지 목적의 질환 가능성(확률) + 근거"로 제한한다.

## 2) 범위
- In scope:
  - 초기 텍스트 입력 후 추가 질문(Adaptive Questioning) 단계
  - 답변 반영 시 실시간 확률 재계산
  - 중단 조건(충분한 확신/질문 한도/응급 분기)
  - 근거 문헌 링크 포함 결과 표시
  - 증세/질병 한영 매핑 커버리지 점검 및 그래프 추적
- Out of scope:
  - 확정 진단 자동 결정
  - 처방/치료 직접 권고 자동화

## 3) 핵심 시나리오
1. 환자 증상 입력 → 초기 Top-k 및 초기 확률 산출
2. 시스템이 초기 증세 조합을 판정
   - 유형 A(수렴): 다수 증세가 동일 상위 질환(`top1`)을 지지
   - 유형 B(분기): 증세가 서로 다른 상위 질환(`top1/top2`)을 각각 지지
3. 첫 질문 이후 후속 질문을 유형별로 선택
   - 유형 A: `top1` 질환의 비중복 핵심 증세를 추가 확인(확증 강화)
   - 유형 B: `top1` vs `top2`의 교차하지 않는 감별 증세를 질문(가설 분리)
4. 환자 답변(예/아니오/모름) 입력
5. 확률 재계산 후, 필요 시 가설 전환 또는 추가 감별 질문 제시
6. 중단 조건 만족 시 최종 결과 고정 출력

### 3-1) 저정보 입력(단일 증세) 시나리오
1. 환자가 단일/저정보 증세(예: `눈부심이 있어요`)만 입력
2. 시스템은 즉시 종료하지 않고, 해당 증세의 하위 감별 축을 순차 질문해야 한다.
   - 예시 체인: `눈부심` → `빛 번짐(halo)` 여부 → `시야 흐림` 여부 → `두통/오심` 여부
3. 각 답변 후 확률을 재계산하고, 감별력이 충분해질 때까지 질문을 반복한다.
4. 충분한 확신/격차 또는 질문 한도 도달 시 종료한다.

## 4) 기능 요구사항

### FR-AQ-001 세션 기반 진행
- 질문-응답은 `triage_session_id` 단위로 관리해야 한다.
- 세션에는 초기 관찰값, 질문 이력, 답변 이력, 중간 랭킹 스냅샷이 저장되어야 한다.

### FR-AQ-002 질문 후보 생성
- 질문 후보는 아래 데이터에서 생성되어야 한다.
  - SafetyGate 질문
  - Disease별 고변별도 EvidenceItem 기반 질문 템플릿
  - 위험요인 질문(콘택트렌즈, 당뇨, 갑상선 등)

### FR-AQ-003 질문 선택 로직
- 각 단계에서 질문 1개를 선택한다.
- 기본 선택 규칙:
  - 정보 이득(엔트로피 감소 예상치) 최대
  - 동일 점수면 더 긴급 질환 분리에 유리한 질문 우선
  - 이미 물은 질문/충돌 질문은 제외

### FR-AQ-004 답변 타입
- 답변 타입은 `yes | no | unknown`을 지원해야 한다.
- `unknown`은 스코어 영향 최소화(중립)에 가깝게 처리해야 한다.

### FR-AQ-005 실시간 재계산
- 질문 답변마다 Top-k, 질환 확률, 최종 트리아지 레벨이 즉시 재계산되어야 한다.

### FR-AQ-006 중단 조건
- 아래 중 하나면 질문 단계를 종료해야 한다.
  - `top1_prob >= P_STOP` (기본 0.75)
  - `top1_prob - top2_prob >= DELTA_STOP` (기본 0.20)
  - 질문 횟수 `>= MAX_Q` (기본 7)
  - SafetyGate 응급 분기(ER_NOW)가 확정

### FR-AQ-007 SafetyGate 우선권
- 레드플래그 "Yes"가 나오면 확률 계산과 무관하게 상위 긴급 라우팅을 우선 적용해야 한다.

### FR-AQ-008 설명 가능성
- 최종 결과는 아래를 포함해야 한다.
  - 초기 대비 확률 변화(`before/after`)
  - 확률 상승에 크게 기여한 질문/답변
  - 각 기여 항목의 참조 문헌 링크

### FR-AQ-009 새 입력 시작
- 사용자가 "새 입력 시작" 버튼을 누를 때만 세션이 초기화되어야 한다.
- 메뉴 이동으로는 세션이 사라지지 않아야 한다.

### FR-AQ-010 Top1 가설 기반 추가 질문
- 각 라운드 시작 시점의 `top1` 질환을 "현재 가설 질환(hypothesis disease)"으로 지정해야 한다.
- 시스템은 해당 질환의 미확인 고가중치 증세(positive/required_absent 포함)를 우선 질문해야 한다.
- 질문 결과는 `top1` 가설의 확률 상승/하락에 즉시 반영되어야 한다.

### FR-AQ-011 감별(Top-k) 증세 질문
- `top1`과 경쟁 질환(`top2~top3`)을 구분하는 감별 증세 질문을 추가로 제시해야 한다.
- 감별 질문은 아래 기준으로 우선순위화한다.
  - `top1`과 경쟁 질환 간 가중치 차이가 큰 증세
  - 응급도 분기를 바꿀 수 있는 증세
  - 아직 질문하지 않은 증세

### FR-AQ-012 질문 전략 노출
- 각 질문은 왜 제시됐는지 전략 메타데이터를 포함해야 한다.
  - 예: `strategy: "top1_nonoverlap_support"` 또는 `strategy: "pairwise_nonoverlap_disambiguation"` 또는 `strategy: "single_symptom_refinement"`
  - 예: `target_diseases: ["Disease_MH", "Disease_AMD"]`

### FR-AQ-013 Top1 불일치 시 가설 전환
- `top1_nonoverlap_support` 질문에 대해 `no` 응답이 누적되어 `top1` 확률이 임계치 이하로 하락하면, 시스템은 가설 질환을 재선정해야 한다.
- 재선정 시 `top2` 또는 `top3` 중 확률 상승 여지가 큰 질환을 새로운 가설로 선택해야 한다.
- 가설 전환 이후 질문 전략은 해당 질환의 핵심 증세 확인(`top1_nonoverlap_support`)과 기존 상위 질환 간 감별(`pairwise_nonoverlap_disambiguation`)을 병행해야 한다.
- 가설 전환 이력(`from`, `to`, `reason`, `step`)은 세션 로그에 남겨야 한다.

### FR-AQ-014 첫 질문 이후 후속 질문 분기(수렴/분기)
- 초기 추출에서 증세 2개 이상이 들어온 경우, 첫 질문 직후 시스템은 아래 두 유형 중 하나로 분류해야 한다.
  - `convergent_evidence`: 주요 증세가 동일 질환(`top1`)으로 수렴
  - `divergent_evidence`: 주요 증세가 서로 다른 질환(`top1/top2`)을 지지
- `convergent_evidence`인 경우 후속 질문은 `top1`의 고가중치 미확인 증세 중 기존 입력 증세와 교차하지 않는 항목을 우선 선택해야 한다.
- `divergent_evidence`인 경우 후속 질문은 `top1`과 `top2` 간 교차하지 않는 감별 증세(한 질환에선 가중치 높고 다른 질환에선 낮거나 absent)를 우선 선택해야 한다.
- 후속 질문 선택 시 이미 확인된 증세 재질문은 금지해야 하며, 질문마다 `selection_reason`을 포함해야 한다.

### FR-AQ-015 질환 간 비중복 증세 기반 감별
- 감별 질문 후보는 질환쌍(`A`,`B`)에 대해 아래를 만족하는 finding을 우선 사용해야 한다.
  - `w(A,f) - w(B,f) >= TAU_DIFF` 또는 `w(B,f) - w(A,f) >= TAU_DIFF`
  - `f`가 기존 질문/답변 이력에 없음
- 동일 질환쌍 감별 질문에서 `unknown`이 연속 발생하면, 다음 라운드에서 다른 finding 축(통증/시력저하/광과민/비문증 등)으로 전환해야 한다.
- 감별 질문의 목표 질환쌍(`target_disease_pair`)은 응답 payload와 세션 로그에 저장되어야 한다.

### FR-AQ-016 저정보 입력 시 단계적 세분화 질문(Progressive Refinement)
- 초기 추출 증세 수가 임계값 미만(`LOW_INFO_THRESHOLD`, 기본 1~2)인 경우, 시스템은 세분화 질문 체인을 시작해야 한다.
- 세분화 질문은 입력 증세와 직접 연관된 하위 감별 축으로 진행해야 한다.
  - 예: `눈부심` 입력 시 `빛 번짐` → `시야 흐림` → `두통/오심` 순으로 감별력 높은 항목을 우선 질문
- 세분화 질문은 각 라운드에서 1문항씩 제시하며, 답변마다 실시간 확률 재계산을 수행해야 한다.
- 세분화 질문 단계에서도 중단 조건(FR-AQ-006)은 적용하되, 단독 입력 예외(FR-AQ-018)를 우선 적용해야 한다.

### FR-AQ-017 후속 질문 반복 보장
- `stop_reason`이 없는 한, 시스템은 항상 `next_question`을 반환해야 한다.
- 특정 증세군의 질문이 소진되면, 다음 우선순위 증세군으로 자동 전환해 질문을 지속해야 한다.
- `no_more_questions` 종료는 아래 조건을 모두 만족할 때만 허용한다.
  - 남은 후보 질문 없음
  - SafetyGate 후보 없음
  - 감별 질환쌍 후보 없음

### FR-AQ-018 단독 증세 입력 시 조기 종료 금지 + 최소 후속질문 강제
- 초기 추출에서 증세가 1개(`single_symptom_mode`)인 경우, 시스템은 `confidence_reached`/`gap_reached` 조기 종료를 금지해야 한다.
- 단독 증세 세션은 최소 `MIN_SINGLE_SYMPTOM_Q`(기본 2)개의 후속 질문을 강제해야 한다.
- 일반 질문 후보가 소진되어도 단독 증세 세분화용 fallback 질문(예: `눈부심 -> 빛 번짐/시야 흐림/두통·오심`)을 우선 생성해 질문을 지속해야 한다.
- 단독 증세 강제 구간에서는 `max_questions_reached` 또는 SafetyGate `ER_NOW`만 즉시 종료 사유로 허용한다.

### FR-AQ-019 증세/질병 한영 매핑 완전성
- 모든 `Finding`과 `Disease`는 최소 1개의 한국어 라벨(`label_ko/name_ko`)과 영어 라벨(`label_en/name_en`)을 가져야 한다.
- 증세 입력(`finding`)과 질병 입력(`disease`)은 URI, 영문 ID, 한국어, 영어 표현을 모두 허용해야 한다.
- 매핑 실패 시 API는 조용히 실패하지 않고, 미매핑 항목을 점검 결과로 노출해야 한다.

### FR-AQ-020 증세→질병 추적의 그래프 응답
- `symptom-disease trace` API는 테이블형 경로 목록(`traces`)과 함께 그래프 렌더링 가능한 `nodes/edges`를 함께 반환해야 한다.
- 그래프 경로에는 최소 `hasProfile`, `hasEvidence`, `evidenceOf`, `hasReference` 관계를 포함해야 한다.

### FR-AQ-021 매핑 커버리지 점검 API
- 시스템은 한영 매핑의 누락/불일치 점검을 위한 API를 제공해야 한다.
- 점검 대상:
  - lexicon 토큰의 `label_ko/label_en`
  - disease_list의 `name_ko/name_en`
  - profiles 그래프의 Disease/Finding와 로컬 매핑 데이터 간 교차 불일치
- 결과는 운영자가 즉시 수정 가능한 단위(노드 ID/질환명)로 반환해야 한다.

## 5) 데이터 요구사항

### DR-AQ-001 질문 지식 모델
- Question 엔티티에 다음 속성이 필요하다.
  - `q_id`, `text_ko`, `target_findings[]`, `target_diseases[]`, `urgency_bias`, `references[]`

### DR-AQ-002 답변 기록
- 세션별 답변은 아래로 저장한다.
  - `session_id`, `q_id`, `answer`, `timestamp`, `source(case/patient/operator)`

### DR-AQ-003 확률 스냅샷
- 각 질문 단계마다 `top_k` 확률 분포를 저장해야 한다.

### DR-AQ-004 질문 선택 근거 메타데이터
- 각 질문 로그에 아래를 저장해야 한다.
  - `evidence_mode`: `convergent_evidence | divergent_evidence`
  - `selection_reason`: `top1_nonoverlap_support | pairwise_nonoverlap_disambiguation | single_symptom_refinement | safety_gate`
  - `target_disease_pair`(선택): `["Disease_A","Disease_B"]`

### DR-AQ-005 매핑 카탈로그 데이터
- `lexicon.yaml`은 토큰별 `label_ko/label_en`을 보유해야 한다.
- `disease_list_v1.csv`는 질환별 `name_ko/name_en`을 보유해야 한다.
- profiles 그래프(`:Disease`, `:Finding|:RiskFactor`)와 로컬 카탈로그의 키 정합성 규칙을 정의해야 한다.

### DR-AQ-006 추적 그래프 데이터
- trace 결과에서 생성되는 그래프는 `nodes[{id, uri, type}]`, `edges[{id, source, target, predicate}]` 구조를 가져야 한다.
- 경로 중복은 제거되어야 하며, 같은 노드는 단일 ID로 통합되어야 한다.

## 6) API 요구사항 (초안)
- `POST /api/v1/triage/start`
  - 입력: `text | observations`
  - 출력: `session_id`, `initial_ranking`, `hypothesis_disease`, `next_question`
- `POST /api/v1/triage/answer`
  - 입력: `session_id`, `q_id`, `answer`
  - 출력: `updated_ranking`, `hypothesis_disease`, `hypothesis_changed`, `next_question | null`, `stop_reason`, `evidence_mode`, `selection_reason`, `target_disease_pair?`
- `GET /api/v1/triage/session/{id}`
  - 출력: 현재 상태, 질문/답변 이력, 확률 변화
- `POST /api/v1/triage/finalize`
  - 출력: 최종 트리아지 + 근거 + 문헌 링크
- `GET /api/v1/graph/trace/symptom-disease`
  - 입력: `finding`, `disease?`, `limit?`
  - 출력: `traces[]` + `graph{nodes,edges}`
- `GET /api/v1/graph/mapping/coverage`
  - 출력: lexicon/disease/profiles 교차 점검 리포트

## 7) UI 요구사항
- 질문 카드에 답변 버튼 `예/아니오/모름` 제공
- 항상 현재 단계 표시: `질문 n / MAX_Q`
- 우측 패널에 실시간 Top-k 확률 바 차트 표시
- 결과 영역에 "확률이 올라간 이유" 섹션 제공
- "새 입력 시작" 클릭 시에만 화면/세션 초기화
- KG 탐색 화면에서 증세→질병 추적 결과를 표 + 그래프 형태로 동시에 확인 가능해야 한다.
- KG 탐색 화면에서 매핑 점검 결과(누락/불일치 건수)를 확인 가능해야 한다.

## 8) 성능/품질 요구사항
- 질문 답변 후 재계산 API 응답: P95 1.5초 이내
- 세션 저장 실패 시 사용자에게 복구 가능한 에러 메시지 제공
- 동일 입력/동일 답변 시 재현 가능한 결과(결정적 로직)

## 9) 안전/컴플라이언스 요구사항
- UI/응답에 "진단 보조용, 의료진 판단 필요" 문구를 노출해야 한다.
- 응급 레벨(ER_NOW)일 때 즉시 행동 권고 문구를 최상단 고정 표시해야 한다.

## 10) 수용 기준 (Acceptance Criteria)
- AC-AQ-001: 초기 불확실 케이스에서 3문항 이내에 `top1_prob`가 유의하게 상승(예: +0.15 이상)해야 한다.
- AC-AQ-002: SafetyGate 위험 질문 "Yes" 응답 시 즉시 `ER_NOW`로 전환되어야 한다.
- AC-AQ-003: 최종 결과에서 질환별 문헌 링크 클릭 가능해야 한다.
- AC-AQ-004: 메뉴 이동 후 복귀 시 세션 상태가 유지되어야 한다.
- AC-AQ-005: "새 입력 시작" 클릭 시 세션/화면이 초기화되어야 한다.
- AC-AQ-006: 질문 로그에서 최소 1개 이상 `top1_nonoverlap_support` 질문이 수행되어야 한다.
- AC-AQ-007: 감별 질문 수행 후 `top1_prob - top2_prob` 격차가 초기 대비 증가해야 한다(동일/감소 시 다음 질문 전략 변경).
- AC-AQ-008: `top1_nonoverlap_support` 질문에서 불일치(`no`)가 연속 발생하면, `hypothesis_disease`가 `top2/top3`로 전환되어 후속 탐색이 지속되어야 한다.
- AC-AQ-009: 초기 2증세가 동일 질환으로 수렴하는 케이스에서, 첫 질문 이후 후속 질문은 해당 질환의 비중복 핵심 증세를 제시해야 한다.
- AC-AQ-010: 초기 2증세가 서로 다른 질환으로 분기하는 케이스에서, 첫 질문 이후 후속 질문은 두 질환의 교차하지 않는 감별 증세를 제시해야 한다.
- AC-AQ-011: 각 질문 응답/세션 로그에 `evidence_mode`와 `selection_reason`이 남아야 한다.
- AC-AQ-012: `눈부심이 있어요` 같은 저정보 입력에서 최소 2개 이상의 세분화 후속 질문이 연속 제시되어야 한다(중단 조건 미충족 시).
- AC-AQ-013: 저정보 입력 세션에서 질문 체인이 `하위 감별 축`(예: `빛 번짐`→`시야 흐림`→`두통/오심`)으로 확장되는 로그가 확인되어야 한다.
- AC-AQ-014: 단독 증세 입력(예: `눈부심이 있어요`)에서 첫 라운드 `top1_prob`가 높아도 최소 `MIN_SINGLE_SYMPTOM_Q` 전에는 `confidence_reached`/`gap_reached`로 종료되지 않아야 하며, `next_question`이 연속 반환되어야 한다.
- AC-AQ-015: `symptom-disease trace` 호출 시 응답에 `traces[]`와 `graph.nodes/edges`가 모두 포함되어야 한다.
- AC-AQ-016: `GET /api/v1/graph/mapping/coverage` 응답에서 누락/불일치 항목이 노드 ID 기준으로 식별 가능해야 한다.
- AC-AQ-017: 한국어 입력(`눈부심`, `백내장`)으로 trace 호출해도 URI 입력과 동일한 추적 결과가 반환되어야 한다.

## 11) 구현 우선순위
1. 세션/질문 상태 모델 + API 2종(`start`, `answer`)
2. 질문 선택 로직(정보 이득 + 긴급도 가중치)
3. UI 질문 카드 + 확률 변화 패널
4. 설명 강화(확률 변화 근거 + 문헌 링크)
5. 매핑 커버리지 점검 + 추적 그래프 시각화 연동
