import { Component } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { HeaderComponent } from './components/header/header.component';
// Nous n'avons plus besoin d'importer HomeComponent ici

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [
    RouterOutlet,     // Pour le routing
    HeaderComponent   // Le header est toujours affiché
    // On enlève HomeComponent d'ici
  ],
  // On passe à un fichier externe pour le template, c'est plus propre
  templateUrl: './app.component.html',
  styleUrls: ['./app.component.css']
})
export class AppComponent {
  // Le titre n'est plus utilisé dans le template, on peut le garder ou l'enlever
  title = 'PC_App';
}