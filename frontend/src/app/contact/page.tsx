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

type FieldName =
  | "category"
  | "name"
  | "email"
  | "message"
  | "agreed";

type FormErrors = Partial<Record<FieldName, string>>;

export default function ContactPage() {
  const [category, setCategory] = useState("");
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [message, setMessage] = useState("");
  const [agreed, setAgreed] = useState(false);

  const [loading, setLoading] = useState(false);
  const [completed, setCompleted] = useState(false);
  const [error, setError] = useState("");

  // 신규 추가
  const [fieldErrors, setFieldErrors] = useState<FormErrors>({});

  // const isValid =
  //   category &&
  //   name.trim() &&
  //   /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.trim()) &&
  //   message.trim() &&
  //   agreed;

  function validateForm(): boolean {
  const errors: FormErrors = {};

  // 문의 종류
  if (!CATEGORIES.some((item) => item.value === category)) {
    errors.category = "문의 종류를 선택해 주세요.";
  }

  // 이름 또는 회사
  if (name.trim().length < 2) {
    errors.name = "이름 또는 회사명을 2자 이상 입력해 주세요.";
  } else if (name.trim().length > 100) {
    errors.name = "100자 이내로 입력해 주세요.";
  }

  // 이메일
  if (!email.trim()) {
    errors.email = "이메일을 입력해 주세요.";
  } else if (
    email.trim().length > 254 ||
    !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.trim())
  ) {
    errors.email = "올바른 이메일 주소를 입력해 주세요.";
  }

  // 문의 내용
  if (message.trim().length < 5) {
    errors.message = "문의 내용을 최소 10자 이상 입력해주세요.";
  } else if (message.trim().length > 2000) {
    errors.message = "최대 2000자 이내로 입력해 주세요.";
  }

  // 개인정보 동의
  if (!agreed) {
    errors.agreed = "개인정보 수집 및 이용에 동의해 주세요.";
  }

  setFieldErrors(errors);

  return Object.keys(errors).length === 0;
  }

  function clearFieldError(field: FieldName) {
    setFieldErrors((prev) => ({
      ...prev,
      [field]: undefined,
    }));

    setError("");
  }

  async function handleSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();

    if (loading) return;

    setError("");

    if (!validateForm()) return;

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
      if (err instanceof TypeError && err.message === "Failed to fetch") {
          setError("API 연결 중 오류가 발생하였습니다.");
        } else {
          setError(
            err instanceof Error
              ? err.message
              : "문의 발송 중 오류가 발생했습니다."
          );
        }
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
          서비스 이용부터 사이트 제작 및 관리까지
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
              문의 내용 확인 후 빠른 시일 내
              <br /> 
              이메일로 답변드리도록 하겠습니다.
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
            noValidate
          >

            {/* 문의 종류 */}
            <div className="qp-contact-field">
              <label htmlFor="category">
                문의 종류 <em>*</em>
              </label>

             <select
                id="category"
                value={category}
                className={fieldErrors.category ? "is-invalid" : ""}
                aria-invalid={!!fieldErrors.category}
                onChange={(e) => {
                  setCategory(e.target.value);
                  clearFieldError("category");
                }}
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

              {fieldErrors.category && (
                <span className="qp-contact-field-error">
                  {fieldErrors.category}
                </span>
              )}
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
                  className={fieldErrors.name ? "is-invalid" : ""}
                  aria-invalid={!!fieldErrors.name}
                  onChange={(e) => {
                    setName(e.target.value);
                    clearFieldError("name");
                  }}
                  required
                />

                {fieldErrors.name && (
                  <span className="qp-contact-field-error">
                    {fieldErrors.name}
                  </span>
                )}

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
                    className={fieldErrors.email ? "is-invalid" : ""}
                    aria-invalid={!!fieldErrors.email}
                    onChange={(e) => {
                      setEmail(e.target.value);
                      clearFieldError("email");
                    }}
                    required
                  />

                  {fieldErrors.email && (
                    <span className="qp-contact-field-error">
                      {fieldErrors.email}
                    </span>
                  )}
              </div>

            </div>

            {/* 문의 내용 */}
            <div className="qp-contact-field">

              <div className="qp-contact-label-row">
                <label htmlFor="message">
                  문의 내용 <em>*</em>
                </label>

                <span>{message.length} / 1000</span>
              </div>

              <textarea
                id="message"
                placeholder="문의 내용을 입력해 주세요."
                value={message}
                maxLength={2000}
                className={fieldErrors.message ? "is-invalid" : ""}
                aria-invalid={!!fieldErrors.message}
                onChange={(e) => {
                  setMessage(e.target.value);
                  clearFieldError("message");
                }}
                required
              />

              {fieldErrors.message && (
                <span className="qp-contact-field-error">
                  {fieldErrors.message}
                </span>
              )}
            </div>

            {/* 개인정보 동의 */}
            <div className="qp-contact-agreement">

              {fieldErrors.agreed && (
                <span className="qp-contact-field-error">
                  {fieldErrors.agreed}
                </span>
              )}

              <input
                id="agreed"
                type="checkbox"
                checked={agreed}
                onChange={(e) => {
                    setAgreed(e.target.checked);
                    clearFieldError("agreed");
                  }}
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
              disabled={loading}
            >
              {loading ? (
                <>
                  <Loader2
                    size={18}
                    className="qp-contact-spinner"
                  />
                  문의사항 접수중...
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

      </div>
    </main>
  );
}