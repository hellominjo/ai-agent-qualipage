"use client";

import {
  LoaderCircle,
  CheckCircle2,
  Circle,
} from "lucide-react";

const steps = [
  "결제 완료",
  "기본 진단 데이터 확인",
  "AI 상세 분석",
  "UX 개선 및 AI 수정 가이드 작성",
  "PDF 리포트 생성",
];

interface Props {
  currentStep: number;
  processingMessage?: string;
}

export default function ReportGenerating({
  currentStep,
  processingMessage,
}: Props) {
  return (
    <section
      className="qr-generating"
      aria-live="polite"
    >
      <div className="qr-state-hero">
        <div className="qr-state-icon">
          <LoaderCircle
            size={38}
            className="qr-spinner"
          />
        </div>

        <h2>AI 진단 리포트를 생성하고 있어요.</h2>

        <p>
          {processingMessage ||
            "내 웹사이트에 맞는 개선 가이드를 작성하고 있습니다."}
        </p>
      </div>

      <div className="qr-generation-steps">
        {steps.map((step, index) => {
          const completed = index < currentStep;
          const active = index === currentStep;

          return (
            <div
              key={step}
              className={`qr-generation-step ${
                completed
                  ? "completed"
                  : active
                  ? "active"
                  : "waiting"
              }`}
            >
              {completed ? (
                <CheckCircle2 size={21} />
              ) : active ? (
                <LoaderCircle
                  size={21}
                  className="qr-spinner"
                />
              ) : (
                <Circle size={21} />
              )}

              <span>{step}</span>

              {active && (
                <small>진행 중</small>
              )}
            </div>
          );
        })}
      </div>

      <p className="qr-generation-notice">
        AI 분석 및 PDF 리포트 생성 다소 시간이 소요될 수 있습니다.
      </p>
    </section>
  );
}