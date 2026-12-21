import { Routes } from '@angular/router';
import { Login } from './pages/login/login';
import { Dashboard } from './pages/dashboard/dashboard';
import { NewAnalysis } from './pages/new-analysis/new-analysis';
import { PreviousCases } from './pages/previous-cases/previous-cases';
import { authGuard } from './core/auth.guard';

export const routes: Routes = [
  { path: 'login', component: Login },
  { path: 'dashboard', component: Dashboard, canActivate: [authGuard] },
  { path: 'analysis', component: NewAnalysis, canActivate: [authGuard] },
  { path: 'cases', component: PreviousCases, canActivate: [authGuard] },
  { path: '', pathMatch: 'full', redirectTo: 'login' },
  { path: '**', redirectTo: 'login' },
];