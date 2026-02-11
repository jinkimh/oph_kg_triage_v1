# Fuseki 기동 및 KG 적재 (순위/그래프 사용)

순위(ranking)와 KG 탐색이 나오려면 Fuseki에 KG 데이터가 적재되어 있어야 합니다.

## 1. Fuseki 기동

```bash
cd /home/jin/prj_ws/opthimus_chat/INTAKE_ROBO_v2/KG
docker compose up -d fuseki
```

- `docker-compose.yml`에서 Fuseki는 **쓰기 가능**하도록 `user: "0"`으로 설정되어 있습니다.
- 데이터셋 `oph`는 컨테이너 기동 시 자동 생성됩니다.

## 2. KG 데이터 적재 (인증 필요)

Fuseki 쓰기는 기본 비밀번호로 보호되어 있으므로, 인증을 넣어 적재합니다.

```bash
FUSEKI_URL=http://localhost:3030/oph FUSEKI_PASSWORD=admin ./scripts/init_data.sh
```

- 성공 시 tbox, references, profiles, cases 4개 Named Graph에 트리플 수가 출력됩니다.

## 3. API 실행 시 Fuseki 인증

케이스 저장(POST) 시에도 같은 인증이 필요하므로, API 실행 시 환경 변수를 줍니다.

```bash
export FUSEKI_URL=http://localhost:3030
export FUSEKI_PASSWORD=admin
python3 -m uvicorn src.server:app --host 0.0.0.0 --port 8000
```

또는 `.env`에 넣고 사용:

```
FUSEKI_URL=http://localhost:3030
FUSEKI_DATASET=oph
FUSEKI_USER=admin
FUSEKI_PASSWORD=admin
```

## 4. 확인

- **Health**: `curl http://localhost:8000/api/v1/health` → `"fuseki":"ok"`
- **트리아지**: 같은 문장으로 POST `/api/v1/triage` → `ranking` 배열이 채워짐 (1위: 급성 폐쇄각 녹내장 등)
