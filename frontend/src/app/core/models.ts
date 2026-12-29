
// ---------- Analysis Models ----------

export interface Prediction {
  condition: string;
  probability: number;
  uncertainty?: number;
  // US-16 uncertainty level for this condition: Low, Moderate or High
  uncertaintyLevel?: string;
  // US-06 confidence: filled in after the backend's confidence reply arrives
  decision?: string;
  confidence?: number;
  level?: string;
}

export interface SimilarCase {
  reportId: string;
  similarity: number;
  conditions: string[];
  reportExcerpt: string;
}

// US-16: the uncertainty of the whole case (its most uncertain condition)
export interface UncertaintySummary {
  percentage: number;
  level: string;
  method: string;
  passes: number;
  note: string;
}

export interface AnalysisResult {
  reportId: string;
  caseId?: string;
  uncertainty?: UncertaintySummary;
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
// ---------- Confidence API Models (US-06) ----------

export interface ConfidenceApiItem {
  condition: string;
  prediction: string;
  probability: number;
  confidence: number;
  confidence_percentage: number;
  level: string;
}

export interface ConfidenceApiResponse {
  case_id: string;
  report_number: string;
  model_version: string | null;
  items: ConfidenceApiItem[];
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
