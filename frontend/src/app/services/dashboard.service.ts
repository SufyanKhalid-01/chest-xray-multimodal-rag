
import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { DashboardApiResponse } from '../core/models';

@Injectable({
  providedIn: 'root',
})
export class DashboardService {
  private readonly http = inject(HttpClient);

  private readonly API_URL = 'http://127.0.0.1:8000/api/dashboard';

  getDashboard(): Observable<DashboardApiResponse> {
    return this.http.get<DashboardApiResponse>(
      `${this.API_URL}/`
    );
  }
    getReliability(): Observable<any> {
    return this.http.get<any>('http://127.0.0.1:8000/api/evaluation/reliability');
  }
}
