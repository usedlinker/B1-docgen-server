# DocGen Server (FastAPI)

문서 자동 생성기 서버(MVP). `.docx`를 생성합니다.

## 로컬 실행 (Windows 10)

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

확인: `http://localhost:8000/templates`

## 엔드포인트
- `GET /templates` — 템플릿 목록 (잠금 여부 포함)
- `POST /token/verify` — 토큰 검증
- `POST /generate` — 문서 생성 스트림 응답

## Render 배포
- Build: `pip install -r requirements.txt`
- Start: `uvicorn main:app --host 0.0.0.0 --port 10000`
- Health: `GET /`

## 파일 구성
- `main.py` — API 라우팅/검증/스트리밍
- `templates_logic.py` — 템플릿별 `.docx` 생성 로직
- `tokens.py` — 유료 템플릿 잠금/토큰 스코프
- `audit.py` — 간단 감사 로그
- `requirements.txt` — 의존성
- `make_samples.py` — 샘플 문서 10개 자동 생성
```

