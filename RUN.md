# 실행 및 문제 해결

## 결과가 안 나올 때 (추출 0, 순위 0)

**원인**: API가 예전 코드/렉시콘을 쓰고 있음 (캐시 또는 재빌드 안 함).

### A) API를 Docker로 돌리는 경우

**반드시 이미지 재빌드 후 재시작**하세요.

```bash
cd /home/jin/prj_ws/opthimus_chat/INTAKE_ROBO_v2/KG
docker compose build api --no-cache
docker compose up -d api
```

또는 한 번에:

```bash
./scripts/restart_api.sh
```

그 다음 웹에서 다시 트리아지 실행 (예: "눈이 부시고, 아파요").

### B) API를 로컬(uvicorn)로 돌리는 경우

1. **실행 중인 uvicorn을 종료** (Ctrl+C).
2. **다시 실행** (Fuseki 연결용 환경 변수 포함):

```bash
cd /home/jin/prj_ws/opthimus_chat/INTAKE_ROBO_v2/KG
export FUSEKI_URL=http://localhost:3030
export FUSEKI_PASSWORD=admin
python3 -m uvicorn src.server:app --host 0.0.0.0 --port 8000
```

3. 웹에서 다시 트리아지 실행.

---

## 전체 스택 한 번에 (Fuseki + API + Web)

```bash
cd /home/jin/prj_ws/opthimus_chat/INTAKE_ROBO_v2/KG
# 기존 서버 모두 종료 후 새로 시작
./scripts/restart_all.sh

# 코드 변경을 반드시 반영하려면
./scripts/restart_all.sh --rebuild

# Fuseki 볼륨까지 완전 초기화하려면
./scripts/restart_all.sh --wipe-volume --rebuild
```

- 웹: http://localhost:1291  
- API: http://localhost:8000  

---

## 확인

- **추출/렉시콘**: `curl -s http://localhost:8000/api/v1/debug/lexicon`  
  - 새 코드가 올라가 있으면 JSON으로 `test_extract_observations: 2`, `test_extract_entities: ["PainMild","Glare"]` 등이 나옴.  
  - 404면 아직 예전 API가 돌아가는 것 → 위처럼 **재빌드/재시작** 필요.

---

## 서비스 데몬(systemd) 등록

재부팅 후 자동으로 서비스가 올라오게 하려면:

```bash
cd /home/jin/prj_ws/opthimus_chat/INTAKE_ROBO_v2/KG
sudo bash ./scripts/install_systemd_service.sh
```

- 서비스 이름: `oph-triage.service`
- 외부 접속: `http://117.16.152.123:1291`

중지/삭제:

```bash
cd /home/jin/prj_ws/opthimus_chat/INTAKE_ROBO_v2/KG
sudo bash ./scripts/uninstall_systemd_service.sh
```
