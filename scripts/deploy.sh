#!/bin/bash

# Script de déploiement pour DNS Zone Editor
# Usage: ./scripts/deploy.sh [environment]

set -e

# Configuration
ENVIRONMENT=${1:-production}
PROJECT_NAME="dns-zone-editor"
DOCKER_IMAGE="dns-zone-editor:latest"

# Couleurs pour les messages
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Fonction de log
log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')] $1${NC}"
}

warn() {
    echo -e "${YELLOW}[$(date +'%Y-%m-%d %H:%M:%S')] WARNING: $1${NC}"
}

error() {
    echo -e "${RED}[$(date +'%Y-%m-%d %H:%M:%S')] ERROR: $1${NC}"
    exit 1
}

# Vérification des prérequis
check_prerequisites() {
    log "Vérification des prérequis..."
    
    if ! command -v docker &> /dev/null; then
        error "Docker n'est pas installé"
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        error "Docker Compose n'est pas installé"
    fi
    
    if [ ! -f ".env" ]; then
        warn "Fichier .env non trouvé, création d'un exemple..."
        cp .env.example .env
        warn "Veuillez configurer le fichier .env avant de continuer"
        exit 1
    fi
    
    log "Prérequis vérifiés ✓"
}

# Construction de l'image Docker
build_image() {
    log "Construction de l'image Docker..."
    
    if docker build -t $DOCKER_IMAGE .; then
        log "Image construite avec succès ✓"
    else
        error "Échec de la construction de l'image"
    fi
}

# Arrêt des services existants
stop_services() {
    log "Arrêt des services existants..."
    
    if docker-compose down; then
        log "Services arrêtés ✓"
    else
        warn "Aucun service en cours d'exécution"
    fi
}

# Démarrage des services
start_services() {
    log "Démarrage des services..."
    
    if docker-compose up -d; then
        log "Services démarrés ✓"
    else
        error "Échec du démarrage des services"
    fi
}

# Vérification de la santé des services
health_check() {
    log "Vérification de la santé des services..."
    
    local max_attempts=30
    local attempt=1
    
    while [ $attempt -le $max_attempts ]; do
        if curl -f http://localhost:5000/health &> /dev/null; then
            log "Service principal accessible ✓"
            break
        fi
        
        if [ $attempt -eq $max_attempts ]; then
            error "Le service n'est pas accessible après $max_attempts tentatives"
        fi
        
        log "Tentative $attempt/$max_attempts - Attente de 2 secondes..."
        sleep 2
        attempt=$((attempt + 1))
    done
}

# Sauvegarde de la base de données
backup_database() {
    log "Sauvegarde de la base de données..."
    
    local backup_dir="backups/$(date +'%Y%m%d_%H%M%S')"
    mkdir -p "$backup_dir"
    
    if [ -f "data/dns_zones.db" ]; then
        cp "data/dns_zones.db" "$backup_dir/"
        log "Base de données sauvegardée dans $backup_dir ✓"
    else
        warn "Aucune base de données existante à sauvegarder"
    fi
}

# Nettoyage des anciennes sauvegardes
cleanup_backups() {
    log "Nettoyage des anciennes sauvegardes..."
    
    # Garder seulement les 10 dernières sauvegardes
    if [ -d "backups" ]; then
        cd backups
        ls -t | tail -n +11 | xargs -r rm -rf
        cd ..
        log "Anciennes sauvegardes supprimées ✓"
    fi
}

# Affichage des informations de déploiement
show_deployment_info() {
    log "=== Déploiement terminé avec succès ==="
    echo ""
    echo "🌐 Application accessible sur: http://localhost:5000"
    echo "🐳 Conteneurs en cours d'exécution:"
    docker-compose ps
    echo ""
    echo "📊 Logs des services:"
    echo "  docker-compose logs -f dns-editor"
    echo ""
    echo "🛑 Arrêt des services:"
    echo "  docker-compose down"
    echo ""
    echo "🔄 Redémarrage des services:"
    echo "  docker-compose restart"
}

# Fonction principale
main() {
    log "Démarrage du déploiement pour l'environnement: $ENVIRONMENT"
    
    check_prerequisites
    backup_database
    build_image
    stop_services
    start_services
    health_check
    cleanup_backups
    show_deployment_info
    
    log "Déploiement terminé avec succès! 🎉"
}

# Gestion des erreurs
trap 'error "Déploiement interrompu par l\'utilisateur"' INT TERM

# Exécution du script principal
main "$@"