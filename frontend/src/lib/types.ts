export type AuditType = "website" | "vibe";

export type Device = "mobile" | "desktop";

export type Priority = "P1" | "P2" | "P3";

export interface Scores {
  [key: string]: number | null;

  performance: number | null;
  accessibility: number | null;
  seo: number | null;
  best_practices: number | null;
}

export interface AuditIssue {
  category: string;
  priority: Priority;
  title: string;
  evidence: string;
  description?: string;
  business_impact?: string;
  solution?: string;
  difficulty?: string;
  coding_prompt?: string;
}

export interface FreeReport {
  summary: string;
  scores: Scores;
  issue_count: number;
  top_issues: AuditIssue[];
}

export interface AuditResponse {
  audit_id: string;
  report_id: string | null;
  url: string;
  device: Device;
  audit_type?: AuditType;
  status: string;
  report_status?: string;
  scores: Scores;
  report: FreeReport | null;
  created_at?: string;
}

export interface FreeReportResponse {
  report_id: string;
  audit_id: string;
  status: string;
  report: FreeReport;
  created_at: string;
}

export interface VisionIssue {
  category: string;
  priority: Priority;
  title: string;
  evidence: string;
  solution: string;
  coding_prompt: string;
}

export interface VisionAnalysis {
  summary: string;
  strengths: string[];
  issues: VisionIssue[];
}

export interface PremiumReportData {
  summary: string;
  scores: Scores;
  strengths: string[];
  issues: AuditIssue[];
  quick_wins: string[];
  improvement_roadmap: string[];
  vision?: VisionAnalysis | null;
  master_prompt?: string;
}


export type ServicePrices = {
  open: number;
  report: number;
  care: {
    monthly: number;
    yearly: number;
  };
  fix: number;
  optimization: number;
  build: number;
};

export const SERVICE_PRICES: ServicePrices = JSON.parse(
  process.env.NEXT_PUBLIC_SERVICE_PRICES || "{}"
);

if (!SERVICE_PRICES.report) {
  throw new Error("Invalid SERVICE_PRICES: report is missing");
}

export const SERVICE_NAMES = JSON.parse(
  process.env.NEXT_PUBLIC_SERVICE_NAMES || "{}"
);

if (!SERVICE_NAMES.report) {
  throw new Error("Invalid SERVICE_NAMES: report is missing");
}


// ---------------------------------
// Order Types
// ---------------------------------

export type ProductCode =
  | "report"
  | "care_monthly"
  | "care_yearly"
  | "fix"
  | "optimization"
  | "build";

export type ProcessingStatus =
  | "pending"
  | "processing"
  | "completed"
  | "failed";

export interface OrderRequest {
  product_code: ProductCode;
  buyer_name?: string | null;
  report_id?: string | null;
  email: string;
  amount?: number;
}

export interface OrderResponse {
  order_id: string;
  product_code: ProductCode;
  buyer_name?: string | null;
  report_id: string | null;
  amount: number;
  currency: string;
  status: string;
  payment_provider: string;
  processing_status: ProcessingStatus;
  current_step: number;
  access_token: string | null;
  message: string;
}

export interface OrderStatusResponse {
  order_id: string;
  product_code: ProductCode;
  buyer_name?: string | null;
  report_id: string | null;
  status: string;
  processing_status: ProcessingStatus;
  current_step: number;
  delivery_status: "pending" | "sending" | "sent" | "failed" | null;
  file_name: string | null;
  download_url: string | null;
  completed_at: string | null;
  message: string;
}


// ---------------------------------
// Common
// ---------------------------------

export const orderId = "";

export const formatPrice = (price: number) =>
  `${price.toLocaleString("ko-KR")}`;
