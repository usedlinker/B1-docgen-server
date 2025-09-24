from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime
from templates_logic import build_docx
from tokens import verify_token, is_locked_template
from audit import audit_log

app = FastAPI(title="DocGen MVP", version="1.1.0")

# Allow local dev + Netlify previews
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class GenerateRequest(BaseModel):
    template_id: str
    fields: dict
    token: str | None = None  # 🔒 유료 템플릿 해제용

TEMPLATES = {
    "resume_basic": {
        "label": "이력서 (기본)",
        "fields": [
            {"key": "name", "label": "이름", "required": True},
            {"key": "phone", "label": "연락처", "required": True},
            {"key": "email", "label": "이메일", "required": False},
            {"key": "address", "label": "주소", "required": False},
            {"key": "summary", "label": "요약 소개", "required": False},
            {"key": "experiences", "label": "경력(줄바꿈으로 구분)", "required": False},
            {"key": "education", "label": "학력(줄바꿈으로 구분)", "required": False},
            {"key": "skills", "label": "스킬(쉼표로 구분)", "required": False}
        ]
    },
    "resume_experienced": {
        "label": "이력서 (경력형)",
        "fields": [
            {"key": "name", "label": "이름", "required": True},
            {"key": "phone", "label": "연락처", "required": True},
            {"key": "email", "label": "이메일", "required": False},
            {"key": "summary", "label": "요약(성과 중심)", "required": False},
            {"key": "achievements", "label": "핵심 성과(줄바꿈)", "required": False},
            {"key": "experiences", "label": "상세 경력(줄바꿈)", "required": True},
            {"key": "skills", "label": "스킬(쉼표)", "required": False}
        ]
    },
    "contract_simple": {
        "label": "간단 계약서",
        "fields": [
            {"key": "party_a", "label": "갑(성명/상호)", "required": True},
            {"key": "party_b", "label": "을(성명/상호)", "required": True},
            {"key": "subject", "label": "계약 목적/대상", "required": True},
            {"key": "price", "label": "대금/보수", "required": True},
            {"key": "term", "label": "계약 기간", "required": False},
            {"key": "etc", "label": "특약사항", "required": False}
        ]
    },
    "sales_contract": {
        "label": "매매계약서 (중고장비/일반)",
        "fields": [
            {"key": "seller", "label": "판매자", "required": True},
            {"key": "buyer", "label": "구매자", "required": True},
            {"key": "item", "label": "물품/장비 내역", "required": True},
            {"key": "price", "label": "매매대금", "required": True},
            {"key": "payment", "label": "지급조건", "required": False},
            {"key": "delivery", "label": "인도/인수 조건", "required": False},
            {"key": "warranty", "label": "하자담보/AS", "required": False},
            {"key": "date", "label": "작성일", "required": False}
        ]
    },
    "power_of_attorney": {
        "label": "위임장",
        "fields": [
            {"key": "principal", "label": "위임인", "required": True},
            {"key": "agent", "label": "수임인", "required": True},
            {"key": "scope", "label": "위임 범위", "required": True},
            {"key": "term", "label": "위임 기간", "required": False},
            {"key": "date", "label": "작성일", "required": False}
        ]
    },
    "agreement_settlement": {
        "label": "합의서",
        "fields": [
            {"key": "party_a", "label": "당사자 A", "required": True},
            {"key": "party_b", "label": "당사자 B", "required": True},
            {"key": "terms", "label": "합의 내용(조항별)", "required": True},
            {"key": "date", "label": "작성일", "required": False}
        ]
    },
    "verification_statement": {
        "label": "사실확인서",
        "fields": [
            {"key": "author", "label": "작성자", "required": True},
            {"key": "subject", "label": "제목/사실의 제목", "required": True},
            {"key": "body", "label": "내용", "required": True},
            {"key": "date", "label": "작성일", "required": False}
        ]
    },
    "receipt_simple": {
        "label": "영수증/거래명세서 (라이트)",
        "fields": [
            {"key": "seller", "label": "공급자", "required": True},
            {"key": "buyer", "label": "공급받는자", "required": True},
            {"key": "items", "label": "품목(수량/단가) 줄바꿈", "required": True},
            {"key": "total", "label": "합계금액", "required": True},
            {"key": "date", "label": "작성일", "required": False}
        ]
    },
    "statement_complaint": {
        "label": "진술/고발서 (기본)",
        "fields": [
            {"key": "complainant", "label": "고발인", "required": True},
            {"key": "accused", "label": "피고발인", "required": False},
            {"key": "title", "label": "제목", "required": True},
            {"key": "body", "label": "내용", "required": True},
            {"key": "date", "label": "작성일(미입력시 오늘)", "required": False}
        ]
    },
    "business_plan_simple": {
        "label": "사업계획서 (간단형)",
        "fields": [
            {"key": "project", "label": "프로젝트명", "required": True},
            {"key": "overview", "label": "개요(문제/해결)", "required": True},
            {"key": "market", "label": "시장/고객(규모/타깃)", "required": True},
            {"key": "strategy", "label": "전략(마케팅/채널)", "required": False},
            {"key": "bizmodel", "label": "수익모델", "required": True},
            {"key": "timeline", "label": "로드맵(주요 일정)", "required": False},
            {"key": "finance", "label": "재무 요약(비용/매출 가정)", "required": False},
            {"key": "risk", "label": "리스크/대응", "required": False}
        ]
    }
}

@app.get("/templates")
async def list_templates():
    return JSONResponse([
        {"id": k, "label": v["label"], "fields": v["fields"], "locked": is_locked_template(k)}
        for k, v in TEMPLATES.items()
    ])

@app.post("/token/verify")
async def token_verify(payload: dict):
    code = (payload or {}).get("code")
    ok, scope = verify_token(code)
    return {"ok": ok, "scope": scope}

@app.post("/generate")
async def generate(req: GenerateRequest, request: Request):
    if req.template_id not in TEMPLATES:
        raise HTTPException(status_code=400, detail="Unknown template_id")

    # 🔒 유료 템플릿 보호
    if is_locked_template(req.template_id):
        ok, scope = verify_token(req.token)
        if not ok:
            raise HTTPException(status_code=402, detail="Payment required or invalid token")
        if scope not in ("ALL", req.template_id):
            raise HTTPException(status_code=403, detail="Token scope not allowed")

    # 필수 필드 검증
    fields_def = {f["key"]: f for f in TEMPLATES[req.template_id]["fields"]}
    for key, meta in fields_def.items():
        if meta.get("required") and not (req.fields or {}).get(key):
            raise HTTPException(status_code=400, detail=f"Missing required field: {key}")

    try:
        buffer, filename = build_docx(req.template_id, dict(req.fields or {}))
    except Exception as e:
        audit_log("generate_error", {"template_id": req.template_id, "err": str(e)})
        raise HTTPException(status_code=500, detail=str(e))

    # 안전 파일명 + 날짜 suffix
    def sanitize(s):
        return "".join(c if c.isalnum() else "_" for c in (s or ""))
    date_tag = datetime.now().strftime("%Y%m%d")
    safe_name = sanitize(filename.rsplit(".", 1)[0])
    out_name = f"{sanitize(req.template_id)}_{safe_name}_{date_tag}.docx"

    # 로깅
    client_ip = request.client.host if request.client else "unknown"
    audit_log("generate_ok", {"template_id": req.template_id, "ip": client_ip})

    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={
            "Content-Disposition": f'attachment; filename="{out_name}"'
        },
    )

@app.get("/")
async def root():
    return {"ok": True, "service": "DocGen MVP", "version": "1.1.0"}
