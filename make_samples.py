"""템플릿별 샘플 .docx 파일을 /samples 디렉터리에 생성합니다."""
import os
from datetime import datetime
from templates_logic import build_docx

SAMPLES = {
  "resume_basic": {"name":"홍길동","phone":"010-0000-0000","summary":"백엔드 개발자 5년.","experiences":"A사 백엔드 개발(2019~2022)\nB사 플랫폼 엔지니어(2022~)"},
  "resume_experienced": {"name":"홍길동","phone":"010-0000-0000","summary":"매출 30% 개선 프로젝트 리드","achievements":"매출 30% 개선\n비용 20% 절감","experiences":"A사: 데이터 파이프라인 구축\nB사: 마이그레이션 총괄","skills":"Python,FastAPI,SQL"},
  "contract_simple": {"party_a":"갑주식회사","party_b":"을상사","subject":"소프트웨어 유지보수","price":"₩5,000,000","term":"2025-10-01 ~ 2026-09-30"},
  "sales_contract": {"seller":"갑상사","buyer":"을회사","item":"중고 지게차 1대(모델X)","price":"₩12,000,000","payment":"계약금 30% 선지급, 잔금 인도시","delivery":"인도장소: 대구 성서","warranty":"인도 후 30일 내 동력계통 무상점검"},
  "power_of_attorney": {"principal":"홍길동","agent":"김대리","scope":"계약 체결 및 서류 제출 일체","term":"2025-10-01 ~ 2026-03-31"},
  "agreement_settlement": {"party_a":"홍길동","party_b":"김철수","terms":"1) 대금 300만원 지급\n2) 온라인 게시물 삭제\n3) 상호 비방 금지"},
  "verification_statement": {"author":"홍길동","subject":"임대차 보증금 수령 사실","body":"2025-08-10 보증금 500만원을 수령하였음."},
  "receipt_simple": {"seller":"갑상사","buyer":"을상사","items":"지게차 타이어 2ea / 120,000\n엔진오일 4L / 80,000","total":"₩320,000"},
  "statement_complaint": {"complainant":"홍길동","accused":"김철수","title":"사기 혐의 고발장","body":"피고발인은..."},
  "business_plan_simple": {"project":"문서자동생성기","overview":"문서 작성 시간을 90% 절감하는 자동화 서비스","market":"자영업자/프리랜서 대상 월간 TAM 50만","strategy":"블로그/티스토리 유입, 무료 3종 체험","bizmodel":"건당 1,500원/월 9,900원 정액","timeline":"3일 MVP→2주 기능보강","finance":"월 고정비 5만원(호스팅) / CAC 1,000원","risk":"법률 템플릿 책임 한계 명시"}
}

out_dir = os.path.join(os.path.dirname(__file__), "..", "samples", "day2")
os.makedirs(out_dir, exist_ok=True)

for tid, payload in SAMPLES.items():
    buf, filename = build_docx(tid, payload)
    out_name = os.path.join(out_dir, f"{tid}_{datetime.now().strftime('%Y%m%d')}.docx")
    with open(out_name, "wb") as f:
        f.write(buf.getvalue())
    print("OK:", out_name)
