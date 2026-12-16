FROM python:3.12-slim

# 01. Environment
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PLAYWRIGHT_BROWSERS_PATH=/ms-playwright \
    TZ=Asia/Seoul \
    PORT=8080

WORKDIR /app

# 02. System Packages / Korean Fonts
RUN apt-get update && apt-get install -y --no-install-recommends \
    libatomic1 \
    fonts-noto-cjk \
    fonts-noto-color-emoji \
    fonts-liberation \
    fontconfig \
    tzdata \
    && fc-cache -fv \
    && rm -rf /var/lib/apt/lists/*

# 03. Python Dependencies
COPY requirements.txt .

RUN pip install --upgrade pip \
    && pip install -r requirements.txt

# 04. Playwright Chromium
RUN python -m playwright install --with-deps chromium \
    && rm -rf /var/lib/apt/lists/*

# 05. Application
COPY . .

# 06. Non-root User
RUN useradd --create-home appuser \
    && chown -R appuser:appuser /app /ms-playwright

USER appuser

# 07. Cloud Run Port
EXPOSE 8080

# 08. Start Server
CMD ["sh", "-c", "exec uvicorn main:app --host 0.0.0.0 --port ${PORT:-8080} --workers 1"]