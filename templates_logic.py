from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
from io import BytesIO
from datetime import datetime

KOREAN_FONT = "Malgun Gothic"  # Windows 기본. macOS는 Apple SD Gothic Neo, 리눅스는 NanumGothic 설치 권장

def _apply_korean_style(run):
    run.font.name = KOREAN_FONT
    r = run._element
    r.rPr.rFonts.set(qn('w:eastAsia'), KOREAN_FONT)
    run.font.size = Pt(11)

def _h1(doc, text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    _apply_korean_style(run)
    run.bold = True
    run.font.size = Pt(16)

def _p(doc, text, bold=False):
    p = doc.add_paragraph()
    run = p.add_run(text)
    _apply_korean_style(run)
    run.bold = bold

def build_docx(template_id: str, fields: dict):
    doc = Document()

    if template_id == "resume_basic":
        name = fields.get("name", "")
        phone = fields.get("phone", "")
        email = fields.get("email", "")
        address = fields.get("address", "")
        summary = fields.get("summary", "")
        experiences = [s for s in (fields.get("experiences", "").split("\n")) if s.strip()]
        skills = [s.strip() for s in fields.get("skills", "").split(",") if s.strip()]
        education = [s for s in (fields.get("education", "").split("\n")) if s.strip()]

        _h1(doc, "이력서")
        _p(doc, f"이름: {name}")
        _p(doc, f"연락처: {phone}")
        if email: _p(doc, f"이메일: {email}")
        if address: _p(doc, f"주소: {address}")
        if summary:
            _p(doc, "요약 소개", bold=True)
            _p(doc, summary)
        if experiences:
            _p(doc, "경력", bold=True)
            for e in experiences: _p(doc, f"- {e}")
        if skills:
            _p(doc, "보유 스킬", bold=True)
            _p(doc, ", ".join(skills))
        if education:
            _p(doc, "학력", bold=True)
            for e in education: _p(doc, f"- {e}")

        filename = f"resume_{name or 'noname'}.docx"

    elif template_id == "resume_experienced":
        name = fields.get("name", "")
        phone = fields.get("phone", "")
        email = fields.get("email", "")
        summary = fields.get("summary", "")
        achievements = [s for s in (fields.get("achievements", "").split("\n")) if s.strip()]
        experiences = [s for s in (fields.get("experiences", "").split("\n")) if s.strip()]
        skills = [s.strip() for s in fields.get("skills", "").split(",") if s.strip()]

        _h1(doc, "이력서 — 경력형")
        _p(doc, f"이름: {name}")
        _p(doc, f"연락처: {phone}")
        if email: _p(doc, f"이메일: {email}")
        if summary:
            _p(doc, "요약 (성과중심)", bold=True)
            _p(doc, summary)
        if achievements:
            _p(doc, "핵심 성과", bold=True)
            for a in achievements: _p(doc, f"- {a}")
        if experiences:
            _p(doc, "상세 경력", bold=True)
            for e in experiences: _p(doc, f"- {e}")
        if skills:
            _p(doc, "보유 스킬", bold=True)
            _p(doc, ", ".join(skills))

        filename = f"resume_exp_{name or 'noname'}.docx"

    elif template_id == "contract_simple":
        a = fields.get("party_a", "")
        b = fields.get("party_b", "")
        subject = fields.get("subject", "")
        price = fields.get("price", "")
        term = fields.get("term", "")
        etc = fields.get("etc", "")

        _h1(doc, "간단 계약서")
        _p(doc, f"갑(甲): {a}")
        _p(doc, f"을(乙): {b}")
        _p(doc, f"제1조(목적) 본 계약은 '{subject}'에 관한 사항을 정함을 목적으로 한다.")
        _p(doc, f"제2조(대금) 본 계약의 대금은 {price}로 한다.")
        if term:
            _p(doc, f"제3조(기간) 본 계약의 기간은 {term}로 한다.")
        if etc:
            _p(doc, f"제4조(특약) {etc}")
        _p(doc, "본 계약의 성립을 증명하기 위하여, 갑과 을은 아래에 서명한다.")
        _p(doc, "")
        _p(doc, f"작성일: {datetime.now().strftime('%Y-%m-%d')}")
        _p(doc, "")
        _p(doc, f"갑: {a} (서명)")
        _p(doc, f"을: {b} (서명)")

        filename = f"contract_{a or 'A'}_{b or 'B'}.docx"

    elif template_id == "sales_contract":
        seller = fields.get("seller", "")
        buyer = fields.get("buyer", "")
        item = fields.get("item", "")
        price = fields.get("price", "")
        payment = fields.get("payment", "")
        delivery = fields.get("delivery", "")
        warranty = fields.get("warranty", "")
        date = fields.get("date", datetime.now().strftime('%Y-%m-%d'))

        _h1(doc, "매매계약서")
        _p(doc, f"판매자(갑): {seller}")
        _p(doc, f"구매자(을): {buyer}")
        _p(doc, "제1조(목적) 본 계약은 다음 물품에 대한 매매에 관한 사항을 정한다.")
        _p(doc, f"- 물품/장비: {item}")
        _p(doc, f"제2조(대금) 매매대금은 {price}로 한다.")
        if payment: _p(doc, f"제3조(지급조건) {payment}")
        if delivery: _p(doc, f"제4조(인도/인수) {delivery}")
        if warranty: _p(doc, f"제5조(하자담보) {warranty}")
        _p(doc, f"작성일: {date}")
        _p(doc, f"갑: {seller} (서명)  |  을: {buyer} (서명)")

        filename = f"sales_{seller or 'A'}_{buyer or 'B'}.docx"

    elif template_id == "power_of_attorney":
        principal = fields.get("principal", "")
        agent = fields.get("agent", "")
        scope = fields.get("scope", "")
        term = fields.get("term", "")
        date = fields.get("date", datetime.now().strftime('%Y-%m-%d'))

        _h1(doc, "위임장")
        _p(doc, f"위임인: {principal}")
        _p(doc, f"수임인: {agent}")
        _p(doc, f"위임 범위: {scope}")
        if term: _p(doc, f"위임 기간: {term}")
        _p(doc, f"작성일: {date}")
        _p(doc, "위임인 서명: __________   수임인 서명: __________")

        filename = f"poa_{principal or 'P'}_{agent or 'A'}.docx"

    elif template_id == "agreement_settlement":
        a = fields.get("party_a", "")
        b = fields.get("party_b", "")
        terms = [s for s in (fields.get("terms", "").split("\n")) if s.strip()]
        date = fields.get("date", datetime.now().strftime('%Y-%m-%d'))

        _h1(doc, "합의서")
        _p(doc, f"당사자 A: {a}")
        _p(doc, f"당사자 B: {b}")
        _p(doc, "합의 내용", bold=True)
        for t in terms: _p(doc, f"- {t}")
        _p(doc, f"작성일: {date}")
        _p(doc, "A 서명: __________   B 서명: __________")

        filename = f"settlement_{a or 'A'}_{b or 'B'}.docx"

    elif template_id == "verification_statement":
        author = fields.get("author", "")
        subject = fields.get("subject", "")
        body = fields.get("body", "")
        date = fields.get("date", datetime.now().strftime('%Y-%m-%d'))

        _h1(doc, f"사실확인서 — {subject}")
        _p(doc, body)
        _p(doc, "")
        _p(doc, f"작성일: {date}")
        _p(doc, f"작성자: {author} (서명)")

        filename = f"verify_{subject or 'subject'}.docx"

    elif template_id == "receipt_simple":
        seller = fields.get("seller", "")
        buyer = fields.get("buyer", "")
        items = [s for s in (fields.get("items", "").split("\n")) if s.strip()]
        total = fields.get("total", "")
        date = fields.get("date", datetime.now().strftime('%Y-%m-%d'))

        _h1(doc, "영수증/거래명세서")
        _p(doc, f"공급자: {seller}")
        _p(doc, f"공급받는자: {buyer}")
        _p(doc, "품목", bold=True)
        for it in items: _p(doc, f"- {it}")
        _p(doc, f"합계: {total}")
        _p(doc, f"작성일: {date}")

        filename = f"receipt_{seller or 'seller'}_{buyer or 'buyer'}.docx"

    elif template_id == "statement_complaint":
        complainant = fields.get("complainant", "")
        accused = fields.get("accused", "")
        title = fields.get("title", "진술/고발서")
        body = fields.get("body", "")
        date = fields.get("date", datetime.now().strftime('%Y-%m-%d'))

        _h1(doc, title)
        _p(doc, f"고발인: {complainant}")
        if accused:
            _p(doc, f"피고발인: {accused}")
        _p(doc, "")
        _p(doc, body)
        _p(doc, "")
        _p(doc, f"작성일: {date}")
        _p(doc, "서명: __________________")

        filename = f"complaint_{complainant or 'noname'}.docx"

    elif template_id == "business_plan_simple":
        project = fields.get("project", "")
        overview = fields.get("overview", "")
        market = fields.get("market", "")
        strategy = fields.get("strategy", "")
        bizmodel = fields.get("bizmodel", "")
        timeline = fields.get("timeline", "")
        finance = fields.get("finance", "")
        risk = fields.get("risk", "")

        _h1(doc, f"사업계획서 — {project}")
        if overview:
            _p(doc, "Ⅰ. 개요 (문제/해결)", bold=True)
            _p(doc, overview)
        if market:
            _p(doc, "Ⅱ. 시장/고객(규모/타깃)", bold=True)
            _p(doc, market)
        if strategy:
            _p(doc, "Ⅲ. 전략(마케팅/채널)", bold=True)
            _p(doc, strategy)
        if bizmodel:
            _p(doc, "Ⅳ. 수익모델", bold=True)
            _p(doc, bizmodel)
        if timeline:
            _p(doc, "Ⅴ. 로드맵(주요 일정)", bold=True)
            _p(doc, timeline)
        if finance:
            _p(doc, "Ⅵ. 재무 요약(비용/매출 가정)", bold=True)
            _p(doc, finance)
        if risk:
            _p(doc, "Ⅶ. 리스크/대응", bold=True)
            _p(doc, risk)
        _p(doc, "")
        _p(doc, f"작성일: {datetime.now().strftime('%Y-%m-%d')}")

        filename = f"bizplan_{project or 'noname'}.docx"

    else:
        raise ValueError("Unsupported template id")

    buf = BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf, filename
