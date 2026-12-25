
import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, map } from 'rxjs';
import { AnalysisResult } from '../core/models';

interface AnalysisApiResponse {
  success: boolean;
  message: string;
  case_id: string;
  filename: string;

  predictions: {
    probabilities: Record<string, number>;
    predicted_conditions: string[];
  };

  // US-16: MC Dropout uncertainty sent by the backend
  uncertainty?: {
    score: number;
    percentage: number;
    level: string;
    method: string;
    passes: number;
    note: string;
    items: {
      condition: string;
      uncertainty: number;
      uncertainty_percentage: number;
      level: string;
    }[];
  };

  gradcam: {
    condition: string;
    class_index: number;
    probability: number;
    image_base64: string;
  };

  segmentation: {
    mask_base64: string;
    lung_only_base64: string;
  };
}

@Injectable({ providedIn: 'root' })
export class AnalysisService {
  private readonly http = inject(HttpClient);

  private readonly API_URL = 'http://127.0.0.1:8000/api/analysis';

  analyze(file: File, imageUrl: string): Observable<AnalysisResult> {
    const formData = new FormData();

    formData.append('file', file);

    return this.http
      .post<AnalysisApiResponse>(
        `${this.API_URL}/predict`,
        formData
      )
      .pipe(
        map((response) => {
          const predictions = Object.entries(
            response.predictions.probabilities
          ).map(([condition, probability]) => {
            // US-16: find this condition's uncertainty in the reply
            const item = response.uncertainty?.items.find(
              (i) => i.condition === condition
            );

            return {
              condition,
              probability: probability / 100,
              uncertainty: item?.uncertainty,
              uncertaintyLevel: item?.level,
            };
          });

          return {
            reportId: 'Pending',
            caseId: response.case_id,
            uncertainty: response.uncertainty,
            imageUrl,

            gradcamUrl: response.gradcam.image_base64
              ? `data:image/png;base64,${response.gradcam.image_base64}`
              : null,

            maskUrl: `data:image/png;base64,${response.segmentation.mask_base64}`,

            lungOnlyUrl: `data:image/png;base64,${response.segmentation.lung_only_base64}`,

            predictions,

            noTargetAbnormality:
              response.predictions.predicted_conditions.length === 0,

            similarCases: [],
            findings: null,
            impression: null,
          };
        })
      );
  }
}
