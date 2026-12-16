"use client";

import Link from "next/link";

import {
  Globe,
  AlertCircle,
  ArrowRight,
  Sparkles,
  Monitor,
  Smartphone,
} from "lucide-react";

import type { AuditResponse } from "@/lib/types";

interface Props {
  audit: AuditResponse;
}

function scoreColor(score: number) {
  if (score >= 90) return "#16a34a";
  if (score >= 50) return "#d97706";
  return "#dc2626";
}

export default function AuditResult({ audit }: Props) {
  const report = audit.report;
  const scores = audit.scores || {};

  const metrics = [
    {
      title: "로딩 속도",
      score: scores.performance,
      description: "사이트가 빠르게 열리나요?",
    },
    {
      title: "검색 최적화",
      score: scores.seo,
      description: "검색에서 잘 발견되나요?",
    },
    {
      title: "접근성",
      score: scores.accessibility,
      description: "누구나 편리하게 이용할 수 있나요?",
    },
    {
      title: "기술 품질",
      score:
        scores.best_practices ??
        scores["best-practices"],
      description: "기술 표준을 잘 지키나요?",
    },
  ];

  const availableScores = metrics
    .map((item) => item.score)
    .filter(
      (score): score is number =>
        typeof score === "number" &&
        Number.isFinite(score) &&
        score >= 0 &&
        score <= 100
    );

  const totalScore = availableScores.length
    ? Math.round(
        availableScores.reduce((a, b) => a + b, 0) /
          availableScores.length
      )
    : null;

  const color =
    totalScore !== null
      ? scoreColor(totalScore)
      : "#94a3b8";

  const verdict =
    totalScore === null
      ? "품질 점수를 확인할 수 없습니다."
      : totalScore >= 90
      ? "기본 품질이 우수한 웹사이트입니다."
      : totalScore >= 50
      ? "일부 개선이 필요한 웹사이트입니다."
      : "우선적인 개선이 필요한 웹사이트입니다.";

  return (
    <main className="report-container">
      <section className="report-heading">
        <span className="eyebrow">WEBSITE AUDIT</span>

        <h1>웹사이트 진단 결과</h1>

        <div className="report-url">
          <Globe size={16} />
          <span>{audit.url}</span>
        </div>

        <div className="report-device">
          {audit.device === "mobile" ? (
            <Smartphone size={15} />
          ) : (
            <Monitor size={15} />
          )}

          {audit.device === "mobile"
            ? "모바일"
            : "데스크톱"}
        </div>
      </section>

      {/* 기본 품질 점수 */}
      <section className="report-card score-section">
        <div
          className="score-ring"
          style={{
            background: `conic-gradient(
              ${color} ${totalScore ?? 0}%,
              #edf0f3 0%
            )`,
          }}
        >
          <div className="score-ring-inner">
            <strong style={{ color }}>
              {totalScore ?? "—"}
            </strong>

            <span>기본 품질 점수</span>
          </div>
        </div>

        <h2>{verdict}</h2>

        <p className="muted">
          측정 가능한 Lighthouse 항목의 평균 점수입니다.
        </p>

        {report?.summary && (
          <p className="report-summary">
            {report.summary}
          </p>
        )}
      </section>

      {/* 진단 지표 */}
      <section className="metric-grid">
        {metrics.map((item) => (
          <div className="metric-card" key={item.title}>
            <span>{item.title}</span>

            <strong
              style={{
                color:
                  item.score == null
                    ? "#94a3b8"
                    : scoreColor(item.score),
              }}
            >
              {item.score ?? "—"}
              {item.score != null && <small>점</small>}
            </strong>

            <div className="metric-track">
              <div
                style={{
                  width: `${Math.max(
                    0,
                    Math.min(100, item.score ?? 0)
                  )}%`,
                  background:
                    item.score == null
                      ? "#94a3b8"
                      : scoreColor(item.score),
                }}
              />
            </div>

            <p>{item.description}</p>
          </div>
        ))}
      </section>

      {/* 주요 문제 */}
      <section className="report-card">
        <h2>우선 개선이 필요한 문제</h2>

        <p className="muted">
          먼저 확인해야 할 주요 문제입니다.
        </p>

        <div className="issue-list">
          {report?.top_issues?.length ? (
            report.top_issues.map((issue, index) => (
              <article
                className="issue-item"
                key={`${issue.title}-${index}`}
              >
                <AlertCircle
                  size={21}
                  className={`priority-${issue.priority}`}
                />

                <div>
                  <span
                    className={`priority-label priority-${issue.priority}`}
                  >
                    {issue.priority === "P1"
                      ? "우선 개선"
                      : issue.priority === "P2"
                      ? "개선 권장"
                      : "추가 개선"}
                  </span>

                  <h3>{issue.title}</h3>

                  <p>{issue.evidence}</p>
                </div>
              </article>
            ))
          ) : (
            <p className="muted">
              표시할 주요 문제 데이터가 없습니다.
            </p>
          )}
        </div>
      </section>

      {/* 유료 리포트 안내 */}
      {audit.report_id && (
        <section className="premium-cta">
          <Sparkles size={24} />

          <h2>
            문제를 발견했다면,
            <br />
            이제 개선할 차례입니다.
          </h2>

          <p>
            상세 AI 분석부터 UX 개선 포인트,
            바로 사용할 수 있는 AI 수정 가이드까지.
          </p>

          <ul>
            <li>상세 문제 분석 및 해결 방법</li>
            <li>화면별 UX 개선 포인트</li>
            <li>AI 코딩 도구용 수정 프롬프트</li>
            <li>전체 개선 Master Prompt</li>
          </ul>

          <Link
            className="primary-button"
            href={`/report/${audit.report_id}`}
          >
            상세 개선 리포트 보기
            <ArrowRight size={18} />
          </Link>
        </section>
      )}
    </main>
  );
}