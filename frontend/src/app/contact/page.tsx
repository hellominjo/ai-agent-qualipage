"use client";

import { useState, type FormEvent } from "react";
import { ArrowRight, CheckCircle2, Loader2 } from "lucide-react";
import Link from "next/link";

const API_URL = (
  process.env.NEXT_PUBLIC_API_URL || ""
).replace(/\/$/, "");

const CATEGORIES = [
  { value: "service", label: "서비스 이용 문의" },
  { value: "renewal", label: "사이트 개선 문의" },
  { value: "price", label: "이용권 관련 문의" },
  { value: "report", label: "진단 및 리포트 문의" },
  { value: "payment", label: "결제 및 환불 문의" },
  { value: "other", label: "기타 문의" },
];

export default function ContactPage() {
  const [category, setCategory] = useState("");
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [message, setMessage] = useState("");
  const [agreed, setAgreed] = useState(false);

  const [loading, setLoading] = useState(false);
  const [completed, setCompleted] = useState(false);
  const [error, setError] = useState("");

  const isValid =
    category &&
    name.trim() &&
    /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.trim()) &&
    message.trim() &&
    agreed;

  async function handleSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();

    if (loading || !isValid) return;

    setError("");
    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/api/contact`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          category,
          name: name.trim(),
          email: email.trim(),
          message: message.trim(),
          agreed,
        }),
      });

      const data = await response.json();

      if (!response.ok || data.status !== "sent") {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "문의 발송에 실패했습니다."
        );
      }

      setCompleted(true);

    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "문의 발송 중 오류가 발생했습니다."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="qp-contact">

      {/* Page Header */}
      <div className="qp-contact-header">
        <span>CONTACT US</span>

        <h1>무엇을 도와드릴까요?</h1>

        <p>
          서비스 이용부터 홈페이지 제작 및 관리까지
          <br />
          궁금한 사항을 문의해 주세요.
        </p>
      </div>

      <div className="qp-contact-container">

        {completed ? (

          /* 발송 완료 */
          <div className="qp-contact-completed">
            <CheckCircle2 size={48} strokeWidth={1.5} />

            <h2>문의가 접수되었습니다.</h2>

            <p>
              문의 내용을 확인한 후 입력하신
              <br />
              이메일로 답변드리겠습니다.
            </p>

            <Link href="/" className="qp-contact-submit">
              홈으로 돌아가기
              <ArrowRight size={16} />
            </Link>
          </div>

        ) : (

          /* 문의 폼 */
          <form
            className="qp-contact-form"
            onSubmit={handleSubmit}
            onChange={() => setError("")}
          >

            {/* 문의 종류 */}
            <div className="qp-contact-field">
              <label htmlFor="category">
                문의 종류 <em>*</em>
              </label>

              <select
                id="category"
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                required
              >
                <option value="">
                  문의 종류를 선택해 주세요.
                </option>

                {CATEGORIES.map((item) => (
                  <option key={item.value} value={item.value}>
                    {item.label}
                  </option>
                ))}
              </select>
            </div>

            {/* 이름 및 이메일 */}
            <div className="qp-contact-row">

              <div className="qp-contact-field">
                <label htmlFor="name">
                  이름 또는 회사 <em>*</em>
                </label>

                <input
                  id="name"
                  type="text"
                  placeholder="이름 또는 회사명"
                  value={name}
                  maxLength={100}
                  onChange={(e) => setName(e.target.value)}
                  required
                />
              </div>

              <div className="qp-contact-field">
                <label htmlFor="email">
                  이메일 <em>*</em>
                </label>

                <input
                  id="email"
                  type="email"
                  placeholder="name@example.com"
                  value={email}
                  maxLength={254}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                />
              </div>

            </div>

            {/* 문의 내용 */}
            <div className="qp-contact-field">

              <div className="qp-contact-label-row">
                <label htmlFor="message">
                  문의 내용 <em>*</em>
                </label>

                <span>{message.length} / 2000</span>
              </div>

              <textarea
                id="message"
                placeholder="문의 내용을 입력해 주세요."
                value={message}
                maxLength={2000}
                onChange={(e) => setMessage(e.target.value)}
                required
              />
            </div>

            {/* 개인정보 동의 */}
            <div className="qp-contact-agreement">
              <input
                id="agreed"
                type="checkbox"
                checked={agreed}
                onChange={(e) => setAgreed(e.target.checked)}
                required
              />

              <label htmlFor="agreed">
                [필수] 개인정보 수집 및 이용에 동의합니다.
              </label>

              <Link
                href="/privacy"
                target="_blank"
                rel="noopener noreferrer"
              >
                보기
              </Link>
            </div>

            {/* 오류 메시지 */}
            {error && (
              <div className="qp-contact-error" role="alert">
                {error}
              </div>
            )}

            {/* 발송 버튼 */}
            <button
              type="submit"
              className="qp-contact-submit"
              disabled={!isValid || loading}
            >
              {loading ? (
                <>
                  <Loader2
                    size={18}
                    className="qp-contact-spinner"
                  />
                  문의 발송 중...
                </>
              ) : (
                <>
                  문의 보내기
                  <ArrowRight size={18} />
                </>
              )}
            </button>

          </form>
        )}

        <p className="qp-contact-notice">
          문의 내용 확인 후 이메일로 답변드립니다.
        </p>

      </div>
    </main>
  );
}