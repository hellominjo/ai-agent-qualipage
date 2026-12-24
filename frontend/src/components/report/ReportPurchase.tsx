"use client";

import { useRef, useState } from "react";
import { FileText, LoaderCircle, CreditCard } from "lucide-react";
import ReportFeatures from "./ReportFeatures";
import ReportSample from "./ReportSample";

import { requestPayment } from "@/lib/payment";

import { SERVICE_NAMES, SERVICE_PRICES, orderId } from "@/lib/types";

interface Props {
  auditType: "website" | "vibe";
  onPayment: (email: string, buyerName: string) => Promise<void>;
}

declare global {
  interface Window {
    requestPayment: (
      shopname: string,
      goodname: string,
      price: number,
      orderId: string
    ) => void;
  }
}

const price = SERVICE_PRICES.open;
const isFree = price === 0;

export default function ReportPurchase({
  auditType,
  onPayment,
}: Props) {

  const [buyerName, setBuyerName] = useState("");
  const [email, setEmail] = useState("");
  const [emailError, setEmailError] = useState("");
  const [paymentError, setPaymentError] = useState("");
  const [isPaying, setIsPaying] = useState(false);
  const [sampleOpen, setSampleOpen] = useState(false);

  const emailRef = useRef<HTMLInputElement>(null);

 
  const handlePayment = async () => {

    // 결제 테스트용
    const value = email.trim();
    const name = buyerName.trim() || "홍길동";

    setPaymentError("");

    if (!value) {
      setEmailError("이메일을 입력해 주세요.");
      emailRef.current?.focus();
      return;
    }

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

    if (!emailRegex.test(value)) {
      setEmailError("올바른 이메일 주소를 입력해 주세요.");
      emailRef.current?.focus();
      return;
    }

    console.log('결제 시작');    

    setEmailError("");
    setIsPaying(true);

    try {
      console.log("[01] 결제 버튼 클릭", value);

      await onPayment(value, name);

      console.log("[02] onPayment 실행 완료");

    } catch (err) {

      console.error("[PAYMENT ERROR]", err);

      setPaymentError(
        err instanceof Error
          ? err.message
          : "결제 요청 중 오류가 발생했습니다."
      );
    } finally {
      setIsPaying(false);
    }
  };


  return (
    <>
      <section className="qr-product">
        <FileText
          size={34}
          strokeWidth={2}
          className="qr-product-icon"
        />

        {/* <div className="qr-product-price">
          {REPORT_PRICE.toLocaleString("ko-KR")}원
        </div> */}

        <h2>
          내 웹사이트를 위한 AI 분석 리포트
        </h2>

        <p className="qr-product-description">
          상세 분석 · UX 개선 · AI 수정 가이드
        </p>

        <div className="qa-price-row">

         <div className="qa-promotion-price">
          <strong className="qr-product-price">
            {SERVICE_PRICES.report.toLocaleString("ko-KR")}원     
          </strong>          
           <span className="qa-sale-price">{SERVICE_PRICES.open.toLocaleString("ko-KR")}원</span>
           <span className="qa-sale-badge">오픈 특가</span>
          </div>
        </div>

        <p className="qr-payment-notice">
          이메일 주소 입력 후 결제 완료 시 AI 분석이 시작됩니다.
        </p>
       
      </section>
    

      <form
        className="qr-payment-form"
        noValidate
        onSubmit={(e) => {
          e.preventDefault();
          if (!isPaying) {
            void handlePayment();
          }
        }}
      >
        
        <div className="qr-email-field">
          {/* <label htmlFor="report-email">
            받을 이메일
          </label> */}
          <input
            ref={emailRef}
            id="report-email"
            type="email"
            autoComplete="email"
            value={email}
            placeholder="이메일 주소를 입력하세요"
            aria-invalid={!!emailError}
            aria-describedby={
              emailError ? "report-email-error" : undefined
            }
            className={`qr-email-input ${
              emailError ? "invalid" : ""
            }`}
            onChange={(e) => {
              setEmail(e.target.value);
              setEmailError("");
              setPaymentError("");
            }}
          />

          {emailError && (
            <p
              id="report-email-error"
              className="qr-email-error"
              role="alert"
            >
              {emailError}
            </p>
          )}
        </div>
  
        <button
            type="button"
            className="qr-payment-button"
            disabled={isPaying}
            onClick={handlePayment}
        >
            {isPaying ? (
                <>
                    <LoaderCircle
                        size={18}
                        className="qr-spinner"
                    />
                    {isFree ? "리포트 요청 중..." : "결제 요청 중..."}
                </>
            ) : (
                <>
                    {isFree ? <FileText size={18} /> : <CreditCard size={18} />}
                    {isFree ? "무료 리포트 받기" : "결제하기"}
                </>
            )}
        </button>

        <ReportFeatures
          onOpenSample={() => setSampleOpen(true)}
        />

        {paymentError && (
          <p className="qr-email-error pt-2" role="alert">
            {paymentError}
          </p>
        )}

      </form>

      <ReportSample
        open={sampleOpen}
        auditType={auditType}
        onClose={() => setSampleOpen(false)}
      />
    </>
  );
}