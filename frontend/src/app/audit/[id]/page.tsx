"use client";

import { Suspense, useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { getAudit } from "@/lib/api";

import Link from "next/link";

import ReportSample from "@/components/report/ReportSample";
import { SERVICE_PRICES } from "@/lib/types";

const IS_VALID_REPORT_PRICE =
  Number.isSafeInteger(SERVICE_PRICES.report) && SERVICE_PRICES.report > 0;

import {
  Gauge,
  Search,
  Accessibility,
  ShieldCheck,
  AlertTriangle,
  ChevronDown,
  ChevronRight,
  ArrowRight,
  Sparkles,
  ClipboardList,
  LayoutTemplate,
  Code2,
  ListChecks,
  Lock,
  LoaderCircle,
  Smartphone,
  Globe,
  ExternalLink,
  Monitor,
  Activity,
  Network,
  MousePointerClick,
  CircleCheck,
  CircleAlert,
  MinusCircle,
  Info,
} from "lucide-react";


type AuditIssue = {
  category?: string;
  priority?: string;
  title: string;
  evidence?: string;
  description?: string;
  user_title?: string;
  user_impact?: string;
};

type AuditType = "website" | "vibe";

type MeasurementStatus =
  | "measured"
  | "partial"
  | "unmeasured";

type VibeCategory =
  | "runtime"
  | "network"
  | "functionality"
  | "responsive"
  | "performance"
  | "security";

interface CategoryResult {
  status: MeasurementStatus;
  score: number | null;
  observed_score?: number | null;
}

type AuditResult = {
  audit_id: string;
  report_id: string | null;
  url: string;
  device: "mobile" | "desktop";
  audit_type?: AuditType;
  status: string;
  report_status?: string;

  scores: Record<string, number | null>;

  report: {
    audit_type?: AuditType;

    summary?: string;

    health_score?: number | null;

    observed_health_score?: number | null;

    coverage?: number;

    scores?: Record<string, number | null>;

    pagespeed_scores?: Record<
      string,
      number | null
    >;

    measured_categories?: VibeCategory[];

    partial_categories?: VibeCategory[];

    unmeasured_categories?: VibeCategory[];

    categories?: Partial<
      Record<VibeCategory, CategoryResult>
    >;

    issue_count?: number;

    top_issues?: AuditIssue[];

    metrics?: {
      page_errors?: number | null;
      api_errors?: number | null;
      horizontal_overflow?: boolean | null;
      broken_images?: number | null;
    };
  } | null;
};

const premiumFeatures = [
  {
    icon: ClipboardList,
    title: "전체 문제 상세 분석",
    description: "문제 발생 원인과 우선순위 확인",
  },
  {
    icon: LayoutTemplate,
    title: "맞춤형 UX 개선 제안",
    description: "실제 웹사이트 화면을 기반으로 디자인 및 사용성 개선",
  },
  {
    icon: Code2,
    title: "AI 수정 가이드",
    description: "ChatGPT, Cursor, Claude 등에 바로 활용할 수정 프롬프트",
  },
  {
    icon: ListChecks,
    title: "단계별 개선 계획",
    description: "무엇부터 수정해야 하는지 실행 순서 제공",
  },
];

const scoreItems = [
  {
    key: "performance",
    icon: Gauge,
    title: "사이트 속도",
    description: "페이지 로딩 성능",
  },
  {
    key: "seo",
    icon: Search,
    title: "검색 최적화",
    description: "검색엔진 노출 환경",
  },
  {
    key: "accessibility",
    icon: Accessibility,
    title: "사용자 접근성",
    description: "누구나 이용하기 편한 환경",
  },
  {
    key: "best-practices",
    icon: ShieldCheck,
    title: "웹 표준 준수",
    description: "웹 개발 권장 기준",
  },
];

const VIBE_SCORE_ITEMS = [
  {
    key: "runtime",
    title: "서비스 안정성",
    icon: Activity,
    description: "서비스 실행 및 오류 상태",
  },
  {
    key: "network",
    title: "API 및 네트워크",
    icon: Network,
    description: "API 연결 및 응답 상태",
  },
  {
    key: "functionality",
    title: "기능 정상 작동",
    icon: MousePointerClick,
    description: "버튼 및 주요 기능 작동",
  },
  {
    key: "responsive",
    title: "반응형 화면",
    icon: Smartphone,
    description: "화면 크기 및 레이아웃",
  },
  {
    key: "performance",
    title: "웹사이트 성능",
    icon: Gauge,
    description: "페이지 로딩 및 실행 성능",
  },
  {
    key: "security",
    title: "기본 보안 설정",
    icon: ShieldCheck,
    description: "HTTPS 및 기본 보안 정책",
  },
] as const;

function getScoreColor(score: number | undefined) {
  if (score === undefined) return "#94a3b8";
  if (score >= 90) return "#16a34a";
  if (score >= 50) return "#d97706";
  return "#dc2626";
}

/* 점수 처리 방식 */

function normalizeScore(
  value: unknown
): number | undefined {

  if (
    typeof value !== "number" ||
    !Number.isFinite(value)
  ) {
    return undefined;
  }

  return Math.max(
    0,
    Math.min(100, Math.round(value))
  );
}



function getScore(
  scores: Record<string, number | null>,
  key: string
): number | undefined {

  const value =
    scores[key] ??
    scores[key.replaceAll("-", "_")];

  return normalizeScore(value);
}

function getAuditType(
  audit: AuditResult
): AuditType {

  return (
    audit.audit_type ??
    audit.report?.audit_type ??
    "website"
  );
}

function getHealthScore(
  audit: AuditResult
): number | undefined {

  const providedScore = normalizeScore(
    audit.report?.health_score
  );

  if (providedScore !== undefined) {
    return providedScore;
  }

  // Vibe Coding: 측정 완료 영역의 참고 점수
  if (getAuditType(audit) === "vibe") {

    return normalizeScore(
      audit.report?.observed_health_score
    );
  }

  // Website: 기존 4개 항목 평균 유지
  const scores =
    audit.report?.scores ?? audit.scores;

  const values = scoreItems.map((item) =>
    getScore(scores, item.key)
  );

  if (
    values.some(
      (value) => value === undefined
    )
  ) {
    return undefined;
  }

  return Math.round(
    values.reduce<number>(
      (sum, value) => sum + (value ?? 0),
      0
    ) / values.length
  );
}

/* Vibe Coding */
function getVibeCategoryStatus(
  audit: AuditResult,
  key: VibeCategory
): MeasurementStatus {

  const category =
    audit.report?.categories?.[key];

  if (category?.status === "partial") {
    return "partial";
  }

  if (category?.status === "unmeasured") {
    return "unmeasured";
  }

  const scores =
    audit.report?.scores ?? audit.scores;

  const score = normalizeScore(
    category ? category.score : scores[key]
  );

  if (category?.status === "measured") {
    return score !== undefined
      ? "measured"
      : "unmeasured";
  }

  if (
    audit.report?.partial_categories?.includes(key)
  ) {
    return "partial";
  }

  if (
    audit.report?.unmeasured_categories?.includes(key)
  ) {
    return "unmeasured";
  }

  if (
    audit.report?.measured_categories?.includes(key)
    && score !== undefined
  ) {
    return "measured";
  }

  return "unmeasured";
}


function getMeasurementSummary(
  audit: AuditResult
) {

  const completedCount =
    VIBE_SCORE_ITEMS.filter(
      (item) =>
        getVibeCategoryStatus(
          audit,
          item.key
        ) === "measured"
    ).length;

  const totalCount =
    VIBE_SCORE_ITEMS.length;

  return {
    completedCount,
    pendingCount:
      totalCount - completedCount,
    totalCount,
  };
}


function getHealthMessage(
  score: number | undefined,
  isPartial: boolean = false
) {

  if (score === undefined) {
    return "수집된 진단 결과를 확인해 주세요.";
  }

  if (isPartial) {

    if (score >= 90) {
      return "사이트의 품질이 양호해요";
    }

    if (score >= 50) {
      return "측정된 영역에 개선이 필요해요";
    }

    return "우선 개선이 필요한 문제가 있어요";
  }

  if (score >= 90) {
    return "웹사이트의 품질이 양호합니다.";
  }

  if (score >= 50) {
    return "개선이 필요한 웹사이트입니다.";
  }

  return "우선 개선이 필요한 웹사이트입니다.";
}


function getHealthDescription(
  score: number | undefined,
  isPartial: boolean = false
) {

  if (score === undefined) {
    return (
      "수집된 진단 데이터를 기반으로 " +
      "주요 문제를 확인해 주세요."
    );
  }

  if (isPartial) {
    return "일부 기능은 추가로 확인이 필요해요.";
  }

  if (score >= 90) {
    return (
      "전반적으로 양호하며 조금만 개선하면 " +
      "더 좋은 웹사이트가 될 수 있어요."
    );
  }

  if (score >= 50) {
    return (
      "몇 가지 문제만 개선하면 " +
      "더 나은 서비스를 제공할 수 있어요"
    );
  }

  return (
    "사이트 이용에 영향을 줄 수 있는 " +
    "문제를 먼저 확인해 주세요."
  );
}

/* =========================
   Diagnostic Score
========================= */

function HealthScore({
  score,
  isVibe = false,
  isPartial = false,
  completedCount = 0,
  pendingCount = 0,
}: {
  score: number | undefined;
  isVibe?: boolean;
  isPartial?: boolean;
  completedCount?: number;
  pendingCount?: number;
}) {
 const radius = 67;

  const circumference =
    2 * Math.PI * radius;

  const offset =
    circumference * (1 - (score ?? 0) / 100);

  const color = getScoreColor(score);

  const scoreLabel =
    isPartial && score !== undefined
      ? "진단 점수*"
      : "진단 점수";

  return (
    <section className="qa-health">

      {/* 원형 진단 점수 */}

      <div className="qa-health-chart">

        <svg
          viewBox="0 0 160 160"
          role="img"
          aria-label={
            score === undefined
              ? "진단 점수 미산정"
              : `${scoreLabel} ${score}점`
          }
        >

          <circle
            cx="80"
            cy="80"
            r={radius}
            fill="none"
            stroke="#e2e8f0"
            strokeWidth="10"
          />

          {score !== undefined && score > 0 && (
            <circle
              cx="80"
              cy="80"
              r={radius}
              fill="none"
              stroke={color}
              strokeWidth="10"
              strokeLinecap="round"
              strokeDasharray={circumference}
              strokeDashoffset={offset}
              transform="rotate(-90 80 80)"
              className="qa-health-progress"
            />
          )}

        </svg>

        <div className="qa-health-value">

          <strong>{score ?? "—"}</strong>

          <span>{scoreLabel}</span>

        </div>

      </div>

      {/* 종합 진단 메시지 */}

      <div className="qa-health-summary">

        <h2>
          {getHealthMessage(score, isPartial)}
        </h2>

        <p className="qa-health-description">

          {getHealthDescription(
            score,
            isPartial
          )}

        </p>

        {/* Vibe 진단 현황 */}

        {isVibe && (

          <div className="qa-measurement-status">

            <span className="qa-measurement-item">

              <CircleCheck
                size={15}
                className="qa-measurement-completed"
                aria-hidden="true"
              />

              <span>
                {completedCount}개 항목 진단 완료
              </span>

            </span>

            {pendingCount > 0 && (

              <>

                <span
                  className="qa-measurement-divider"
                  aria-hidden="true"
                >
                  ·
                </span>

                <span
                  className={
                    "qa-measurement-item " +
                    "qa-measurement-pending"
                  }
                >

                  <Info
                    size={15}
                    aria-hidden="true"
                  />

                  <span>
                    {pendingCount}개 확인 필요
                  </span>

                </span>

              </>

            )}

          </div>

        )}

        {/* 부분 측정 안내 */}

        {isPartial && score !== undefined && (

          <p className="qa-measurement-note">
            * 측정 완료된 영역을 기준으로
            산정한 점수입니다.
          </p>

        )}

      </div>

    </section>
  );
}

/* =========================
   Audit Score Card
========================= */

function ScoreCard({
  icon: Icon,
  title,
  description,
  score,
  status,
}: {
  icon: typeof Gauge;
  title: string;
  description: string;
  score: number | undefined;
  status?: MeasurementStatus;
}) {

  const color = getScoreColor(score);

  const isPartial =
    status === "partial";

  const isUnmeasured =
    !isPartial &&
    (status === "unmeasured" || score === undefined);

  const isPending =
    isPartial || isUnmeasured;

  return (

    <div className="qa-score-card">

      {/* 평가 항목 제목 */}

      <div className="qa-score-label">

        <Icon size={17} />

        <span>{title}</span>

      </div>

      {/* 부분 측정 또는 미측정 */}

      {isPending ? (

        <>

          <div className="qa-score-pending">

            {isPartial ? (

              <CircleAlert
                size={22}
                strokeWidth={2}
                className="qa-score-pending-icon"
                aria-hidden="true"
              />

            ) : (

              <MinusCircle
                size={22}
                strokeWidth={2}
                className={
                  "qa-score-pending-icon " +
                  "qa-score-unmeasured-icon"
                }
                aria-hidden="true"
              />

            )}

            <strong
              className="qa-score-pending-label"
            >
              {isPartial
                ? "확인 필요"
                : "미측정"}
            </strong>

          </div>

          <p
            className="qa-score-pending-description"
          >
            {isPartial
              ? "일부 기능 검증불가"
              : "진단 데이터 없음"}
          </p>

        </>

      ) : (

        <>

          {/* 기존 점수 표시 */}

          <div className="qa-score-value">

            <strong style={{ color }}>
              {score ?? "—"}
            </strong>

            <span>/ 100</span>

          </div>

          {/* 기존 점수 그래프 */}

          <div className="qa-score-track">

            <div
              className="qa-score-fill"
              style={{
                width: `${score ?? 0}%`,
                backgroundColor: color,
              }}
            />

          </div>

          <p className="qa-score-description">

            {score === undefined
              ? "진단 데이터 없음"
              : description}

          </p>

        </>

      )}

    </div>

  );
}


/* =========================
   Vibe Coding Score Grid
========================= */

function VibeScoreGrid({
  audit,
}: {
  audit: AuditResult;
}) {

  const scores =
    audit.report?.scores ?? audit.scores;

  return (

    <div className="qa-score-grid">

      {VIBE_SCORE_ITEMS.map((item) => {

        const category =
          audit.report?.categories?.[item.key];

        const status =
          getVibeCategoryStatus(
            audit,
            item.key
          );

        const score =
          status === "measured"
            ? normalizeScore(
                category
                  ? category.score
                  : scores[item.key]
              )
            : undefined;

        return (

          <ScoreCard
            key={item.key}
            icon={item.icon}
            title={item.title}
            description={item.description}
            score={score}
            status={status}
          />

        );

      })}

    </div>

  );
}

/* =========================
   Issue Accordion
========================= */

function IssueList({
  issues,
}: {
  issues: AuditIssue[];
}) {
  const [opened, setOpened] =
    useState<number | null>(null);

  return (
    <section className="qa-issues">
      <div className="qa-section-heading">
        <h2>가장 먼저 확인할 문제</h2>
        <p>
          고객의 웹사이트 이용에 영향을 줄 수 있는
          주요 문제입니다.
        </p>
      </div>

      <div className="qa-issue-list">
        {issues.length === 0 && (
          <div className="qa-empty">
            표시할 주요 문제 데이터가 없습니다.
          </div>
        )}

        {issues.slice(0, 3).map((issue, index) => {
          const isOpen = opened === index;
          const isCritical = issue.priority === "P1";

          return (
            <div
              className="qa-issue-item"
              key={`${issue.title}-${index}`}
            >
              <button
                type="button"
                className="qa-issue-trigger"
                aria-expanded={isOpen}
                aria-controls={`qa-issue-${index}`}
                onClick={() =>
                  setOpened(isOpen ? null : index)
                }
              >
                <div
                  className={`qa-issue-icon ${
                    isCritical ? "critical" : "warning"
                  }`}
                >
                  <AlertTriangle size={19} />
                </div>

                <div className="qa-issue-content">
                  <h3>
                    {issue.user_title || issue.title}
                  </h3>

                  {issue.evidence && (
                    <p>{issue.evidence}</p>
                  )}
                </div>

                <ChevronDown
                  size={18}
                  className={`qa-issue-chevron ${
                    isOpen ? "open" : ""
                  }`}
                />
              </button>

              {isOpen && (
                <div
                  id={`qa-issue-${index}`}
                  className="qa-issue-detail"
                >
                  {(issue.user_impact ||
                    issue.description) && (
                    <>
                      <h4>
                        사용자에게 어떤 영향이 있나요?
                      </h4>

                      <p>
                        {issue.user_impact ||
                          issue.description}
                      </p>
                    </>
                  )}

                  {issue.evidence && (
                    <>
                      <h4>진단 근거</h4>
                      <p>{issue.evidence}</p>
                    </>
                  )}

                  <div className="qa-issue-locked">
                    <Lock size={14} />
                    <span>
                      구체적인 해결 방법은 <b>AI 상세 리포트</b>를 확인해주세요.
                    </span>
                  </div>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </section>
  );
}

/* =========================
   Premium Report CTA
========================= */

function PremiumCTA({
  reportId,
  auditStatus,
  auditType,
}: {
  reportId?: string | null;
  auditStatus: string;
  auditType: AuditType;
}) {
  
  const [sampleOpen, setSampleOpen] = useState(false);

  const canPurchase =
    Boolean(reportId) &&
    auditStatus === "completed" &&
    IS_VALID_REPORT_PRICE;
  return (
    <section className="qa-premium">
      <div className="qa-premium-label">
        <Sparkles size={20} />
        <span>AI 상세 리포트</span>
      </div>

      <h2>
        문제를 찾았다면,
        이제 해결할 차례입니다.
      </h2>

      <p className="qa-premium-description">
        무엇을 어떻게 수정해야 할지 AI가 분석하고
        구체적인 개선 방법을 제안합니다.
      </p>

      <div className="qa-premium-features">
        {premiumFeatures.map((feature) => {
          const Icon = feature.icon;

          return (
            <div
              className="qa-premium-feature"
              key={feature.title}
            >
              <div className="qa-premium-feature-icon">
                <Icon size={20} />
              </div>

              <div className="qa-premium-feature-content">
                <h3>{feature.title}</h3>
                <p>{feature.description}</p>
              </div>

              <Lock
                size={15}
                className="qa-lock-icon"
              />
            </div>
          );
        })}
      </div>

      <div className="qa-premium-divider" />

      <div className="qa-price-row">
        <div className="qa-price">
          <span>1회 구매 · 추가 구독 없음</span>

         <div className="qa-promotion-price">
          <strong className="qa-original-price">
            {IS_VALID_REPORT_PRICE
              ? `${SERVICE_PRICES.report.toLocaleString("ko-KR")}원`
              : "가격 확인 중"}           
          </strong>          
           <span className="qa-sale-price">{SERVICE_PRICES.open.toLocaleString("ko-KR")}원</span>
          <span className="qa-sale-badge">오픈 특가</span>
          </div>     

        </div>

        <button
            type="button"
            className="qa-sample-link"
            onClick={() => setSampleOpen(true)}
          >
          리포트 샘플 보기
          <ChevronRight size={15} />
        </button>
      </div>

      {canPurchase ? (
        <Link
          href={`/report/${reportId}`}
          className="qa-premium-button"
        >
          <Sparkles size={18} />
            AI 상세 리포트 받기
          <ArrowRight size={17} />
        </Link>
      ) : (
       <button
          type="button"
          className="qa-premium-button"
          disabled
        >
          {auditStatus !== "completed"
            ? "리포트 구매 불가"
            : !IS_VALID_REPORT_PRICE
              ? "가격 확인 중"
              : "리포트 준비 중"}
        </button>
      )}

      <p className="qa-premium-notice">
        결제 후 내 웹사이트에 맞는 AI 개선 리포트가
        생성됩니다.
      </p>
        
      <ReportSample
        open={sampleOpen}
        auditType={auditType}
        onClose={() => setSampleOpen(false)}
      />
    </section>
  );
}

/* =========================
   Audit Result Page
========================= */

function AuditContent() {

  const params = useParams<{ id: string }>();
  const id = params.id;

  
  const [audit, setAudit] =
    useState<AuditResult | null>(null);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;

    async function loadAudit() {
      if (!id) {
        setAudit(null);
        setError("잘못된 진단 ID입니다.");
        setLoading(false);
        return;
      }

      try {
        setLoading(true);
        setError("");
        setAudit(null);

        const result = await getAudit(id);
        if (cancelled) return;

        if (!result) {
          throw new Error("존재하지 않는 진단입니다.");
        }

        setAudit(result);
      } catch (err) {
        if (!cancelled) {
          setError(
            err instanceof Error
              ? err.message
              : "진단 결과를 불러올 수 없습니다."
          );
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    void loadAudit();

    return () => {
      cancelled = true;
    };
  }, [id]);

  if (loading) {
    return (
      <main className="qa-report">
        <div className="qa-loading">
          <LoaderCircle
            size={32}
            className="qa-spinner"
          />

          <h2>진단 결과를 불러오고 있습니다.</h2>
          <p>잠시만 기다려 주세요.</p>
        </div>
      </main>
    );
  }

  if (error || !audit || audit.status === "failed") {
    return (
      <main className="qa-report">
        <div className="qa-loading">
          <AlertTriangle size={32} />

          <h2>진단 결과를 확인할 수 없습니다.</h2>

          <p>{error ||
              (audit?.status === "failed"
                ? "진단에 실패했습니다. 다시 시도해 주세요."
                : "존재하지 않는 진단입니다.")}</p>

          <Link href="/" className="qa-home-link">
            홈으로 돌아가기
          </Link>
        </div>
      </main>
    );
  }

  const isVibe = getAuditType(audit) === "vibe";

  const healthScore = getHealthScore(audit);

  const issues = audit.report?.top_issues ?? [];

  const measurement = getMeasurementSummary(audit);

  const isPartialScore =
    isVibe &&
    normalizeScore(
      audit.report?.health_score
    ) === undefined &&
    measurement.pendingCount > 0;

  return (
    <main className="qa-report">
      {/* 01. 진단 결과 제목 */}

    <section className="qa-report-heading">
    <h1>
      {isVibe
        ? "바이브 코딩 진단 결과"
        : "웹사이트 진단 결과"}
    </h1>

    <div className="qa-report-meta">

      {/* 웹사이트 주소 */}
      <div className="qa-report-website">
        <Globe size={16} />

        <a
          href={audit.url}
          target="_blank"
          rel="noopener noreferrer"
          className="qa-website-link"
        >
          <span>{audit.url}</span>
          <ExternalLink size={13} />
        </a>
      </div>

      <span className="qa-meta-dot">·</span>

      {/* 진단 환경 */}
      <div className="qa-report-device">
        {audit.device === "mobile" ? (
          <>
            <Smartphone size={16} />
            <span>모바일</span>
          </>
        ) : (
          <>
            <Monitor size={16} />
            <span>데스크톱</span>
          </>
        )}
      </div>

    </div>
  </section>

      {audit.status === "partial" && (
        <p className="qa-partial-notice">
          일부 진단 항목을 수집하지 못했습니다.
          확인 가능한 결과만 표시합니다.
        </p>
      )}

      {/* 02. 진단 점수 */}

      <HealthScore
        score={healthScore}
        isVibe={isVibe}
        isPartial={isPartialScore}
        completedCount={
          measurement.completedCount
        }
        pendingCount={
          measurement.pendingCount
        }
      />

      {/* 03. 항목별 진단 결과 */}

      {isVibe ? (

        <VibeScoreGrid audit={audit} />

      ) : (

        <div className="qa-score-grid">

          {scoreItems.map((item) => (

            <ScoreCard
              key={item.key}
              icon={item.icon}
              title={item.title}
              description={item.description}
              score={getScore(
                audit.report?.scores ??
                audit.scores,
                item.key
              )}
            />

          ))}

        </div>

      )}

      {/* 04. 주요 문제 */}

      <IssueList issues={issues} />

      {/* 05. AI 상세 리포트 구매 */}

      <PremiumCTA
        reportId={audit.report_id}
        auditStatus={audit.status}
        auditType={audit.audit_type ?? "website"}
      />
    </main>
  );
}

export default function AuditPage() {
  return (
    <Suspense
      fallback={
        <main className="qa-report">
          <div className="qa-loading">
            <LoaderCircle
              size={32}
              className="qa-spinner"
            />
            <h2>진단 결과를 불러오고 있습니다.</h2>
            <p>잠시만 기다려 주세요.</p>
          </div>
        </main>
      }
    >
      <AuditContent />
    </Suspense>
  );
}