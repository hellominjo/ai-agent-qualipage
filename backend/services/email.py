import os
import ssl
import smtplib
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo

from pathlib import Path
from html import escape
from email.message import EmailMessage
from email.utils import formataddr, make_msgid
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

SMTP_HOST = os.environ["SMTP_HOST"]
SMTP_PORT = int(os.getenv("SMTP_PORT", "465"))
SMTP_USER = os.environ["SMTP_USER"]
SMTP_PASSWORD = os.environ["SMTP_PASSWORD"]

SMTP_SSL = os.getenv("SMTP_SSL", "true").lower() == "true"

EMAIL_FROM = os.environ["EMAIL_FROM"]
EMAIL_FROM_NAME = os.getenv("EMAIL_FROM_NAME", "QualiPage")

# 공통 SMTP 발송
def send_email(
    email: str,
    subject: str,
    content: str,
    html: str,
    reply_to: str | None = None
) -> dict:

    message = EmailMessage()

    message["Subject"] = subject
    message["From"] = formataddr(
        (EMAIL_FROM_NAME, EMAIL_FROM)
    )
    message["To"] = email
    message["Message-ID"] = make_msgid()

    if reply_to:
        message["Reply-To"] = reply_to   

    message.set_content(content)
    message.add_alternative(html, subtype="html")

    context = ssl.create_default_context()

    if SMTP_SSL:

        with smtplib.SMTP_SSL(
            SMTP_HOST,
            SMTP_PORT,
            context=context,
            timeout=30
        ) as server:

            server.login(SMTP_USER, SMTP_PASSWORD)
            server.send_message(message)

    else:

        with smtplib.SMTP(
            SMTP_HOST,
            SMTP_PORT,
            timeout=30
        ) as server:

            server.ehlo()
            server.starttls(context=context)
            server.ehlo()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.send_message(message)

    return {
        "status": "sent",
        "message_id": message["Message-ID"]
    }

# 진단 리포트 발송
def send_report_email(
    email: str,
    website_url: str,
    audit_type: str,
    download_url: str
) -> dict:

    report_types = {
        "website": "웹사이트",
        "vibe": "바이브 코딩"
    }

    if audit_type not in report_types:
        raise ValueError("Invalid audit type")

    report_name = report_types[audit_type]

    subject = f"[퀄리페이지] {report_name} AI 분석 리포트"

    content = (
        f"요청하신 {report_name} AI 분석 리포트가 준비되었습니다.\n\n"
        f"분석 대상: {website_url}\n"
        f"다운로드: {download_url}"
    )

    html = f"""
    <div style="
        max-width:560px;
        margin:0 auto;
        padding:32px;
        font-family:Arial,sans-serif;
        color:#1e293b;
        line-height:1.7;
    ">
        <h2 style="color:#2563eb;">QualiPage</h2>

        <h2>AI 상세 진단 리포트</h2>

        <p>
            안녕하세요. QualiPage입니다.<br>
            요청하신 AI 상세 진단 리포트를 보내드립니다.
        </p>

        <div style="
            background:#f8fafc;
            padding:20px;
            border-radius:8px;
            margin:24px 0;
        ">
            <strong>진단 대상</strong><br>
            {escape(website_url)}<br><br>

            <strong>리포트 유형</strong><br>
            {escape(report_name)}
        </div>

        <div style="text-align:center;margin:32px 0;">
            <a href="{escape(download_url, quote=True)}"
               style="
                   display:inline-block;
                   padding:14px 32px;
                   background:#2563eb;
                   color:#ffffff;
                   border-radius:8px;
                   text-decoration:none;
                   font-weight:bold;
               ">
                PDF 리포트 다운로드
            </a>
        </div>

        <p style="font-size:13px;color:#64748b;">
            다운로드 링크는 발급일로부터 7일간 유효합니다.
        </p>

        <hr style="border:0;border-top:1px solid #e2e8f0;">

        <p style="font-size:12px;color:#94a3b8;">
            QualiPage | ZEROFOUND STUDIO<br>
            본 메일은 리포트 요청에 따라 자동 발송되었습니다.
        </p>
    </div>
    """

    return send_email(
        email=email,
        subject=subject,
        content=content,
        html=html
    )

# 홈페이지 문의 접수
def send_contact_email(
    category: str,
    name: str,
    email: str,
    message: str,
) -> dict:

    msg = EmailMessage()

    msg["Subject"] = f"[QualiPage] {category} - {name}"
    msg["From"] = EMAIL_FROM
    msg["To"] = EMAIL_FROM
    msg["Reply-To"] = email

    subject = f"[QualiPage] {category} - {name}"

    content = (
        f"새로운 문의가 접수되었습니다.\n\n"
        f"문의 종류: {category}\n"
        f"이름 또는 회사: {name}\n"
        f"이메일: {email}\n\n"
        f"문의 내용:\n{message}"
    )

    html = f"""
    <div style="
        max-width:560px;
        margin:0 auto;
        padding:32px;
        font-family:Arial,sans-serif;
        color:#1e293b;
        line-height:1.7;
    ">
        <h2 style="color:#2563eb;">QualiPage</h2>

        <h2>새로운 문의가 접수되었습니다.</h2>

        <p>
            QualiPage 홈페이지를 통해 문의가 접수되었습니다.<br>
            아래 문의 내용을 확인해 주세요.
        </p>

        <div style="
            background:#f8fafc;
            padding:20px;
            border-radius:8px;
            margin:24px 0;
            overflow-wrap:anywhere;
        ">
            <strong>문의 종류</strong><br>
            {escape(category)}<br><br>

            <strong>이름 또는 회사</strong><br>
            {escape(name)}<br><br>

            <strong>이메일</strong><br>
            {escape(email)}<br><br>

            <strong>문의 내용</strong><br>
            {escape(message).replace(chr(10), "<br>")}
        </div>

        <hr style="border:0;border-top:1px solid #e2e8f0;">

        <p style="font-size:12px;color:#94a3b8;">
            QualiPage | ZEROFOUND STUDIO<br>
            본 메일은 홈페이지 문의 접수에 따라 자동 발송되었습니다.
        </p>
    </div>
    """

    result = send_email(
        email=EMAIL_FROM,
        subject=subject,
        content=content,
        html=html,
        reply_to=email
    )

    return {"status": result["status"]}


# 결제 완료 이메일 발송
def send_payment_email(
    email: str,
    product_code: str,
    order_id: str,
    amount: int,
    paid_at: str,
    buyer_name: str = ""
) -> dict:

    product_names = {
        "report": "AI 상세 진단 리포트",
        "care_monthly": "홈페이지 월간 관리",
        "care_yearly": "홈페이지 연간 관리",
        "fix": "홈페이지 수정 및 개선",
        "optimization": "홈페이지 최적화",
        "build": "맞춤형 홈페이지 제작"
    }

    if product_code not in product_names:
        raise ValueError("Invalid product code")

    product_name = product_names[product_code]
    payment_amount = f"{amount:,}원"

    payment_date = (
        datetime.fromisoformat(paid_at)
        .astimezone(timezone(timedelta(hours=9)))
        .strftime("%Y-%m-%d %H:%M:%S")
    )

    if product_code == "report":
        notice = (
            "AI 상세 진단 리포트 생성이 완료되면 "
            "다운로드 링크를 이메일로 보내드립니다."
        )
    else:
        notice = (
            "구매하신 서비스 일정 및 "
            "상세 이용 방법은 별도로 안내드리도록 하겠습니다."
        )

    subject = "[퀄리페이지] 결제가 완료되었습니다."

    content = (
        f"안녕하세요. {buyer_name}님.\n\n"
        f"결제가 완료되었습니다.\n\n"
        f"구매자: {buyer_name}\n"
        f"이메일: {email}\n"
        f"구매 상품: {product_name}\n"
        f"결제 금액: {payment_amount}\n"
        f"주문번호: {order_id}\n"
        f"결제 일시: {payment_date}\n\n"
        f"{notice}"
    )

    html = f"""
    <div style="
        max-width:560px;
        margin:0 auto;
        padding:32px;
        font-family:Arial,sans-serif;
        color:#1e293b;
        line-height:1.7;
    ">
        <h2 style="color:#2563eb;">QualiPage</h2>

        <h2>결제가 완료되었습니다.</h2>

        <p>
            안녕하세요. {escape(buyer_name)}님. 서비스를 구매해 주셔서 감사합니다. <br />  
            주문하신 상품 정보는 아래와 같습니다.
        </p>

        <div style="
            background:#f8fafc;
            padding:15px;
            border-radius:8px;
            margin:24px 0;
        ">

            <strong>구매자</strong><br>
            {escape(buyer_name)}<br><br>

            <strong>이메일</strong><br>
            {escape(email)}<br><br>

            <strong>구매 상품</strong><br>
            {escape(product_name)}<br><br>

            <strong>결제 금액</strong><br>
            <span style="
                font-size:24px;
                font-weight:bold;
                color:#2563eb;
            ">
                {escape(payment_amount)}
            </span><br><br>

            <strong>주문번호</strong><br>
            {escape(order_id)}<br><br>

            <strong>결제 일시</strong><br>
            {escape(payment_date)}
        </div>

        <h4 style="padding-left:10px">서비스 이용 안내</h4>

        <p  style="padding:5px 0 20px 10px">
            {escape(notice)}
        </p>

        <hr style="border:0;border-top:1px solid #e2e8f0;">

        <p style="font-size:12px;color:#94a3b8;">
            QualiPage | Zerofound.io<br>
            본 메일은 결제 완료에 따라 자동 발송되었습니다.
        </p>
    </div>
    """

    return send_email(
        email=email,
        subject=subject,
        content=content,
        html=html
    )