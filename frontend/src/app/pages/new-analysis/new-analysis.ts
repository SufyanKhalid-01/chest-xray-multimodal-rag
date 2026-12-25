import { Component, OnDestroy, inject, signal } from '@angular/core';
import { Navbar } from '../../layout/navbar/navbar';
import { AnalysisResults } from '../../components/analysis-results/analysis-results';
import { AnalysisService } from '../../services/analysis.service';
import { ConfidenceService } from '../../services/confidence.service';
import { AnalysisResult } from '../../core/models';

const ALLOWED_TYPES = ['image/png', 'image/jpeg'];

@Component({
  selector: 'app-new-analysis',
  imports: [Navbar, AnalysisResults],
  templateUrl: './new-analysis.html',
  styleUrl: './new-analysis.css',
})
export class NewAnalysis implements OnDestroy {
  private analysisService = inject(AnalysisService);
  private confidenceService = inject(ConfidenceService);

  file = signal<File | null>(null);
  previewUrl = signal<string | null>(null);
  dragging = signal(false);
  loading = signal(false);
  error = signal('');
  result = signal<AnalysisResult | null>(null);

  onFileInput(event: Event) {
    const input = event.target as HTMLInputElement;
    const f = input.files?.[0];
    if (f) this.setFile(f);
    input.value = '';
  }

  onDragOver(event: DragEvent) {
    event.preventDefault();
    this.dragging.set(true);
  }

  onDragLeave() {
    this.dragging.set(false);
  }

  onDrop(event: DragEvent) {
    event.preventDefault();
    this.dragging.set(false);
    const f = event.dataTransfer?.files?.[0];
    if (f) this.setFile(f);
  }

  removeFile() {
    this.clearPreview();
    this.file.set(null);
    this.error.set('');
  }

  analyze() {
    const f = this.file();
    const url = this.previewUrl();
    if (!f || !url) return;

    this.loading.set(true);
    this.error.set('');
    this.analysisService.analyze(f, url).subscribe({
      next: (r) => {
        this.result.set(r);
        this.loading.set(false);
        this.loadConfidence(r);
      },
      error: () => {
        this.error.set('Analysis failed. Please try again.');
        this.loading.set(false);
      },
    });
  }

  newAnalysis() {
    this.result.set(null);
    this.removeFile();
  }

  ngOnDestroy() {
    this.clearPreview();
  }

  // US-06: once the bars are on screen, ask the backend for the confidence
  // of each prediction and attach it to the matching condition.
  private loadConfidence(r: AnalysisResult) {
    if (!r.caseId) return;

    this.confidenceService.getConfidence(r.caseId).subscribe({
      next: (reply) => {
        const predictions = r.predictions.map((p) => {
          const item = reply.items.find((i) => i.condition === p.condition);
          if (!item) return p;

          return {
            ...p,
            decision: item.prediction,
            confidence: item.confidence_percentage,
            level: item.level,
          };
        });

        // Only update if this result is still the one on screen.
        if (this.result() === r) {
          this.result.set({ ...r, predictions });
        }
      },
      // If confidence cannot be loaded, the bars still show as before.
      error: () => {},
    });
  }

  private setFile(f: File) {
    if (!ALLOWED_TYPES.includes(f.type)) {
      this.error.set('Please choose a PNG or JPG image.');
      return;
    }
    this.clearPreview();
    this.error.set('');
    this.file.set(f);
    this.previewUrl.set(URL.createObjectURL(f));
  }

  private clearPreview() {
    const url = this.previewUrl();
    if (url) URL.revokeObjectURL(url);
    this.previewUrl.set(null);
  }
}