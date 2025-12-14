/**
 * JavaScript pour le chatbot OncoAssistant Pro
 * Chatbot médical spécialisé cancer du sein
 */

let chatHistory = [];
let isTyping = false;

// Initialisation
document.addEventListener('DOMContentLoaded', function() {
    initChatbot();
    initRiskEvaluator();
    initQuickButtons();
    
    // Message de bienvenue automatique
    setTimeout(() => {
        sendWelcomeMessage();
    }, 500);
});

// ============================================================================
// CHATBOT PRINCIPAL
// ============================================================================

function initChatbot() {
    const chatInput = document.getElementById('chat-input');
    const sendBtn = document.getElementById('send-btn');
    
    // Envoyer avec le bouton
    sendBtn.addEventListener('click', sendMessage);
    
    // Envoyer avec Enter
    chatInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });
    
    // Focus sur l'input
    chatInput.focus();
}

function sendWelcomeMessage() {
    // Le message de bienvenue est déjà dans le HTML, on peut ajouter des suggestions
    addSuggestions([
        'Comment fonctionne le modèle ?',
        'Quels sont les symptômes ?',
        'Comment interpréter mes résultats ?'
    ]);
}

async function sendMessage() {
    const chatInput = document.getElementById('chat-input');
    const message = chatInput.value.trim();
    
    if (!message || isTyping) return;
    
    // Afficher le message de l'utilisateur
    addMessage(message, 'user');
    chatInput.value = '';
    chatHistory.push({ role: 'user', message: message });
    
    // Afficher un indicateur de chargement
    isTyping = true;
    const loadingId = addTypingIndicator();
    
    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ message: message })
        });
        
        const data = await response.json();
        
        // Supprimer l'indicateur de chargement
        removeMessage(loadingId);
        isTyping = false;
        
        // Afficher la réponse
        if (data.error) {
            addMessage('❌ Désolé, une erreur est survenue. Veuillez réessayer.', 'bot');
        } else {
            // Formater la réponse avec markdown basique
            const formattedResponse = formatMarkdown(data.response);
            addMessage(formattedResponse, 'bot', false, true);
            
            // Ajouter les suggestions si disponibles
            if (data.suggestions && data.suggestions.length > 0) {
                addSuggestions(data.suggestions);
            }
            
            chatHistory.push({ role: 'bot', message: data.response });
        }
    } catch (error) {
        removeMessage(loadingId);
        isTyping = false;
        addMessage('❌ Erreur de connexion. Veuillez réessayer.', 'bot');
        console.error('Erreur chatbot:', error);
    }
}

function addMessage(text, type, isLoading = false, isHtml = false) {
    const chatMessages = document.getElementById('chat-messages');
    const messageId = 'msg-' + Date.now() + '-' + Math.random().toString(36).substr(2, 9);
    
    const messageDiv = document.createElement('div');
    messageDiv.id = messageId;
    messageDiv.className = `message ${type}-message`;
    
    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.innerHTML = type === 'bot' 
        ? '<i class="fas fa-robot"></i>' 
        : '<i class="fas fa-user"></i>';
    
    const content = document.createElement('div');
    content.className = 'message-content';
    
    const textDiv = document.createElement('div');
    textDiv.className = 'message-text';
    
    if (isHtml) {
        textDiv.innerHTML = text;
    } else {
        textDiv.textContent = text;
    }
    content.appendChild(textDiv);
    
    if (!isLoading) {
        const timeP = document.createElement('p');
        timeP.className = 'message-time';
        timeP.textContent = new Date().toLocaleTimeString('fr-FR', { 
            hour: '2-digit', 
            minute: '2-digit' 
        });
        content.appendChild(timeP);
    }
    
    messageDiv.appendChild(avatar);
    messageDiv.appendChild(content);
    
    chatMessages.appendChild(messageDiv);
    
    // Animation d'apparition
    messageDiv.style.opacity = '0';
    messageDiv.style.transform = 'translateY(10px)';
    setTimeout(() => {
        messageDiv.style.transition = 'all 0.3s ease';
        messageDiv.style.opacity = '1';
        messageDiv.style.transform = 'translateY(0)';
    }, 10);
    
    // Scroll vers le bas
    chatMessages.scrollTop = chatMessages.scrollHeight;
    
    return messageId;
}

function addTypingIndicator() {
    const chatMessages = document.getElementById('chat-messages');
    const messageId = 'typing-' + Date.now();
    
    const messageDiv = document.createElement('div');
    messageDiv.id = messageId;
    messageDiv.className = 'message bot-message typing-indicator';
    
    messageDiv.innerHTML = `
        <div class="message-avatar">
            <i class="fas fa-robot"></i>
        </div>
        <div class="message-content">
            <div class="typing-dots">
                <span></span>
                <span></span>
                <span></span>
            </div>
        </div>
    `;
    
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    
    return messageId;
}

function addSuggestions(suggestions) {
    const chatMessages = document.getElementById('chat-messages');
    
    const suggestionsDiv = document.createElement('div');
    suggestionsDiv.className = 'chat-suggestions';
    
    suggestions.forEach(suggestion => {
        const btn = document.createElement('button');
        btn.className = 'suggestion-btn';
        btn.textContent = suggestion;
        btn.onclick = () => {
            askQuestion(suggestion);
            suggestionsDiv.remove();
        };
        suggestionsDiv.appendChild(btn);
    });
    
    chatMessages.appendChild(suggestionsDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function removeMessage(messageId) {
    const message = document.getElementById(messageId);
    if (message) {
        message.remove();
    }
}

function askQuestion(question) {
    const chatInput = document.getElementById('chat-input');
    chatInput.value = question;
    sendMessage();
}

function formatMarkdown(text) {
    // Convertir le markdown basique en HTML
    let html = text
        // Titres
        .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
        // Italique
        .replace(/\*(.+?)\*/g, '<em>$1</em>')
        // Listes à puces
        .replace(/^• (.+)$/gm, '<li>$1</li>')
        .replace(/^- (.+)$/gm, '<li>$1</li>')
        // Numéros
        .replace(/^(\d+)\. (.+)$/gm, '<li><strong>$1.</strong> $2</li>')
        // Emojis et icônes (garder tels quels)
        // Sauts de ligne
        .replace(/\n\n/g, '</p><p>')
        .replace(/\n/g, '<br>');
    
    // Envelopper les listes
    html = html.replace(/(<li>.*<\/li>)+/g, '<ul>$&</ul>');
    
    // Envelopper dans un paragraphe
    if (!html.startsWith('<')) {
        html = '<p>' + html + '</p>';
    }
    
    return html;
}

// ============================================================================
// BOUTONS RAPIDES
// ============================================================================

function initQuickButtons() {
    // Les boutons sont déjà configurés dans le HTML avec onclick
    // On peut ajouter des animations ici
    const quickBtns = document.querySelectorAll('.quick-btn');
    quickBtns.forEach(btn => {
        btn.addEventListener('mouseenter', () => {
            btn.style.transform = 'translateX(5px)';
        });
        btn.addEventListener('mouseleave', () => {
            btn.style.transform = 'translateX(0)';
        });
    });
}

// ============================================================================
// ÉVALUATION DES RISQUES
// ============================================================================

function initRiskEvaluator() {
    const riskForm = document.getElementById('risk-form');
    
    if (!riskForm) return;
    
    riskForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const age = parseInt(document.getElementById('risk-age').value);
        const familyHistory = document.getElementById('risk-family').checked;
        const previousCancer = document.getElementById('risk-previous').checked;
        
        if (!age || age < 18 || age > 120) {
            showNotification('Veuillez entrer un âge valide (18-120)', 'error');
            return;
        }
        
        // Construire le message pour le chatbot
        let riskMessage = `Évaluation de risque: J'ai ${age} ans`;
        if (familyHistory) riskMessage += ', j\'ai des antécédents familiaux de cancer du sein';
        if (previousCancer) riskMessage += ', j\'ai eu un cancer auparavant';
        riskMessage += '. Quel est mon niveau de risque ?';
        
        // Envoyer au chatbot
        askQuestion(riskMessage);
    });
}

function displayRiskResults(data) {
    const riskLevel = data.risk_level;
    const recommendations = data.recommendations || [];
    
    let message = `📊 **Évaluation de votre risque**\n\n`;
    message += `**Niveau de risque:** ${riskLevel}\n\n`;
    
    if (recommendations.length > 0) {
        message += `**Recommandations:**\n`;
        recommendations.forEach(rec => {
            message += `• ${rec}\n`;
        });
    }
    
    if (data.note) {
        message += `\n⚠️ ${data.note}`;
    }
    
    addMessage(formatMarkdown(message), 'bot', false, true);
}

// ============================================================================
// NOTIFICATIONS
// ============================================================================

function showNotification(message, type = 'info') {
    // Créer la notification
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
        <i class="fas fa-${type === 'error' ? 'exclamation-circle' : 'info-circle'}"></i>
        <span>${message}</span>
    `;
    
    document.body.appendChild(notification);
    
    // Animation d'entrée
    setTimeout(() => {
        notification.classList.add('show');
    }, 10);
    
    // Supprimer après 3 secondes
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// ============================================================================
// EXPORT CONVERSATION
// ============================================================================

function exportConversation() {
    if (chatHistory.length === 0) {
        showNotification('Aucune conversation à exporter', 'error');
        return;
    }
    
    let text = '=== Conversation OncoAssistant Pro ===\n';
    text += `Date: ${new Date().toLocaleDateString('fr-FR')}\n\n`;
    
    chatHistory.forEach(msg => {
        const role = msg.role === 'user' ? 'Vous' : 'Assistant';
        text += `[${role}]\n${msg.message}\n\n`;
    });
    
    // Télécharger
    const blob = new Blob([text], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `conversation_oncoassistant_${Date.now()}.txt`;
    a.click();
    URL.revokeObjectURL(url);
    
    showNotification('Conversation exportée !', 'success');
}

// ============================================================================
// CLEAR CHAT
// ============================================================================

function clearChat() {
    const chatMessages = document.getElementById('chat-messages');
    chatMessages.innerHTML = '';
    chatHistory = [];
    
    // Réafficher le message de bienvenue
    addMessage('👋 Conversation effacée. Comment puis-je vous aider ?', 'bot');
    
    showNotification('Conversation effacée', 'info');
}
