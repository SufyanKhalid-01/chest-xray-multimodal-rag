import { Component, OnInit, inject, signal } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { Navbar } from '../../layout/navbar/navbar';
import { AnalysisResults } from '../../components/analysis-results/analysis-results';
import { CaseService } from '../../services/case.service';
import { AnalysisResult, CaseSummary } from '../../core/models';

@Component({
  selector: 'app-previous-cases',
  imports: [Navbar, AnalysisResults],
  templateUrl: './previous-cases.html',
  styleUrl: './previous-cases.css',
})
export class PreviousCases implements OnInit {
  private caseService = inject(CaseService);
  private route = inject(ActivatedRoute);

  query = signal('');
  cases = signal<CaseSummary[]>([]);
  loading = signal(false);
  opened = signal<AnalysisResult | null>(null);
  message = signal('');

  ngOnInit() {
    this.search();
    // The dashboard links here with ?id=RPT-0043
    const id = this.route.snapshot.queryParamMap.get('id');
    if (id) this.open(id);
  }

  onInput(event: Event) {
    this.query.set((event.target as HTMLInputElement).value);
  }

  onSubmit(event: Event) {
    event.preventDefault();
    this.search();
  }

  search() {
    this.loading.set(true);
    this.caseService.searchCases(this.query()).subscribe((list) => {
      this.cases.set(list);
      this.loading.set(false);
    });
  }

  clear() {
    this.query.set('');
    this.search();
  }

  open(reportId: string) {
    this.message.set('');
    this.caseService.getCaseDetail(reportId).subscribe((detail) => {
      if (detail) {
        this.opened.set(detail);
      } else {
        this.message.set(`Case ${reportId} was not found.`);
      }
    });
  }

  back() {
    this.opened.set(null);
  }
}