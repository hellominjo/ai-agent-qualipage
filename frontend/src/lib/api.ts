import type {
  AuditResponse,
  FreeReportResponse,  
} from "./types";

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

// STEP4. 리포트 주문 요청
export type ProcessingStatus =
  | "pending"
  | "processing"
  | "completed"
  | "failed";

export type DeliveryStatus =
  | "pending"
  | "sending"
  | "sent"
  | "failed";

export interface OrderResponse {
  order_id: string;
  report_id: string;
  amount: number;
  currency: string;
  status: string;
  payment_provider: string;
  processing_status: ProcessingStatus;
  current_step: number;
  access_token: string | null;
  message: string;
}

export function createOrder(
  reportId: string,
  email: string
) {
  return request<OrderResponse>("/api/orders", {
    method: "POST",
    body: JSON.stringify({
      report_id: reportId,
      email: email.trim(),
    }),
  });
}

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

// STEP5. 리포트 주문 싱태
export interface OrderStatusResponse {
  order_id: string;
  report_id: string;
  status: string;
  processing_status: ProcessingStatus;
  current_step: number;
  delivery_status: DeliveryStatus | null;
  file_name: string | null;
  download_url: string | null;
  completed_at: string | null;
  message: string;
}