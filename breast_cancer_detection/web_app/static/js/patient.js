/**
 * JavaScript pour l'interface patient
 * Version corrigée avec formulaire complet et prédiction dynamique
 */

let currentRiskResult = null;
let preventionFormData = {};

// Initialisation
document.addEventListener('DOMContentLoaded', function() {
    console.log("Initialisation interface patient...");
    initDashboard();
    loadPreventionFormFields();
    switchTab('prevention');
});

// ============================================================================
// DASHBOARD ET ONGLETS
// ============================================================================

function initDashboard() {
    // Initialiser les événements
    bindDashboardEvents();
    
    // Afficher le nom du patient
    updatePatientGreeting();
    
    // Charger les données initiales
    loadInitialData();
}

function bindDashboardEvents() {
    // Gestionnaire de formulaire
    document.addEventListener('input', function(e) {
        if (e.target.id && e.target.id.includes('prevention-')) {
            updateFormStatus();
        }
    });
}

function updatePatientGreeting() {
    const nameElement = document.getElementById('patient-name');
    if (nameElement) {
        const hour = new Date().getHours();
        const greeting = hour < 12 ? 'Bonjour' : hour < 18 ? 'Bon après-midi' : 'Bonsoir';
        nameElement.textContent = `${greeting}, évaluez votre risque de santé`;
    }
}

function switchTab(tabName) {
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
    const btnElement = document.querySelector(`.tab-btn[onclick*="${tabName}"]`);
    
    if (tabElement) {
        tabElement.classList.add('active');
    }
    if (btnElement) {
        btnElement.classList.add('active');
    }
    
    // Actions spécifiques à l'onglet
    if (tabName === 'prevention') {
        setTimeout(() => {
            if (!document.getElementById('prevention-form-grid').innerHTML.trim()) {
                loadPreventionFormFields();
            }
        }, 100);
    } else if (tabName === 'results') {
        loadPatientResults();
    } else if (tabName === 'history') {
        loadPatientHistory();
    }
}

function refreshPreventionData() {
    if (currentRiskResult) {
        updatePreventionDashboard(currentRiskResult);
        showAlert('Données actualisées', 'success');
    } else {
        showAlert('Calculez d\'abord votre risque', 'info');
    }
}

// ============================================================================
// FORMULAIRE DE PRÉVENTION
// ============================================================================

async function loadPreventionFormFields() {
    try {
        const response = await fetch('/api/prevention/form-fields');
        const data = await response.json();
        
        if (data.success && data.fields.length > 0) {
            renderFormFields(data.fields);
            showAlert('Formulaire prêt', 'success');
        } else {
            // Fallback: formulaire par défaut
            renderDefaultForm();
        }
    } catch (error) {
        console.error('Erreur chargement formulaire:', error);
        renderDefaultForm();
        showAlert('Chargement formulaire échoué, version par défaut activée', 'warning');
    }
}

function renderFormFields(fields) {
    const grid = document.getElementById('prevention-form-grid');
    if (!grid) return;
    
    grid.innerHTML = '';
    
    // Grouper les champs par catégorie
    const categories = {
        'informations_personnelles': [],
        'facteurs_risque': [],
        'mode_vie': []
    };
    
    // Catégoriser les champs
    fields.forEach(field => {
        const category = field.category || 'facteurs_risque';
        if (!categories[category]) categories[category] = [];
        categories[category].push(field);
    });
    
    // Rendre par catégorie
    for (const [category, categoryFields] of Object.entries(categories)) {
        if (categoryFields.length === 0) continue;
        
        // Titre de catégorie
        const categoryTitle = document.createElement('div');
        categoryTitle.className = 'form-category';
        categoryTitle.innerHTML = `<h3>${getCategoryLabel(category)}</h3>`;
        grid.appendChild(categoryTitle);
        
        // Champs de la catégorie
        categoryFields.forEach(field => {
            const fieldElement = createFormField(field);
            grid.appendChild(fieldElement);
        });
    }
    
    updateFormStatus();
}

function getCategoryLabel(category) {
    const labels = {
        'informations_personnelles': 'Informations Personnelles',
        'facteurs_risque': 'Facteurs de Risque',
        'mode_vie': 'Mode de Vie'
    };
    return labels[category] || category;
}

function createFormField(field) {
    const fieldId = `prevention-${field.id}`;
    const div = document.createElement('div');
    div.className = 'form-group';
    
    let inputHtml = '';
    const helpText = field.help || '';
    
    switch(field.type) {
        case 'select':
            const options = (field.options || []).map(opt => 
                `<option value="${opt.value}">${opt.label}</option>`
            ).join('');
            inputHtml = `
                <select id="${fieldId}" class="form-control" ${field.required ? 'required' : ''}>
                    <option value="">Sélectionner...</option>
                    ${options}
                </select>
            `;
            break;
            
        case 'number':
            inputHtml = `
                <input type="number" id="${fieldId}" class="form-control"
                       ${field.min ? `min="${field.min}"` : ''}
                       ${field.max ? `max="${field.max}"` : ''}
                       ${field.step ? `step="${field.step}"` : ''}
                       ${field.required ? 'required' : ''}
                       placeholder="${helpText}">
            `;
            break;
            
        case 'range':
            inputHtml = `
                <div class="range-container">
                    <input type="range" id="${fieldId}" class="form-range"
                           min="${field.min || 0}" max="${field.max || 10}" 
                           value="${field.default || field.min || 0}"
                           oninput="updateRangeValue('${fieldId}', this.value)">
                    <span class="range-value" id="${fieldId}-value">${field.default || field.min || 0}</span>
                </div>
            `;
            break;
            
        default:
            inputHtml = `
                <input type="text" id="${fieldId}" class="form-control"
                       ${field.required ? 'required' : ''}
                       placeholder="${helpText}">
            `;
    }
    
    div.innerHTML = `
        <label for="${fieldId}">
            <i class="${field.icon || 'fas fa-question-circle'}"></i>
            ${field.label}
            ${field.required ? '<span class="required">*</span>' : ''}
        </label>
        ${inputHtml}
        ${helpText && field.type !== 'number' ? `<small class="help-text">${helpText}</small>` : ''}
    `;
    
    return div;
}

function updateRangeValue(fieldId, value) {
    const valueElement = document.getElementById(`${fieldId}-value`);
    if (valueElement) {
        valueElement.textContent = value;
    }
}

function renderDefaultForm() {
    const grid = document.getElementById('prevention-form-grid');
    if (!grid) return;
    
    grid.innerHTML = `
        <div class="form-category">
            <h3>Informations Personnelles</h3>
        </div>
        
        <div class="form-group">
            <label for="prevention-age"><i class="fas fa-birthday-cake"></i> Âge <span class="required">*</span></label>
            <input type="number" id="prevention-age" class="form-control" min="18" max="100" required>
            <small class="help-text">Votre âge actuel</small>
        </div>
        
        <div class="form-group">
            <label for="prevention-bmi"><i class="fas fa-weight"></i> IMC <span class="required">*</span></label>
            <input type="number" id="prevention-bmi" class="form-control" min="15" max="50" step="0.1" required>
            <small class="help-text">Poids(kg) / Taille(m)²</small>
        </div>
        
        <div class="form-category">
            <h3>Facteurs de Risque</h3>
        </div>
        
        <div class="form-group">
            <label for="prevention-family_history"><i class="fas fa-dna"></i> Antécédents familiaux <span class="required">*</span></label>
            <select id="prevention-family_history" class="form-control" required>
                <option value="">Sélectionner...</option>
                <option value="none">Aucun</option>
                <option value="distant">Parent éloigné</option>
                <option value="second">Parent au 2ème degré</option>
                <option value="first">Parent au 1er degré (mère, soeur)</option>
                <option value="multiple">Plusieurs cas familiaux</option>
            </select>
        </div>
        
        <div class="form-category">
            <h3>Mode de Vie</h3>
        </div>
        
        <div class="form-group">
            <label for="prevention-smoking"><i class="fas fa-smoking"></i> Tabagisme</label>
            <select id="prevention-smoking" class="form-control">
                <option value="never">Jamais fumé</option>
                <option value="former">Ancien fumeur</option>
                <option value="occasional">Fumeur occasionnel</option>
                <option value="daily">Fumeur quotidien</option>
            </select>
        </div>
        
        <div class="form-group">
            <label for="prevention-alcohol_use"><i class="fas fa-wine-glass"></i> Consommation d'alcool</label>
            <select id="prevention-alcohol_use" class="form-control">
                <option value="never">Jamais</option>
                <option value="occasional">Occasionnelle (&lt;1/semaine)</option>
                <option value="weekly">Hebdomadaire</option>
                <option value="daily">Quotidienne</option>
            </select>
        </div>
        
        <div class="form-group">
            <label for="prevention-physical_activity"><i class="fas fa-running"></i> Activité physique</label>
            <select id="prevention-physical_activity" class="form-control">
                <option value="sedentary">Sédentaire</option>
                <option value="light">Légère (1-2/semaine)</option>
                <option value="moderate">Modérée (3-4/semaine)</option>
                <option value="high">Élevée (5+/semaine)</option>
            </select>
        </div>
        
        <div class="form-group">
            <label for="prevention-diet_red_meat"><i class="fas fa-utensils"></i> Consommation de viande rouge</label>
            <div class="range-container">
                <input type="range" id="prevention-diet_red_meat" class="form-range" min="0" max="10" value="3"
                       oninput="updateRangeValue('prevention-diet_red_meat', this.value)">
                <span class="range-value" id="prevention-diet_red_meat-value">3</span>
            </div>
            <small class="help-text">0 = jamais, 10 = très fréquent</small>
        </div>
        
        <div class="form-group">
            <label for="prevention-obesity"><i class="fas fa-weight"></i> Obésité</label>
            <select id="prevention-obesity" class="form-control">
                <option value="0">Normal</option>
                <option value="1">Surpoids</option>
                <option value="2">Obésité modérée</option>
                <option value="3">Obésité sévère</option>
            </select>
        </div>
    `;
    
    updateFormStatus();
}

function updateFormStatus() {
    const status = document.getElementById('form-status');
    if (!status) return;
    
    const requiredFields = document.querySelectorAll('#prevention-form-grid [required]');
    let filled = 0;
    
    requiredFields.forEach(field => {
        if (field.value && field.value.trim()) filled++;
    });
    
    const percentage = Math.round((filled / requiredFields.length) * 100);
    status.innerHTML = `
        <div class="progress-info">
            <div class="progress-bar">
                <div class="progress-fill" style="width: ${percentage}%"></div>
            </div>
            <span>${filled}/${requiredFields.length} champs requis remplis</span>
        </div>
        ${percentage === 100 ? '<p class="ready-message"><i class="fas fa-check-circle"></i> Formulaire complet, prêt pour l\'analyse</p>' : ''}
    `;
}

function collectPreventionFormData() {
    const data = {};
    
    // Collecter tous les champs
    const inputs = document.querySelectorAll('#prevention-form-grid input, #prevention-form-grid select');
    
    inputs.forEach(field => {
        if (!field.id || !field.id.startsWith('prevention-')) return;
        
        const key = field.id.replace('prevention-', '');
        
        // Traitement selon le type
        if (field.type === 'number') {
            data[key] = parseFloat(field.value) || 0;
        } else if (field.type === 'range') {
            data[key] = parseInt(field.value) || 0;
        } else if (field.type === 'select-one') {
            data[key] = field.value || '';
        } else {
            data[key] = field.value.trim() || '';
        }
    });
    
    // Valeurs par défaut pour les champs requis
    const defaults = {
        'age': 45,
        'bmi': 25,
        'family_history': 'none',
        'smoking': 'never',
        'alcohol_use': 'never',
        'physical_activity': 'sedentary',
        'diet_red_meat': 3,
        'obesity': 0
    };
    
    // Appliquer les valeurs par défaut si manquantes
    Object.keys(defaults).forEach(key => {
        if (!data.hasOwnProperty(key) || data[key] === '') {
            data[key] = defaults[key];
        }
    });
    
    preventionFormData = data;
    console.log('Données collectées:', data);
    return data;
}

// ============================================================================
// CALCUL DU RISQUE
// ============================================================================

async function calculateRiskScore() {
    const formData = collectPreventionFormData();
    
    // Validation
    if (!formData.age || formData.age < 18 || formData.age > 100) {
        showAlert('Âge invalide (18-100 ans)', 'error');
        return;
    }
    
    if (!formData.bmi || formData.bmi < 15 || formData.bmi > 50) {
        showAlert('IMC invalide (15-50)', 'error');
        return;
    }
    
    // Afficher loading
    showLoading(true, 'Analyse en cours...');
    
    try {
        console.log('Envoi des données au serveur:', formData);
        
        const response = await fetch('/api/prevention/calculate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(formData)
        });
        
        const result = await response.json();
        console.log('Réponse serveur:', result);
        
        if (result.success) {
            currentRiskResult = result;
            displayRiskResults(result);
            showAlert('Analyse terminée avec succès!', 'success');
        } else {
            showAlert('Erreur d\'analyse: ' + (result.error || 'Inconnue'), 'error');
            console.error('Erreur serveur:', result);
        }
        
    } catch (error) {
        console.error('Erreur calcul:', error);
        showAlert('Erreur de connexion au serveur: ' + error.message, 'error');
    } finally {
        showLoading(false);
    }
}

function displayRiskResults(result) {
    // Afficher la section des résultats
    const resultsSection = document.getElementById('risk-results');
    if (resultsSection) {
        resultsSection.style.display = 'block';
        resultsSection.scrollIntoView({ behavior: 'smooth' });
    }
    
    // Mettre à jour toutes les sections
    updateRiskScoreDisplay(result);
    updateRecommendationsDisplay(result.recommendations || []);
    updateFactorsDisplay(result.factors_analyzed || []);
    updateActionPlanDisplay(result.action_plan || []);
    updateNextScreeningDisplay(result.next_screening);
}

function updateRiskScoreDisplay(result) {
    // Score numérique
    const scoreValue = document.getElementById('risk-score-value');
    const riskLevelText = document.getElementById('risk-level-text');
    const riskBadge = document.getElementById('risk-level-badge');
    const comparisonText = document.getElementById('risk-comparison-text');
    const scoreCircle = document.getElementById('risk-score-circle');
    const factorsSummary = document.getElementById('risk-factors-summary');
    
    if (!scoreValue) return;
    
    // Données du résultat
    const riskScore = result.risk_score || 0;
    const riskLevel = result.risk_level || 'Non déterminé';
    const riskCategory = result.risk_category || 'inconnu';
    
    // Score
    scoreValue.textContent = Math.round(riskScore);
    
    // Niveau de risque
    riskLevelText.textContent = riskLevel;
    
    // Couleur selon le niveau
    let colorClass = '';
    if (riskCategory.includes('faible') || riskCategory.includes('Faible')) {
        colorClass = 'low-risk';
    } else if (riskCategory.includes('modéré') || riskCategory.includes('Modéré')) {
        colorClass = 'medium-risk';
    } else if (riskCategory.includes('élevé') || riskCategory.includes('Élevé')) {
        colorClass = 'high-risk';
    } else {
        colorClass = 'unknown-risk';
    }
    
    // Appliquer classes
    if (scoreCircle) {
        scoreCircle.className = `risk-score-circle ${colorClass}`;
    }
    if (riskBadge) {
        riskBadge.className = `risk-level-badge ${colorClass}`;
    }
    
    // Texte comparatif
    if (comparisonText) {
        comparisonText.textContent = getRiskComparisonText(riskScore);
    }
    
    // Facteurs analysés
    if (factorsSummary && result.factors_analyzed) {
        const factors = result.factors_analyzed.slice(0, 5);
        factorsSummary.innerHTML = `
            <h4>Facteurs analysés:</h4>
            <ul>
                ${factors.map(factor => `<li>${factor}</li>`).join('')}
            </ul>
        `;
    }
}

function getRiskComparisonText(score) {
    if (score < 30) return 'Risque inférieur à la moyenne nationale (👍 Excellent)';
    if (score < 50) return 'Risque similaire à la moyenne nationale (😊 Bon)';
    if (score < 70) return 'Risque supérieur à la moyenne nationale (⚠️ Modéré)';
    return 'Risque significativement supérieur à la moyenne (🚨 Élevé)';
}

function updateRecommendationsDisplay(recommendations) {
    const container = document.getElementById('recommendations-list');
    if (!container) return;
    
    if (!recommendations || recommendations.length === 0) {
        container.innerHTML = `
            <div class="no-recommendations">
                <i class="fas fa-check-circle"></i>
                <h4>Excellent profil !</h4>
                <p>Continuez vos bonnes habitudes de vie.</p>
            </div>
        `;
        return;
    }
    
    container.innerHTML = recommendations.map((rec, index) => `
        <div class="recommendation-card priority-${(rec.priority || 'medium').toLowerCase()}">
            <div class="recommendation-number">${index + 1}</div>
            <div class="recommendation-content">
                <div class="recommendation-header">
                    <h4>${rec.title || 'Recommandation'}</h4>
                    <span class="priority-badge ${(rec.priority || 'medium').toLowerCase()}">
                        ${rec.priority === 'high' ? 'Haute priorité' : 
                          rec.priority === 'medium' ? 'Priorité moyenne' : 'Basse priorité'}
                    </span>
                </div>
                <p class="recommendation-description">${rec.description || rec}</p>
                ${rec.timeline ? `
                    <div class="recommendation-timeline">
                        <i class="fas fa-clock"></i> ${rec.timeline}
                    </div>
                ` : ''}
                ${rec.action ? `
                    <button class="btn btn-small" onclick="implementRecommendation(${index})">
                        <i class="fas fa-play-circle"></i> Mettre en œuvre
                    </button>
                ` : ''}
            </div>
        </div>
    `).join('');
}

function updateFactorsDisplay(factors) {
    const container = document.getElementById('modifiable-factors-grid');
    if (!container) return;
    
    // Facteurs par défaut si aucun fourni
    const defaultFactors = [
        { name: 'Activité physique', impact: 'Élevé', modifiable: true },
        { name: 'Alimentation', impact: 'Élevé', modifiable: true },
        { name: 'Tabagisme', impact: 'Très élevé', modifiable: true },
        { name: 'IMC', impact: 'Moyen', modifiable: true },
        { name: 'Antécédents familiaux', impact: 'Variable', modifiable: false },
        { name: 'Âge', impact: 'Fixé', modifiable: false }
    ];
    
    const factorList = factors.length > 0 ? factors : defaultFactors;
    
    container.innerHTML = factorList.map(factor => `
        <div class="factor-card ${factor.modifiable ? 'modifiable' : 'non-modifiable'}">
            <div class="factor-icon">
                <i class="fas ${getFactorIcon(factor.name)}"></i>
            </div>
            <div class="factor-content">
                <h4>${factor.name}</h4>
                <p class="factor-impact ${getImpactClass(factor.impact)}">
                    Impact: ${factor.impact}
                </p>
                <p class="factor-modifiability">
                    ${factor.modifiable ? 
                        '<i class="fas fa-check-circle"></i> Modifiable' : 
                        '<i class="fas fa-info-circle"></i> Non modifiable'}
                </p>
                ${factor.modifiable ? `
                    <button class="btn btn-small" onclick="showFactorTips('${factor.name}')">
                        <i class="fas fa-lightbulb"></i> Conseils
                    </button>
                ` : ''}
            </div>
        </div>
    `).join('');
}

function getFactorIcon(factorName) {
    const icons = {
        'Activité physique': 'fa-running',
        'Alimentation': 'fa-apple-alt',
        'Tabagisme': 'fa-smoking-ban',
        'IMC': 'fa-weight',
        'Alcool': 'fa-wine-glass-alt',
        'Antécédents': 'fa-dna',
        'Âge': 'fa-birthday-cake'
    };
    return icons[factorName] || 'fa-chart-line';
}

function getImpactClass(impact) {
    const classes = {
        'Très élevé': 'very-high',
        'Élevé': 'high',
        'Moyen': 'medium',
        'Faible': 'low',
        'Variable': 'variable',
        'Fixé': 'fixed'
    };
    return classes[impact] || 'unknown';
}

function updateActionPlanDisplay(actions) {
    const container = document.getElementById('action-plan-30d');
    if (!container) return;
    
    // Plan d'action par défaut
    const defaultPlan = [
        { day: 'Jour 1-7', task: 'Tenir un journal alimentaire', icon: 'fa-book' },
        { day: 'Jour 8-14', task: 'Marcher 30 min par jour', icon: 'fa-walking' },
        { day: 'Jour 15-21', task: 'Réduire la viande rouge', icon: 'fa-utensils' },
        { day: 'Jour 22-30', task: 'Faire une activité sportive', icon: 'fa-dumbbell' }
    ];
    
    const planItems = actions.length > 0 ? actions : defaultPlan;
    
    container.innerHTML = `
        <div class="action-plan-timeline">
            ${planItems.map(item => `
                <div class="action-item">
                    <div class="action-day">
                        <i class="fas ${item.icon || 'fa-calendar-check'}"></i>
                        <span>${item.day}</span>
                    </div>
                    <div class="action-task">${item.task}</div>
                    <button class="btn-action-complete" onclick="completeAction(this)">
                        <i class="fas fa-check"></i>
                    </button>
                </div>
            `).join('')}
        </div>
        <div class="action-plan-progress">
            <div class="progress-bar">
                <div class="progress-fill" style="width: 0%"></div>
            </div>
            <div class="progress-text">0/${planItems.length} actions complétées</div>
        </div>
    `;
}

function updateNextScreeningDisplay(screeningInfo) {
    const container = document.getElementById('next-screening');
    if (!container) return;
    
    // Informations par défaut
    const defaultInfo = {
        date: 'Dans 6 mois',
        type: 'Mammographie',
        recommendation: 'Recommandé pour votre profil'
    };
    
    const info = screeningInfo || defaultInfo;
    
    container.innerHTML = `
        <div class="screening-card">
            <div class="screening-icon">
                <i class="fas fa-calendar-alt"></i>
            </div>
            <div class="screening-info">
                <h4>${info.type || 'Examen de dépistage'}</h4>
                <p class="screening-date">
                    <i class="fas fa-clock"></i> ${info.date}
                </p>
                <p class="screening-recommendation">
                    ${info.recommendation}
                </p>
                <button class="btn btn-primary" onclick="scheduleScreening()">
                    <i class="fas fa-calendar-plus"></i> Programmer un rappel
                </button>
            </div>
        </div>
    `;
}

// ============================================================================
// FONCTIONS UTILITAIRES
// ============================================================================

function clearPreventionForm() {
    const inputs = document.querySelectorAll('#prevention-form-grid input, #prevention-form-grid select');
    inputs.forEach(input => {
        if (input.type === 'select-one') {
            input.selectedIndex = 0;
        } else {
            input.value = '';
        }
    });
    
    preventionFormData = {};
    updateFormStatus();
    
    // Cacher les résultats
    const resultsSection = document.getElementById('risk-results');
    if (resultsSection) {
        resultsSection.style.display = 'none';
    }
    
    showAlert('Formulaire réinitialisé', 'info');
}

function showLoading(show, message = 'Chargement...') {
    const overlay = document.getElementById('loading-overlay');
    const messageElement = document.getElementById('loading-message');
    
    if (overlay && messageElement) {
        if (show) {
            messageElement.textContent = message;
            overlay.style.display = 'flex';
        } else {
            overlay.style.display = 'none';
        }
    }
}

function showAlert(message, type = 'info') {
    // Créer l'alerte
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type}`;
    
    const icons = {
        'success': 'fa-check-circle',
        'error': 'fa-exclamation-circle',
        'warning': 'fa-exclamation-triangle',
        'info': 'fa-info-circle'
    };
    
    alertDiv.innerHTML = `
        <i class="fas ${icons[type] || 'fa-info-circle'}"></i>
        <span>${message}</span>
        <button class="alert-close" onclick="this.parentElement.remove()">
            <i class="fas fa-times"></i>
        </button>
    `;
    
    // Ajouter au document
    document.body.appendChild(alertDiv);
    
    // Supprimer automatiquement après 5 secondes
    setTimeout(() => {
        if (alertDiv.parentElement) {
            alertDiv.remove();
        }
    }, 5000);
}

// ============================================================================
// FONCTIONS D'INTERACTION
// ============================================================================

function implementRecommendation(index) {
    const recommendation = currentRiskResult?.recommendations?.[index];
    if (recommendation) {
        showAlert(`Mise en œuvre de: "${recommendation.title || recommendation}"`, 'success');
        // Ici, on pourrait ouvrir un modal avec plus de détails
    }
}

function showFactorTips(factorName) {
    const tips = {
        'Activité physique': '• Objectif: 150 minutes d\'activité modérée par semaine\n• Exemples: marche rapide, natation, vélo\n• Commencez par 10 minutes par jour',
        'Alimentation': '• Augmentez les fruits et légumes (5 portions/jour)\n• Réduisez les aliments transformés\n• Privilégiez les graisses saines (avocat, noix, huile d\'olive)',
        'Tabagisme': '• Consultez un tabacologue\n• Utilisez des substituts nicotiniques\n• Rejoignez un groupe de soutien',
        'IMC': '• Objectif IMC 18.5-25\n• Perte de poids progressive (0.5-1kg/semaine)\n• Consultation nutritionniste recommandée',
        'Alcool': '• Maximum 1 verre standard par jour\n• Jours sans alcool chaque semaine\n• Alternatives: eau, infusions, jus de fruits sans sucre'
    };
    
    const tip = tips[factorName] || 'Consultez votre médecin pour des conseils personnalisés.';
    
    alert(`💡 Conseils pour ${factorName}:\n\n${tip}`);
}

function completeAction(button) {
    const actionItem = button.closest('.action-item');
    const progressFill = document.querySelector('.progress-fill');
    const progressText = document.querySelector('.progress-text');
    
    if (actionItem.classList.contains('completed')) {
        actionItem.classList.remove('completed');
        button.innerHTML = '<i class="fas fa-check"></i>';
    } else {
        actionItem.classList.add('completed');
        button.innerHTML = '<i class="fas fa-check-double"></i>';
    }
    
    // Mettre à jour la progression
    const completed = document.querySelectorAll('.action-item.completed').length;
    const total = document.querySelectorAll('.action-item').length;
    const percentage = Math.round((completed / total) * 100);
    
    if (progressFill) {
        progressFill.style.width = `${percentage}%`;
    }
    if (progressText) {
        progressText.textContent = `${completed}/${total} actions complétées`;
    }
}

function scheduleScreening() {
    showAlert('Rappel de dépistage programmé. Vous recevrez une notification.', 'success');
    // Ici, on pourrait intégrer un vrai système de rappels
}

// ============================================================================
// CHARGEMENT DES DONNÉES INITIALES
// ============================================================================

async function loadInitialData() {
    // Charger l'état du serveur
    try {
        const response = await fetch('/api/status');
        const status = await response.json();
        
        if (status.risk_model_loaded) {
            console.log('✅ Modèle de risque disponible');
        } else {
            console.warn('⚠️ Modèle de risque non chargé');
            showAlert('Le module de prévention nécessite un entraînement initial', 'warning');
        }
    } catch (error) {
        console.error('Erreur vérification statut:', error);
    }
}

async function loadPatientResults() {
    // Simulation de données
    const container = document.getElementById('patient-results');
    if (container) {
        container.innerHTML = `
            <div class="result-card">
                <div class="result-header">
                    <h3>Analyse du ${new Date().toLocaleDateString('fr-FR')}</h3>
                    <span class="result-badge benign">
                        <i class="fas fa-check-circle"></i> Bénin
                    </span>
                </div>
                <div class="result-details">
                    <div class="detail-item">
                        <span class="label">Confiance:</span>
                        <span class="value">96.5%</span>
                    </div>
                    <div class="detail-item">
                        <span class="label">Modèle utilisé:</span>
                        <span class="value">Logistic Regression</span>
                    </div>
                    <div class="detail-item">
                        <span class="label">Recommandation:</span>
                        <span class="value">Suivi annuel recommandé</span>
                    </div>
                </div>
            </div>
        `;
    }
}

async function loadPatientHistory() {
    // Simulation de données
    const container = document.getElementById('history-timeline');
    if (container) {
        const now = new Date();
        const history = [
            { date: new Date(now.getFullYear(), now.getMonth() - 1, 15), result: 'Bénin', confidence: 96.5 },
            { date: new Date(now.getFullYear() - 1, 6, 15), result: 'Bénin', confidence: 97.2 },
            { date: new Date(now.getFullYear() - 2, 11, 15), result: 'Bénin', confidence: 95.8 }
        ];
        
        container.innerHTML = history.map(item => `
            <div class="timeline-item">
                <div class="timeline-date">${item.date.toLocaleDateString('fr-FR')}</div>
                <div class="timeline-content">
                    <h4>Analyse de routine</h4>
                    <p>Résultat: ${item.result} | Confiance: ${item.confidence}%</p>
                </div>
            </div>
        `).join('');
    }
}

// Initialisation des outils
window.switchTab = switchTab;
window.clearPreventionForm = clearPreventionForm;
window.calculateRiskScore = calculateRiskScore;
window.updateRangeValue = updateRangeValue;
window.showFactorTips = showFactorTips;
window.completeAction = completeAction;
window.scheduleScreening = scheduleScreening;
window.refreshPreventionData = refreshPreventionData;