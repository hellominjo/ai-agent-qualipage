"use client";

import { useParams } from "next/navigation";
import Link from "next/link";

import {
  ArrowLeft,
  Globe,
  ExternalLink,
  Smartphone,
  Monitor,
  LoaderCircle,
} from "lucide-react";

import {
  getFreeReport,
  getAudit,
  createOrder,
  getOrderStatus,
} from "@/lib/api";


import {
  Suspense,
  useEffect,
  useRef,
  useState,
} from "react";

import { requestPayment } from "@/lib/payment";
import { SERVICE_NAMES, SERVICE_PRICES } from "@/lib/types";

import ReportPurchase from "@/components/report/ReportPurchase";
import ReportGenerating from "@/components/report/ReportGenerating";
import ReportCompleted from "@/components/report/ReportCompleted";

/* =========================
   Types
========================= */

type ReportStatus =
  | "pending"
  | "generating"
  | "completed"
  | "failed";

interface ReportInfo {
  report_id: string;
  audit_id: string;
  url: string;
  device: "mobile" | "desktop";
  audit_type: "website" | "vibe";
  audit_status: string;
}


/* =========================
   Report Content
========================= */

function ReportContent() {
  const params = useParams<{ id: string }>();
  const id = params.id;

  // Report Information
  const [report, setReport] =
    useState<ReportInfo | null>(null);

  // Page State
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // Report State
  const [status, setStatus] =
    useState<ReportStatus>("pending");

  const [downloadUrl, setDownloadUrl] =
    useState<string | null>(null);

  const [currentStep, setCurrentStep] =
    useState(1);

  // Order Request Lock
  const submittingRef = useRef(false);

  const [orderId, setOrderId] = useState<string | null>(null);

  const [accessToken, setAccessToken] = useState<string | null>(
    null
  );

  const [fileName, setFileName] = useState<string | null>(null);

  const [processingMessage, setProcessingMessage] = useState("");

  /* =========================
     Load Report
  ========================= */

  useEffect(() => {
    let cancelled = false;

    async function loadReport() {
      try {
        setLoading(true);
        setError("");
        setReport(null);

        setStatus("pending");
        setDownloadUrl(null);
        setCurrentStep(1);

        const freeReport = await getFreeReport(id);

        const audit = await getAudit(
          freeReport.audit_id
        );

        if (cancelled) return;

        setReport({
          report_id: id,
          audit_id: freeReport.audit_id,
          url: audit.url,
          device: audit.device,
          audit_type: audit.audit_type ?? "website",
          audit_status: audit.status,
        });

      } catch {
        if (!cancelled) {
          setError(
            "리포트 정보를 불러올 수 없습니다."
          );
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    void loadReport();

    return () => {
      cancelled = true;
    };
  }, [id]);

  /* =========================
     Create Order
  ========================= */
 const handlePayment = async (email: string) => {
  if (!report) {
    throw new Error(
      "리포트 정보를 확인할 수 없습니다."
    );
  }

  if (
    submittingRef.current ||
    status !== "pending"
  ) {
    return;
  }

  // 01. Audit Validation
  if (report.audit_status !== "completed") {
    throw new Error(
      "진단이 정상적으로 완료된 리포트만 구매할 수 있습니다."
    );
  }

  // 02. Email Validation
  const recipient = email.trim();

  if (!recipient) {
    throw new Error(
      "이메일 주소를 입력해 주세요."
    );
  }

  submittingRef.current = true;

  try {
    // 03. Create Order
    if (!report) {
      throw new Error("리포트 정보를 확인할 수 없습니다.");
    }

    const order = await createOrder({
      product_code: "report",
      report_id: report.report_id,
      email: email,
      amount: SERVICE_PRICES.open,
    });

    console.log("[SERVICE PRICE]", SERVICE_PRICES.open);
    console.log("[ORDER AMOUNT]", order.amount);

     requestPayment(
        SERVICE_NAMES.report,
        order.amount,
        order.order_id
      );

    // 04. Free Order
    if (
      order.payment_provider === "free" &&
      order.status === "paid"
    ) {
      // Order Access Validation
      if (!order.order_id || !order.access_token) {
        throw new Error(
          "주문 인증 정보를 확인할 수 없습니다."
        );
      }

      // Order Information
      setOrderId(order.order_id);
      setAccessToken(order.access_token);

      // Reset Report Result
      setDownloadUrl(null);
      setFileName(null);

      // Order Processing Status
      setCurrentStep(
        Math.max(1, order.current_step)
      );
      setProcessingMessage(order.message);

      setStatus("generating");

      return;
    }

    // 05. PayApp 결제
    if (
      order.status === "pending" &&
      order.payment_provider === "payapp"
    ) {
      requestPayment(
        SERVICE_NAMES.report,
        order.amount,
        order.order_id
      );

      return;
    }

    throw new Error("주문 승인 상태를 확인할 수 없습니다.");

  } finally {
    submittingRef.current = false;
  }
 };


useEffect(() => {
  if (
    status !== "generating" ||
    !orderId ||
    !accessToken
  ) {
    return;
  }

  const POLL_INTERVAL = 2000;
  const POLL_TIMEOUT = 300000;
  const MAX_RETRIES = 3;

  let cancelled = false;

  let timer: ReturnType<typeof setTimeout> | null = null;

  let retryCount = 0;

  const startedAt = Date.now();

  const pollOrderStatus = async () => {
    if (cancelled) return;

    // 최대 대기 시간 확인
    if (Date.now() - startedAt >= POLL_TIMEOUT) {
      setError(
        "리포트 생성 시간이 초과되었습니다. 이메일을 확인해 주세요."
      );

      setStatus("failed");

      return;
    }

    try {
      const result = await getOrderStatus(
        orderId,
        accessToken
      );

      if (cancelled) return;

      retryCount = 0;

      // Backend 실제 진행 상태 반영
      setCurrentStep(
        Math.max(1, result.current_step)
      );

      setProcessingMessage(result.message);

      // 리포트 생성 완료
      if (result.processing_status === "completed") {
        if (!result.download_url || !result.file_name) {
          throw new Error(
            "리포트 다운로드 정보를 확인할 수 없습니다."
          );
        }

        setDownloadUrl(result.download_url);
        setFileName(result.file_name);

        setCurrentStep(5);
        setStatus("completed");

        return;
      }

      // 리포트 생성 실패
      if (result.processing_status === "failed") {
        setError(result.message);
        setStatus("failed");

        return;
      }

      // 다음 상태 조회 예약
      timer = setTimeout(
        pollOrderStatus,
        POLL_INTERVAL
      );

    } catch (err) {
      if (cancelled) return;

      retryCount += 1;

      if (retryCount >= MAX_RETRIES) {
        setError(
          err instanceof Error
            ? err.message
            : "주문 상태를 조회할 수 없습니다."
        );

        setStatus("failed");

        return;
      }

      // 일시적인 API 오류 재시도
      timer = setTimeout(
        pollOrderStatus,
        POLL_INTERVAL
      );
    }
  };

  // 최초 상태 조회
  void pollOrderStatus();

  // 페이지 이탈 및 상태 변경 시 정리
  return () => {
    cancelled = true;

    if (timer !== null) {
      clearTimeout(timer);
    }
  };

}, [status, orderId, accessToken]);

  /* =========================
     Loading
  ========================= */

  if (loading) {
    return (
      <main className="qr-report">
        <div className="qr-loading">
          <LoaderCircle
            size={32}
            className="qr-spinner"
          />

          <h2>
            리포트 정보를 불러오고 있습니다.
          </h2>
        </div>
      </main>
    );
  }

  /* =========================
     Error
  ========================= */

  if (error || !report) {
    return (
      <main className="qr-report">
        <div className="qr-loading">
          <h2>
            {error || "리포트를 찾을 수 없습니다."}
          </h2>

          <span className="qr-contact">문의 : zerofound@naver.com</span>

          <Link
            href="/"
            className="qr-back-link"
          >
            홈으로 이동
          </Link>
        </div>
      </main>
    );
  }

  /* =========================
     Report Page
  ========================= */

  return (
    <main className="qr-report">

      <Link
        href={`/audit/${report.audit_id}`}
        className="qr-back-link"
      >
        <ArrowLeft size={16} />
        무료 진단 결과
      </Link>

      {/* Report Heading */}

      <section className="qa-report-heading">

        <h1 className="qr-report-title">
          <span>AI 상세 분석 리포트</span>
        </h1>

        <div className="qa-report-meta">

          <div className="qa-report-website">
            <Globe size={16} />

            <a
              href={report.url}
              target="_blank"
              rel="noopener noreferrer"
              className="qa-website-link"
            >
              <span>{report.url}</span>
              <ExternalLink size={13} />
            </a>
          </div>

          <span className="qa-meta-dot">·</span>

          <div className="qa-report-device">

            {report.device === "mobile" ? (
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

      <div className="qr-page-divider" />

      {/* Purchase */}

      {status === "pending" &&
        report.audit_status === "completed" && (
          <ReportPurchase
            auditType={report.audit_type}
            onPayment={handlePayment}
          />
        )}

      {status === "pending" &&
        report.audit_status !== "completed" && (
          <div className="qr-loading">
            <h2>리포트를 구매할 수 없습니다.</h2>
            <p>
              정상적으로 완료된 진단 결과만
              구매할 수 있습니다.
            </p>
          </div>
        )}

      {/* Generating */}

      {status === "generating" && (
        <ReportGenerating
          currentStep={currentStep}
          processingMessage={processingMessage}
        />
      )}
      
      {/* Completed */}

      {status === "completed" &&
        orderId &&
        fileName &&
        downloadUrl && (
          <ReportCompleted
            orderId={orderId}
            fileName={fileName}
            downloadUrl={downloadUrl}
          />
      )}
      {/* Failed */}

      {status === "failed" && (
        <div className="qr-loading">
          <h2>리포트 생성에 실패했습니다.</h2>

          <p>
            다시 결제하지 마시고 고객지원에 문의해 주세요.
          </p>
          <span>문의 : zerofound@naver.com</span>
        </div>
      )}

    </main>
  );
}

/* =========================
   Report Page Entry
========================= */

export default function ReportPage() {
  return (
    <Suspense
      fallback={
        <main className="qr-report">
          <div className="qr-loading">
            <LoaderCircle
              size={32}
              className="qr-spinner"
            />
          </div>
        </main>
      }
    >
      <ReportContent />
    </Suspense>
  );
}