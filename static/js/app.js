/**
 * DNS Zone Editor - JavaScript principal
 * Fonctions utilitaires et gestionnaires d'événements communs
 */

// Configuration globale
const APP_CONFIG = {
    apiBase: '',
    debug: false,
    autoSave: true,
    autoSaveDelay: 5000
};

// Utilitaires
const Utils = {
    // Formatage des dates
    formatDate: function(date) {
        if (!date) return 'N/A';
        const d = new Date(date);
        return d.toLocaleDateString('fr-FR', {
            year: 'numeric',
            month: '2-digit',
            day: '2-digit',
            hour: '2-digit',
            minute: '2-digit'
        });
    },
    
    // Formatage des durées
    formatDuration: function(seconds) {
        if (seconds < 60) return `${seconds}s`;
        if (seconds < 3600) return `${Math.floor(seconds / 60)}m ${seconds % 60}s`;
        const hours = Math.floor(seconds / 3600);
        const minutes = Math.floor((seconds % 3600) / 60);
        return `${hours}h ${minutes}m`;
    },
    
    // Validation des noms de domaine
    validateDomain: function(domain) {
        const regex = /^[a-zA-Z0-9]([a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?(\.[a-zA-Z0-9]([a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)*$/;
        return regex.test(domain);
    },
    
    // Validation des adresses IP
    validateIPv4: function(ip) {
        const regex = /^(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$/;
        return regex.test(ip);
    },
    
    validateIPv6: function(ip) {
        const regex = /^(?:[0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}$/;
        return regex.test(ip);
    },
    
    // Validation des enregistrements DNS
    validateDNSRecord: function(record) {
        const errors = [];
        
        if (!record.name && record.type !== 'SOA') {
            errors.push('Le nom est requis pour tous les enregistrements sauf SOA');
        }
        
        if (!record.content) {
            errors.push('Le contenu est requis');
        }
        
        if (!record.type) {
            errors.push('Le type est requis');
        }
        
        // Validation spécifique par type
        switch (record.type) {
            case 'A':
                if (!this.validateIPv4(record.content)) {
                    errors.push('Le contenu doit être une adresse IPv4 valide');
                }
                break;
            case 'AAAA':
                if (!this.validateIPv6(record.content)) {
                    errors.push('Le contenu doit être une adresse IPv6 valide');
                }
                break;
            case 'MX':
                if (record.priority === null || record.priority === undefined) {
                    errors.push('La priorité est requise pour les enregistrements MX');
                }
                if (record.priority < 0 || record.priority > 65535) {
                    errors.push('La priorité doit être entre 0 et 65535');
                }
                break;
            case 'CNAME':
                if (record.name === '@') {
                    errors.push('Un enregistrement CNAME ne peut pas être à la racine (@)');
                }
                break;
        }
        
        return errors;
    },
    
    // Génération d'ID unique
    generateId: function() {
        return Date.now().toString(36) + Math.random().toString(36).substr(2);
    },
    
    // Debounce function
    debounce: function(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    },
    
    // Throttle function
    throttle: function(func, limit) {
        let inThrottle;
        return function() {
            const args = arguments;
            const context = this;
            if (!inThrottle) {
                func.apply(context, args);
                inThrottle = true;
                setTimeout(() => inThrottle = false, limit);
            }
        };
    }
};

// Gestionnaire de notifications
const NotificationManager = {
    notifications: [],
    
    show: function(title, message, type = 'info', duration = 5000) {
        const notification = {
            id: Utils.generateId(),
            title,
            message,
            type,
            timestamp: new Date()
        };
        
        this.notifications.push(notification);
        this.render(notification);
        
        if (duration > 0) {
            setTimeout(() => {
                this.hide(notification.id);
            }, duration);
        }
        
        return notification.id;
    },
    
    hide: function(id) {
        const index = this.notifications.findIndex(n => n.id === id);
        if (index > -1) {
            this.notifications.splice(index, 1);
            this.removeFromDOM(id);
        }
    },
    
    render: function(notification) {
        const container = this.getContainer();
        const element = this.createNotificationElement(notification);
        container.appendChild(element);
        
        // Animation d'entrée
        setTimeout(() => {
            element.classList.add('show');
        }, 10);
    },
    
    createNotificationElement: function(notification) {
        const element = document.createElement('div');
        element.id = `notification-${notification.id}`;
        element.className = `notification notification-${notification.type}`;
        
        const icon = this.getIconForType(notification.type);
        
        element.innerHTML = `
            <div class="notification-content">
                <div class="notification-icon">${icon}</div>
                <div class="notification-text">
                    <div class="notification-title">${notification.title}</div>
                    <div class="notification-message">${notification.message}</div>
                </div>
                <button class="notification-close" onclick="NotificationManager.hide('${notification.id}')">
                    <i class="fas fa-times"></i>
                </button>
            </div>
        `;
        
        return element;
    },
    
    getIconForType: function(type) {
        const icons = {
            success: '<i class="fas fa-check-circle"></i>',
            error: '<i class="fas fa-exclamation-triangle"></i>',
            warning: '<i class="fas fa-exclamation-circle"></i>',
            info: '<i class="fas fa-info-circle"></i>'
        };
        return icons[type] || icons.info;
    },
    
    getContainer: function() {
        let container = document.getElementById('notification-container');
        if (!container) {
            container = document.createElement('div');
            container.id = 'notification-container';
            container.className = 'notification-container';
            document.body.appendChild(container);
        }
        return container;
    },
    
    removeFromDOM: function(id) {
        const element = document.getElementById(`notification-${id}`);
        if (element) {
            element.classList.remove('show');
            setTimeout(() => {
                if (element.parentNode) {
                    element.parentNode.removeChild(element);
                }
            }, 300);
        }
    }
};

// Gestionnaire de formulaires
const FormManager = {
    forms: new Map(),
    
    register: function(formId, config = {}) {
        const form = document.getElementById(formId);
        if (!form) return;
        
        const formConfig = {
            autoSave: config.autoSave !== false,
            autoSaveDelay: config.autoSaveDelay || 5000,
            validation: config.validation || true,
            onSubmit: config.onSubmit || null,
            onChange: config.onChange || null
        };
        
        this.forms.set(formId, formConfig);
        this.bindEvents(form, formConfig);
    },
    
    bindEvents: function(form, config) {
        // Gestion de la soumission
        form.addEventListener('submit', (e) => {
            if (config.onSubmit) {
                config.onSubmit(e, form);
            }
        });
        
        // Gestion des changements pour l'auto-sauvegarde
        if (config.autoSave) {
            const debouncedSave = Utils.debounce(() => {
                if (config.onChange) {
                    config.onChange(form);
                }
            }, config.autoSaveDelay);
            
            form.addEventListener('input', debouncedSave);
            form.addEventListener('change', debouncedSave);
        }
    },
    
    validate: function(form) {
        const inputs = form.querySelectorAll('input[required], select[required], textarea[required]');
        let isValid = true;
        
        inputs.forEach(input => {
            if (!input.value.trim()) {
                this.showError(input, 'Ce champ est requis');
                isValid = false;
            } else {
                this.clearError(input);
            }
        });
        
        return isValid;
    },
    
    showError: function(input, message) {
        this.clearError(input);
        
        const errorDiv = document.createElement('div');
        errorDiv.className = 'form-error';
        errorDiv.textContent = message;
        
        input.classList.add('error');
        input.parentNode.appendChild(errorDiv);
    },
    
    clearError: function(input) {
        input.classList.remove('error');
        const errorDiv = input.parentNode.querySelector('.form-error');
        if (errorDiv) {
            errorDiv.remove();
        }
    }
};

// Gestionnaire d'API
const APIManager = {
    baseURL: APP_CONFIG.apiBase,
    
    request: async function(endpoint, options = {}) {
        const url = this.baseURL + endpoint;
        const config = {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        };
        
        try {
            const response = await fetch(url, config);
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            const data = await response.json();
            return data;
        } catch (error) {
            console.error('API request failed:', error);
            throw error;
        }
    },
    
    get: function(endpoint) {
        return this.request(endpoint, { method: 'GET' });
    },
    
    post: function(endpoint, data) {
        return this.request(endpoint, {
            method: 'POST',
            body: JSON.stringify(data)
        });
    },
    
    put: function(endpoint, data) {
        return this.request(endpoint, {
            method: 'PUT',
            body: JSON.stringify(data)
        });
    },
    
    delete: function(endpoint) {
        return this.request(endpoint, { method: 'DELETE' });
    }
};

// Gestionnaire de stockage local
const StorageManager = {
    prefix: 'dns_editor_',
    
    set: function(key, value) {
        try {
            localStorage.setItem(this.prefix + key, JSON.stringify(value));
            return true;
        } catch (error) {
            console.error('Storage set failed:', error);
            return false;
        }
    },
    
    get: function(key, defaultValue = null) {
        try {
            const item = localStorage.getItem(this.prefix + key);
            return item ? JSON.parse(item) : defaultValue;
        } catch (error) {
            console.error('Storage get failed:', error);
            return defaultValue;
        }
    },
    
    remove: function(key) {
        try {
            localStorage.removeItem(this.prefix + key);
            return true;
        } catch (error) {
            console.error('Storage remove failed:', error);
            return false;
        }
    },
    
    clear: function() {
        try {
            Object.keys(localStorage)
                .filter(key => key.startsWith(this.prefix))
                .forEach(key => localStorage.removeItem(key));
            return true;
        } catch (error) {
            console.error('Storage clear failed:', error);
            return false;
        }
    }
};

// Gestionnaire de thème
const ThemeManager = {
    currentTheme: 'light',
    
    init: function() {
        this.currentTheme = StorageManager.get('theme', 'light');
        this.applyTheme(this.currentTheme);
        this.bindEvents();
    },
    
    applyTheme: function(theme) {
        document.documentElement.setAttribute('data-theme', theme);
        this.currentTheme = theme;
        StorageManager.set('theme', theme);
    },
    
    toggle: function() {
        const newTheme = this.currentTheme === 'light' ? 'dark' : 'light';
        this.applyTheme(newTheme);
    },
    
    bindEvents: function() {
        // Ajouter un bouton de basculement de thème si nécessaire
        const themeToggle = document.getElementById('theme-toggle');
        if (themeToggle) {
            themeToggle.addEventListener('click', () => this.toggle());
        }
    }
};

// Initialisation de l'application
document.addEventListener('DOMContentLoaded', function() {
    // Initialiser les gestionnaires
    ThemeManager.init();
    
    // Configuration du mode debug
    if (APP_CONFIG.debug) {
        console.log('DNS Zone Editor initialized in debug mode');
        window.Utils = Utils;
        window.NotificationManager = NotificationManager;
        window.FormManager = FormManager;
        window.APIManager = APIManager;
        window.StorageManager = StorageManager;
        window.ThemeManager = ThemeManager;
    }
    
    // Gestionnaire d'erreurs global
    window.addEventListener('error', function(e) {
        console.error('Global error:', e.error);
        NotificationManager.show('Erreur', 'Une erreur inattendue s\'est produite', 'error');
    });
    
    // Gestionnaire de promesses rejetées
    window.addEventListener('unhandledrejection', function(e) {
        console.error('Unhandled promise rejection:', e.reason);
        NotificationManager.show('Erreur', 'Une opération asynchrone a échoué', 'error');
    });
});

// Export des utilitaires pour utilisation dans d'autres scripts
window.DNSEditor = {
    Utils,
    NotificationManager,
    FormManager,
    APIManager,
    StorageManager,
    ThemeManager
};