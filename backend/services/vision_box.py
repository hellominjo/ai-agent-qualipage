import math

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


BASE_DIR = Path(__file__).resolve().parents[1]

SCREENSHOT_DIR = BASE_DIR / "storage" / "screenshots"
OUTPUT_DIR = BASE_DIR / "storage" / "annotations"

BOX_COLOR = "#DC2626"
TEXT_COLOR = "#FFFFFF"

MAX_ISSUES = 3


# ==========================================
# Bounding Box Validation
# ==========================================

def validate_bbox(bbox: dict | None) -> bool:

    if not isinstance(bbox, dict):
        return False

    keys = ["x", "y", "width", "height"]

    for key in keys:

        value = bbox.get(key)

        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
        ):
            return False

    x = bbox["x"]
    y = bbox["y"]
    width = bbox["width"]
    height = bbox["height"]

    return (
        0 <= x <= 1
        and 0 <= y <= 1
        and 0 < width <= 1
        and 0 < height <= 1
        and x + width <= 1.000001
        and y + height <= 1.000001
    )


# ==========================================
# Coordinate Conversion
# ==========================================

def to_pixel_bbox(
    bbox: dict,
    image_width: int,
    image_height: int
):

    if not validate_bbox(bbox):
        return None

    x1 = min(
        image_width - 1,
        round(bbox["x"] * image_width)
    )

    y1 = min(
        image_height - 1,
        round(bbox["y"] * image_height)
    )

    x2 = min(
        image_width - 1,
        round(
            (bbox["x"] + bbox["width"])
            * image_width
        )
    )

    y2 = min(
        image_height - 1,
        round(
            (bbox["y"] + bbox["height"])
            * image_height
        )
    )

    if x2 <= x1 or y2 <= y1:
        return None

    return x1, y1, x2, y2


# ==========================================
# Font
# ==========================================

def get_font(size: int):

    try:
        return ImageFont.truetype(
            "arial.ttf",
            size
        )

    except OSError:
        return ImageFont.load_default()


# ==========================================
# Draw Bounding Box
# ==========================================

def draw_box(
    draw,
    coordinates,
    number: int,
    image_width: int,
    image_height: int
):

    x1, y1, x2, y2 = coordinates

    line_width = max(
        2,
        round(image_width * 0.003)
    )

    radius = max(
        12,
        round(image_width * 0.014)
    )

    radius = min(
        radius,
        (image_width - 1) // 2,
        (image_height - 1) // 2
    )

    font = get_font(max(12, radius))

    # 문제 영역 표시
    draw.rectangle(
        (x1, y1, x2, y2),
        outline=BOX_COLOR,
        width=line_width
    )

    # 번호 위치
    cx = max(
        radius,
        min(x1, image_width - radius - 1)
    )

    cy = max(
        radius,
        min(y1, image_height - radius - 1)
    )

    # 번호 배경
    draw.ellipse(
        (
            cx - radius,
            cy - radius,
            cx + radius,
            cy + radius
        ),
        fill=BOX_COLOR
    )

    # 번호 텍스트
    draw.text(
        (cx, cy),
        str(number),
        fill=TEXT_COLOR,
        font=font,
        anchor="mm"
    )


# ==========================================
# Generate Annotated Image
# ==========================================

def generate_vision_box(
    filename: str,
    issues: list[dict],
    image_id: str | None = None
) -> dict:

    source_path = (
        SCREENSHOT_DIR / filename
    ).resolve()

    if not source_path.is_relative_to(
        SCREENSHOT_DIR.resolve()
    ):
        raise ValueError("Invalid screenshot path")

    if not source_path.is_file():
        raise FileNotFoundError(source_path)

    if source_path.suffix.lower() != ".png":
        raise ValueError("PNG file required")

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path = OUTPUT_DIR / (
        f"{source_path.stem}_annotation.png"
    )

    with Image.open(source_path) as source:
        image = source.convert("RGB")

    draw = ImageDraw.Draw(image)

    image_width, image_height = image.size

    annotations = []
    skipped = []

    # 전체 개선 항목 최대 3개
    for index, issue in enumerate(
        issues[:MAX_ISSUES],
        start=1
    ):

        # 추후 Split 모드 대응
        if (
            image_id is not None
            and issue.get("image_id") != image_id
        ):
            continue

        bbox = issue.get("bounding_box")

        coordinates = to_pixel_bbox(
            bbox,
            image_width,
            image_height
        )

        if coordinates is None:

            skipped.append({
                "number": index,
                "title": issue.get("title"),
                "reason": "invalid_or_missing_bbox"
            })

            continue

        draw_box(
            draw,
            coordinates,
            index,
            image_width,
            image_height
        )

        annotations.append({
            "number": index,
            "title": issue.get("title"),
            "bounding_box": bbox,
            "pixel_box": {
                "x1": coordinates[0],
                "y1": coordinates[1],
                "x2": coordinates[2],
                "y2": coordinates[3]
            }
        })

    # 표시할 좌표가 없는 경우 원본 사용
    if annotations:

        image.save(
            output_path,
            format="PNG"
        )

        annotated_filename = output_path.name

    else:

        annotated_filename = None

    return {
        "source_filename": source_path.name,
        "annotated_filename": annotated_filename,
        "image_width": image_width,
        "image_height": image_height,
        "issue_count": min(len(issues), MAX_ISSUES),
        "annotated_count": len(annotations),
        "annotations": annotations,
        "skipped": skipped
    }