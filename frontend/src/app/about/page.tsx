"use client";

import Link from "next/link";

import {
  ScanLine,
  ScanSearch,
  LayoutTemplate,
  Sparkles,
  Globe,
  Code2,
  Gauge,
  Search,
  Accessibility,
  ShieldCheck,
  Smartphone,
  Bug,
  Server,
  ImageOff,
  ArrowRight,
} from "lucide-react";

const features = [
  {
    icon: ScanSearch,
    title: "웹 품질 진단",
    description: "사이트 문제를 발견",
  },
  {
    icon: LayoutTemplate,
    title: "UX 개선 제안",
    description: "더 나은 사용자 경험",
  },
  {
    icon: Sparkles,
    title: "AI 수정 가이드",
    description: "문제를 직접 해결",
  },
];

const auditTypes = [
  {
    icon: Globe,
    title: "웹사이트 진단",
    description:
      "홈페이지, 쇼핑몰 등 운영중인 웹사이트의 품질과 UI/UX를 AI로 상세 분석합니다.",
    items: [
      {
        icon: Gauge,
        title: "웹사이트 성능",
        description: "로딩 속도 및 페이지 성능",
      },
      {
        icon: Search,
        title: "검색 최적화 (SEO)",
        description: "검색엔진 노출 환경",
      },
      {
        icon: Accessibility,
        title: "사용자 접근성",
        description: "누구나 이용하기 편한 환경",
      },
      {
        icon: ShieldCheck,
        title: "웹 표준 준수",
        description: "웹 개발 권장 기준",
      },
      {
        icon: Smartphone,
        title: "반응형 화면",
        description: "모바일 화면 및 레이아웃",
      },
      {
        icon: LayoutTemplate,
        title: "UI/UX 개선",
        description: "화면 구성 및 사용자 경험",
      },
    ],
  },
  {
    icon: Code2,
    title: "바이브 코딩 진단",
    description:
      "AI 도구로 제작한 사이트의 오류 및 개선사항, 사용자 이용 오류 등을 분석합니다.",
    items: [
      {
        icon: Bug,
        title: "JavaScript 실행 오류",
        description: "스크립트 및 콘솔 오류",
      },
      {
        icon: Server,
        title: "API 및 네트워크 오류",
        description: "실패한 요청 및 응답 오류",
      },
      {
        icon: ImageOff,
        title: "이미지 및 리소스 오류",
        description: "이미지 로딩 및 요청 실패",
      },
      {
        icon: Smartphone,
        title: "반응형 화면",
        description: "화면 넘침 및 레이아웃 오류",
      },
      {
        icon: Gauge,
        title: "웹사이트 성능",
        description: "페이지 로딩 및 실행 성능",
      },
      {
        icon: LayoutTemplate,
        title: "UI/UX 개선",
        description: "화면 구성 및 사용성 문제",
      },
    ],
  },
];

const steps = [
  {
    title: "웹사이트 주소 입력",
    description:
      "진단 유형과 모바일·데스크톱 환경을 선택하세요.",
  },
  {
    title: "무료 진단 결과 확인",
    description:
      "건강 점수와 주요 개선 사항을 확인하세요.",
  },
  {
    title: "AI 상세 개선 리포트 구매",
    description:
      "맞춤형 UX 개선 제안과 AI 수정 가이드를 받아보세요.",
  },
  {
    title: "PDF 리포트 다운로드",
    description:
      "개선 가이드를 활용해 웹사이트를 개선해보세요.",
  },
];

export default function AboutPage() {
  return (
    <main className="qi-page">

      {/* 01. 서비스 소개 */}
      {/* <section className="qi-hero">

        <span className="qi-eyebrow">
          ABOUT QUALIPAGE
        </span>

        <h1>
          더 나은 웹사이트를 만드는 첫걸음
        </h1>

        <p>
          웹사이트의 문제를 발견하고,
          AI로 개선 방법을 찾아보세요.
        </p>
      </section> */}

      {/* Hero */}
      <section className="qi-page-hero">
        <span className="qi-page-eyebrow">
          ABOUT QUALIPAGE
        </span>

        <h1>
          내 사이트의 가치를 높이는
          <br />
          <span>서비스를 만나보세요.</span>
        </h1>

        <p>
          내가 만든 사이트를 AI로 분석하고
          <br />
          사이트 품질과 사용자 오류까지 개선 방법을 찾아보세요.
        </p>
      </section>


      {/* 02. 핵심 서비스 */}

      <section className="qi-feature-grid">
        {features.map((feature) => {
          const Icon = feature.icon;

          return (
            <div
              key={feature.title}
              className="qi-feature"
            >
              <Icon
                size={32}
                strokeWidth={1.8}
                className="qi-primary-icon"
              />

              <h3>{feature.title}</h3>
              <p>{feature.description}</p>
            </div>
          );
        })}
      </section>

      {/* 03. 진단 유형 및 세부 항목 */}

      <section className="qi-section">
        <div className="qi-section-heading">
          <h2>어떤 항목을 진단하나요?</h2>

          <p>
            웹사이트의 목적과 개발 환경에 맞는
            진단을 제공합니다.
          </p>
        </div>

        <div className="qi-two-column">
          {auditTypes.map((audit) => {
            const AuditIcon = audit.icon;

            return (
              <article
                key={audit.title}
                className="qi-type-card"
              >
                <AuditIcon
                  size={30}
                  strokeWidth={1.8}
                  className="qi-primary-icon"
                />

                <h3>{audit.title}</h3>

                <p>{audit.description}</p>

                <div className="qi-audit-divider" />

                <h4 className="qi-audit-label">
                  주요 진단 항목
                </h4>

                <div className="qi-audit-items">
                  {audit.items.map((item) => {
                    const Icon = item.icon;

                    return (
                      <div
                        key={item.title}
                        className="qi-audit-item"
                      >
                        <Icon
                          size={20}
                          strokeWidth={1.8}
                          className="qi-primary-icon"
                        />

                        <div className="qi-audit-content">
                          <h5>{item.title}</h5>

                          <p>{item.description}</p>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </article>
            );
          })}
        </div>
      </section>

      {/* 04. 이용 방법 */}

      <section className="qi-section">
        <div className="qi-section-heading">
          <h2>사이트 이용 방법</h2>
          <p>간단하게 4단계로 시작해 보세요.</p>
        </div>

        <div className="qi-steps">
          {steps.map((step, index) => (
            <div
              key={step.title}
              className="qi-step"
            >
              <span className="qi-step-number">
                {String(index + 1).padStart(2, "0")}
              </span>

              <div>
                <h3>{step.title}</h3>
                <p>{step.description}</p>
              </div>
            </div>
          ))}
        </div>

        {/* 05. 무료 진단 시작하기 */}
        <div className="qi-about-action">
          <Link
            href="/"
            className="qi-primary-button"
          >
            무료 진단 시작하기
            <ArrowRight size={18} />
          </Link>
        </div>
      </section>

    </main>
  );
}