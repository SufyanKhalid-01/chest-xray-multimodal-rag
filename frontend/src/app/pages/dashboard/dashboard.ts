
import {
  Component,
  OnInit,
  computed,
  inject,
  signal,
} from '@angular/core';

import { RouterLink } from '@angular/router';
import { Navbar } from '../../layout/navbar/navbar';

import { DashboardService } from '../../services/dashboard.service';

import {
  CaseSummary,
  ConditionCount,
  DashboardStats,
  DashboardApiResponse,
} from '../../core/models';

@Component({
  selector: 'app-dashboard',
  imports: [RouterLink, Navbar],
  templateUrl: './dashboard.html',
  styleUrl: './dashboard.css',
})
export class Dashboard implements OnInit {

  private dashboardService = inject(DashboardService);

  stats = signal<DashboardStats | null>(null);

  recent = signal<CaseSummary[]>([]);

  counts = signal<ConditionCount[]>([]);

  loading = signal(true);

  error = signal('');
    reliability = signal<any>(null);
  selectedCondition = signal<string>('Cardiomegaly');

  currentReliability = computed(() => {
    const r = this.reliability();
    const c = this.selectedCondition();
    return r?.conditions?.[c] ?? null;
  });

  maxCount = computed(() =>
    Math.max(1, ...this.counts().map((c) => c.count))
  );

  ngOnInit() {
    this.loadDashboard();
    this.loadReliability();
  }

  loadDashboard() {
    this.loading.set(true);
    this.error.set('');

    this.dashboardService.getDashboard().subscribe({

      next: (response: DashboardApiResponse) => {

        // Map backend statistics to frontend model
        this.stats.set({
          totalCases: response.stats.total_cases,
          casesThisWeek: response.stats.cases_this_week,
          mostCommonCondition:
            response.stats.most_common_condition,
          noAbnormality:
            response.stats.no_abnormality_cases,
        });

        // Map recent cases
        this.recent.set(
          response.recent_cases.map((item) => ({
            reportId: item.report_number,
            date: item.analysis_date,
            conditions: item.predicted_conditions,
          }))
        );

        // Map condition distribution
        this.counts.set(
          Object.entries(response.condition_distribution).map(
            ([name, count]) => ({
              name,
              count,
            })
          )
        );

        this.loading.set(false);
      },

      error: (err) => {
        console.error('Dashboard API error:', err);

        this.error.set(
          'Unable to load dashboard data. Please try again.'
        );

        this.loading.set(false);
      },

    });
  }

  barWidth(count: number): number {
    return (count / this.maxCount()) * 100;
  }
    loadReliability() {
    this.dashboardService.getReliability().subscribe({
      next: (res) => this.reliability.set(res),
      error: (err) => console.error('Reliability API error:', err),
    });
  }

  selectCondition(name: string) {
    this.selectedCondition.set(name);
  }
}
