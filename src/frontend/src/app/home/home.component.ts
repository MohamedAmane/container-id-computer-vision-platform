import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule, NgForm } from '@angular/forms';
import { PointageService } from '../services/pointage.service';
import { Navire } from '../model/navire.type';
import { Conteneur } from '../model/conteneur.type';
import { Departement } from '../model/departement.type';
import { forkJoin, of } from 'rxjs';
import { catchError, map } from 'rxjs/operators';

@Component({
  selector: 'app-home',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './home.component.html',
  styleUrls: ['./home.component.css']
})
export class HomeComponent implements OnInit {

  // --- Propriétés pour les données affichées ---
  navires: Navire[] = [];
  conteneurs: Conteneur[] = [];
  departements: Departement[] = [];
  dernierPointages: any[] = [];

  // --- Propriétés pour le formulaire de POINTAGE PRINCIPAL ---
  pointingMode: 'manual' | 'image' = 'manual';
  selectedPointingFile: File | null = null;
  isPointingProcessing = false;

  // --- Propriétés pour la section "GÉRER LES DONNÉES" ---
  showAddNavireForm = false;
  nouveauNavireNom = '';
  
  showAddConteneurForm = false;
  addConteneurMode: 'manual' | 'image' = 'manual';
  selectedNavireForNewConteneur: number | null = null;
  nouveauConteneurId = '';
  selectedFiles: File[] = [];
  isProcessing = false; // Renommé pour éviter les conflits, ex: isProcessingAddConteneur
  imageUploadResults: any[] = [];
  
  // --- Messages pour l'utilisateur ---
  successMessage: string | null = null;
  errorMessage: string | null = null;

  constructor(private pointageService: PointageService) {}

  ngOnInit(): void {
    this.loadNavires();
    this.loadDepartements();
    this.loadDerniersPointages();
  }

  // --- Méthodes de chargement ---
  loadNavires(): void { this.pointageService.getNavires().subscribe(data => { this.navires = data; }); }
  loadDepartements(): void { this.pointageService.getDepartements().subscribe(data => { this.departements = data; }); }
  loadDerniersPointages(): void { this.pointageService.getDerniersPointages().subscribe(data => { this.dernierPointages = data; }); }
  onNavireChange(navireId: number): void {
    if (navireId) {
      this.pointageService.getConteneursParNavire(navireId).subscribe(data => { this.conteneurs = data; });
    } else {
      this.conteneurs = [];
    }
  }

  // --- Gestion de l'affichage des formulaires ---
  toggleAddNavireForm(): void {
    this.showAddNavireForm = !this.showAddNavireForm;
    if (this.showAddNavireForm) this.showAddConteneurForm = false;
  }
  toggleAddConteneurForm(): void {
    this.showAddConteneurForm = !this.showAddConteneurForm;
    if (this.showAddConteneurForm) {
      this.showAddNavireForm = false;
      this.resetConteneurForm();
    }
  }

  // --- Gestion de la sélection de fichiers ---
  onFileSelected(event: any): void {
    if (event.target.files.length > 0) this.selectedFiles = Array.from(event.target.files);
  }
  onPointingFileSelected(event: any): void {
    if (event.target.files && event.target.files.length > 0) this.selectedPointingFile = event.target.files[0];
  }

  // --- Méthodes de soumission ---

  onSubmit(form: NgForm): void {
    if (!form.valid) { this.displayMessage("Veuillez remplir tous les champs requis.", true); return; }
    if (this.pointingMode === 'manual') {
      this.pointageService.creerPointage(form.value).subscribe({
        next: () => {
          this.displayMessage('Pointage créé avec succès !');
          this.loadDerniersPointages();
          form.resetForm();
          this.pointingMode = 'manual';
        },
        error: (err) => this.displayMessage("Erreur lors de la création du pointage.", true)
      });
    } else if (this.pointingMode === 'image') {
      if (!this.selectedPointingFile) { this.displayMessage("Veuillez sélectionner une image.", true); return; }
      this.isPointingProcessing = true;
      this.pointageService.creerPointageDeZoneParImage(form.value.departement, this.selectedPointingFile).subscribe({
        next: (response) => {
          this.isPointingProcessing = false;
          this.displayMessage(response.message || 'Pointage par image réussi !');
          this.loadDerniersPointages();
          form.resetForm();
          this.pointingMode = 'manual';
        },
        error: (err) => {
          this.isPointingProcessing = false;
          const errorMessage = err.error?.error || err.error?.detail || "Erreur lors du traitement de l'image.";
          this.displayMessage(errorMessage, true);
        }
      });
    }
  }

  onSubmitNavire(): void {
    if (!this.nouveauNavireNom.trim()) { this.displayMessage('Le nom du navire ne peut pas être vide.', true); return; }
    this.pointageService.creerNavire(this.nouveauNavireNom).subscribe({
      next: (nouveauNavire) => {
        this.displayMessage(`Le navire "${nouveauNavire.nom}" a été créé avec succès !`);
        this.loadNavires();
        this.nouveauNavireNom = '';
        this.showAddNavireForm = false;
      },
      error: (err) => this.displayMessage("Erreur : Ce nom de navire existe peut-être déjà.", true)
    });
  }

  onSubmitConteneur(): void {
    if (!this.isConteneurFormValid()) { this.displayMessage("Veuillez sélectionner un navire et remplir les champs requis.", true); return; }
    if (this.addConteneurMode === 'manual') {
      const data = { id_conteneur: this.nouveauConteneurId, navire: this.selectedNavireForNewConteneur! };
      this.pointageService.creerConteneur(data).subscribe({
        next: (res) => {
          this.displayMessage(`Conteneur "${res.id_conteneur}" ajouté manuellement.`);
          this.resetConteneurForm();
          this.showAddConteneurForm = false;
        },
        error: () => this.displayMessage("Erreur : Cet ID de conteneur existe peut-être déjà.", true)
      });
    } else {
      this.isProcessing = true;
      this.imageUploadResults = [];
      const uploadObservables = this.selectedFiles.map(file => 
        this.pointageService.creerPointageParImage(this.selectedNavireForNewConteneur!, file).pipe(
          map(response => ({ ...response, imageName: file.name, success: true })),
          catchError(error => of({ imageName: file.name, success: false, message: 'Erreur de traitement' }))
        )
      );
      forkJoin(uploadObservables).subscribe(allResults => {
        this.isProcessing = false;
        this.imageUploadResults = allResults;
        this.loadDerniersPointages();
        const successCount = allResults.filter(r => r.success).length;
        this.displayMessage(`${successCount} sur ${allResults.length} conteneur(s) ajouté(s) avec succès.`);
      });
    }
  }

  // --- Fonctions utilitaires ---
  isConteneurFormValid(): boolean {
    if (!this.selectedNavireForNewConteneur) return false;
    if (this.addConteneurMode === 'manual') return this.nouveauConteneurId.trim() !== '';
    if (this.addConteneurMode === 'image') return this.selectedFiles.length > 0;
    return false;
  }
  private resetConteneurForm(): void {
    this.nouveauConteneurId = '';
    this.selectedFiles = [];
    this.imageUploadResults = [];
    this.isProcessing = false;
    this.selectedNavireForNewConteneur = null;
  }
  private displayMessage(message: string, isError: boolean = false): void {
    if (isError) {
      this.errorMessage = message;
      this.successMessage = null;
    } else {
      this.successMessage = message;
      this.errorMessage = null;
    }
    setTimeout(() => {
      this.successMessage = null;
      this.errorMessage = null;
    }, 5000);
  }
}