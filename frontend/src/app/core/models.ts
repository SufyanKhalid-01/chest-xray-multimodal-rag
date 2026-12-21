
// ---------- Analysis Models ----------

export interface Prediction {
  condition: string;
  probability: number;
  uncertainty?: number;
}

export interface SimilarCase {
  reportId: string;
  similarity: number;
  conditions: string[];
  reportExcerpt: string;
}

export interface AnalysisResult {
  reportId: string;
  imageUrl: string;
  gradcamUrl: string | null;
 maskUrl?: string | null;
lungOnlyUrl?: string | null;
  predictions: Prediction[];
  noTargetAbnormality: boolean;
  similarCases: SimilarCase[];
  findings: string | null;
  impression: string | null;
}
// ---------- Dashboard UI Models ----------

export interface DashboardStats {
  totalCases: number;
  casesThisWeek: number;
  mostCommonCondition: string | null;
  noAbnormality: number;
}

export interface CaseSummary {
  reportId: string;
  date: string;
  conditions: string[];
}

export interface ConditionCount {
  name: string;
  count: number;
  none?: boolean;
}

export interface ReliabilityCurve {
  condition: string;
  points: { predicted: number; observed: number }[];
}

// ---------- Dashboard API Models ----------

export interface DashboardApiResponse {
  stats: {
    total_cases: number;
    cases_this_week: number;
    most_common_condition: string | null;
    no_abnormality_cases: number;
  };

  recent_cases: {
    case_id: string;
    report_number: string;
    analysis_date: string;
    status: string;
    predicted_conditions: string[];
  }[];

  condition_distribution: Record<string, number>;
}
