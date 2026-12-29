import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { ConfidenceApiResponse } from '../core/models';

// US-06: asks the backend how confident the model is for one saved case.
@Injectable({
  providedIn: 'root',
})
export class ConfidenceService {
  private readonly http = inject(HttpClient);

  private readonly API_URL = 'http://127.0.0.1:8000/api/confidence';

  getConfidence(caseId: string): Observable<ConfidenceApiResponse> {
    return this.http.get<ConfidenceApiResponse>(
      `${this.API_URL}/${caseId}`
    );
  }
}
