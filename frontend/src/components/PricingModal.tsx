"use client";

import {
  useState,
  useEffect,
  type FormEvent,
} from "react";

import {
  X,
  Link2,
  Mail,
  ArrowRight,
  Check,
} from "lucide-react";

import { SERVICE_PRICES, formatPrice } from "@/lib/types";

export type ProductType =
  | "care"
  | "fix"
  | "optimization"
  | "build";

type PlanType = "monthly" | "yearly";

interface PricingModalProps {
  open: boolean;
  product: ProductType;
  initialPlan?: PlanType;
  onClose: () => void;
}

const PRODUCT_INFO = {
  care: {
    name: "홈페이지 관리",
    price: SERVICE_PRICES.care.monthly,
  },
  fix: {
    name: "홈페이지 오류 수정",
    price: SERVICE_PRICES.fix,
  },
  optimization: {
    name: "홈페이지 최적화",
    price: SERVICE_PRICES.optimization,
  },
  build: {
    name: "홈페이지 제작",
    price: SERVICE_PRICES.build,
  },
};

const CARE_FEATURES = [
  "매일 홈페이지 상태 모니터링",
  "월간 AI 상세 진단 리포트",
  "검색 최적화 및 방문자 현황 분석",
  "이상 발생 시 이메일 알림",
];

export default function PricingModal({
  open,
  product,
  initialPlan = "monthly",
  onClose,
}: PricingModalProps) {
  const [plan, setPlan] =
    useState<PlanType>(initialPlan);

  const [url, setUrl] = useState("");
  const [email, setEmail] = useState("");
  const [request, setRequest] = useState("");
  const [agreed, setAgreed] = useState(false);
  const [error, setError] = useState("");

  const [applicantName, setApplicantName] = useState("");

  const [startDate, setStartDate] = useState(() => {
    const now = new Date();

    const year = now.getFullYear();
    const month = String(now.getMonth() + 1).padStart(2, "0");
    const day = String(now.getDate()).padStart(2, "0");

    return `${year}-${month}-${day}`;
   });

  const [minStartDate] = useState(startDate);

  const isCare = product === "care";
  const isYearly = plan === "yearly";

  const productInfo = PRODUCT_INFO[product];

  const price = isCare
    ? isYearly
      ? SERVICE_PRICES.care.yearly
      : SERVICE_PRICES.care.monthly
    : productInfo.price;

  // 입력값 변경 시 오류 메시지 초기화
  useEffect(() => {
    setError("");
    }, [url, applicantName, email, startDate, plan, request, agreed]);

  // 모달 스크롤 및 키보드 이벤트 관리
  useEffect(() => {
    if (!open) return;

    const previousOverflow =
      document.body.style.overflow;

    document.body.style.overflow = "hidden";

    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        onClose();
      }
    };

    document.addEventListener(
      "keydown",
      handleKeyDown
    );

    return () => {
      document.body.style.overflow =
        previousOverflow;

      document.removeEventListener(
        "keydown",
        handleKeyDown
      );
    };
  }, [open, onClose]);

  if (!open) return null;

  const handleSubmit = (
    event: FormEvent<HTMLFormElement>
  ) => {
    event.preventDefault();
    setError("");

    let targetUrl = "";

    if (product !== "build" && !url.trim()) {
      setError("홈페이지 주소를 입력해 주세요.");
      return;
    }

    if (!applicantName.trim()) {
    setError(
        isCare
        ? "신청자명 또는 회사명을 입력해 주세요."
        : "이름을 입력해 주세요."
    );
    return;
    }

    if (isCare) {
    if (!startDate) {
        setError("시작 요청일을 선택해 주세요.");
        return;
    }

    if (startDate < minStartDate) {
        setError("시작 요청일은 오늘 이후로 선택해 주세요.");
        return;
    }
    }

    if (url.trim()) {
      try {
        const input = url.trim();

        if (/\s/.test(input)) {
          throw new Error();
        }

        const parsed = new URL(
          /^https?:\/\//i.test(input)
            ? input
            : `https://${input}`
        );

        if (
          !["http:", "https:"].includes(
            parsed.protocol
          ) ||
          !parsed.hostname.includes(".") ||
          parsed.username ||
          parsed.password
        ) {
          throw new Error();
        }

        targetUrl = parsed.href;
      } catch {
        setError(
          "올바른 홈페이지 주소를 입력해 주세요."
        );
        return;
      }
    }

    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.trim())) {
      setError("올바른 이메일 주소를 입력해 주세요.");
      return;
    }

    if (!isCare && !request.trim()) {
      setError("요청 사항을 입력해 주세요.");
      return;
    }

    if (!agreed) {
      setError(
        "서비스 이용약관 및 개인정보 수집에 동의해 주세요."
      );
      return;
    }

    const payload = {
    product,
    url: targetUrl,
    applicant_name: applicantName.trim(),
    email: email.trim(),

    plan: isCare ? plan : null,
    start_date: isCare ? startDate : null,

    amount: isCare ? price : null,
    request: isCare ? null : request.trim(),
    };
    
    // TODO: 상품 주문 API 및 PayApp 연동
    console.log("[PRICING ORDER]", payload);

    setError(
      "현재 신청 및 결제 기능을 준비 중입니다."
    );
  };

  return (
    <div
      className="qp-modal-overlay"
      onClick={onClose}
    >
      <div
        className="qp-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="qp-modal-title"
        onClick={(event) => event.stopPropagation()}
      >
        <div className="qp-modal-header">
          <div>
            <span>SERVICE APPLICATION</span>

            <h2 id="qp-modal-title">
              {productInfo.name}
            </h2>
          </div>

          <button
            type="button"
            className="qp-modal-close"
            aria-label="닫기"
            onClick={onClose}
          >
            <X size={22} />
          </button>
        </div>

        <form
          className="qp-modal-form"
          onSubmit={handleSubmit}
        >
        

        {/* Applicant Information */}
        <div className={`qp-form-row ${isCare ? "qp-form-row-two" : ""}`}>
        <div className="qp-form-group">
            <label htmlFor="qp-applicant-name">
            {isCare ? "신청자명 / 회사명" : "이름 / 회사명"}
            </label>

            <div className="qp-input-wrapper">
            <input
                id="qp-applicant-name"
                type="text"
                value={applicantName}
                placeholder={
                isCare
                    ? "이름 또는 회사명"
                    : "이름 또는 회사명을 입력하세요."
                }
                maxLength={100}
                onChange={(event) =>
                setApplicantName(event.target.value)
                }
            />
            </div>
        </div>

        {isCare && (
            <div className="qp-form-group">
            <label htmlFor="qp-start-date">
                시작 요청일
            </label>

            <div className="qp-input-wrapper">
                <input
                id="qp-start-date"
                type="date"
                value={startDate}
                min={minStartDate}
                onChange={(event) =>
                    setStartDate(event.target.value)
                }
                />
            </div>
            </div>
        )}
        </div>

  {/* Email */}
          <div className="qp-form-group">
            <label htmlFor="qp-customer-email">
              {isCare
                ? "담당자 이메일"
                : "이메일"}
            </label>

            <div className="qp-input-wrapper">
              <Mail size={18} />

              <input
                id="qp-customer-email"
                type="email"
                value={email}
                placeholder="example@email.com"
                onChange={(event) =>
                  setEmail(event.target.value)
                }
              />
            </div>
          </div>
        

          {/* Website URL */}
          <div className="qp-form-group">
            <label htmlFor="qp-website-url">
              홈페이지 주소
              {product === "build" && " (선택)"}
            </label>

            <div className="qp-input-wrapper">
              <Link2 size={18} />

              <input
                id="qp-website-url"
                type="text"
                value={url}
                placeholder="https://example.com"
                onChange={(event) =>
                  setUrl(event.target.value)
                }
              />
            </div>
          </div>

{/* Monthly / Yearly */}
{isCare && (
  <div className="qp-form-group">
    <label>이용권 선택</label>

    <div className="qp-plan-options">
      <label
        className={`qp-plan-option ${
          plan === "monthly" ? "is-active" : ""
        }`}
      >
        <div className="qp-plan-option-header">
          <input
            type="radio"
            name="care-plan"
            value="monthly"
            checked={plan === "monthly"}
            onChange={() => setPlan("monthly")}
          />
          <span>월간 이용권</span>
        </div>

        <div className="qp-plan-option-price">
          <strong>{formatPrice(SERVICE_PRICES.care.monthly)}원</strong>
          <span>/ 30일</span>
        </div>
      </label>

      <label
        className={`qp-plan-option ${
          plan === "yearly" ? "is-active" : ""
        }`}
      >
        <div className="qp-plan-option-header">
          <input
            type="radio"
            name="care-plan"
            value="yearly"
            checked={plan === "yearly"}
            onChange={() => setPlan("yearly")}
          />
          <span>연간 이용권</span>
          <small>17% 할인</small>
        </div>

        <div className="qp-plan-option-price">
          <strong>{formatPrice(SERVICE_PRICES.care.yearly)}원</strong>
          <span>/ 1년</span>
        </div>

        <p className="qp-plan-option-note">
          월 환산 약 16,667원
        </p>
      </label>
    </div>

    <p className="qp-plan-help">
      월간·연간 이용권의 제공 기능은 동일합니다.
    </p>
  </div>
)}


          {/* Custom Request */}
          {!isCare && (
            <div className="qp-form-group">
              <label htmlFor="qp-request">
                요청 사항
              </label>

              <textarea
                id="qp-request"
                rows={3}
                value={request}
                placeholder="필요한 작업 내용을 입력해 주세요."
                onChange={(event) =>
                  setRequest(event.target.value)
                }
              />
            </div>
          )}

          {/* Agreement */}
          <label className="qp-agreement">
            <input
              type="checkbox"
              checked={agreed}
              onChange={(event) =>
                setAgreed(event.target.checked)
              }
            />

            <span>
              서비스 이용약관 및 개인정보 수집에 동의합니다.
            </span>
          </label>

          {/* Price */}
          <div className="qp-payment-summary">
            <span>
              {isCare
                ? "최종 결제 금액"
                : "예상 시작 가격"}
            </span>

            <strong>
              {price.toLocaleString("ko-KR")}원
              {!isCare && "~"}
            </strong>
          </div>

          {error && (
            <p
              className="qp-form-error"
              role="alert"
            >
              {error}
            </p>
          )}

          <button
            type="submit"
            className="qp-modal-submit"
          >
            {isCare
              ? "이용권 구매하기"
              : "서비스 신청하기"}

            <ArrowRight size={18} />
          </button>

          <p className="qp-modal-notice">
            {isCare ? (
              <>
                결제 확인 후 홈페이지 관리가 시작됩니다.
                <br />
                자동 갱신 및 추가 결제는 없습니다.
              </>
            ) : (
              <>
                요청 사항 확인 후 이메일로 견적을 안내드립니다.
                <br />
                견적 확정 전에는 결제가 발생하지 않습니다.
              </>
            )}
          </p>
        </form>
      </div>
    </div>
  );
}