/**
 * JavaScript pour l'interface patient
 */

let currentPatientId = null;
let currentUserData = null;
let currentRiskData = null;

// Initialisation
document.addEventListener('DOMContentLoaded', function() {
    initLoginForm();
    initPatientDashboard();
});

// ============================================================================
// CONNEXION
// ============================================================================

function initLoginForm() {
    const loginForm = document.getElementById('login-form');
    
    loginForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const username = document.getElementById('patient-id').value;
        const password = document.getElementById('patient-password').value;
        
        if (!username || !password) {
            showNotification('Veuillez remplir tous les champs', 'error');
            return;
        }
        
        try {
            // Authentification réelle via API
            const response = await fetch('/api/auth/login', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    username: username,
                    password: password
                })
            });
            
            const data = await response.json();
            
            if (data.success && data.user) {
                currentPatientId = data.user.id;
                showPatientDashboard(data.user.username, data.user);
                showNotification('Connexion réussie', 'success');
                
                // Charger et enregistrer les données de prévention
                await loadAndSavePreventionData(data.user.id);
            } else {
                showNotification(data.error || 'Identifiants incorrects', 'error');
            }
        } catch (error) {
            console.error('Erreur connexion:', error);
            showNotification('Erreur de connexion. Essayez le mode démo.', 'error');
        }
    });
}

function showDemo() {
    showPatientDashboard('DEMO-001');
    showNotification('Mode démo activé', 'info');
}

function showPatientDashboard(patientId, userData = null) {
    document.getElementById('login-section').style.display = 'none';
    document.getElementById('patient-dashboard').style.display = 'block';
    
    const patientName = document.getElementById('patient-name');
    if (patientName) {
        if (userData) {
            const name = userData.first_name || userData.username;
            patientName.textContent = `Bienvenue, ${name}`;
        } else {
            patientName.textContent = `Bienvenue, Patient ${patientId}`;
        }
    }
    
    // Charger les données du patient
    loadPatientData(patientId);
    
    // Charger les données de prévention
    loadPreventionData();
}

function logout() {
    document.getElementById('login-section').style.display = 'block';
    document.getElementById('patient-dashboard').style.display = 'none';
    
    // Réinitialiser le formulaire
    document.getElementById('login-form').reset();
}

// ============================================================================
// DASHBOARD PATIENT
// ============================================================================

function initPatientDashboard() {
    // Initialiser les graphiques
    initResultChart();
    
    // Charger les données de prévention
    loadPreventionData();
}

// ============================================================================
// PRÉVENTION ET RISQUES
// ============================================================================

async function loadPreventionData() {
    // Données d'exemple par défaut
    const demoData = {
        age: 55,
        gender: 0, // 0 = Femme
        smoking: 7,
        alcohol_use: 5,
        obesity: 6,
        family_history: 0,
        diet_red_meat: 6,
        diet_salted_processed: 5,
        fruit_veg_intake: 4,
        physical_activity: 3,
        air_pollution: 5,
        occupational_hazards: 2,
        bmi: 28.5,
        brca_mutation: 0
    };
    
    try {
        // Évaluer les risques
        const riskResponse = await fetch('/api/risk/assess', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(demoData)
        });
        
        const riskData = await riskResponse.json();
        currentRiskData = riskData;
        
        // Afficher le score de risque
        displayRiskScore(riskData.risk_assessment, riskData.population_comparison);
        
        // Charger les recommandations
        const recResponse = await fetch('/api/risk/recommendations', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(demoData)
        });
        
        const recData = await recResponse.json();
        displayRecommendations(recData.recommendations);
        displayModifiableFactors(riskData.risk_assessment.modifiable_factors);
        displayActionPlan(recData.action_plan_30d);
        
        // Charger le prochain dépistage (si patient_id disponible)
        if (currentPatientId) {
            loadNextScreening(currentPatientId);
        }
        
    } catch (error) {
        console.error('Erreur chargement prévention:', error);
        showNotification('Erreur lors du chargement des données de prévention', 'error');
    }
}

async function loadAndSavePreventionData(userId) {
    // Données d'exemple - en production, récupérer depuis le profil utilisateur
    const patientData = {
        patient_id: userId.toString(),
        age: 55,
        gender: 0,
        smoking: 7,
        alcohol_use: 5,
        obesity: 6,
        family_history: 0,
        diet_red_meat: 6,
        diet_salted_processed: 5,
        fruit_veg_intake: 4,
        physical_activity: 3,
        air_pollution: 5,
        occupational_hazards: 2,
        bmi: 28.5,
        brca_mutation: 0
    };
    
    try {
        // Enregistrer les données dans la base
        const saveResponse = await fetch('/api/patient/record', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(patientData)
        });
        
        if (saveResponse.ok) {
            console.log('Données de prévention enregistrées');
        }
        
        // Recharger les données de prévention
        await loadPreventionData();
        
    } catch (error) {
        console.error('Erreur enregistrement prévention:', error);
    }
}

function displayRiskScore(riskAssessment, comparison) {
    const score = riskAssessment.risk_score;
    const level = riskAssessment.risk_level;
    const color = riskAssessment.risk_color;
    
    // Afficher le score
    const scoreElement = document.getElementById('risk-score-value');
    if (scoreElement) {
        scoreElement.textContent = Math.round(score);
    }
    
    // Afficher le niveau
    const levelElement = document.getElementById('risk-level-text');
    if (levelElement) {
        levelElement.textContent = level;
    }
    
    // Style du cercle selon le niveau
    const circleElement = document.getElementById('risk-score-circle');
    if (circleElement) {
        circleElement.style.borderColor = color === 'green' ? '#4CAF50' : 
                                          color === 'orange' ? '#FF9800' : '#f44336';
    }
    
    // Badge de niveau
    const badgeElement = document.getElementById('risk-level-badge');
    if (badgeElement) {
        badgeElement.className = `risk-level-badge ${color}`;
    }
    
    // Comparaison avec population
    const comparisonElement = document.getElementById('risk-comparison-text');
    if (comparisonElement && comparison) {
        comparisonElement.textContent = comparison.comparison;
    }
    
    // Top risques
    const factorsElement = document.getElementById('risk-factors-summary');
    if (factorsElement && riskAssessment.top_risks) {
        let html = '<h4>Principaux facteurs de risque:</h4><ul>';
        riskAssessment.top_risks.slice(0, 3).forEach(risk => {
            html += `<li>${risk.factor}: ${risk.contribution}% ${risk.modifiable ? '(modifiable)' : ''}</li>`;
        });
        html += '</ul>';
        factorsElement.innerHTML = html;
    }
}

function displayRecommendations(recommendations) {
    const container = document.getElementById('recommendations-list');
    if (!container) return;
    
    if (!recommendations || recommendations.length === 0) {
        container.innerHTML = '<p class="empty-state">Aucune recommandation disponible</p>';
        return;
    }
    
    let html = '';
    recommendations.slice(0, 5).forEach((rec, index) => {
        const priorityClass = rec.priority === 'high' ? 'high' : rec.priority === 'medium' ? 'medium' : 'low';
        html += `
            <div class="recommendation-item ${priorityClass}">
                <div class="rec-number">${index + 1}</div>
                <div class="rec-content">
                    <h4>${rec.title}</h4>
                    <p>${rec.description}</p>
                    <div class="rec-details">
                        <span class="rec-priority"><i class="fas fa-exclamation-circle"></i> ${rec.priority === 'high' ? 'Priorité élevée' : 'Priorité moyenne'}</span>
                        <span class="rec-impact"><i class="fas fa-chart-line"></i> ${rec.impact}</span>
                    </div>
                    ${rec.milestones && rec.milestones.length > 0 ? `
                        <div class="rec-milestones">
                            <strong>Objectifs:</strong>
                            <ul>
                                ${rec.milestones.slice(0, 2).map(m => `<li>${m}</li>`).join('')}
                            </ul>
                        </div>
                    ` : ''}
                </div>
            </div>
        `;
    });
    
    container.innerHTML = html;
}

function displayModifiableFactors(factors) {
    const container = document.getElementById('modifiable-factors-grid');
    if (!container) return;
    
    if (!factors) {
        container.innerHTML = '<p class="empty-state">Aucun facteur disponible</p>';
        return;
    }
    
    const factorLabels = {
        'smoking': 'Tabagisme',
        'alcohol_use': 'Alcool',
        'obesity': 'Obésité',
        'diet_red_meat': 'Viande rouge',
        'diet_salted_processed': 'Aliments transformés',
        'fruit_veg_intake': 'Fruits & Légumes',
        'physical_activity': 'Activité physique'
    };
    
    let html = '';
    Object.entries(factors).forEach(([key, data]) => {
        const value = data.value;
        const normalized = data.normalized;
        const percentage = Math.round(normalized * 100);
        
        // Déterminer si c'est bon ou mauvais
        let isGood = false;
        if (key === 'fruit_veg_intake' || key === 'physical_activity') {
            isGood = normalized < 0.5; // Plus bas = moins bon
        } else {
            isGood = normalized < 0.5; // Plus bas = mieux
        }
        
        html += `
            <div class="factor-card ${isGood ? 'good' : 'needs-improvement'}">
                <h4>${factorLabels[key] || key}</h4>
                <div class="factor-value">${value}/10</div>
                <div class="factor-bar">
                    <div class="factor-fill" style="width: ${percentage}%"></div>
                </div>
                <p class="factor-status">${isGood ? '✅ Bon' : '⚠️ À améliorer'}</p>
            </div>
        `;
    });
    
    container.innerHTML = html;
}

function displayActionPlan(actionPlan) {
    const container = document.getElementById('action-plan-30d');
    if (!container) return;
    
    if (!actionPlan || !actionPlan.recommendations) {
        container.innerHTML = '<p class="empty-state">Aucun plan d\'action disponible</p>';
        return;
    }
    
    let html = `
        <div class="action-plan-summary">
            <p><strong>${actionPlan.total_recommendations}</strong> recommandations pour les 30 prochains jours</p>
            <p><strong>${actionPlan.high_priority}</strong> prioritaires, <strong>${actionPlan.medium_priority}</strong> moyennes</p>
        </div>
        <div class="action-plan-items">
    `;
    
    actionPlan.recommendations.slice(0, 3).forEach(rec => {
        html += `
            <div class="action-item">
                <h4>${rec.title}</h4>
                <p>${rec.action}</p>
                <div class="action-timeline">${rec.estimated_time}</div>
            </div>
        `;
    });
    
    html += '</div>';
    container.innerHTML = html;
}

async function loadNextScreening(patientId) {
    try {
        const response = await fetch(`/api/patient/${patientId}/screening`);
        const data = await response.json();
        
        const container = document.getElementById('next-screening');
        if (container) {
            if (data.next_screening_date) {
                container.innerHTML = `
                    <div class="screening-card ${data.is_due ? 'due' : ''}">
                        <h3>${data.is_due ? '⚠️ Dépistage à planifier' : 'Prochain dépistage'}</h3>
                        <p class="screening-date">${new Date(data.next_screening_date).toLocaleDateString('fr-FR')}</p>
                        <p class="screening-days">Dans ${data.days_until} jours</p>
                        <p class="screening-frequency">Fréquence: ${data.frequency}</p>
                        ${data.is_due ? '<button class="btn btn-primary">Prendre rendez-vous</button>' : ''}
                    </div>
                `;
            } else {
                container.innerHTML = '<p>Aucune recommandation de dépistage disponible</p>';
            }
        }
    } catch (error) {
        console.error('Erreur chargement dépistage:', error);
    }
}

async function loadPatientData(patientId) {
    // Charger les résultats du patient (simulation)
    // Dans une vraie application, cela ferait un appel API
    
    const resultsContainer = document.getElementById('patient-results');
    if (resultsContainer) {
        // Données d'exemple
        resultsContainer.innerHTML = `
            <div class="result-card">
                <div class="result-header">
                    <h3>Analyse du ${formatDate(new Date())}</h3>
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
                        <span class="value">Softmax Regression</span>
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

function initResultChart() {
    const ctx = document.getElementById('result-chart');
    if (!ctx) return;
    
    // Graphique d'exemple
    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Bénin', 'Malin'],
            datasets: [{
                data: [96.5, 3.5],
                backgroundColor: ['#4CAF50', '#f44336']
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false
        }
    });
}

