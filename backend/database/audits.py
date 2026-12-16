from database.supabase import get_database
from database.reports import get_report_by_audit

async def save_audit(
    audit: dict,
    screenshot_path: str | None = None
):

    db = await get_database()

    payload = {
        "id": audit["audit_id"],
        "url": audit["url"],
        "audit_type": audit["audit_type"],
        "device": audit["device"],
        "status": audit["status"],
        "scores": audit.get("scores", {}),
        "raw_data": audit,
        "screenshot_path": screenshot_path,
        "errors": audit.get("errors", []),
        "created_at": audit["created_at"]
    }

    response = await (
        db.table("audits")
        .insert(payload)
        .execute()
    )

    return response.data[0]


async def get_audit(audit_id: str):

    db = await get_database()

    response = await (
        db.table("audits")
        .select("*")
        .eq("id", audit_id)
        .limit(1)
        .execute()
    )

    return response.data[0] if response.data else None