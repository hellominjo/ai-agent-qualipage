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
  care: {
    monthly: number;
    yearly: number;
  };
  fix: number;
  optimization: number;
  build: number;
};

const rawPrices = process.env.NEXT_PUBLIC_SERVICE_PRICES;

if (!rawPrices) {
  throw new Error("NEXT_PUBLIC_SERVICE_PRICES is missing");
}

export const SERVICE_PRICES: ServicePrices = JSON.parse(rawPrices);

if (!SERVICE_PRICES.care) {
  throw new Error("Invalid SERVICE_PRICES: care is missing");
}

export const formatPrice = (price: number) =>
  `${price.toLocaleString("ko-KR")}`;