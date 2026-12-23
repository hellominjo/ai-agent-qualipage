import { CreditCard, Check } from "lucide-react";
import { SERVICE_NAMES, SERVICE_PRICES } from "@/lib/types";

interface Props {
  reportId: string;
}

export default function Payment({ reportId }: Props) {
  const features = [
    "AI 종합 진단 및 상세 문제 분석",
    "화면별 UX 개선 포인트",
    "AS-IS / TO-BE 개선 제안",
    "항목별 AI 수정 프롬프트",
    "전체 개선 Master Prompt",
    "PDF 상세 리포트",
  ];

  return (
    <section
      className="report-card payment-card"
      data-report-id={reportId}
    >
      <span className="eyebrow">
        PREMIUM REPORT
      </span>

      <h2>웹사이트 상세 개선 리포트</h2>

      <div className="payment-price">
        {SERVICE_PRICES.report.toLocaleString("ko-KR")}<small>원</small>
      </div>

      <p className="muted">
        한 번의 결제로 상세 개선 가이드를 확인하세요.
      </p>

      <div className="payment-features">
        {features.map((feature) => (
          <div key={feature}>
            <Check size={17} />
            <span>{feature}</span>
          </div>
        ))}
      </div>

      <button
        type="button"
        className="primary-button"
        disabled
      >
        <CreditCard size={18} />
        결제 서비스 준비 중
      </button>

      <p className="muted">
        결제 완료 후 AI 상세 분석이 시작됩니다.
      </p>
    </section>
  );
}