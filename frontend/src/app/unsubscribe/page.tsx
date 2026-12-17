"use client";

import { useEffect, useState } from "react";

const API_URL = "https://ggulyxdpghlkjxqavoim.supabase.co/functions/v1/qualipage-unsubscribe";

const UUID_PATTERN =
  /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

type PageStatus =
  | "loading"
  | "ready"
  | "processing"
  | "success"
  | "invalid"
  | "error";

export default function UnsubscribePage() {
  const [leadId, setLeadId] = useState("");
  const [status, setStatus] =
    useState<PageStatus>("loading");

  useEffect(() => {
    const params = new URLSearchParams(
      window.location.search
    );

    const id = params.get("id") || "";

    if (!UUID_PATTERN.test(id)) {
      setStatus("invalid");
      return;
    }

    setLeadId(id);
    setStatus("ready");
  }, []);

  const handleUnsubscribe = async () => {
    if (
      !leadId ||
      status === "processing" ||
      status === "success"
    ) {
      return;
    }

    setStatus("processing");

    try {
      const response = await fetch(API_URL, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          id: leadId,
        }),
      });

      const data = await response.json();

      if (response.status === 404) {
        setStatus("invalid");
        return;
      }

      if (!response.ok || data.status !== "success") {
        throw new Error("Unsubscribe failed");
      }

      setStatus("success");
    } catch {
      setStatus("error");
    }
  };

  return (
    <main className="flex min-h-screen items-center
                     justify-center bg-slate-50 px-5 py-12">

      <div className="w-full max-w-[440px]
                      rounded-xl border border-slate-200
                      bg-white px-8 py-10 text-center">

        <a
          href="https://qualipage.zerofound.io"
          className="text-[26px] font-bold
                     text-[#0075f5] no-underline"
        >
          QualiPage
        </a>

        {status === "loading" && (
          <p className="mt-8 text-sm text-slate-500">
            확인 중입니다.
          </p>
        )}

        {(status === "ready" ||
          status === "processing" ||
          status === "error") && (
          <>
            <h1 className="mt-8 text-[22px]
                           font-bold text-slate-900">
              이메일 수신거부
            </h1>

            <p className="mt-4 text-sm leading-7
                          text-slate-500">
              QualiPage에서 발송하는 광고성 이메일의
              <br />
              수신을 거부하시겠습니까?
            </p>

            <button
              type="button"
              onClick={handleUnsubscribe}
              disabled={status === "processing"}
              className="mt-7 w-full rounded-lg
                         bg-[#0075f5] px-5 py-3.5
                         text-sm font-bold text-white
                         transition-colors
                         hover:bg-[#0065d8]
                         disabled:cursor-not-allowed
                         disabled:opacity-60"
            >
              {status === "processing"
                ? "처리 중..."
                : "수신거부"}
            </button>

            {status === "error" && (
              <p
                role="alert"
                className="mt-4 text-sm text-red-500"
              >
                처리 중 오류가 발생했습니다.
                <br />
                다시 시도해 주세요.
              </p>
            )}
          </>
        )}

        {status === "success" && (
          <div role="status">
            <div className="mx-auto mt-8 flex
                            h-14 w-14 items-center
                            justify-center rounded-full
                            bg-blue-50 text-[#0075f5]">

              <svg
                width="30"
                height="30"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
                aria-hidden="true"
              >
                <path d="M20 6 9 17l-5-5" />
              </svg>

            </div>

            <h1 className="mt-5 text-[22px]
                           font-bold text-slate-900">
              수신거부 완료
            </h1>

            <p className="mt-4 text-sm leading-7
                          text-slate-500">
              광고성 이메일 수신거부가
              <br />
              정상적으로 처리되었습니다.
            </p>
          </div>
        )}

        {status === "invalid" && (
          <>
            <h1 className="mt-8 text-[22px]
                           font-bold text-slate-900">
              유효하지 않은 링크입니다.
            </h1>

            <p className="mt-4 text-sm leading-7
                          text-slate-500">
              이메일의 수신거부 링크를
              <br />
              다시 확인해 주세요.
            </p>
          </>
        )}

        <footer className="mt-8 border-t
                           border-slate-200 pt-5
                           text-xs text-slate-400">
          QualiPage | ZEROFOUND STUDIO
        </footer>

      </div>
    </main>
  );
}
