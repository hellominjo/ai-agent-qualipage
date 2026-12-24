import type {
  AuditResponse,
  FreeReportResponse,
  OrderRequest,
  OrderResponse,
  OrderStatusResponse,
} from "./types";

export type {
  ProcessingStatus,
  OrderResponse,
  OrderStatusResponse,
} from "./types";

export type DeliveryStatus = NonNullable<
  OrderStatusResponse["delivery_status"]
>;

const API_URL = (
  process.env.NEXT_PUBLIC_API_URL ||
  "http://localhost:8000"
).replace(/\/$/, "");


// ========================================
// 공통 API 오류 메시지
// ========================================

const API_ERROR_MESSAGES: Record<number, string> = {
  400: "잘못된 요청입니다.",
  401: "인증이 필요합니다.",
  403: "접근 권한이 없습니다.",
  404: "요청하신 정보를 찾을 수 없습니다.",
  408: "요청 시간이 초과되었습니다.",
  409: "이미 처리되었거나 중복된 요청입니다.",
  422: "입력 정보를 다시 확인해 주세요.",
  429: "요청이 너무 많습니다. 잠시 후 다시 시도해 주세요.",
  500: "서버 처리 중 오류가 발생하였습니다.",
  502: "서버 연결 중 오류가 발생하였습니다.",
  503: "서비스를 일시적으로 이용할 수 없습니다.",
  504: "서버 응답 시간이 초과되었습니다.",
};


// ========================================
// 공통 request() 함수
// ========================================

async function request<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {

  const headers = new Headers(options.headers);

  if (!headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  let response: Response;

  // 1. 네트워크 연결 오류 처리
  try {
    response = await fetch(`${API_URL}${path}`, {
      ...options,
      headers,
      cache: "no-store",
    });
  } catch (err) {

    if (err instanceof Error && err.name === "AbortError") {
      throw err;
    }

    throw new Error(
      "API 연결 중 오류가 발생하였습니다."
    );
  }

  // 2. HTTP 응답 오류 처리
  if (!response.ok) {

    // 응답 본문은 한 번만 읽음
    const error = await response.json().catch(() => null);

    // 개발 환경에서만 오류 정보 출력
    if (process.env.NODE_ENV === "development") {
      console.warn("[API ERROR]", {
        path,
        status: response.status,
        detail: error?.detail ?? error,
      });
    }

    let message =
      API_ERROR_MESSAGES[response.status] ||
      (response.status >= 500
        ? "서버 처리 중 오류가 발생하였습니다."
        : "API 요청 중 오류가 발생하였습니다.");

    // 백엔드에서 전달한 상세 메시지 사용
    if (
      response.status < 500 &&
      typeof error?.detail === "string" &&
      error.detail.trim()
    ) {
      message = error.detail;
    }

    throw new Error(message);
  }

  // 3. 정상 응답 처리
  try {
    return (await response.json()) as T;
  } catch {
    throw new Error(
      "서버 응답을 처리하는 중 오류가 발생하였습니다."
    );
  }
}


// ========================================
// STEP1. 사이트 진단 요청
// ========================================

export async function createAudit(
  url: string,
  mobile: boolean,
  auditType: "website" | "vibe" = "website"
): Promise<AuditResponse> {

  return request<AuditResponse>("/api/audits", {
    method: "POST",
    body: JSON.stringify({
      url,
      mobile,
      audit_type: auditType,
    }),
  });
}


// ========================================
// STEP2. 진단 결과 조회
// ========================================

export async function getAudit(
  id: string
): Promise<AuditResponse> {

  return request<AuditResponse>(
    `/api/audits/${encodeURIComponent(id)}`,
    {
      method: "GET",
    }
  );
}


// ========================================
// STEP3. 리포트 조회 (Free)
// ========================================

export function getFreeReport(
  reportId: string
): Promise<FreeReportResponse> {

  return request<FreeReportResponse>(
    `/api/reports/${encodeURIComponent(reportId)}/free`
  );
}


// ========================================
// STEP4. 상품 주문 요청
// ========================================

export function createOrder(
  data: OrderRequest
): Promise<OrderResponse> {

  return request<OrderResponse>("/api/orders", {
    method: "POST",
    body: JSON.stringify({
      product_code: data.product_code,
      report_id: data.report_id ?? null,
      buyer_name: data.buyer_name?.trim() || null,
      email: data.email.trim(),
      amount: data.amount,
    }),
  });
}


// ========================================
// STEP5. 상품 주문 상태 조회
// ========================================

export async function getOrderStatus(
  orderId: string,
  accessToken: string
): Promise<OrderStatusResponse> {

  return request<OrderStatusResponse>(
    `/api/orders/${encodeURIComponent(orderId)}`,
    {
      method: "GET",
      headers: {
        Authorization: `Bearer ${accessToken}`,
      },
    }
  );
}