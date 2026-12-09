import { Component } from '@angular/core';
import { CommonModule } from '@angular/common'; // Nécessaire pour *ngIf
import { RouterLink } from '@angular/router'; // Nécessaire pour routerLink
import { AuthService } from '../../services/auth.service';

@Component({
  selector: 'app-header',
  standalone: true,
  imports: [CommonModule, RouterLink], // Ajoutez CommonModule et RouterLink
  templateUrl: './header.component.html',
  styleUrl: './header.component.css'
})
export class HeaderComponent {
  // On injecte le service pour savoir si l'utilisateur est connecté
  constructor(public authService: AuthService) {}

  logout(): void {
    this.authService.logout();
  }
}