import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { AuthService } from '../services/auth.service';

@Component({
  selector: 'app-signup',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink],
  templateUrl: './signup.component.html',
  styleUrls: ['../login/login.component.css'] // On réutilise le style de la page de login
})
export class SignupComponent {
  credentials = { username: '', password: '' };
  successMessage: string | null = null;
  errorMessage: string | null = null;

  constructor(private authService: AuthService, private router: Router) {}

  onSubmit(): void {
    this.authService.signup(this.credentials).subscribe({
      next: () => {
        this.successMessage = "Inscription réussie ! Vous allez être redirigé...";
        setTimeout(() => this.router.navigate(['/login']), 2000);
      },
      error: (err) => {
        this.errorMessage = "Erreur lors de l'inscription. L'utilisateur existe peut-être déjà.";
        console.error(err);
      }
    });
  }
}