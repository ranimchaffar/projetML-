/**
 * JavaScript pour l'interface médecin - VERSION COMPLÈTE CORRIGÉE
 * Connecté au backend Python pour vraies prédictions
 */

// ============================================================================
// CONFIGURATION API
// ============================================================================

const API_BASE_URL = window.location.origin + '/api';

// ============================================================================
// VARIABLES GLOBALES
// ============================================================================

let currentPatientId = 1;
let analysisHistory = [];
let currentResults = [];
let currentTab = 'upload';
let currentAnalysisData = null;
const FEATURE_NAMES = [
    'radius_mean', 'texture_mean', 'perimeter_mean', 'area_mean',
    'smoothness_mean', 'compactness_mean', 'concavity_mean',
    'concave_points_mean', 'symmetry_mean', 'fractal_dimension_mean',
    'radius_se', 'texture_se', 'perimeter_se', 'area_se',
    'smoothness_se', 'compactness_se', 'concavity_se',
    'concave_points_se', 'symmetry_se', 'fractal_dimension_se',
    'radius_worst', 'texture_worst', 'perimeter_worst', 'area_worst',
    'smoothness_worst', 'compactness_worst', 'concavity_worst',
    'concave_points_worst', 'symmetry_worst', 'fractal_dimension_worst'
];

// ============================================================================
// FONCTIONS API - VRAIES PRÉDICTIONS
// ============================================================================

/**
 * Envoyer les données à l'API Python et obtenir de VRAIES prédictions
 */
async function getPrediction(features) {
    try {
        console.log('📤 Envoi prédiction à l\'API:', features.length, 'features');
        
        const response = await fetch(`${API_BASE_URL}/predict`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                features: features
            })
        });

        if (!response.ok) {
            const errorText = await response.text();
            console.error('❌ Réponse API non-OK:', response.status, errorText);
            throw new Error(`Erreur API ${response.status}: ${errorText}`);
        }

        const data = await response.json();
        console.log('📥 Réponse API reçue:', data);
        return data;
    } catch (error) {
        console.error('❌ Erreur lors de la prédiction:', error);
        showNotification(`Erreur: ${error.message}`, 'error');
        return null;
    }
}

/**
 * Analyser un fichier CSV via l'API
 */
async function analyzeCsvViaAPI(file) {
    try {
        console.log('📤 Envoi CSV à l\'API:', file.name);
        
        const formData = new FormData();
        formData.append('file', file);

        const response = await fetch(`${API_BASE_URL}/analyze`, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const errorText = await response.text();
            console.error('❌ Réponse CSV non-OK:', response.status, errorText);
            throw new Error(`Erreur API ${response.status}: ${errorText}`);
        }

        const data = await response.json();
        console.log('📥 Réponse CSV reçue:', data);
        return data;
    } catch (error) {
        console.error('❌ Erreur lors de l\'analyse CSV:', error);
        showNotification(`Erreur: ${error.message}`, 'error');
        return null;
    }
}

// ============================================================================
// FONCTIONS PRINCIPALES
// ============================================================================

/**
 * Analyser un fichier CSV
 */
async function analyzeCSV(file) {
    console.log('🔍 Analyse CSV:', file.name);
    
    const uploadArea = document.getElementById('upload-area');
    const resultsDiv = document.getElementById('upload-results');
    const statsDiv = document.getElementById('upload-stats');
    
    if (uploadArea) {
        uploadArea.innerHTML = '<i class="fas fa-spinner fa-spin"></i><p>Analyse en cours...</p>';
        uploadArea.style.borderColor = '#2196F3';
    }
    
    // Afficher la progression
    const progressBar = document.getElementById('upload-progress');
    if (progressBar) {
        progressBar.style.display = 'block';
        const progressFill = progressBar.querySelector('.progress-fill');
        if (progressFill) progressFill.style.width = '50%';
    }
    
    // Appel à l'API
    const apiResults = await analyzeCsvViaAPI(file);
    
    // Réinitialiser la zone d'upload
    if (uploadArea) {
        uploadArea.innerHTML = `
            <i class="fas fa-cloud-upload-alt"></i>
            <p>Glissez-déposez votre fichier CSV ici</p>
            <p class="upload-hint">ou cliquez pour sélectionner</p>
        `;
        uploadArea.style.borderColor = '#ddd';
    }
    
    // Cacher la barre de progression
    if (progressBar) {
        progressBar.style.display = 'none';
    }
    
    if (apiResults) {
        if (apiResults.error) {
            showNotification(`Erreur: ${apiResults.error}`, 'error');
        } else {
            processUploadResults(apiResults);
            showNotification(`Analyse CSV terminée (${apiResults.predictions?.length || 0} résultats)`, 'success');
        }
    }
}

/**
 * Traiter les résultats de l'upload CSV
 */
function processUploadResults(apiResults) {
    console.log('🔄 Traitement des résultats upload:', apiResults);
    
    if (!apiResults || typeof apiResults !== 'object') {
        console.error('❌ Résultats invalides');
        showNotification('Format de réponse invalide', 'error');
        return;
    }
    
    // Vérifier si on a des prédictions ou une seule prédiction
    let predictions = [];
    if (Array.isArray(apiResults.predictions)) {
        predictions = apiResults.predictions;
    } else if (apiResults.prediction !== undefined) {
        // Si c'est une seule prédiction (pour compatibilité)
        predictions = [apiResults];
    }
    
    // Réinitialiser les résultats
    currentResults = [];
    
    // Calculer les statistiques
    let total = 0;
    let beninCount = 0;
    let malinCount = 0;
    
    predictions.forEach((pred, index) => {
        total++;
        
        // Déterminer si c'est malin ou bénin
        let isMalin = false;
        let confidence = 0;
        
        if (pred && typeof pred === 'object') {
            isMalin = pred.prediction === 1 || 
                      pred.label === "Malin" || 
                      pred.label === "MALIN" ||
                      (pred.result && pred.result.includes("MALIN"));
            
            confidence = pred.confidence || 
                        (pred.probabilities && Math.max(...Object.values(pred.probabilities))) || 
                        0.5;
        }
        
        if (isMalin) {
            malinCount++;
        } else {
            beninCount++;
        }
        
        // Ajouter aux résultats courants
        currentResults.push({
            id: index + 1,
            result: isMalin ? "MALIN" : "BÉNIN",
            details: getDetailsFromPrediction(pred),
            confidence: confidence,
            rawPrediction: pred
        });
    });
    
    // Mettre à jour les statistiques d'affichage
    updateUploadStats(total, beninCount, malinCount);
    
    // Afficher les résultats dans le tableau
    displayUploadResults();
    
    // Mettre à jour les statistiques globales
    updateGlobalStats(total);
}

/**
 * Mettre à jour les statistiques de l'upload
 */
function updateUploadStats(total, benin, malin) {
    const totalElem = document.getElementById('upload-total-count');
    const beninElem = document.getElementById('upload-benin-count');
    const malinElem = document.getElementById('upload-malin-count');
    const statsDiv = document.getElementById('upload-stats');
    const resultsDiv = document.getElementById('upload-results');
    
    if (totalElem) totalElem.textContent = total;
    if (beninElem) beninElem.textContent = benin;
    if (malinElem) malinElem.textContent = malin;
    
    // Afficher les conteneurs
    if (statsDiv) statsDiv.style.display = 'block';
    if (resultsDiv) resultsDiv.style.display = 'block';
}

/**
 * Afficher les résultats de l'upload dans le tableau
 */
function displayUploadResults() {
    const tbody = document.getElementById('upload-results-body');
    const container = document.getElementById('upload-results');
    
    if (!tbody || !container) {
        console.error('❌ Éléments HTML non trouvés');
        return;
    }
    
    // Vider le tableau
    tbody.innerHTML = '';
    
    if (currentResults.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="4" class="empty-state">Aucun résultat à afficher</td>
            </tr>
        `;
        return;
    }
    
    // Ajouter chaque résultat au tableau
    currentResults.forEach(result => {
        const row = document.createElement('tr');
        
        // Déterminer la classe CSS en fonction du résultat
        const badgeClass = result.result === "MALIN" ? 'badge-malin' : 'badge-benin';
        
        // Formater la confiance
        const confidencePercent = Math.round(result.confidence * 100);
        const confidenceBar = getConfidenceBar(confidencePercent);
        
        row.innerHTML = `
            <td>${result.id}</td>
            <td>
                <span class="${badgeClass}">
                    ${result.result}
                </span>
            </td>
            <td>
                ${result.details}
            </td>
            <td>
                ${confidenceBar}
            </td>
        `;
        
        tbody.appendChild(row);
    });
    
    // Afficher le conteneur si caché
    container.style.display = 'block';
}

/**
 * Générer la barre de confiance
 */
function getConfidenceBar(percent) {
    let color = '#28a745'; // Vert par défaut
    if (percent < 70) color = '#ffc107'; // Jaune
    if (percent < 50) color = '#dc3545'; // Rouge
    
    return `
        <div class="confidence-container">
            <div class="confidence-bar" style="width: ${percent}%; background-color: ${color};">
                <span class="confidence-text">${percent}%</span>
            </div>
        </div>
    `;
}

/**
 * Fonction pour générer les détails (version corrigée)
 */
function getDetailsFromPrediction(pred) {
    // Validation des données
    if (!pred || typeof pred !== 'object') {
        return "❌ Erreur: données de prédiction invalides";
    }
    
    // Déterminer si malin
    const isMalin = (
        pred.prediction === 1 || 
        pred.label === "Malin" || 
        pred.label === "MALIN" ||
        (pred.result && pred.result.includes("MALIN"))
    );
    
    // Obtenir le pourcentage de confiance
    let confidencePercent = 50; // Valeur par défaut
    try {
        if (typeof pred.confidence === 'number') {
            confidencePercent = pred.confidence * 100;
        } else if (pred.confidence !== undefined && pred.confidence !== null) {
            const match = String(pred.confidence).match(/(\d+\.?\d*)/);
            confidencePercent = match ? parseFloat(match[1]) : 50;
        } else if (pred.probabilities) {
            // Calculer la confiance à partir des probabilités
            const values = Object.values(pred.probabilities);
            if (values.length > 0) {
                confidencePercent = Math.max(...values) * 100;
            }
        }
    } catch (e) {
        console.error('Erreur lors de la lecture de la confiance:', e);
    }
    
    // Générer le message en fonction du résultat et de la confiance
    if (isMalin) {
        if (confidencePercent >= 95) {
            return "⚠️ TUMEUR AGRESSIVE DÉTECTÉE - Intervention urgente recommandée";
        } else if (confidencePercent >= 90) {
            return "🔴 SUSPICION FORTE DE MALIGNITÉ - Biopsie immédiate conseillée";
        } else if (confidencePercent >= 85) {
            return "🟠 CARACTÈRES MALINS PROBABLES - Consultation oncologique nécessaire";
        } else if (confidencePercent >= 80) {
            return "🟡 ANOMALIES SUSPECTES - Examens complémentaires requis";
        } else if (confidencePercent >= 70) {
            return "🟢 INDICES DE MALIGNITÉ - Surveillance rapprochée recommandée";
        } else {
            return "⚪️ INCERTITUDE MODÉRÉE - Second avis conseillé";
        }
    } else {
        // Cas Bénin
        if (confidencePercent >= 95) {
            return "✅ TISSU SAIN - Aucune anomalie maligne détectée";
        } else if (confidencePercent >= 90) {
            return "🟢 FORTE PROBABILITÉ BÉNIGNE - Surveillance standard";
        } else if (confidencePercent >= 85) {
            return "🟡 LÉGÈRES ATYPIES - Contrôle à 1 an recommandé";
        } else if (confidencePercent >= 80) {
            return "🟠 MODIFICATIONS BÉNIGNES - Suivi à 6 mois conseillé";
        } else if (confidencePercent >= 70) {
            return "⚪️ CARACTÈRES INDÉTERMINÉS - Nouvel examen suggéré";
        } else {
            return "❓ INCERTITUDE SIGNIFICATIVE - Investigations approfondies";
        }
    }
}

/**
 * Prédiction manuelle
 */
async function predictManual() {
    console.log('🔍 Analyse manuelle en cours...');
    
    const resultsDiv = document.getElementById('manual-results');
    if (resultsDiv) {
        resultsDiv.style.display = 'block';
        resultsDiv.innerHTML = `
            <div class="loading-state">
                <i class="fas fa-spinner fa-spin"></i>
                <p>Analyse en cours par les modèles IA...</p>
            </div>
        `;
    }
    
    // Récupérer les valeurs du formulaire
    const features = [];
    let hasError = false;
    
    for (let i = 0; i < 30; i++) {
        const input = document.getElementById(`feature_${i}`);
        if (!input) {
            showNotification('Formulaire incomplet', 'error');
            hasError = true;
            break;
        }
        
        const value = parseFloat(input.value);
        if (isNaN(value)) {
            showNotification(`Veuillez entrer une valeur valide pour le champ ${i + 1}`, 'error');
            hasError = true;
            break;
        }
        features.push(value);
    }
    
    if (hasError) {
        if (resultsDiv) resultsDiv.style.display = 'none';
        return;
    }
    
    // Vérifier le nombre de features
    if (features.length !== 30) {
        showNotification(`Erreur: ${features.length} valeurs au lieu de 30`, 'error');
        if (resultsDiv) resultsDiv.style.display = 'none';
        return;
    }
    
    // Appel à l'API
    const apiResult = await getPrediction(features);
    
    if (apiResult && !apiResult.error) {
        displayManualResult(apiResult);
        showNotification('Analyse manuelle terminée', 'success');
    } else {
        if (resultsDiv) resultsDiv.style.display = 'none';
    }
}

/**
 * Afficher le résultat de la saisie manuelle
 */
function displayManualResult(prediction) {
    const container = document.getElementById('manual-results');
    if (!container) return;
    
    const isMalin = prediction.prediction === 1 || prediction.label === "Malin";
    const confidence = prediction.confidence || 0;
    const confidencePercent = Math.round(confidence * 100);
    
    container.innerHTML = `
        <div class="stats-container">
            <h5>📊 Résultat de l'analyse</h5>
            <div class="row">
                <div class="col-md-12">
                    <div class="stat-item">
                        <strong>Diagnostic:</strong> 
                        <span id="manual-diagnosis" class="stat-value ${isMalin ? 'stat-malin' : 'stat-benin'}">
                            ${isMalin ? 'MALIN' : 'BÉNIN'}
                        </span>
                    </div>
                    <div class="stat-item">
                        <strong>Niveau de confiance:</strong> 
                        <span id="manual-confidence" class="stat-value">
                            ${confidencePercent}%
                        </span>
                    </div>
                    <div class="stat-item">
                        <strong>Détails:</strong> 
                        <span id="manual-details" class="stat-value">
                            ${getDetailsFromPrediction(prediction)}
                        </span>
                    </div>
                </div>
            </div>
        </div>
        
        <div class="mt-4">
            <button onclick="exportManualResult()" class="btn btn-primary">
                <i class="fas fa-download"></i> Exporter le rapport
            </button>
            <button onclick="saveToHistory()" class="btn btn-outline-success ml-2">
                <i class="fas fa-save"></i> Sauvegarder dans l'historique
            </button>
        </div>
    `;
}

/**
 * Exporter le résultat manuel
 */
function exportManualResult() {
    const diagnosis = document.getElementById('manual-diagnosis');
    const confidence = document.getElementById('manual-confidence');
    const details = document.getElementById('manual-details');
    
    if (!diagnosis || !confidence || !details) {
        showNotification('Impossible d\'exporter: données manquantes', 'error');
        return;
    }
    
    const csvContent = `Diagnostic,Confiance,Détails\n"${diagnosis.textContent}","${confidence.textContent}","${details.textContent}"\n\nDate,${new Date().toLocaleString('fr-FR')}`;
    
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `diagnostic_${new Date().toISOString().slice(0, 10)}.csv`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
    
    showNotification('Résultat exporté avec succès', 'success');
}

/**
 * Sauvegarder dans l'historique
 */
function saveToHistory() {
    // À implémenter avec une base de données réelle
    showNotification('Fonctionnalité à implémenter', 'info');
}

/**
 * Mettre à jour les statistiques globales
 */
function updateGlobalStats(additionalAnalyses = 0) {
    const totalPatientsElem = document.getElementById('total-patients');
    const todayAnalysesElem = document.getElementById('today-analyses');
    
    if (totalPatientsElem) {
        const currentTotal = parseInt(totalPatientsElem.textContent) || 0;
        totalPatientsElem.textContent = currentTotal + additionalAnalyses;
    }
    
    if (todayAnalysesElem) {
        const currentToday = parseInt(todayAnalysesElem.textContent) || 0;
        todayAnalysesElem.textContent = currentToday + additionalAnalyses;
    }
}

// ============================================================================
// FONCTIONS D'INITIALISATION
// ============================================================================

/**
 * Initialiser le formulaire manuel
 */
function initManualForm() {
    const formGrid = document.getElementById('features-grid');
    if (!formGrid) return;
    
    formGrid.innerHTML = '';
    
    // Créer les champs pour les 30 features
    for (let i = 0; i < FEATURE_NAMES.length; i++) {
        const featureName = FEATURE_NAMES[i];
        const displayName = featureName.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
        
        const col = document.createElement('div');
        col.className = 'col-md-4';
        col.innerHTML = `
            <div class="form-group">
                <label for="feature_${i}" class="form-label">${displayName}</label>
                <input type="number" 
                       step="0.001" 
                       id="feature_${i}" 
                       class="form-control" 
                       placeholder="0.000" 
                       required>
            </div>
        `;
        formGrid.appendChild(col);
    }
    
    // Gérer la soumission du formulaire
    const form = document.getElementById('manual-form');
    if (form) {
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            predictManual();
        });
    }
}

/**
 * Initialiser l'upload
 */
function initUpload() {
    const uploadArea = document.getElementById('upload-area');
    const fileInput = document.getElementById('csv-file');
    
    if (!uploadArea || !fileInput) {
        console.error('❌ Éléments upload non trouvés');
        return;
    }
    
    // Gestion du clic sur la zone d'upload
    uploadArea.addEventListener('click', () => fileInput.click());
    
    // Gestion du drag & drop
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });
    
    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
    });
    
    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            const file = files[0];
            if (file.name.endsWith('.csv')) {
                fileInput.files = files;
                analyzeCSV(file);
            } else {
                showNotification('Veuillez uploader un fichier CSV (.csv)', 'error');
            }
        }
    });
    
    // Gestion du changement de fichier
    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            analyzeCSV(e.target.files[0]);
        }
    });
}

// ============================================================================
// FONCTIONS UTILITAIRES
// ============================================================================

/**
 * Afficher une notification
 */
function showNotification(message, type = 'info') {
    // Créer la notification
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    
    let icon = 'info-circle';
    if (type === 'success') icon = 'check-circle';
    if (type === 'error') icon = 'exclamation-triangle';
    if (type === 'warning') icon = 'exclamation-circle';
    
    notification.innerHTML = `
        <i class="fas fa-${icon}"></i>
        <span>${message}</span>
    `;
    
    // Style de la notification
    Object.assign(notification.style, {
        position: 'fixed',
        top: '20px',
        right: '20px',
        padding: '15px 25px',
        background: type === 'error' ? '#f44336' : 
                   type === 'success' ? '#4CAF50' : 
                   type === 'warning' ? '#FF9800' : '#2196F3',
        color: 'white',
        borderRadius: '5px',
        boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
        zIndex: '9999',
        display: 'flex',
        alignItems: 'center',
        gap: '10px',
        fontWeight: '500',
        animation: 'slideIn 0.3s ease-out'
    });
    
    // Ajouter au document
    document.body.appendChild(notification);
    
    // Supprimer après 3 secondes
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease-in';
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 300);
    }, 3000);
}

/**
 * Tester le système de prédiction
 */
function testPredictionSystem() {
    console.log("=== TEST DU SYSTÈME DE PRÉDICTION ===");
    
    // Données de test
    const testPredictions = [
        {
            prediction: 1,
            confidence: 0.96,
            label: "Malin",
            probabilities: { benin: 0.04, malin: 0.96 }
        },
        {
            prediction: 0,
            confidence: 0.88,
            label: "Bénin",
            probabilities: { benin: 0.88, malin: 0.12 }
        },
        {
            prediction: 1,
            confidence: 0.75,
            label: "Malin",
            probabilities: { benin: 0.25, malin: 0.75 }
        }
    ];
    
    console.log("Test 1 - Haut risque:");
    console.log(getDetailsFromPrediction(testPredictions[0]));
    
    console.log("Test 2 - Bénin:");
    console.log(getDetailsFromPrediction(testPredictions[1]));
    
    console.log("Test 3 - Risque modéré:");
    console.log(getDetailsFromPrediction(testPredictions[2]));
    
    console.log("=== FIN DU TEST ===");
}

// ============================================================================
// FONCTIONS DE GESTION DES ONGLETS
// ============================================================================

/**
 * Changer d'onglet
 */
function switchTab(tabName) {
    // Mettre à jour la variable globale
    currentTab = tabName;
    
    // Cacher tous les onglets
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    
    // Désactiver tous les boutons d'onglets
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Activer l'onglet sélectionné
    const tabElement = document.getElementById(`tab-${tabName}`);
    if (tabElement) {
        tabElement.classList.add('active');
    }
    
    // Activer le bouton correspondant
    document.querySelectorAll('.tab-btn').forEach(btn => {
        if (btn.textContent.includes(tabName) || btn.onclick?.toString().includes(tabName)) {
            btn.classList.add('active');
        }
    });
    
    // Actions spécifiques par onglet
    switch(tabName) {
        case 'results':
            loadHistory();
            break;
        case 'comparison':
            initComparisonChart();
            break;
    }
}

/**
 * Charger l'historique
 */
function loadHistory() {
    // À implémenter avec une vraie API
    const tbody = document.getElementById('results-tbody');
    if (tbody) {
        tbody.innerHTML = `
            <tr>
                <td colspan="6" class="empty-state">
                    <i class="fas fa-history"></i>
                    <p>Historique vide</p>
                    <small>Effectuez des analyses pour les voir apparaître ici</small>
                </td>
            </tr>
        `;
    }
}

/**
 * Initialiser le graphique de comparaison
 */
function initComparisonChart() {
    const canvas = document.getElementById('comparison-chart');
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    const chart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['SVM', 'MLP', 'KNN-L1', 'KNN-L2', 'Softmax', 'LinReg'],
            datasets: [{
                label: 'Précision (%)',
                data: [96.2, 97.8, 94.5, 95.1, 93.7, 91.2],
                backgroundColor: [
                    '#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', 
                    '#9966FF', '#FF9F40'
                ]
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: false
                },
                title: {
                    display: true,
                    text: 'Performance des modèles'
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    title: {
                        display: true,
                        text: 'Précision (%)'
                    }
                }
            }
        }
    });
}

// ============================================================================
// INITIALISATION AU CHARGEMENT
// ============================================================================

document.addEventListener('DOMContentLoaded', function() {
    console.log('🚀 Interface médecin initialisée');
    console.log('🔗 API configurée sur:', API_BASE_URL);
    
    // Initialiser les composants
    initManualForm();
    initUpload();
    
    // Tester la connexion API
    fetch(`${API_BASE_URL}/status`)
        .then(response => {
            if (!response.ok) throw new Error(`HTTP ${response.status}`);
            return response.json();
        })
        .then(data => {
            console.log('✅ API Status:', data);
            showNotification(`API connectée - ${data.total_models || 6} modèles chargés`, 'success');
        })
        .catch(err => {
            console.error('❌ Erreur connexion API:', err);
            showNotification('Erreur de connexion au serveur', 'error');
        });
    
    // Lancer le test système (optionnel)
    testPredictionSystem();
});
// Dans static/js/doctor.js, vérifiez la fonction d'upload :

async function uploadCSV() {
    const fileInput = document.getElementById('csvFile');
    const file = fileInput.files[0];
    
    if (!file) {
        showAlert('Veuillez sélectionner un fichier CSV', 'warning');
        return;
    }
    
    // Vérifier que c'est un CSV
    if (!file.name.toLowerCase().endsWith('.csv')) {
        showAlert('Veuillez sélectionner un fichier CSV (.csv)', 'warning');
        return;
    }
    
    // Vérifier la taille
    if (file.size === 0) {
        showAlert('Le fichier est vide', 'warning');
        return;
    }
    
    console.log('Fichier à uploader:', file.name, 'Taille:', file.size, 'bytes');
    
    const formData = new FormData();
    formData.append('file', file);
    
    try {
        showAlert('Analyse en cours...', 'info');
        
        const response = await fetch('/api/analyze', {
            method: 'POST',
            body: formData
            // NE PAS ajouter Content-Type header, FormData le fait automatiquement
        });
        
        const result = await response.json();
        
        if (!response.ok) {
            showAlert(`Erreur: ${result.error || 'Erreur inconnue'}`, 'error');
            return;
        }
        
        // Afficher les résultats
        displayCSVResults(result);
        showAlert('Analyse terminée avec succès', 'success');
        
    } catch (error) {
        console.error('Erreur upload:', error);
        showAlert(`Erreur lors de l'upload: ${error.message}`, 'error');
    }
}

// Ajoutez un log pour voir ce qui est envoyé
document.getElementById('csvFile').addEventListener('change', function(e) {
    const file = e.target.files[0];
    if (file) {
        console.log('Fichier sélectionné:', {
            name: file.name,
            size: file.size,
            type: file.type,
            lastModified: file.lastModified
        });
    }
});
// ============================================================================
// AJOUTER DES ANIMATIONS CSS
// ============================================================================

const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    
    @keyframes slideOut {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
    
    .badge-malin {
        background-color: #dc3545;
        color: white;
        padding: 4px 12px;
        border-radius: 20px;
        font-weight: bold;
        display: inline-block;
    }
    
    .badge-benin {
        background-color: #28a745;
        color: white;
        padding: 4px 12px;
        border-radius: 20px;
        font-weight: bold;
        display: inline-block;
    }
    
    .confidence-container {
        width: 100%;
        background-color: #e9ecef;
        border-radius: 10px;
        overflow: hidden;
        height: 24px;
        position: relative;
    }
    
    .confidence-bar {
        height: 100%;
        border-radius: 10px;
        transition: width 0.5s ease;
        display: flex;
        align-items: center;
        justify-content: center;
        min-width: 40px;
    }
    
    .confidence-text {
        color: white;
        font-weight: bold;
        font-size: 12px;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.3);
    }
    
    .stat-malin {
        color: #dc3545 !important;
        font-weight: bold;
    }
    
    .stat-benin {
        color: #28a745 !important;
        font-weight: bold;
    }
    
    .dragover {
        background-color: #f0f8ff !important;
        border-color: #2196F3 !important;
    }
    
    .loading-state {
        text-align: center;
        padding: 40px;
        color: #666;
    }
    
    .loading-state .fa-spinner {
        font-size: 2em;
        margin-bottom: 15px;
        color: #2196F3;
    }
    
    .empty-state {
        text-align: center;
        padding: 40px;
        color: #999;
    }
    
    .empty-state i {
        font-size: 3em;
        margin-bottom: 15px;
        color: #ddd;
    }
`;
document.head.appendChild(style);

console.log('✅ Script doctor.js chargé - VERSION COMPLÈTE CORRIGÉE');