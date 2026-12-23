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

// 공통 request() 함수
async function request<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const headers = new Headers(options.headers);

  if (!headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers,
    cache: "no-store",
  });

  if (!response.ok) {
    const error = await response.json().catch(() => null);

    // 추가
    console.error("[API VALIDATION ERROR]", error);

    throw new Error(
      typeof error?.detail === "string"
        ? error.detail
        : `API request failed (${response.status})`
    );
  }

  return response.json() as Promise<T>;
}


// STEP1. 사이트 진단 요청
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

// STEP2. 진단 결과 조회
export async function getAudit(id: string) {
  const response = await fetch(
    `${process.env.NEXT_PUBLIC_API_URL}/api/audits/${id}`,
    {
      method: "GET",
      cache: "no-store",
    }
  );

  if (!response.ok) {
    throw new Error(
      "진단 결과를 불러올 수 없습니다."
    );
  }

  return request<AuditResponse>(
    `/api/audits/${encodeURIComponent(id)}`
  );
}

// STEP3. 리포트 조회 (Free)
export function getFreeReport(reportId: string) {
  return request<FreeReportResponse>(
    `/api/reports/${encodeURIComponent(reportId)}/free`
  );
}


// STEP4. 상품 주문 요청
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

// STEP5. 상품 주문 상태 조회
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
      cache: "no-store",
    }
  );
}