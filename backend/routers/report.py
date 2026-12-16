import asyncio

from uuid import UUID
from fastapi import APIRouter, HTTPException
from database.reports import get_report

from pathlib import Path
from fastapi.responses import FileResponse
from services.storage import STORAGE_MODE

BASE_DIR = Path(__file__).resolve().parents[1]

router = APIRouter(
    prefix="/api/reports",
    tags=["Reports"]
)


@router.get("/{report_id}/free")
async def read_free_report(report_id: UUID):

    report = await asyncio.to_thread(
        get_report,
        str(report_id)
    )

    if not report:
        raise HTTPException(
            status_code=404,
            detail="리포트를 찾을 수 없습니다."
        )

    return {
        "report_id": report["id"],
        "audit_id": report["audit_id"],
        "status": report["status"],
        "report": report["free_report"],
        "created_at": report["created_at"]
    }


# ==========================================
# Local Report Download
# ==========================================

@router.get("/download")
async def download_local_report(path: str):

    if STORAGE_MODE != "local":
        raise HTTPException(status_code=404)

    report_dir = (BASE_DIR / "storage" / "reports").resolve()
    file_path = (BASE_DIR / path).resolve()

    if (
        not file_path.is_relative_to(report_dir)
        or file_path.suffix.lower() != ".pdf"
        or not file_path.is_file()
    ):
        raise HTTPException(
            status_code=404,
            detail="리포트 파일을 찾을 수 없습니다."
        )

    return FileResponse(
        path=file_path,
        media_type="application/pdf",
        filename=file_path.name
    )