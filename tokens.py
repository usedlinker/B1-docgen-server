from typing import Tuple

# 예시: 코드 → 스코프(특정 템플릿ID 또는 "ALL")
TOKENS = {
    "DEMO-123-456": "ALL",
    "PACK-10-ONCE": "ALL",
    "SP-PLAN-ONLY": "business_plan_simple",
}

# 🔒 잠금 템플릿 지정 (무료 3종 제외)
LOCKED = {
    "resume_experienced",
    "sales_contract",
    "power_of_attorney",
    "agreement_settlement",
    "verification_statement",
    "receipt_simple",
    "business_plan_simple",
}

def is_locked_template(template_id: str) -> bool:
    return template_id in LOCKED

def verify_token(code: str | None) -> Tuple[bool, str | None]:
    if not code:
        return False, None
    scope = TOKENS.get(code.strip())
    return (scope is not None), scope
