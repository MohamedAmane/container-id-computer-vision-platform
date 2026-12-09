import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, tap } from 'rxjs';
import { Router } from '@angular/router';

@Injectable({
  providedIn: 'root'
})
export class AuthService {

  private apiUrl = 'http://127.0.0.1:8000/api';
  private readonly TOKEN_NAME = 'auth_token';
  private readonly USERNAME_NAME = 'auth_username';

  constructor(
    private http: HttpClient,
    private router: Router
  ) { }

  login(credentials: any): Observable<{ token: string }> {
    return this.http.post<{ token: string }>(`${this.apiUrl}/login/`, credentials).pipe(
      tap(response => {
        // Si la réponse du serveur est positive et contient un token
        if (response && response.token) {
          // 1. On sauvegarde le token
          this.setToken(response.token);

          // 2. LA LIGNE CRUCIALE : On sauvegarde aussi le nom d'utilisateur
          //    qui a servi à la connexion (`credentials.username`).
          localStorage.setItem(this.USERNAME_NAME, credentials.username);
        }
      })
    );
  }

  logout(): void {
    this.removeToken();
    // On s'assure de supprimer aussi le nom d'utilisateur à la déconnexion
    localStorage.removeItem(this.USERNAME_NAME);
    this.router.navigate(['/login']);
  }

  private setToken(token: string): void {
    localStorage.setItem(this.TOKEN_NAME, token);
  }

  private removeToken(): void {
    localStorage.removeItem(this.TOKEN_NAME);
  }

  getToken(): string | null {
    return localStorage.getItem(this.TOKEN_NAME);
  }

  isLoggedIn(): boolean {
    const token = this.getToken();
    return token !== null && token.length > 0;
  }

  getUsername(): string | null {
    return localStorage.getItem(this.USERNAME_NAME);
  }

  signup(credentials: any): Observable<any> {
    return this.http.post(`${this.apiUrl}/signup/`, credentials);
  }
}