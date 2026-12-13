export type Hospital = {
  ccn: string;
  name: string;
  state: string;
  city: string;
  system: string;
  hospital_type: string;
  overall_rating: number | null;
  system_evidence: string;
};
export type Measure = {
  measure_id: string;
  name: string;
  category: string;
  unit: string;
  direction: string;
  definition: string;
  methodology_url: string;
};
export type Performance = {
  id: string;
  ccn: string;
  hospital_name: string;
  state: string;
  system: string;
  measure_id: string;
  measure_name: string;
  category: string;
  period_id: string;
  period_label: string;
  value: number | null;
  unit: string;
  direction: string;
  value_status: string;
  footnote: string;
  footnote_text: string;
  comparison: string;
  snapshot_id: string;
  source_row: number;
  national?: number | null;
  gap?: {
    absolute: number | null;
    relative_percent: number | null;
    unfavorable: boolean | null;
  };
};
export type Issue = {
  id: string;
  ccn: string;
  measure_id: string;
  rule: string;
  severity: string;
  message: string;
  status: string;
  resolution: string;
  source_row: number;
};
export type Initiative = {
  id: string;
  title: string;
  ccn: string;
  measure_id: string;
  period_id: string;
  baseline: number;
  target: number;
  owner_role: string;
  hypothesis: string;
  status: string;
  actions: { text: string; due_date: string | null; done: boolean }[];
  cycles: { plan: string; do: string; study: string; act: string }[];
};
export const formatValue = (v: number | null | undefined, digits = 1) =>
  v == null
    ? "Not available"
    : new Intl.NumberFormat("en-US", { maximumFractionDigits: digits }).format(
        v,
      );

export type Period = {
  period_id: string;
  label: string;
  start_date: string;
  end_date: string;
};
export type Source = {
  snapshot_id: string;
  landing_page: string;
  dataset_id: string;
  title: string;
  url: string;
  sha256: string;
  retrieved_at: string;
  released: string;
  rows: number;
};
export type Overview = {
  total: number;
  available: number;
  coverage_percent: number | null;
  scope: string;
};
export type Quality = {
  total: number;
  summary: { rule: string; severity: string; n: number }[];
  rows: Issue[];
};
export type AuditEntry = {
  id: string;
  timestamp: string;
  role: string;
  action: string;
  object_id: string;
  detail: string;
};
export type Schedule = {
  id: string;
  report_type: string;
  cadence: string;
  next_due: string;
  recipient_roles: string;
};
export type History = {
  message: string;
  rows: {
    period_id: string;
    start_date: string;
    end_date: string;
    value: number | null;
    unit: string;
  }[];
  spc: { eligible: boolean; reason?: string };
};
export type Peer = Pick<
  Performance,
  "ccn" | "hospital_name" | "state" | "value" | "value_status" | "comparison"
> & {
  hospital_type: string;
  gap: NonNullable<Performance["gap"]>;
  percentile: number | null;
  outlier: boolean;
};
export type Benchmark = {
  rows: Peer[];
  statistics: { n: number; mean: number | null };
  official: { geography: string; value: number | null }[];
  period_id: string | null;
  method: string;
  percentile_method: string;
};
