"""QualiPage storage service."""

import os
import re
import asyncio

from pathlib import Path
from uuid import UUID
from urllib.parse import urlsplit
from datetime import datetime, timezone, timedelta

from dotenv import load_dotenv
from supabase import create_client

from urllib.parse import urlencode

BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_SERVICE_ROLE_KEY = os.environ["SUPABASE_SERVICE_ROLE_KEY"]

REPORT_BUCKET = os.environ["SUPABASE_REPORT_BUCKET"]
SCREENSHOT_BUCKET = os.environ["SUPABASE_SCREENSHOT_BUCKET"]

DOWNLOAD_EXPIRES = int(os.environ["REPORT_DOWNLOAD_EXPIRES"])

SCREENSHOT_DIR = BASE_DIR / "storage" / "screenshots"
ANNOTATION_DIR = BASE_DIR / "storage" / "annotations"
REPORT_DIR = BASE_DIR / "storage" / "reports"

KST = timezone(timedelta(hours=9))

supabase = create_client(
    SUPABASE_URL,
    SUPABASE_SERVICE_ROLE_KEY
)

API_BASE_URL = os.getenv(
    "API_BASE_URL",
    "http://127.0.0.1:8000"
).rstrip("/")

STORAGE_MODE = os.getenv("STORAGE_MODE", "local").strip().lower()

if STORAGE_MODE not in {"local", "supabase"}:
    raise ValueError(f"Invalid STORAGE_MODE: {STORAGE_MODE}")


# ==========================================
# Image Download
# ==========================================

async def download_image(
    storage_path: str,
    filename: str,
    image_type: str = "screenshot"
) -> Path:

    directories = {
        "screenshot": SCREENSHOT_DIR,
        "annotation": ANNOTATION_DIR,
    }

    if image_type not in directories:
        raise ValueError("Invalid image type")

    local_path = (
        directories[image_type] / Path(filename).name
    )

    # Local Mode
    if STORAGE_MODE == "local":

        if not local_path.is_file():
            raise FileNotFoundError(local_path)

        return local_path

    # Supabase Mode
    if not storage_path:
        raise ValueError("Image storage path is missing")

    local_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    def _download():

        data = supabase.storage.from_(
            SCREENSHOT_BUCKET
        ).download(storage_path)

        local_path.write_bytes(data)

    await asyncio.to_thread(_download)

    print(
        f"[STORAGE] Image downloaded: {storage_path}",
        flush=True
    )

    return local_path

# ==========================================
# Screenshot Upload
# ==========================================

async def upload_screenshot(
    audit_id: str,
    browser: dict | None,
    audit_type: str,
    url: str
) -> str | None:

    # 01. Validation
    audit_id = str(UUID(audit_id))

    if audit_type not in {"website", "vibe"}:
        raise ValueError("Invalid audit type")

    if not browser:
        print(
            "[STORAGE] Browser result is empty. Upload skipped.",
            flush=True
        )
        return None

    screenshot = browser.get("screenshot") or {}
    filename = screenshot.get("filename")

    if not filename:
        print(
            "[STORAGE] Screenshot filename is missing. Upload skipped.",
            flush=True
        )
        return None

    # 02. Local Screenshot
    screenshot_path = (
        SCREENSHOT_DIR / Path(filename).name
    )

    if not screenshot_path.is_file():
        raise FileNotFoundError(
            f"Screenshot not found: {screenshot_path}"
        )

    # 03. Domain Name
    hostname = urlsplit(url).hostname or "website"

    hostname = hostname.removeprefix("www.")
    domain_name = hostname.split(".")[0]

    domain_name = re.sub(
        r"[^a-zA-Z0-9-]",
        "-",
        domain_name
    ) or "website"

    # 04. Date / Device
    date_folder = datetime.now(KST).strftime("%Y%m%d")

    device = (
        screenshot.get("device")
        or browser.get("device")
        or "mobile"
    )

    if device not in {"mobile", "desktop"}:
        raise ValueError("Invalid screenshot device")

    short_id = audit_id[:8]

    # 05. Storage Filename
    storage_filename = (
        f"QualiPage_{domain_name}_"
        f"{short_id}_{date_folder}_{device}.png"
    )

    # 06. Storage Path
    storage_path = (
        f"{audit_type}/"
        f"{date_folder}/"
        f"{storage_filename}"
    )
    
    # 07. Local Storage
    if STORAGE_MODE == "local":
        local_path = screenshot_path.relative_to(
            BASE_DIR
        ).as_posix()

        print(
            f"[STORAGE] Local screenshot: {local_path}",
            flush=True
        )

        return local_path

    # 08. Supabase Storage Upload
    def _upload():
        with screenshot_path.open("rb") as file:
            supabase.storage.from_(
                SCREENSHOT_BUCKET
            ).upload(
                path=storage_path,
                file=file,
                file_options={
                    "content-type": "image/png",
                    "upsert": "true"
                }
            )

    await asyncio.to_thread(_upload)

    print(
        f"[STORAGE] Screenshot uploaded: {storage_path}",
        flush=True
    )

    cleanup_local_files(
        screenshot_filename=filename
    )

    return storage_path

# ==========================================
# Screenshot Download
# ==========================================

async def download_screenshot(
    storage_path: str,
    filename: str
) -> Path:

    return await download_image(
        storage_path=storage_path,
        filename=filename,
        image_type="screenshot"
    )

# ==========================================
# Temporary Image Cleanup
# ==========================================

# ==========================================
# Temporary File Cleanup
# ==========================================

# ==========================================
# Temporary File Cleanup
# ==========================================

def cleanup_local_files(
    screenshot_filename: str | None = None,
    annotated_filename: str | None = None,
    report_filename: str | None = None
) -> None:

    if STORAGE_MODE != "supabase":
        return

    targets = [
        (SCREENSHOT_DIR, screenshot_filename),
        (ANNOTATION_DIR, annotated_filename),
        (REPORT_DIR, report_filename),
    ]

    for directory, filename in targets:

        try:

            # 01. 임시 파일 삭제
            if filename:

                file_path = directory / Path(filename).name

                if file_path.is_file():

                    file_path.unlink()

                    print(
                        f"[STORAGE] Local file removed: {file_path}",
                        flush=True
                    )

            # 02. 비어 있는 폴더 삭제
            if directory.is_dir() and not any(directory.iterdir()):

                directory.rmdir()

                print(
                    f"[STORAGE] Local directory removed: {directory}",
                    flush=True
                )

        except OSError as exc:

            print(
                f"[STORAGE] Cleanup failed: {directory} | {exc}",
                flush=True
            )

            
# ==========================================
# Annotation Upload
# ==========================================

async def upload_annotation(
    screenshot_storage_path: str,
    annotated_filename: str
) -> str:

    annotation_path = (
        ANNOTATION_DIR / Path(annotated_filename).name
    )

    if not annotation_path.is_file():
        raise FileNotFoundError(
            f"Annotation not found: {annotation_path}"
        )

    # 01. Local Storage
    if STORAGE_MODE == "local":

        local_path = annotation_path.relative_to(
            BASE_DIR
        ).as_posix()

        print(
            f"[STORAGE] Local annotation: {local_path}",
            flush=True
        )

        return local_path

    # 02. Storage Path
    original_path = Path(screenshot_storage_path)

    storage_path = original_path.with_name(
        f"{original_path.stem}_annotation.png"
    ).as_posix()

    # 03. Supabase Storage Upload
    def _upload():
        with annotation_path.open("rb") as file:
            supabase.storage.from_(
                SCREENSHOT_BUCKET
            ).upload(
                path=storage_path,
                file=file,
                file_options={
                    "content-type": "image/png",
                    "upsert": "true"
                }
            )

    await asyncio.to_thread(_upload)

    print(
        f"[STORAGE] Annotation uploaded: {storage_path}",
        flush=True
    )

    return storage_path

# ==========================================
# PDF Report Upload
# ==========================================

def upload_report(
    report_id: str,
    audit_type: str,
    pdf_path: str | Path
) -> dict:

    # 01. Validation
    report_id = str(UUID(report_id))

    if audit_type not in ("website", "vibe"):
        raise ValueError("Invalid audit type")

    pdf_path = Path(pdf_path).resolve()

    if not pdf_path.is_file():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported")

    # 02. Storage Path
    date_folder = datetime.now(KST).strftime("%Y%m%d")

    storage_path = f"{audit_type}/{date_folder}/{pdf_path.name}"

    # 03. Local Storage
    if STORAGE_MODE == "local":

        local_path = pdf_path.relative_to(
            BASE_DIR
        ).as_posix()

        print(
            f"[STORAGE] Local report: {local_path}",
            flush=True
        )

        return {
            "bucket": None,
            "storage_path": local_path,
            "file_name": pdf_path.name,
            "file_size": pdf_path.stat().st_size
        }

    # 04. Supabase Storage Upload
    with pdf_path.open("rb") as file:

        supabase.storage.from_(REPORT_BUCKET).upload(
            path=storage_path,
            file=file,
            file_options={
                "content-type": "application/pdf",
                "upsert": "true"
            }
        )

    print(
        f"[STORAGE] Report uploaded: {storage_path}",
        flush=True
    )

    return {
        "bucket": REPORT_BUCKET,
        "storage_path": storage_path,
        "file_name": pdf_path.name,
        "file_size": pdf_path.stat().st_size
    }

# ==========================================
# Report Download URL
# ==========================================

def create_download_url(
    storage_path: str,
    expires_in: int = DOWNLOAD_EXPIRES
) -> str:

    # Local Storage
    if STORAGE_MODE == "local":

       params = urlencode({"path": storage_path})

       return f"{API_BASE_URL}/api/reports/download?{params}"

    # Supabase Storage
    response = supabase.storage.from_(
        REPORT_BUCKET
    ).create_signed_url(
        storage_path,
        expires_in
    )

    signed_url = response.get("signedURL")

    if not signed_url:
        raise RuntimeError("Failed to create signed URL")

    return signed_url