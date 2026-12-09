import { HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { AuthService } from './auth.service';

// On exporte directement une fonction, pas une classe.
export const authInterceptor: HttpInterceptorFn = (req, next) => {

  // Pour obtenir notre service, on utilise inject() au lieu d'un constructeur
  const authService = inject(AuthService);
  const token = authService.getToken();

  // La logique reste exactement la même
  if (token) {
    const clonedRequest = req.clone({
      setHeaders: {
        Authorization: `Token ${token}`
      }
    });
    return next(clonedRequest);
  }

  return next(req);
};