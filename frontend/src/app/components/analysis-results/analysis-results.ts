
import { Component, input, signal } from '@angular/core';
import { AnalysisResult } from '../../core/models';

type Tab = 'gradcam' | 'similar' | 'report';

@Component({
  selector: 'app-analysis-results',
  templateUrl: './analysis-results.html',
  styleUrl: './analysis-results.css',
})
export class AnalysisResults {
  result = input.required<AnalysisResult>();
  tab = signal<Tab>('gradcam');
  selected = signal(0);

  pct(value: number): number {
    return Math.round(value * 100);
  }
}
