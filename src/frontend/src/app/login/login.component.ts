import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { AuthService } from '../services/auth.service';

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [CommonModule, FormsModule], // FormsModule est essentiel pour [(ngModel)]
  templateUrl: './login.component.html',
  styleUrls: ['./login.component.css']
})
export class LoginComponent {

  // Objet pour stocker les identifiants saisis par l'utilisateur
  credentials = {
    username: '',
    password: ''
  };

  // Pour afficher un message en cas d'erreur
  errorMessage: string | null = null;

  constructor(
    private authService: AuthService,
    private router: Router
  ) {}

  /**
   * Appelé lors de la soumission du formulaire de connexion.
   */
  onSubmit(): void {
    this.authService.login(this.credentials).subscribe({
      next: () => {
        // En cas de succès, redirige l'utilisateur vers la page d'accueil.
        this.router.navigate(['/']);
      },
      error: (err) => {
        // En cas d'erreur, affiche un message.
        this.errorMessage = 'Nom d\'utilisateur ou mot de passe incorrect.';
        console.error('Erreur de connexion', err);
      }
    });
  }
}