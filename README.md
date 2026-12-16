# QualiPage - AI Website Diagnostic Agent

**Diagnose. Discover. Improve.**

AI 기반 웹사이트 진단 및 품질 개선 서비스입니다. 웹사이트 URL을 입력하면 성능, 접근성, SEO, 사용자 경험 등을 분석하고 개선 가이드를 제공합니다.

## 주요 기능

- **웹사이트 진단**: 성능, 접근성, SEO, 웹 표준 및 UX 분석
- **바이브코딩 진단**: 기능 오류, API, 콘솔 오류 및 반응형 UI 점검
- **AI 상세 분석**: Vision 기반 화면 분석 및 개선 가이드 제공
- **PDF 리포트**: 진단 결과, 개선 우선순위 및 화면 Annotation 제공
- **주문 및 발송**: 리포트 생성 상태 확인, 다운로드 및 이메일 발송

## 기술 스택

| 영역 | 기술 |
| --- | --- |
| Frontend | Next.js, TypeScript |
| Backend | Python, FastAPI |
| Diagnostics | Google PageSpeed Insights, Playwright |
| AI | LLM, Vision |
| Database & Storage | Supabase |
| Deployment (예정) | Google Cloud Run, Vercel |

## 서비스 흐름

```text
URL 입력 → 무료 진단 → 상세 리포트 신청
→ AI 분석 → PDF 생성 → 이메일 발송 및 다운로드
```

## 프로젝트 구조

```text
ai-qualipage/
├── backend/
│   ├── routers/       # API endpoints
│   ├── services/      # 진단, AI 분석, PDF, 이메일
│   ├── database/      # 데이터베이스 연동
│   ├── prompts/       # AI 분석 프롬프트
│   ├── test/          # 기능 및 통합 테스트
│   └── main.py
└── frontend/
    ├── public/
    └── src/
        ├── app/       # 서비스 페이지
        └── lib/       # API 및 공통 설정
```

## 로컬 실행

### Backend

```bash
cd backend
pip install -r requirements.txt
python -m playwright install chromium
python run.py
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Backend는 `.env`, Frontend는 `.env.local`에 환경변수를 설정합니다. API 키, Supabase 인증 정보 및 SMTP 비밀번호는 Git에 커밋하지 않습니다.

## 개발 현황

- [x] 무료 진단 및 AI 상세 리포트
- [x] PDF 생성, 주문 및 이메일 발송
- [ ] 운영 환경 통합 테스트 및 보안 검증
- [ ] Cloud Run 및 Vercel 배포
- [ ] PayApp 결제 연동
- [ ] OpenClaw 기반 고객 발굴 자동화
- [ ] 홈페이지 정기 관리 및 월간 리포트

---

© 2026 Zerofound Studio. All rights reserved.
