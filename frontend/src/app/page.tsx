"use client";

import { useState, type FormEvent } from "react";
import { useRouter } from "next/navigation";

import {
  Globe,
  Code2,
  ArrowRight,
  LoaderCircle,
  ScanSearch,
  LayoutTemplate,
  Sparkles,
  Link2,
  XCircle,
  CheckCircle,
  Info,
} from "lucide-react";

import { createAudit } from "@/lib/api";

type AuditType = "website" | "vibe";
type Device = "mobile" | "desktop";

const BLOCKED_DOMAINS = [
  "test.com",
  "abc.com",
  "example.com",
  "example.net",
  "example.org",
  "localhost",
];

function validateUrl(value: string): string {
  const input = value.trim();

  // 01. Required Validation
  if (!input) {
    throw new Error(
      "사이트 주소를 입력해 주세요."
    );
  }

  // 02. Whitespace Validation
  if (/\s/.test(input)) {
    throw new Error(
      "웹사이트 주소에 공백을 포함할 수 없습니다."
    );
  }

  // 03. Protocol Validation
  if (
    /^[a-z][a-z0-9+.-]*:\/\//i.test(input) &&
    !/^https?:\/\//i.test(input)
  ) {
    throw new Error(
      "HTTP 또는 HTTPS 주소를 입력해 주세요."
    );
  }

  // 04. URL Normalization
  const targetUrl = /^https?:\/\//i.test(input)
    ? input
    : `https://${input}`;

  let parsedUrl: URL;

  try {
    parsedUrl = new URL(targetUrl);
  } catch {
    throw new Error(
      "올바른 웹사이트 주소를 입력해 주세요."
    );
  }

  // 05. Domain Validation
  const hostname = parsedUrl.hostname.toLowerCase();

  // Test Domain Validation
  const isBlockedDomain = BLOCKED_DOMAINS.some(
    (domain) =>
      hostname === domain ||
      hostname.endsWith(`.${domain}`)
  );

  if (isBlockedDomain) {
    throw new Error(
      "실제 운영 중인 웹사이트 주소를 입력해 주세요."
    );
  }

  const domainPattern =
    /^(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$/i;

  if (
    !domainPattern.test(hostname) ||
    /^www\.[^.]+$/.test(hostname) ||
    /\.(local|localhost|invalid|test|example)$/.test(hostname)
  ) {
    throw new Error(
      "유효한 웹사이트 도메인을 입력해 주세요."
    );
  }

  // 06. Credential Validation
  if (parsedUrl.username || parsedUrl.password) {
    throw new Error(
      "올바른 웹사이트 주소를 입력해 주세요."
    );
  }

  // 07. Root URL Normalization
  if (
    parsedUrl.pathname === "/" &&
    !parsedUrl.search &&
    !parsedUrl.hash
  ) {
    return parsedUrl.origin;
  }

  return parsedUrl.href;
}

export default function Home() {

  const router = useRouter();

  const [auditType, setAuditType] =
    useState<"website" | "vibe">("website");

  const [device, setDevice] =
    useState<Device>("mobile");

  const [url, setUrl] = useState("");

  const [loading, setLoading] = useState(false);  
  const [auditCompleted, setAuditCompleted] = useState(false);

  const [urlError, setUrlError] = useState("");
  const [apiError, setApiError] = useState("");

  const auditDescription =
    auditType === "website"
      ? "사이트 속도, 검색 노출, 접근성 및 UX를 진단합니다."
      : "기능 오류, 화면 깨짐, API 오류 및 UX를 진단합니다.";

  const handleAudit = async (
    e: FormEvent<HTMLFormElement>
  ) => {
    e.preventDefault();

    if (loading) return;

    setUrlError("");
    setApiError("");

    let targetUrl: string;

    // 01. URL Validation
    try {
      targetUrl = validateUrl(url);

    } catch (err) {
      setUrlError(
        err instanceof Error
          ? err.message
          : "올바른 웹사이트 주소를 입력해 주세요."
      );

      document.getElementById("audit-url")?.focus();

      return;
    }

    // 02. Start Loading
    setLoading(true);
    setAuditCompleted(false);

    try {
      // 03. Create Audit
      const result = await createAudit(
        targetUrl,
        device === "mobile",
        auditType
      );

      // 04. Response Validation
      if (!result.audit_id) {
        throw new Error(
          "진단 결과를 확인할 수 없습니다."
        );
      }

      // 05. Navigate
      if (result.audit_id) {
        setAuditCompleted(true);

        // 완료 메시지 표시 후 결과 페이지 이동
        await new Promise(resolve => setTimeout(resolve, 800));

        router.push(`/audit/${result.audit_id}`);

        return;

    } else {
        throw new Error("진단 결과를 확인할 수 없습니다.");
    }

    } catch (err) {
      setApiError(
        err instanceof Error
          ? err.message
          : "진단 중 오류가 발생했습니다."
      );

    } finally {
        setLoading(false);
    }
  };

  const clearUrl = () => {
    setUrl("");
    setUrlError("");
    setApiError("");

    document.getElementById("audit-url")?.focus();
  };

  return (
    <main className="home">

      {/* =========================
          Hero
      ========================= */}

      <section className="home-hero">

        <span className="hero-eyebrow">
          AI WEBSITE DIAGNOSTICS & IMPROVEMENT
        </span>

        <h1>내 웹사이트, 정말 괜찮을까?</h1>

        <p className="hero-description">
          느린 속도, 작동하지 않는 기능,
          불편한 사용자 경험까지.
        </p>

        <p className="hero-subtitle">
          문제를 발견하고 <b>AI로 개선하는 웹사이트 진단 서비스</b>
        </p>

      </section>

      {/* =========================
          Audit Form
      ========================= */}

      <form
        className="audit-form"
        onSubmit={handleAudit}
        noValidate
        aria-busy={loading}
      >

        {/* URL 검색바 */}

        <div className="audit-field">

          <div
            className={`url-input-wrapper ${
              urlError ? "input-error" : ""
            }`}
          >

            <Link2
              size={22}
              className="url-input-icon"
              aria-hidden="true"
            />

            <input
              id="audit-url"
              type="text"
              inputMode="url"
              autoComplete="url"
              autoCapitalize="none"
              spellCheck={false}
              placeholder="https://example.com"
              aria-label="진단할 웹사이트 주소"
              value={url}
              aria-invalid={!!urlError}
              aria-describedby={
                urlError ? "url-error" : undefined
              }
              onChange={(e) => {
                setUrl(e.target.value);
                setUrlError("");
                setApiError("");
              }}
              disabled={loading}
            />

            {url && !loading && (
              <button
                type="button"
                className="url-clear"
                aria-label="주소 지우기"
                onClick={clearUrl}
              >
                <XCircle size={20} />
              </button>
            )}

          </div>

          {urlError && (
            <p
              id="url-error"
              className="audit-error"
              role="alert"
            >
              {urlError}
            </p>
          )}

        </div>

        {/* =========================
            Audit Options
        ========================= */}

        <div className="audit-options">

          {/* 진단 유형 */}

          <div
            className="audit-types"
            role="group"
            aria-label="진단 유형"
          >

            <button
              type="button"
              className={`audit-type ${
                auditType === "website" ? "active" : ""
              }`}
              onClick={() => setAuditType("website")}
              aria-pressed={auditType === "website"}
              disabled={loading}
            >
              <Globe size={16} />
              <span>웹사이트</span>
            </button>

            <button
              type="button"
              className={`audit-type ${
                auditType === "vibe" ? "active" : ""
              }`}
              onClick={() => setAuditType("vibe")}
              aria-pressed={auditType === "vibe"}
              disabled={loading}
            >
              <Code2 size={17} />
              <span>바이브 코딩</span>
            </button>

          </div>

          {/* 진단 환경 */}

          <div
            className="device-options"
            role="radiogroup"
            aria-label="진단 환경"
          >

            <label className="device-radio">
              <input
                type="radio"
                name="device"
                value="mobile"
                checked={device === "mobile"}
                onChange={() => setDevice("mobile")}
                disabled={loading}
              />
              <span>모바일</span>
            </label>

            <label className="device-radio">
              <input
                type="radio"
                name="device"
                value="desktop"
                checked={device === "desktop"}
                onChange={() => setDevice("desktop")}
                disabled={loading}
              />
              <span>데스크톱</span>
            </label>

          </div>

        </div>

        {/* 진단 유형 설명 */}

        <div
          className="audit-description"
          aria-live="polite"
        >
          <Info size={15} />
          <span>{auditDescription}</span>
        </div>

        {/* =========================
            Submit
        ========================= */}
        {/* 
        <div>
            loading: {String(loading)} /
            auditCompleted: {String(auditCompleted)}
        </div> */}

        <button
            type="submit"
            className="audit-submit"
            disabled={loading || auditCompleted}
        >
            {!auditCompleted && !loading ? (
                <>
                    무료 진단 시작
                    <ArrowRight size={18} />
                </>
            ) : auditCompleted ? (
                <>
                    웹사이트 분석 완료
                    <CheckCircle size={18} />
                </>
            ) : (
                <>
                    <LoaderCircle size={18} className="spinner" />
                    웹사이트 진단 중...
                </>
            )}
        </button>

        {apiError && (
          <p className="audit-error" role="alert">
            {apiError}
          </p>
        )}

        <p className="audit-notice" aria-live="polite">
          {loading
            ? "웹사이트를 분석하고 있습니다. 잠시만 기다려 주세요."
            : "회원가입 없이 내 사이트의 진단 결과를 확인해 보세요."}
        </p>

      </form>

      {/* =========================
          Features
      ========================= */}

      <section className="home-features" id="features">

        <p className="features-eyebrow">
          DIAGNOSE · DISCOVER · IMPROVE
        </p>

        <div className="feature-grid">

          <div className="feature-item">
            <ScanSearch size={28} />
            <h3>웹 품질 진단</h3>
            <p>사이트 문제를 발견</p>
          </div>

          <div className="feature-item">
            <LayoutTemplate size={28} />
            <h3>UX 개선 제안</h3>
            <p>더 나은 사용자 경험</p>
          </div>

          <div className="feature-item">
            <Sparkles size={28} />
            <h3>AI 수정 가이드</h3>
            <p>문제를 직접 해결</p>
          </div>

        </div>

      </section>

    </main>
  );
}