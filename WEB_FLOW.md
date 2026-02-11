# 웹 기반 진행 흐름

아래는 **브라우저에서 웹 앱을 켠 뒤** 어떻게 진행되는지를 단계별로 정리한 내용입니다.

---

## 실행 방법

```bash
# 터미널 1: API (프로젝트 루트)
cd /home/jin/prj_ws/opthimus_chat/INTAKE_ROBO_v2/KG
python3 -m uvicorn src.server:app --host 0.0.0.0 --port 8000

# 터미널 2: 웹 (Vite)
cd web && npm run dev
```

브라우저에서 **http://localhost:5173** 접속.

---

## 1. 메인(트리아지 입력) 화면

- **경로**: `/` 또는 **트리아지 입력** 링크
- **화면**: 상단 네비(안과 트리아지 KG, KG 탐색, 트리아지 입력, 케이스 이력) + 큰 텍스트 영역
- **동작**: 증상 문장 입력 후 **「트리아지 실행」** 클릭

### 1-1. 트리아지 실행 클릭 시 (POST /api/v1/triage)

1. 입력 텍스트가 그대로 `{"text": "...", "top_k": 5}` 로 API에 전송됨.
2. 서버에서:
   - **추출**: lexicon/clusters 기반으로 토큰 매칭 → `extracted_observations`, `activated_clusters`
   - **SafetyGate**: 요청에 `safety_gate_responses` 없으면 생략
   - **Persist**: Fuseki에 케이스 저장 시도 (Fuseki 503이면 건너뜀)
   - **Rank**: Fuseki에서 Q-SCORE 실행 (연결 실패 시 `ranking: []`)
   - **final_triage**: SafetyGate 결과가 있으면 그걸로, 없으면 ranking 기반(또는 ROUTINE)
3. 응답 예시 (Fuseki 미연결 시):

```json
{
  "case_id": "Case_20260211_004510",
  "extracted_observations": [
    {"entity": "PainSevere", "label_ko": "심한 안통", "status": "present", "source_text": "눈이 터질 듯"},
    {"entity": "Halo", "label_ko": "빛 번짐(무지개)", "status": "present", "source_text": "무지개 링"},
    {"entity": "NauseaVom", "label_ko": "오심/구토", "status": "present", "source_text": "토할 것 같아"}
  ],
  "activated_clusters": ["B1", "B3"],
  "safety_gate": null,
  "ranking": [],
  "final_triage": {"level": "ROUTINE", "label_ko": "일반", "source": "scoring", "primary_concern": null}
}
```

4. **웹에 표시되는 것**:
   - 케이스 ID
   - **최종 트리아지**: 일반 (ROUTINE) 등 + 우선 의심 질환(있을 때)
   - **추출된 소견** 리스트 (한글 라벨, status, 원문)
   - **순위** 리스트 (Fuseki 연결 시 1~5위 질환 + 점수) + **기여도 바 차트**(CaseTraceView)

---

## 2. KG 탐색 화면

- **경로**: **KG 탐색** 링크 → `/explore`
- **화면**: 검색창 + Cytoscape 그래프 영역 + (노드 클릭 시) 노드 상세 패널

### 2-1. 노드 검색 (예: Disease_RD)

1. 검색창에 `Disease_RD` 입력 후 **검색** 클릭
2. **GET /api/v1/graph/subgraph?node_uri=Disease_RD&depth=2** 호출
3. 서버: Fuseki `graph/profiles`에 SPARQL로 1홉/2홉 이웃 조회 → `nodes`, `edges` 반환
4. **Fuseki 미기동 시**: 503 → 웹에 에러 메시지
5. **Fuseki 기동 + init_data.sh 적재 후**: 그래프가 그려지고, 노드 클릭 시 상세(URI, 타입) 표시

### 2-2. 노드 클릭 시

- 선택한 노드와 중심 노드 사이 **경로** 조회: **GET /api/v1/graph/path?start=...&end=...**
- 하단에 경로(프레디케이트) 표시 (ProvenancePath)

---

## 3. 케이스 이력 화면

- **경로**: **케이스 이력** → `/cases`
- **동작**: **GET /api/v1/health** 호출해 API/Fuseki 상태 표시
- 현재는 이력 목록 API가 없어, “Fuseki 연결 여부” 안내만 표시

---

## 4. 데모 페이지 (흐름만 확인)

**http://localhost:5173/demo-flow.html** 에서:

- **1단계**: Health 호출 → `status`, `fuseki` 확인
- **2단계**: 트리아지 실행 → 위와 동일한 POST triage 후 결과 요약 + JSON
- **3단계**: Diseases 호출 → 질환 목록 일부
- **4단계**: 서브그래프 로드 → node_uri 입력 후 호출 (Fuseki 필요)

같은 API를 쓰므로, 실제 앱(트리아지 입력 / KG 탐색)에서 보이는 흐름과 동일합니다.

---

## 요약

| 화면           | 사용자 동작           | API 호출                    | Fuseki 필요 |
|----------------|------------------------|-----------------------------|-------------|
| 트리아지 입력  | 증상 입력 후 실행     | POST /api/v1/triage         | ranking만 O |
| KG 탐색       | 노드 검색             | GET /api/v1/graph/subgraph  | O           |
| KG 탐색       | 노드 클릭             | GET /api/v1/graph/path      | O           |
| 케이스 이력   | 페이지 로드           | GET /api/v1/health          | X           |
| 데모          | 각 단계 버튼 클릭      | 위와 동일                   | 4단계만 O   |

**Fuseki를 띄우고** `FUSEKI_URL=http://localhost:3030/oph ./scripts/init_data.sh` 로 데이터를 넣으면, 트리아지 **순위**와 **KG 탐색 그래프**가 모두 채워집니다.
