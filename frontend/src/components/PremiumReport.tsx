"use client";

import { useState } from "react";

import {
  Copy,
  Check,
  Sparkles,
  LayoutTemplate,
  Code2,
} from "lucide-react";

import type {
  PremiumReportData,
} from "@/lib/types";

interface Props {
  report?: PremiumReportData;
}

const samplePrompt = `현재 웹사이트의 첫 화면을 개선해 줘.

1. 서비스의 핵심 가치를 제목에 명확하게 표현해 줘.
2. 서비스 설명을 고객 혜택 중심으로 정리해 줘.
3. 주요 CTA 버튼의 가시성을 높여 줘.
4. 기존 브랜드 컬러와 정상 기능은 유지해 줘.
5. 모바일과 데스크톱에서 화면을 검증해 줘.`;

export default function PremiumReport({
  report,
}: Props) {
  const [copied, setCopied] = useState("");
  const [copyError, setCopyError] = useState("");

  const copyPrompt = async (
    key: string,
    text: string
  ) => {
    try {
      await navigator.clipboard.writeText(text);
      setCopied(key);
      setCopyError("");
    } catch {
      setCopyError("복사하지 못했습니다. 직접 선택해 복사해 주세요.");
    }
  };

  const uxIssues = report?.vision?.issues ?? [];
  const isSample = !report;

  return (
    <div className="premium-preview">
      <div className="section-heading">
        <span className="eyebrow">
          {isSample ? "REPORT SAMPLE" : "PREMIUM REPORT"}
        </span>

        <h2>
          {isSample
            ? "이런 리포트를 제공해 드려요."
            : "AI 상세 개선 리포트"}
        </h2>

        {isSample && (
          <p className="muted">
            아래 내용은 실제 진단 결과가 아닌 예시입니다.
          </p>
        )}
      </div>

      {/* AI 종합 분석 */}
      <section className="report-card">
        <div className="report-section-title">
          <Sparkles size={21} />
          <h2>AI 종합 분석</h2>
        </div>

        <p>
          {report?.summary ??
            "웹사이트의 기본 구조는 안정적이지만 로딩 속도와 사용자 동선 개선이 필요합니다."}
        </p>
      </section>

      {/* 상세 문제 분석 */}
      {report?.issues?.map((issue, index) => (
        <section
          className="report-card"
          key={`issue-${index}`}
        >
          <span className={`priority-label priority-${issue.priority}`}>
            {issue.priority}
          </span>

          <h2>{issue.title}</h2>

          <p>{issue.evidence}</p>

          {issue.business_impact && (
            <>
              <h3>고객에게 미치는 영향</h3>
              <p>{issue.business_impact}</p>
            </>
          )}

          {issue.solution && (
            <>
              <h3>개선 방법</h3>
              <p>{issue.solution}</p>
            </>
          )}

          {issue.coding_prompt && (
            <div className="prompt-box">
              <pre>{issue.coding_prompt}</pre>

              <button
                className="copy-button"
                onClick={() =>
                  copyPrompt(
                    `issue-${index}`,
                    issue.coding_prompt!
                  )
                }
              >
                {copied === `issue-${index}` ? (
                  <Check size={16} />
                ) : (
                  <Copy size={16} />
                )}

                AI 수정 프롬프트 복사
              </button>
            </div>
          )}
        </section>
      ))}

      {/* UX 개선 포인트 */}
      <section className="report-card">
        <div className="report-section-title">
          <LayoutTemplate size={21} />
          <h2>UX 개선 포인트</h2>
        </div>

        {isSample ? (
          <>
            <h3>
              첫 화면에서 서비스의 목적이 명확하지 않아요.
            </h3>

            <div className="design-comparison">
              <div>
                <span>AS-IS</span>

                <div className="design-sample before">
                  <strong>Create Experience.</strong>
                  <p>We make things better.</p>
                  <span>Learn more</span>
                </div>
              </div>

              <div>
                <span>TO-BE</span>

                <div className="design-sample after">
                  <strong>맞춤형 웹사이트 제작</strong>
                  <p>기획부터 개발까지 한 번에</p>
                  <span>무료 제작 상담하기</span>
                </div>
              </div>
            </div>

            <p>
              고객이 얻는 혜택을 중심으로 메시지를
              변경하고 주요 버튼의 가시성을 높여 주세요.
            </p>
          </>
        ) : uxIssues.length ? (
          uxIssues.map((issue, index) => (
            <article
              className="ux-issue"
              key={`ux-${index}`}
            >
              <h3>{issue.title}</h3>
              <p>{issue.evidence}</p>
              <p>{issue.solution}</p>

              <div className="prompt-box">
                <pre>{issue.coding_prompt}</pre>

                <button
                  className="copy-button"
                  onClick={() =>
                    copyPrompt(
                      `ux-${index}`,
                      issue.coding_prompt
                    )
                  }
                >
                  {copied === `ux-${index}` ? (
                    <Check size={16} />
                  ) : (
                    <Copy size={16} />
                  )}

                  AI 수정 프롬프트 복사
                </button>
              </div>
            </article>
          ))
        ) : (
          <p className="muted">
            UX 분석 결과가 없습니다.
          </p>
        )}
      </section>

      {/* AI 수정 가이드 */}
      {(isSample || report?.master_prompt) && (
        <section className="report-card">
          <div className="report-section-title">
            <Code2 size={21} />
            <h2>AI 수정 가이드</h2>
          </div>

          <p className="muted">
            Cursor, Claude Code, ChatGPT 등의
            AI 개발 도구에 입력해 보세요.
          </p>

          <div className="prompt-box">
            <pre>
              {report?.master_prompt ?? samplePrompt}
            </pre>

            <button
              className="copy-button"
              onClick={() =>
                copyPrompt(
                  "master",
                  report?.master_prompt ?? samplePrompt
                )
              }
            >
              {copied === "master" ? (
                <Check size={16} />
              ) : (
                <Copy size={16} />
              )}

              {copied === "master"
                ? "복사 완료"
                : "AI 수정 가이드 복사"}
            </button>
          </div>
        </section>
      )}

      {copyError && (
        <p className="audit-error" role="alert">
          {copyError}
        </p>
      )}
    </div>
  );
}