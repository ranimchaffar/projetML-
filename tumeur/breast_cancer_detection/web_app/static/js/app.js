/**
 * JavaScript principal - Fonctions communes COMPLÈTES
 */

// ============================================================================
// FONCTIONS PRINCIPALES MANQUANTES (POUR L'ANALYSE CSV)
// ============================================================================

// Fonction pour analyser un fichier CSV - AJOUTÉE
async function analyzeCSV() {
    console.log('🔍 Début analyse CSV...');
    
    const fileInput = document.getElementById('csvFile');
    const file = fileInput.files[0];
    
    if (!file) {
        alert('Veuillez sélectionner un fichier CSV');
        return;
    }
    
    const formData = new FormData();
    formData.append('file', file);
    
    // Afficher la section résultats
    const resultsDiv = document.getElementById('csvResults');
    if (resultsDiv) {
        resultsDiv.style.display = 'block';
    }
    
    // Afficher "Analyse en cours..."
    const resultsBody = document.getElementById('resultsBody');
    if (resultsBody) {
        resultsBody.innerHTML = '<tr><td colspan="3" class="text-center"><div class="spinner-border spinner-border-sm me-2" role="status"></div> Analyse en cours...</td></tr>';
    }
    
    try {
        const response = await fetch('/api/analyze', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        console.log('📊 Réponse API:', data);
        
        if (!response.ok) {
            throw new Error(data.error || 'Erreur serveur');
        }
        
        // Mettre à jour l'interface avec les données
        updateCSVResults(data);
        
    } catch (error) {
        console.error('❌ Erreur:', error);
        if (resultsBody) {
            resultsBody.innerHTML = `
                <tr>
                    <td colspan="3" class="text-center text-danger">
                        <i class="bi bi-exclamation-triangle"></i> Erreur: ${error.message}
                    </td>
                </tr>
            `;
        }
    }
}

// Mettre à jour les résultats CSV - AJOUTÉE
function updateCSVResults(data) {
    console.log('🔄 Mise à jour des résultats:', data);
    
    // Récupérer les éléments DOM
    const totalEl = document.getElementById('totalCount');
    const benignEl = document.getElementById('benignCount');
    const malignantEl = document.getElementById('malignantCount');
    const errorsEl = document.getElementById('errorCount');
    const resultsBody = document.getElementById('resultsBody');
    
    if (!totalEl || !resultsBody) {
        console.error('❌ Éléments DOM manquants');
        return;
    }
    
    // Initialiser les compteurs
    totalEl.textContent = '0';
    benignEl.textContent = '0';
    malignantEl.textContent = '0';
    errorsEl.textContent = '0';
    
    // Vérifier le format des données
    if (!data || typeof data !== 'object') {
        console.error('❌ Format de données invalide');
        resultsBody.innerHTML = '<tr><td colspan="3" class="text-center text-danger">Format de réponse invalide</td></tr>';
        return;
    }
    
    // Extraire les prédictions selon différents formats
    let predictions = [];
    let summary = { total: 0, benign: 0, malignant: 0, errors: 0 };
    
    if (data.predictions && Array.isArray(data.predictions)) {
        predictions = data.predictions;
        if (data.summary) {
            summary = data.summary;
        } else {
            // Calculer le résumé à partir des prédictions
            predictions.forEach(pred => {
                if (pred.error) {
                    summary.errors++;
                } else if (pred.consensus === 'Bénin' || pred.prediction === 0) {
                    summary.benign++;
                } else if (pred.consensus === 'Malin' || pred.prediction === 1) {
                    summary.malignant++;
                }
            });
            summary.total = predictions.length;
        }
    } else if (Array.isArray(data)) {
        predictions = data;
        summary.total = data.length;
    }
    
    console.log(`📊 Résumé: ${summary.total} total, ${summary.benign} bénin, ${summary.malignant} malin, ${summary.errors} erreurs`);
    
    // Mettre à jour les compteurs
    totalEl.textContent = summary.total || 0;
    benignEl.textContent = summary.benign || 0;
    malignantEl.textContent = summary.malignant || 0;
    errorsEl.textContent = summary.errors || 0;
    
    // Remplir le tableau des résultats
    resultsBody.innerHTML = '';
    
    if (predictions.length === 0) {
        resultsBody.innerHTML = '<tr><td colspan="3" class="text-center text-muted">Aucune donnée à afficher</td></tr>';
        return;
    }
    
    predictions.forEach((pred, index) => {
        const row = document.createElement('tr');
        
        // Colonne ID
        const tdId = document.createElement('td');
        tdId.textContent = pred.id || pred.patient_id || (index + 1);
        row.appendChild(tdId);
        
        // Colonne Résultat
        const tdResult = document.createElement('td');
        
        // Déterminer le résultat
        let resultText = 'Indéterminé';
        let badgeClass = 'secondary';
        
        if (pred.error) {
            resultText = 'Erreur';
            badgeClass = 'warning';
        } else if (pred.consensus) {
            resultText = pred.consensus;
            badgeClass = pred.consensus === 'Bénin' ? 'success' : 'danger';
        } else if (pred.prediction !== undefined) {
            resultText = pred.prediction === 0 ? 'Bénin' : 'Malin';
            badgeClass = pred.prediction === 0 ? 'success' : 'danger';
        } else if (pred.result) {
            resultText = pred.result;
            badgeClass = pred.result === 'Bénin' ? 'success' : 'danger';
        }
        
        tdResult.innerHTML = `<span class="badge bg-${badgeClass}">${resultText}</span>`;
        row.appendChild(tdResult);
        
        // Colonne Détails
        const tdDetails = document.createElement('td');
        let detailsHtml = '';
        
        // Ajouter les détails de prédiction par modèle
        if (pred.model_predictions && typeof pred.model_predictions === 'object') {
            for (const [model, modelData] of Object.entries(pred.model_predictions)) {
                if (modelData && modelData.prediction !== undefined) {
                    const modelResult = modelData.prediction === 0 ? 'Bénin' : 'Malin';
                    const modelClass = modelData.prediction === 0 ? 'success' : 'danger';
                    detailsHtml += `<small><span class="badge bg-${modelClass} bg-opacity-25 text-${modelClass}">${model}: ${modelResult}</span></small> `;
                }
            }
        }
        
        // Ajouter la confiance si disponible
        if (pred.confidence !== undefined) {
            detailsHtml += `<br><small>Confiance: ${(pred.confidence * 100).toFixed(1)}%</small>`;
        }
        
        // Ajouter l'erreur si présente
        if (pred.error) {
            detailsHtml += `<br><small class="text-warning">${pred.error}</small>`;
        }
        
        tdDetails.innerHTML = detailsHtml || '<small class="text-muted">Pas de détails</small>';
        row.appendChild(tdDetails);
        
        resultsBody.appendChild(row);
    });
}

// Fonction pour prédiction manuelle - AJOUTÉE
async function predictSingle() {
    const inputs = document.querySelectorAll('#manualInputs input[type="number"]');
    const features = [];
    
    inputs.forEach(input => {
        const value = parseFloat(input.value);
        features.push(isNaN(value) ? 0 : value);
    });
    
    if (features.length < 30) {
        showNotification('Veuillez remplir tous les champs (30 valeurs requises)', 'error');
        return;
    }
    
    const resultDiv = document.getElementById('predictionResult');
    if (resultDiv) {
        resultDiv.innerHTML = '<div class="text-center"><div class="spinner-border spinner-border-sm me-2"></div>Analyse en cours...</div>';
    }
    
    try {
        const response = await fetch('/api/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ features: features })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Erreur serveur');
        }
        
        displayPredictionResult(data);
        
    } catch (error) {
        console.error('Erreur prédiction:', error);
        if (resultDiv) {
            resultDiv.innerHTML = `
                <div class="alert alert-danger">
                    <i class="bi bi-exclamation-triangle"></i> Erreur: ${error.message}
                </div>
            `;
        }
    }
}

// Afficher le résultat d'une prédiction - AJOUTÉE
function displayPredictionResult(data) {
    const resultDiv = document.getElementById('predictionResult');
    if (!resultDiv) return;
    
    if (data.error) {
        resultDiv.innerHTML = `
            <div class="alert alert-danger">
                <i class="bi bi-exclamation-triangle"></i> ${data.error}
            </div>
        `;
        return;
    }
    
    let html = '<div class="prediction-results">';
    
    if (data.predictions) {
        // Affichage de tous les modèles
        html += '<h5>Résultats par modèle:</h5><div class="row">';
        
        for (const [modelName, modelResult] of Object.entries(data.predictions)) {
            if (modelResult.error) {
                html += `
                    <div class="col-md-4 mb-3">
                        <div class="card border-warning">
                            <div class="card-body">
                                <h6 class="card-title text-warning">${modelName}</h6>
                                <p class="card-text"><small>${modelResult.error}</small></p>
                            </div>
                        </div>
                    </div>
                `;
            } else {
                const isBenign = modelResult.prediction === 0;
                const badgeClass = isBenign ? 'success' : 'danger';
                const label = isBenign ? 'Bénin' : 'Malin';
                
                html += `
                    <div class="col-md-4 mb-3">
                        <div class="card border-${badgeClass}">
                            <div class="card-body">
                                <h6 class="card-title">${modelName.toUpperCase()}</h6>
                                <span class="badge bg-${badgeClass}">${label}</span>
                                ${modelResult.confidence ? 
                                    `<p class="mt-2 mb-0"><small>Confiance: ${(modelResult.confidence * 100).toFixed(1)}%</small></p>` : 
                                    ''
                                }
                            </div>
                        </div>
                    </div>
                `;
            }
        }
        
        html += '</div>';
        
        // Calcul du consensus
        const predictions = Object.values(data.predictions)
            .filter(r => !r.error && r.prediction !== undefined)
            .map(r => r.prediction);
        
        if (predictions.length > 0) {
            const benignCount = predictions.filter(p => p === 0).length;
            const malignantCount = predictions.filter(p => p === 1).length;
            const consensus = benignCount > malignantCount ? 0 : 1;
            const consensusClass = consensus === 0 ? 'success' : 'danger';
            const consensusLabel = consensus === 0 ? 'BÉNIN' : 'MALIN';
            
            html += `
                <div class="mt-4">
                    <h5>Consensus (${benignCount} Bénin vs ${malignantCount} Malin):</h5>
                    <div class="alert alert-${consensusClass}">
                        <h4 class="alert-heading">${consensusLabel}</h4>
                        <p class="mb-0">Majorité des modèles indiquent: <strong>${consensusLabel}</strong></p>
                    </div>
                </div>
            `;
        }
        
    } else if (data.prediction !== undefined) {
        // Affichage d'une seule prédiction
        const isBenign = data.prediction === 0;
        const badgeClass = isBenign ? 'success' : 'danger';
        const label = isBenign ? 'Bénin' : 'Malin';
        
        html += `
            <div class="alert alert-${badgeClass}">
                <h4 class="alert-heading">Résultat: ${label}</h4>
                ${data.confidence ? 
                    `<p>Confiance: ${(data.confidence * 100).toFixed(2)}%</p>` : 
                    ''
                }
                ${data.probabilities ? `
                    <hr>
                    <p class="mb-1">Probabilités détaillées:</p>
                    <div class="progress" style="height: 25px;">
                        <div class="progress-bar bg-success" style="width: ${data.probabilities.benin * 100}%">
                            Bénin: ${(data.probabilities.benin * 100).toFixed(1)}%
                        </div>
                        <div class="progress-bar bg-danger" style="width: ${data.probabilities.malin * 100}%">
                            Malin: ${(data.probabilities.malin * 100).toFixed(1)}%
                        </div>
                    </div>
                ` : ''}
            </div>
        `;
    } else {
        html = '<div class="alert alert-warning">Aucun résultat disponible</div>';
    }
    
    html += '</div>';
    resultDiv.innerHTML = html;
}

// Fonction pour charger un exemple de données - AJOUTÉE
function loadSampleData() {
    const sampleFeatures = [
        17.99, 10.38, 122.8, 1001.0, 0.1184, 0.2776, 0.3001, 
        0.1471, 0.2419, 0.07871, 1.095, 0.9053, 8.589, 153.4, 
        0.006399, 0.04904, 0.05373, 0.01587, 0.03003, 0.006193, 
        25.38, 17.33, 184.6, 2019.0, 0.1622, 0.6656, 0.7119, 
        0.2654, 0.4601, 0.1189
    ];
    
    const inputs = document.querySelectorAll('#manualInputs input[type="number"]');
    inputs.forEach((input, index) => {
        if (index < sampleFeatures.length) {
            input.value = sampleFeatures[index];
        }
    });
    
    showNotification('Exemple de données chargé', 'success');
}

// Fonction pour télécharger un exemple CSV - AJOUTÉE
function downloadSampleCSV() {
    const csvContent = `radius_mean,texture_mean,perimeter_mean,area_mean,smoothness_mean,compactness_mean,concavity_mean,concave_points_mean,symmetry_mean,fractal_dimension_mean,radius_se,texture_se,perimeter_se,area_se,smoothness_se,compactness_se,concavity_se,concave_points_se,symmetry_se,fractal_dimension_se,radius_worst,texture_worst,perimeter_worst,area_worst,smoothness_worst,compactness_worst,concavity_worst,concave_points_worst,symmetry_worst,fractal_dimension_worst
17.99,10.38,122.8,1001.0,0.1184,0.2776,0.3001,0.1471,0.2419,0.07871,1.095,0.9053,8.589,153.4,0.006399,0.04904,0.05373,0.01587,0.03003,0.006193,25.38,17.33,184.6,2019.0,0.1622,0.6656,0.7119,0.2654,0.4601,0.1189
13.54,14.36,87.46,566.3,0.09779,0.08129,0.06664,0.04781,0.1885,0.05766,0.2699,0.7886,2.058,23.56,0.008462,0.0146,0.02387,0.01315,0.0198,0.0023,15.11,19.26,99.7,711.2,0.144,0.1773,0.239,0.1288,0.2977,0.07259
9.504,12.44,60.34,273.9,0.1024,0.06492,0.02956,0.02076,0.1815,0.06905,0.2773,0.9768,1.909,15.7,0.009606,0.01432,0.01985,0.01421,0.02027,0.002968,10.23,15.66,65.13,314.9,0.1324,0.1148,0.08867,0.06227,0.245,0.07773`;

    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'exemple_patients.csv';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);
    
    showNotification('Exemple CSV téléchargé', 'success');
}

// ============================================================================
// FONCTIONS ORIGINALES (DÉJÀ PRÉSENTES)
// ============================================================================

// Fonction pour changer d'onglet
function switchTab(tabName) {
    // Masquer tous les onglets
    const tabContents = document.querySelectorAll('.tab-content');
    tabContents.forEach(tab => {
        tab.classList.remove('active');
    });
    
    // Désactiver tous les boutons
    const tabButtons = document.querySelectorAll('.tab-btn');
    tabButtons.forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Afficher l'onglet sélectionné
    const selectedTab = document.getElementById(`tab-${tabName}`);
    if (selectedTab) {
        selectedTab.classList.add('active');
    }
    
    // Activer le bouton correspondant
    const buttons = document.querySelectorAll('.tab-btn');
    buttons.forEach(btn => {
        if (btn.textContent.includes(tabName) || btn.onclick.toString().includes(tabName)) {
            btn.classList.add('active');
        }
    });
}

// Fonction pour formater les dates
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('fr-FR', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
}

// Fonction pour afficher les notifications
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.textContent = message;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 15px 25px;
        background: ${type === 'error' ? '#f44336' : type === 'success' ? '#4CAF50' : '#2196F3'};
        color: white;
        border-radius: 5px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.2);
        z-index: 3000;
        animation: slideIn 0.3s;
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// Fonction pour charger le statut de l'API
async function loadAPIStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();
        
        if (data.models_loaded) {
            const modelsCount = document.getElementById('models-loaded');
            if (modelsCount) {
                modelsCount.textContent = data.total_models || data.model_names.length;
            }
        }
        
        return data;
    } catch (error) {
        console.error('Erreur chargement statut API:', error);
        return null;
    }
}

// Fonction pour charger la liste des features
async function loadFeatures() {
    try {
        const response = await fetch('/api/features');
        const data = await response.json();
        return data.features;
    } catch (error) {
        console.error('Erreur chargement features:', error);
        return [];
    }
}

// Fonction pour charger la liste des modèles
async function loadModels() {
    try {
        const response = await fetch('/api/models');
        const data = await response.json();
        return data.models;
    } catch (error) {
        console.error('Erreur chargement modèles:', error);
        return [];
    }
}

// Fonction pour formater les résultats de prédiction
function formatPredictionResult(result) {
    if (result.error) {
        return `<div class="error-message">${result.error}</div>`;
    }
    
    let html = '<div class="prediction-results">';
    
    if (result.prediction !== undefined) {
        // Résultat unique
        const isBenign = result.prediction === 0;
        html += `
            <div class="prediction-card ${isBenign ? 'benign' : 'malignant'}">
                <h3>Résultat: ${result.label}</h3>
                ${result.confidence ? `<p>Confiance: ${(result.confidence * 100).toFixed(2)}%</p>` : ''}
                ${result.probabilities ? `
                    <div class="probabilities">
                        <p>Probabilité Bénin: ${(result.probabilities.benin * 100).toFixed(2)}%</p>
                        <p>Probabilité Malin: ${(result.probabilities.malin * 100).toFixed(2)}%</p>
                    </div>
                ` : ''}
            </div>
        `;
    } else {
        // Résultats multiples (tous les modèles)
        html += '<div class="predictions-grid">';
        for (const [modelName, modelResult] of Object.entries(result)) {
            if (modelResult.error) {
                html += `<div class="prediction-item error">${modelName}: ${modelResult.error}</div>`;
            } else {
                const isBenign = modelResult.prediction === 0;
                html += `
                    <div class="prediction-item ${isBenign ? 'benign' : 'malignant'}">
                        <h4>${modelName.toUpperCase()}</h4>
                        <p><strong>${modelResult.label}</strong></p>
                        ${modelResult.confidence ? `<p>Confiance: ${(modelResult.confidence * 100).toFixed(2)}%</p>` : ''}
                    </div>
                `;
            }
        }
        html += '</div>';
    }
    
    html += '</div>';
    return html;
}

// ============================================================================
// INITIALISATION COMPLÈTE
// ============================================================================

// Initialisation au chargement de la page
document.addEventListener('DOMContentLoaded', function() {
    console.log('🚀 Interface initialisée');
    
    // Charger le statut de l'API
    loadAPIStatus();
    
    // Attacher les événements aux boutons
    const predictBtn = document.getElementById('predictBtn');
    if (predictBtn) {
        predictBtn.addEventListener('click', predictSingle);
    }
    
    const loadSampleBtn = document.getElementById('loadSampleBtn');
    if (loadSampleBtn) {
        loadSampleBtn.addEventListener('click', loadSampleData);
    }
    
    const analyzeCSVBtn = document.querySelector('[onclick="analyzeCSV()"]');
    if (!analyzeCSVBtn) {
        // Si le bouton n'existe pas, en créer un
        const csvButtons = document.querySelectorAll('button');
        csvButtons.forEach(btn => {
            if (btn.textContent.includes('Analyser le CSV') || btn.textContent.includes('Analyse CSV')) {
                btn.addEventListener('click', analyzeCSV);
            }
        });
    }
    
    // Ajouter les styles d'animation pour les notifications
    if (!document.getElementById('notification-styles')) {
        const style = document.createElement('style');
        style.id = 'notification-styles';
        style.textContent = `
            @keyframes slideIn {
                from {
                    transform: translateX(400px);
                    opacity: 0;
                }
                to {
                    transform: translateX(0);
                    opacity: 1;
                }
            }
            @keyframes slideOut {
                from {
                    transform: translateX(0);
                    opacity: 1;
                }
                to {
                    transform: translateX(400px);
                    opacity: 0;
                }
            }
        `;
        document.head.appendChild(style);
    }
    
    // Activer l'onglet par défaut
    setTimeout(() => {
        const activeTab = document.querySelector('.tab-btn.active') || 
                         document.querySelector('.tab-btn') ||
                         document.querySelector('[onclick*="switchTab"]');
        
        if (activeTab && activeTab.onclick) {
            const onclickStr = activeTab.onclick.toString();
            const match = onclickStr.match(/switchTab\('([^']+)'\)/);
            if (match) {
                switchTab(match[1]);
            }
        } else {
            switchTab('manual');
        }
    }, 100);
});

// ============================================================================
// FONCTION POUR DÉBOGUER L'API (UTILE POUR DIAGNOSTIQUER)
// ============================================================================

async function testAPIEndpoints() {
    console.group('🧪 Test des endpoints API');
    
    try {
        // Test /api/status
        const statusResp = await fetch('/api/status');
        const statusData = await statusResp.json();
        console.log('✅ /api/status:', statusData);
        
        // Test /api/features
        const featuresResp = await fetch('/api/features');
        const featuresData = await featuresResp.json();
        console.log('✅ /api/features:', featuresData);
        
        // Test /api/models
        const modelsResp = await fetch('/api/models');
        const modelsData = await modelsResp.json();
        console.log('✅ /api/models:', modelsData);
        
        // Test prédiction simple
        const sampleFeatures = [17.99, 10.38, 122.8, 1001.0, 0.1184, 0.2776, 0.3001, 0.1471, 0.2419, 0.07871, 1.095, 0.9053, 8.589, 153.4, 0.006399, 0.04904, 0.05373, 0.01587, 0.03003, 0.006193, 25.38, 17.33, 184.6, 2019.0, 0.1622, 0.6656, 0.7119, 0.2654, 0.4601, 0.1189];
        const predictResp = await fetch('/api/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ features: sampleFeatures })
        });
        const predictData = await predictResp.json();
        console.log('✅ /api/predict:', predictData);
        
    } catch (error) {
        console.error('❌ Erreur test API:', error);
    }
    
    console.groupEnd();
}

// Fonction pour tester manuellement (à appeler depuis la console)
function debugInterface() {
    console.log('🔧 Debug interface');
    console.log('1. Appelez testAPIEndpoints() pour tester l\'API');
    console.log('2. Appelez analyzeCSV() après avoir sélectionné un fichier');
    console.log('3. Vérifiez les éléments DOM avec document.getElementById(...)');
}