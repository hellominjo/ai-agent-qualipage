from urllib.parse import urlparse
from datetime import datetime, timezone, timedelta


def generate_file_key(url, report_id, generated_at):

    domain = urlparse(url).hostname or "unknown"
    domain = domain.removeprefix("www.").split(".")[0]

    short_id = report_id[:8]

    date = datetime.fromisoformat(
        generated_at.replace("Z", "+00:00")
    ).astimezone(
        timezone(timedelta(hours=9))
    ).strftime("%Y%m%d")

    return f"{domain}_{short_id}_{date}"