"use client";

import {
  ClipboardList,
  LayoutTemplate,
  Columns2,
  Code2,
  Sparkles,
  FileText,
  Check,
  ExternalLink,
} from "lucide-react";

const features = [
  {
    icon: ClipboardList,
    title: "AI 종합 진단 및 상세 문제 분석",
    description: "웹사이트의 문제 원인과 개선 방향",
  },
  {
    icon: LayoutTemplate,
    title: "맞춤형 UX 개선 포인트",
    description: "화면 구성 및 사용자 경험 개선",
  },
  {
    icon: Columns2,
    title: "AS-IS / TO-BE 개선 제안",
    description: "현재 화면과 개선 방향 비교",
  },
  {
    icon: Code2,
    title: "항목별 AI 수정 프롬프트",
    description: "ChatGPT, Claude, Cursor 활용",
  },
  {
    icon: Sparkles,
    title: "전체 개선 Master Prompt",
    description: "주요 개선 사항을 하나의 프롬프트로 제공",
  },
  {
    icon: FileText,
    title: "PDF 상세 개선 리포트",
    description: "다운로드 및 이메일 제공",
  },
];

interface Props {
  onOpenSample: () => void;
}

export default function ReportFeatures({
  onOpenSample,
}: Props) {
  return (
    <section className="qr-features">
      <div className="qr-features-header">
        <h3>상세 리포트 제공 항목</h3>

        <button
          type="button"
          className="qr-sample-link"
          onClick={onOpenSample}
        >
          샘플 리포트 보기
          <ExternalLink size={13} />
        </button>
      </div>

      <div className="qr-features-divider" />

      <div className="qr-features-list">
        {features.map((feature) => {
          const Icon = feature.icon;

          return (
            <div
              className="qr-feature-item"
              key={feature.title}
            >
              <div className="qr-feature-icon">
                <Icon size={21} strokeWidth={2} />
              </div>

              <div className="qr-feature-content">
                <h4>{feature.title}</h4>
                <p>{feature.description}</p>
              </div>

              <Check
                size={16}
                className="qr-feature-check"
              />
            </div>
          );
        })}
      </div>
    </section>
  );
}