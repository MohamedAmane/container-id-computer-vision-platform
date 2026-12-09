import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { Navire } from '../model/navire.type';
import { Conteneur } from '../model/conteneur.type';
import { Departement } from '../model/departement.type';

@Injectable({
  providedIn: 'root'
})
export class PointageService {

  // L'URL de base de notre API Django.
  private apiUrl = 'http://127.0.0.1:8000/api';

  constructor(private http: HttpClient) { }

  // --- Méthodes existantes pour lire les données ---

  getNavires(): Observable<Navire[]> {
    return this.http.get<Navire[]>(`${this.apiUrl}/navires/`);
  }

  getConteneursParNavire(navireId: number): Observable<Conteneur[]> {
    return this.http.get<Conteneur[]>(`${this.apiUrl}/navires/${navireId}/conteneurs/`);
  }

  getDepartements(): Observable<Departement[]> {
    return this.http.get<Departement[]>(`${this.apiUrl}/departements/`);
  }

  getDerniersPointages(): Observable<any[]> {
    return this.http.get<any[]>(`${this.apiUrl}/pointages/derniers/`);
  }

  creerPointage(pointageData: any): Observable<any> {
    return this.http.post(`${this.apiUrl}/pointages/`, pointageData);
  }


  // --- NOUVELLES MÉTHODES POUR LA CRÉATION ---

  /**
   * Envoie une requête POST pour créer un nouveau navire.
   * @param nom Le nom du navire à créer.
   * @returns Un Observable qui émettra la réponse du serveur (le navire créé).
   */
  creerNavire(nom: string): Observable<Navire> {
    const body = { nom: nom }; // On crée le corps de la requête, comme dans Postman
    return this.http.post<Navire>(`${this.apiUrl}/navires/creer/`, body);
  }

  /**
   * Envoie une requête POST pour créer un nouveau conteneur.
   * @param data Un objet contenant l'ID du conteneur et l'ID du navire associé.
   * @returns Un Observable qui émettra la réponse du serveur (le conteneur créé).
   */
  creerConteneur(data: { id_conteneur: string; navire: number }): Observable<Conteneur> {
    // Ici, l'objet 'data' a déjà le bon format, on peut l'envoyer directement.
    return this.http.post<Conteneur>(`${this.apiUrl}/conteneurs/creer/`, data);
  }

    // --- NOUVELLE MÉTHODE POUR L'UPLOAD D'IMAGE ---

  /**
   * Envoie une image et un ID de navire à l'API pour traitement.
   * @param navireId L'ID du navire sélectionné.
   * @param image Le fichier image à envoyer.
   * @returns Un Observable avec la réponse de l'API.
   */
  creerPointageParImage(navireId: number, image: File): Observable<any> {
    // Pour envoyer des fichiers, on doit utiliser un objet FormData.
    // C'est comme un formulaire HTML invisible.
    const formData = new FormData();

    // On ajoute les données au formulaire. Les noms ('navire_id', 'image')
    // doivent correspondre à ce que la vue Django attend.
    formData.append('navire_id', navireId.toString());
    formData.append('image', image, image.name);

    // On envoie la requête POST avec le FormData.
    // Angular s'occupe de mettre les bons en-têtes pour un upload de fichier.
    return this.http.post(`${this.apiUrl}/pointage-par-image/`, formData);
  }


  // --- NOUVELLE MÉTHODE POUR LE POINTAGE DE ZONE PAR IMAGE ---

  /**
   * Envoie une image et un nom de département à l'API pour un pointage de zone.
   * @param departement Le nom du département de destination.
   * @param image Le fichier image du conteneur.
   * @returns Un Observable avec la réponse de l'API.
   */
  creerPointageDeZoneParImage(departement: string, image: File): Observable<any> {
    const formData = new FormData();
    
    // Les noms ('departement', 'image') doivent correspondre à ce que la vue Django attend.
    formData.append('departement', departement);
    formData.append('image', image, image.name);

    return this.http.post(`${this.apiUrl}/pointage-de-zone-par-image/`, formData);
  }

}