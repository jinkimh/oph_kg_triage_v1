ㅕㄹ# Field Dictionary (Clinical KG Excel Template v1)

이 문서는 `data/templates/clinical_kg_excel_template_v1` 내 CSV 템플릿의 모든 필드를 설명합니다.

기본 규칙:
- 날짜 형식: `YYYY-MM-DD`
- 다중값 구분자: `|`
- ID 권장 패턴:
  - `symptom_id`: `S001`
  - `disease_id`: `D001`
  - `ref_id`: `R001`
  - `exam_id`: `E001`
  - `indicator_id`: `I001`
  - `tx_id`: `TX001`
  - `followup_id`: `F001`
  - `mapping_id`: `M001`

## 01_symptom_catalog_template.csv

| 필드명 | 설명 | 형식/허용값 | 필수 | 예시 | 연계 |
|---|---|---|---|---|---|
| `symptom_id` | 증상 고유 식별자 | 문자열 (`S001`) | 예 | `S014` | PK, 다른 시트 참조 |
| `symptom_name_ko` | 증상 한글명 | 문자열 | 예 | `비문증` | - |
| `symptom_name_en` | 증상 영문명 | 문자열 | 예 | `Floaters` | - |
| `symptom_category` | 증상 분류 | 문자열(자유 입력/내부 코드) | 예 | `RetinalSymptom` | 분석/필터링 |
| `definition` | 임상적 정의 | 문자열 | 권장 | `시야 내 떠다니는 점/선 인지` | - |
| `onset_pattern` | 발현 양상 | `acute/subacute/chronic/episodic/unknown` | 권장 | `acute` | 분류/질환 감별 |
| `severity_scale` | 중증도 평가 기준 | 문자열 | 권장 | `mild-moderate-severe` | - |
| `laterality_applicable` | 측성 적용 여부 | `unilateral/bilateral/both/not_applicable` | 권장 | `both` | 문진 구조화 |
| `trigger_or_modifier` | 유발/완화 요인 | 문자열(다중값 `|`) | 선택 | `dark_room_worse|improves_with_blink` | 감별 보조 |
| `synonym_ko` | 한글 동의어 | 문자열(다중값 `|`) | 선택 | `날파리증|떠다니는 점` | NLP 정규화 |
| `synonym_en` | 영문 동의어 | 문자열(다중값 `|`) | 선택 | `muscae volitantes` | NLP 정규화 |
| `mapping_token_id` | 내부 토큰 매핑 ID | 문자열 | 권장 | `Floaters` | `token_list_v1.csv` 매핑 |
| `linked_disease_count` | 연결 질환 수 | 정수 | 권장 | `3` | 품질 점검 |
| `linked_disease_ids` | 연결 질환 ID 목록 | 문자열(다중값 `|`) | 권장 | `D018|D019|D021` | `02` 시트 FK |
| `linked_ref_ids` | 근거 문헌 ID 목록 | 문자열(다중값 `|`) | 권장 | `R005|R009` | `03` 시트 FK |
| `data_source` | 데이터 출처 | 문자열 | 권장 | `AAO 2024 guideline` | 감사 추적 |
| `status` | 데이터 상태 | `draft/reviewed/approved/deprecated` | 권장 | `reviewed` | 거버넌스 |
| `owner` | 담당자/팀 | 문자열 | 권장 | `oph-kg-team` | 운영 |
| `last_review_date` | 최종 검토일 | 날짜 | 권장 | `2026-02-11` | 운영 |
| `note` | 기타 메모 | 문자열 | 선택 | `고령층 표현 다양성 높음` | - |

## 02_disease_catalog_template.csv

| 필드명 | 설명 | 형식/허용값 | 필수 | 예시 | 연계 |
|---|---|---|---|---|---|
| `disease_id` | 질환 고유 식별자 | 문자열 (`D001`) | 예 | `D012` | PK |
| `disease_name_ko` | 질환 한글명 | 문자열 | 예 | `급성 폐쇄각 녹내장` | - |
| `disease_name_en` | 질환 영문명 | 문자열 | 예 | `Acute angle-closure glaucoma` | - |
| `icd10_code` | ICD-10 코드 | 문자열 | 권장 | `H40.2` | 표준코드 |
| `kcd_code` | KCD 코드(국내) | 문자열 | 권장 | `H402` | 표준코드 |
| `icd11_code` | ICD-11 코드 | 문자열 | 선택 | `9B71` | 표준코드 |
| `snomed_ct_code` | SNOMED CT 코드 | 문자열(숫자) | 선택 | `193570009` | 표준코드 |
| `umls_cui` | UMLS 개념 코드 | 문자열(`C`로 시작) | 선택 | `C0339573` | 표준코드 |
| `mesh_id` | MeSH Descriptor ID | 문자열 | 선택 | `D005901` | 표준코드 |
| `orphanet_code` | ORPHANET 코드 | 문자열 | 선택 | `ORPHA:12345` | 희귀질환 |
| `omim_code` | OMIM 코드 | 문자열 | 선택 | `137760` | 유전질환 |
| `disease_group` | 질환 군 | 문자열 | 권장 | `Glaucoma` | 분류 |
| `triage_level` | 권장 트리아지 레벨 | `ER_NOW/SAME_DAY/URGENT/ROUTINE/SELF_CARE` | 예 | `ER_NOW` | 의사결정 핵심 |
| `urgency_rationale` | 긴급도 근거 요약 | 문자열 | 권장 | `영구 시력손실 위험` | 설명 가능성 |
| `key_red_flags` | 주요 레드플래그 | 문자열(다중값 `|`) | 권장 | `severe_pain|halo|nausea_vomiting` | Safety gate |
| `key_risk_factors` | 주요 위험인자 | 문자열(다중값 `|`) | 권장 | `age_over_50|hyperopia` | 감별 |
| `required_history_points` | 필수 병력 질문 | 문자열(다중값 `|`) | 권장 | `onset_time|pain_severity` | 문진 가이드 |
| `required_physical_exam_points` | 필수 신체진찰 | 문자열(다중값 `|`) | 권장 | `pupil_reaction|ciliary_injection` | 진찰 가이드 |
| `required_initial_tests` | 초기 필수 검사 | 문자열(다중값 `|`) | 권장 | `IOP|slit_lamp` | `04` 시트와 정합 |
| `linked_symptom_count` | 연결 증상 수 | 정수 | 권장 | `6` | 품질 점검 |
| `linked_symptom_ids` | 연결 증상 ID 목록 | 문자열(다중값 `|`) | 권장 | `S001|S007|S010` | `01` 시트 FK |
| `linked_ref_count` | 연결 문헌 수 | 정수 | 권장 | `3` | 품질 점검 |
| `linked_ref_ids` | 질환 수준 문헌 목록 | 문자열(다중값 `|`) | 예 | `R001|R002|R003` | `03` 시트 FK |
| `guideline_latest_year` | 최신 지침 연도 | 정수(YYYY) | 권장 | `2024` | 최신성 관리 |
| `data_status` | 데이터 상태 | `draft/reviewed/approved/deprecated` | 권장 | `approved` | 거버넌스 |
| `owner` | 담당자/팀 | 문자열 | 권장 | `clinical-curation-team` | 운영 |
| `last_review_date` | 최종 검토일 | 날짜 | 권장 | `2026-02-11` | 운영 |
| `note` | 기타 메모 | 문자열 | 선택 | `지역별 코드 차이 확인 필요` | - |

## 03_reference_library_template.csv

| 필드명 | 설명 | 형식/허용값 | 필수 | 예시 | 연계 |
|---|---|---|---|---|---|
| `ref_id` | 문헌 고유 ID | 문자열 (`R001`) | 예 | `R035` | PK |
| `source_org` | 출처 기관/저자 | 문자열 | 예 | `AAO` | - |
| `reference_title` | 문헌 제목 | 문자열 | 예 | `What Is Glaucoma?` | - |
| `publication_type` | 출판 유형 | `guideline/systematic_review/meta_analysis/rct/cohort/case_series/expert_opinion` | 권장 | `guideline` | 근거 수준 해석 |
| `publication_year` | 출판 연도 | 정수(YYYY) | 권장 | `2024` | 최신성 |
| `journal_or_publisher` | 저널/발행기관 | 문자열 | 선택 | `American Academy of Ophthalmology` | - |
| `doi` | DOI | 문자열 | 선택 | `10.1016/S0161-6420(24)00001-2` | 추적 |
| `pmid` | PubMed ID | 문자열(숫자) | 선택 | `38900123` | 추적 |
| `url` | 원문 URL | URL | 예 | `https://www.aao.org/...` | 링크 |
| `language` | 문헌 언어 | ISO 코드 권장 | 선택 | `en` | - |
| `evidence_level` | 근거 수준 | `A/B/C/D` | 권장 | `A` | 품질 |
| `recommendation_strength` | 권고 강도 | `strong/moderate/weak` | 권장 | `strong` | 품질 |
| `key_clinical_statement` | 핵심 임상 문장 요약 | 문자열 | 권장 | `AACG 의심 시 즉시 안압 평가` | 설명 가능성 |
| `linked_disease_ids` | 연결 질환 ID 목록 | 문자열(다중값 `|`) | 권장 | `D012|D013` | `02` 시트 FK |
| `linked_symptom_ids` | 연결 증상 ID 목록 | 문자열(다중값 `|`) | 선택 | `S001|S006` | `01` 시트 FK |
| `linked_exam_ids` | 연결 검사 ID 목록 | 문자열(다중값 `|`) | 선택 | `E010|E011` | `04` 시트 FK |
| `citation_format` | 권장 인용문 형식 | 문자열 | 선택 | `AAO. What Is Glaucoma? 2024.` | 문서화 |
| `access_date` | 접근일 | 날짜 | 권장 | `2026-02-11` | 웹 문헌 관리 |
| `owner` | 담당자/팀 | 문자열 | 권장 | `evidence-review-team` | 운영 |
| `last_review_date` | 최종 검토일 | 날짜 | 권장 | `2026-02-11` | 운영 |
| `note` | 기타 메모 | 문자열 | 선택 | `URL 리디렉션 점검 필요` | - |

## 04_required_exams_template.csv

| 필드명 | 설명 | 형식/허용값 | 필수 | 예시 | 연계 |
|---|---|---|---|---|---|
| `exam_id` | 검사 고유 ID | 문자열 (`E001`) | 예 | `E021` | PK |
| `disease_id` | 대상 질환 ID | 문자열 | 예 | `D012` | `02` 시트 FK |
| `exam_name_ko` | 검사명 한글 | 문자열 | 예 | `안압 측정` | - |
| `exam_name_en` | 검사명 영문 | 문자열 | 권장 | `Intraocular pressure` | - |
| `exam_type` | 검사 종류 | `history/physical/lab/imaging/procedure/functional` | 예 | `physical` | 분류 |
| `required_level` | 수행 우선도 | `mandatory/recommended/optional` | 예 | `mandatory` | 진료 경로 |
| `timing` | 시행 시점 | 문자열 | 권장 | `initial_visit_immediate` | 워크플로우 |
| `target_population` | 적용 대상 | 문자열 | 선택 | `suspected_AACG_adults` | 조건부 적용 |
| `test_purpose` | 검사 목적 | 문자열 | 권장 | `응급 안압 상승 확인` | 임상 의미 |
| `preparation_needed` | 준비사항 | 문자열 | 선택 | `contact_lens_remove` | 운영 |
| `contraindications` | 금기/주의 | 문자열 | 선택 | `corneal_open_globe_suspected` | 안전 |
| `interpretation_summary` | 해석 요약 | 문자열 | 권장 | `안압 상승 시 ER 경로` | 판단 |
| `abnormal_if` | 이상 판정 조건 | 문자열 | 권장 | `IOP >= 30 mmHg` | 지표 연계 |
| `priority_if_abnormal` | 이상 시 우선순위 | `ER_NOW/SAME_DAY/URGENT/ROUTINE` | 권장 | `ER_NOW` | 트리아지 |
| `next_action_if_abnormal` | 이상 시 다음 액션 | 문자열 | 권장 | `즉시 안과 응급 의뢰` | 프로토콜 |
| `reference_ids` | 근거 문헌 ID 목록 | 문자열(다중값 `|`) | 예 | `R001|R002` | `03` 시트 FK |
| `guideline_name` | 지침명 | 문자열 | 선택 | `AAO Preferred Practice Pattern` | - |
| `guideline_version_year` | 지침 버전 연도 | 정수(YYYY) | 선택 | `2024` | 최신성 |
| `owner` | 담당자/팀 | 문자열 | 권장 | `exam-protocol-team` | 운영 |
| `last_review_date` | 최종 검토일 | 날짜 | 권장 | `2026-02-11` | 운영 |
| `note` | 기타 메모 | 문자열 | 선택 | `야간 응급실 장비 가용성 확인` | - |

## 05_exam_indicators_template.csv

| 필드명 | 설명 | 형식/허용값 | 필수 | 예시 | 연계 |
|---|---|---|---|---|---|
| `indicator_id` | 검사 지표 ID | 문자열 (`I001`) | 예 | `I104` | PK |
| `exam_id` | 연계 검사 ID | 문자열 | 예 | `E021` | `04` 시트 FK |
| `disease_id` | 연계 질환 ID | 문자열 | 예 | `D012` | `02` 시트 FK |
| `indicator_name_ko` | 지표 한글명 | 문자열 | 예 | `안압` | - |
| `indicator_name_en` | 지표 영문명 | 문자열 | 권장 | `IOP` | - |
| `indicator_unit` | 단위 | 문자열 | 권장 | `mmHg` | 정량 해석 |
| `normal_range` | 정상 범위 | 문자열 | 선택 | `10-21` | 기준 |
| `diagnostic_cutoff` | 진단 컷오프 | 문자열 | 권장 | `>=22` | 진단 조건 |
| `severity_cutoff` | 중증 컷오프 | 문자열 | 선택 | `>=30` | 중증도 분류 |
| `red_flag_cutoff` | 즉시 대응 컷오프 | 문자열 | 선택 | `>=40` | Safety gate |
| `sensitivity` | 민감도 | 숫자(0~1) | 선택 | `0.82` | 성능 |
| `specificity` | 특이도 | 숫자(0~1) | 선택 | `0.76` | 성능 |
| `lr_positive` | 양성 우도비 | 숫자 | 선택 | `3.4` | 성능 |
| `lr_negative` | 음성 우도비 | 숫자 | 선택 | `0.24` | 성능 |
| `evidence_level` | 근거 수준 | `A/B/C/D` | 권장 | `B` | 품질 |
| `reference_ids` | 근거 문헌 ID 목록 | 문자열(다중값 `|`) | 예 | `R001|R003` | `03` 시트 FK |
| `interpretation_note` | 해석 보충 | 문자열 | 선택 | `고도근시 환자에서 보정 필요` | 임상 주석 |
| `owner` | 담당자/팀 | 문자열 | 권장 | `biomarker-team` | 운영 |
| `last_review_date` | 최종 검토일 | 날짜 | 권장 | `2026-02-11` | 운영 |
| `note` | 기타 메모 | 문자열 | 선택 | `장비 제조사별 차이` | - |

## 06_treatment_guidelines_template.csv

| 필드명 | 설명 | 형식/허용값 | 필수 | 예시 | 연계 |
|---|---|---|---|---|---|
| `tx_id` | 치료 권고 ID | 문자열 (`TX001`) | 예 | `TX020` | PK |
| `disease_id` | 대상 질환 ID | 문자열 | 예 | `D012` | `02` 시트 FK |
| `clinical_stage_or_severity` | 적용 병기/중증도 | 문자열 | 예 | `acute_severe` | 조건 |
| `first_line_treatment` | 1차 치료 | 문자열 | 예 | `topical beta-blocker + acetazolamide` | 치료 |
| `second_line_treatment` | 2차 치료 | 문자열 | 선택 | `laser peripheral iridotomy` | 치료 |
| `emergency_treatment` | 응급 처치 | 문자열 | 선택 | `immediate IOP lowering protocol` | 응급 |
| `non_pharmacologic_management` | 비약물 치료 | 문자열 | 선택 | `dark room avoidance` | 관리 |
| `drug_name_generic` | 일반명 약물 | 문자열(다중값 `|`) | 선택 | `acetazolamide|timolol` | 약물 |
| `dose_route_frequency` | 용량/경로/빈도 | 문자열 | 선택 | `Acetazolamide 500mg PO stat` | 처방 |
| `duration` | 치료 기간 | 문자열 | 선택 | `24-48h then reassess` | 처방 |
| `contraindications` | 금기/주의 | 문자열 | 선택 | `sulfa allergy` | 안전 |
| `major_adverse_effects` | 주요 이상반응 | 문자열(다중값 `|`) | 선택 | `hypotension|electrolyte_imbalance` | 안전 |
| `monitoring_plan` | 모니터링 계획 | 문자열 | 권장 | `IOP q2h until stable` | 추적 |
| `followup_interval` | 추적 간격 | 문자열 | 권장 | `same_day or within 24h` | 추적 |
| `referral_criteria` | 의뢰 기준 | 문자열 | 권장 | `no response to initial therapy` | 에스컬레이션 |
| `admission_criteria` | 입원 기준 | 문자열 | 선택 | `uncontrolled pain and IOP` | 입원 |
| `discharge_criteria` | 퇴원 기준 | 문자열 | 선택 | `IOP stabilized and specialist plan set` | 퇴원 |
| `patient_education` | 환자 교육 포인트 | 문자열 | 권장 | `응급 재내원 증상 안내` | 교육 |
| `recommendation_strength` | 권고 강도 | `strong/moderate/weak` | 권장 | `strong` | 품질 |
| `evidence_level` | 근거 수준 | `A/B/C/D` | 권장 | `A` | 품질 |
| `reference_ids` | 근거 문헌 ID 목록 | 문자열(다중값 `|`) | 예 | `R001|R002|R003` | `03` 시트 FK |
| `guideline_name` | 적용 지침명 | 문자열 | 권장 | `AAO PPP Glaucoma` | 근거 |
| `guideline_version_year` | 지침 버전 연도 | 정수(YYYY) | 권장 | `2024` | 최신성 |
| `owner` | 담당자/팀 | 문자열 | 권장 | `tx-guideline-team` | 운영 |
| `last_review_date` | 최종 검토일 | 날짜 | 권장 | `2026-02-11` | 운영 |
| `note` | 기타 메모 | 문자열 | 선택 | `국내 허가사항과 교차검토 필요` | - |

## 07_followup_outcomes_template.csv

| 필드명 | 설명 | 형식/허용값 | 필수 | 예시 | 연계 |
|---|---|---|---|---|---|
| `followup_id` | 추적관리 ID | 문자열 (`F001`) | 예 | `F045` | PK |
| `disease_id` | 대상 질환 ID | 문자열 | 예 | `D012` | `02` 시트 FK |
| `followup_timepoint` | 추적 시점 | 문자열 | 예 | `24h`, `1w`, `1m` | 일정 |
| `reassessment_items` | 재평가 항목 | 문자열(다중값 `|`) | 권장 | `symptom_change|IOP|VA` | 추적 |
| `response_criteria` | 치료 반응 기준 | 문자열 | 권장 | `IOP < 21 and pain improved` | 판단 |
| `non_response_criteria` | 비반응 기준 | 문자열 | 권장 | `IOP remains >= 30` | 판단 |
| `escalation_plan` | 비반응 시 상향 계획 | 문자열 | 권장 | `urgent specialist intervention` | 에스컬레이션 |
| `long_term_monitoring_exam` | 장기 모니터링 검사 | 문자열(다중값 `|`) | 선택 | `visual_field|OCT` | 장기추적 |
| `long_term_monitoring_interval` | 장기 모니터링 주기 | 문자열 | 선택 | `every 3 months` | 장기추적 |
| `recurrence_risk_factors` | 재발 위험인자 | 문자열(다중값 `|`) | 선택 | `poor_adherence|family_history` | 리스크 |
| `complication_watchlist` | 합병증 감시 항목 | 문자열(다중값 `|`) | 선택 | `optic_nerve_damage` | 안전 |
| `patient_self_monitoring` | 자가 모니터링 교육 | 문자열 | 선택 | `pain/halo recurrence alert` | 교육 |
| `reference_ids` | 근거 문헌 ID 목록 | 문자열(다중값 `|`) | 권장 | `R001|R003` | `03` 시트 FK |
| `owner` | 담당자/팀 | 문자열 | 권장 | `followup-team` | 운영 |
| `last_review_date` | 최종 검토일 | 날짜 | 권장 | `2026-02-11` | 운영 |
| `note` | 기타 메모 | 문자열 | 선택 | `고위험군은 48시간 내 재평가` | - |

## 08_disease_code_mapping_template.csv

| 필드명 | 설명 | 형식/허용값 | 필수 | 예시 | 연계 |
|---|---|---|---|---|---|
| `mapping_id` | 코드 매핑 행 ID | 문자열 (`M001`) | 예 | `M301` | PK |
| `disease_id` | 질환 ID | 문자열 | 예 | `D012` | `02` 시트 FK |
| `code_system` | 코드 체계 | `ICD10/KCD/ICD11/SNOMED_CT/UMLS_CUI/MESH/ORPHANET/OMIM` | 예 | `ICD10` | 표준 |
| `code_value` | 실제 코드 값 | 문자열 | 예 | `H40.2` | 표준 |
| `code_label` | 코드 공식 명칭 | 문자열 | 권장 | `Primary angle-closure glaucoma` | 표준 |
| `code_version` | 코드 버전 | 문자열 | 권장 | `ICD-10 2025` | 버전관리 |
| `is_primary` | 대표 코드 여부 | `true/false` | 권장 | `true` | 정규화 |
| `is_billable` | 청구 가능 코드 여부 | `true/false` | 선택 | `true` | 보험/청구 |
| `region` | 적용 지역 | 문자열(ISO 국가코드 권장) | 선택 | `KR` | 지역화 |
| `valid_from` | 유효 시작일 | 날짜 | 선택 | `2025-01-01` | 이력 |
| `valid_to` | 유효 종료일 | 날짜 | 선택 | `2027-12-31` | 이력 |
| `source_org` | 코드 출처 기관 | 문자열 | 권장 | `WHO` | 감사 추적 |
| `source_url` | 코드 출처 URL | URL | 선택 | `https://icd.who.int/...` | 감사 추적 |
| `note` | 기타 메모 | 문자열 | 선택 | `국내 KCD 매핑 수동 검증 완료` | - |

