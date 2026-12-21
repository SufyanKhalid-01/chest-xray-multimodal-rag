
import { Component, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { Router } from '@angular/router';
import { AuthService } from '../../core/auth.service';

@Component({
  selector: 'app-login',
  imports: [ReactiveFormsModule],
  templateUrl: './login.html',
  styleUrl: './login.css',
})
export class Login {
  private fb = inject(FormBuilder);
  private auth = inject(AuthService);
  private router = inject(Router);

  form = this.fb.nonNullable.group({
    username: ['', Validators.required],
    password: ['', Validators.required],
  });

  loading = signal(false);
  error = signal('');

  onSubmit() {
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      return;
    }

    this.loading.set(true);
    this.error.set('');

    const { username, password } = this.form.getRawValue();

    this.auth.login(username, password).subscribe({
      next: (response) => {
        this.loading.set(false);

        if (response.role === 'RADIOLOGIST') {
          this.router.navigate(['/dashboard']);
        } else {
          this.auth.logout();
          this.error.set('You are not authorized to access this application.');
        }
      },

      error: (err) => {
        this.loading.set(false);

        if (err.status === 401) {
          this.error.set('Invalid username or password.');
        } else if (err.status === 0) {
          this.error.set('Cannot connect to the server. Please try again.');
        } else {
          this.error.set('Login failed. Please try again.');
        }
      },
    });
  }
}
