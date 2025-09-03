#!/bin/bash

# Script de démarrage pour DNS Zone Editor

echo "🚀 Démarrage de DNS Zone Editor..."

# Vérifier si l'environnement virtuel existe
if [ ! -d "venv" ]; then
    echo "📦 Création de l'environnement virtuel..."
    python3 -m venv venv
fi

# Activer l'environnement virtuel
echo "🔧 Activation de l'environnement virtuel..."
source venv/bin/activate

# Installer/mettre à jour les dépendances
echo "📚 Installation des dépendances..."
pip install -r requirements.txt

# Vérifier que kzonecheck est installé
if ! command -v kzonecheck &> /dev/null; then
    echo "⚠️  kzonecheck non trouvé. Installation..."
    sudo apt update
    sudo apt install -y knot-dnssecutils
fi

# Créer le fichier .env s'il n'existe pas
if [ ! -f ".env" ]; then
    echo "⚙️  Création du fichier de configuration .env..."
    cp .env.example .env
    echo "📝 Veuillez configurer le fichier .env avant de continuer"
    echo "   Variables importantes: SSH_HOST, SSH_USER, SSH_PASSWORD"
fi

# Démarrer l'application
echo "🌐 Démarrage de l'application..."
echo "   URL: http://localhost:5000"
echo "   Compte de test: admin / admin123"
echo ""
echo "Appuyez sur Ctrl+C pour arrêter l'application"
echo ""

python app.py