import os
import ssl
import smtplib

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


def send_report_email(
    email: str,
    website_url: str,
    audit_type: str,
    download_url: str
) -> dict:

    report_types = {
        "website": "웹사이트 진단 리포트",
        "vibe": "바이브 코딩 진단 리포트"
    }

    if audit_type not in report_types:
        raise ValueError("Invalid audit type")

    report_name = report_types[audit_type]

    message = EmailMessage()

    message["Subject"] = f"[QualiPage] {report_name} 발송"

    message["From"] = formataddr(
        (EMAIL_FROM_NAME, EMAIL_FROM)
    )

    message["To"] = email
    message["Message-ID"] = make_msgid()

    message.set_content(
        f"요청하신 {report_name}가 준비되었습니다.\n\n"
        f"진단 대상: {website_url}\n"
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

        <h2>진단 리포트가 준비되었습니다.</h2>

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

    msg.set_content(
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

    msg.add_alternative(html, subtype="html")

    with smtplib.SMTP_SSL(
        SMTP_HOST,
        SMTP_PORT,
        timeout=30,
    ) as smtp:
        smtp.login(SMTP_USER, SMTP_PASSWORD)
        smtp.send_message(msg)

    return {"status": "sent"}