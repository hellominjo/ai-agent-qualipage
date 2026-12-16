"use client";

import { useState } from "react";
import Link from "next/link";
import Image from "next/image";

import {
  Globe,
  Code2,
  Check,
  Minus,
  ArrowRight,
  FileText,
} from "lucide-react";

import ReportSample from "@/components/report/ReportSample";

type AuditType = "website" | "vibe";

const REPORTS = [
  {
    id: "website" as const,
    icon: Globe,
    image: "/images/website-report-preview.webp",
    en: "Website Audit",
    title: "웹사이트 진단 리포트",
    description:
      "홈페이지의 전반적인 품질과 개선이 필요한 영역을 분석합니다.",
    features: [
      "웹사이트 종합 분석",
      "성능 및 페이지 로딩 속도",
      "검색 엔진 최적화 (SEO)",
      "웹 접근성 및 사용자 경험",
      "AI 프롬프트 가이드",
    ],
  },
  {
    id: "vibe" as const,
    icon: Code2,
    image: "/images/vibe-report-preview.webp",
    en: "Vibe Coding Audit",
    title: "바이브코딩 진단 리포트",
    description:
      "AI로 개발한 서비스의 기능, 오류 및 기술적 품질을 분석합니다.",
    features: [
      "바이브 코딩 사이트 종합 분석",
      "기능 동작 및 실행 오류",
      "API 및 네트워크 상태",
      "반응형 및 보안 점검",
       "AI 프롬프트 가이드",
    ],
  },
];

const COMPARISON = [
  { label: "종합 품질 분석", website: true, vibe: true },
  { label: "성능 및 로딩 속도", website: true, vibe: true },
  { label: "검색 엔진 최적화", website: true, vibe: false },
  { label: "웹 접근성 분석", website: true, vibe: false },
  { label: "사용자 경험 분석", website: true, vibe: true },
  { label: "기능 및 실행 오류 분석", website: false, vibe: true },
  { label: "API 및 네트워크 분석", website: false, vibe: true },
  { label: "보안 상태 점검", website: false, vibe: true },
  { label: "상세 PDF 리포트", website: true, vibe: true },
  { label: "AI 기반 개선 가이드", website: true, vibe: true },
];

export default function SamplesPage() {
  const [sampleOpen, setSampleOpen] = useState(false);
  const [auditType, setAuditType] =
    useState<AuditType>("website");

  const openSample = (type: AuditType) => {
    setAuditType(type);
    setSampleOpen(true);
  };

  return (
    <main className="qp-sample">

      {/* Page Title */}
      <section className="qp-sample-hero">
        <span className="qp-sample-eyebrow">
          SAMPLE REPORT
        </span>

        <h1>
          더 나은 웹사이트를 위한
          <br />
          <span>AI 진단 리포트를 만나보세요.</span>
        </h1>

        <p>
          웹사이트의 품질부터 기능, 오류, 사용성까지
          <br />
          QualiPage의 AI 진단 리포트를 만나 보세요.
        </p>
      </section>

      <div className="qp-sample-content">

        {/* Report Cards */}
        <section className="qp-sample-grid">
          {REPORTS.map((report) => {
            const Icon = report.icon;

            return (
              <article
                key={report.id}
                className="qp-sample-card"
              >
                <div className="qp-sample-card-icon">
                  <Icon size={24} />
                </div>

                <span className="qp-sample-card-en">
                  {report.en}
                </span>

                <h2>{report.title}</h2>

                <p className="qp-sample-card-description">
                  {report.description}
                </p>


                {/* Report Preview */}
                <button
                type="button"
                className="qp-report-preview"
                onClick={() => openSample(report.id)}
                aria-label={`${report.title} 미리보기`}
                >
                   <Image
                        src={report.image}
                        alt={`${report.title} 미리보기`}
                        fill
                        loading="eager"
                        unoptimized
                        className="qp-report-preview-image"
                    />
                   <span className="qp-sample-preview-label">
                    PDF REPORT
                  </span>
                </button>              

                <button
                  type="button"
                  className="qp-sample-button"
                  onClick={() => openSample(report.id)}
                >
                  샘플 리포트 보기
                  <ArrowRight size={17} />
                </button>

                <div className="qp-sample-divider" />

                <h3>주요 리포트 제공 항목</h3>

                <ul className="qp-sample-features">
                  {report.features.map((feature) => (
                    <li key={feature}>
                      <Check size={16} />
                      <span>{feature}</span>
                    </li>
                  ))}
                </ul>
              </article>
            );
          })}
        </section>

        {/* Comparison */}
        <section className="qp-sample-comparison">
          <div className="qp-sample-section-title">
            <h2>리포트 제공 항목 비교</h2>
            <p>
              웹사이트의 목적에 맞는 진단 리포트를 선택하세요.
            </p>
          </div>

          <div className="qp-sample-table-wrapper">
            <table className="qp-sample-table">
              <thead>
                <tr>
                  <th scope="col">진단 항목</th>
                  <th scope="col">웹사이트 진단</th>
                  <th scope="col">바이브코딩 진단</th>
                </tr>
              </thead>

              <tbody>
                {COMPARISON.map((item) => (
                  <tr key={item.label}>
                    <th scope="row">{item.label}</th>

                    <td>
                      {item.website ? (
                        <Check
                          className="qp-sample-check"
                          size={18}
                          aria-label="제공"
                        />
                      ) : (
                        <Minus
                          className="qp-sample-minus"
                          size={16}
                          aria-label="미제공"
                        />
                      )}
                    </td>

                    <td>
                      {item.vibe ? (
                        <Check
                          className="qp-sample-check"
                          size={18}
                          aria-label="제공"
                        />
                      ) : (
                        <Minus
                          className="qp-sample-minus"
                          size={16}
                          aria-label="미제공"
                        />
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        {/* CTA */}
        <section className="qp-sample-cta">
          <h2>내 웹사이트도 진단해 보세요.</h2>

          <p>
            홈페이지 주소만 입력하면 무료로 품질을 확인할 수 있습니다.
          </p>

          <Link href="/" className="qp-sample-cta-button">
            무료 진단 시작하기
            <ArrowRight size={18} />
          </Link>
        </section>

      </div>

      {/* Existing Report Sample Modal */}
      <ReportSample
        open={sampleOpen}
        auditType={auditType}
        onClose={() => setSampleOpen(false)}
      />

    </main>
  );
}