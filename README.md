# DNS Zone Editor

Interface web moderne pour éditer, valider et déployer des zones DNS avec validation locale et déploiement SSH automatique.

## 🚀 Fonctionnalités

- **Interface graphique intuitive** pour la gestion des zones DNS
- **Validation locale** avec `kzonecheck` (Knot DNS)
- **Déploiement automatique** via SSH vers vos serveurs DNS
- **Support complet** des types d'enregistrements DNS (A, AAAA, CNAME, MX, TXT, etc.)
- **Authentification utilisateur** avec système de comptes
- **Aperçu en temps réel** des zones DNS
- **Interface responsive** et moderne avec Tailwind CSS
- **Stockage SQLite** pour la persistance des données

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend       │    │   Serveur DNS   │
│   (React/Vue)   │◄──►│   Flask         │◄──►│   (Knot/BIND)   │
│   + Tailwind    │    │   + SQLAlchemy  │    │   via SSH       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 📋 Prérequis

- Python 3.8+
- `kzonecheck` (inclus dans knot-dnsutils)
- Accès SSH à votre serveur DNS
- Docker (optionnel, pour le déploiement)

## 🛠️ Installation

### Installation locale

1. **Cloner le repository**
```bash
git clone <repository-url>
cd dns-zone-editor
```

2. **Créer un environnement virtuel**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate     # Windows
```

3. **Installer les dépendances**
```bash
pip install -r requirements.txt
```

4. **Configurer l'environnement**
```bash
cp .env.example .env
# Éditer .env avec vos paramètres SSH et autres configurations
```

5. **Installer knot-dnsutils**
```bash
# Ubuntu/Debian
sudo apt-get install knot-dnsutils

# CentOS/RHEL
sudo yum install knot-dnsutils

# macOS
brew install knot
```

6. **Lancer l'application**
```bash
python app.py
```

L'application sera accessible sur `http://localhost:5000`

### Installation avec Docker

1. **Cloner et configurer**
```bash
git clone <repository-url>
cd dns-zone-editor
cp .env.example .env
# Configurer .env
```

2. **Lancer avec Docker Compose**
```bash
docker-compose up -d
```

3. **Ou utiliser le script de déploiement**
```bash
./scripts/deploy.sh
```

## ⚙️ Configuration

### Variables d'environnement (.env)

```bash
# Sécurité
SECRET_KEY=your-super-secret-key-here

# Configuration SSH pour le déploiement
SSH_HOST=your-dns-server.com
SSH_USER=root
SSH_PORT=22
SSH_KEY_PATH=/path/to/private/key
SSH_PASSWORD=your-ssh-password

# Configuration du serveur
HOST=0.0.0.0
PORT=5000
```

### Configuration SSH

1. **Générer une clé SSH** (si vous n'en avez pas)
```bash
ssh-keygen -t rsa -b 4096 -C "dns-editor@your-domain.com"
```

2. **Ajouter la clé publique au serveur DNS**
```bash
ssh-copy-id -i ~/.ssh/id_rsa.pub user@your-dns-server.com
```

3. **Tester la connexion**
```bash
ssh user@your-dns-server.com
```

## 🎯 Utilisation

### 1. Connexion

- Utilisez le compte par défaut : `admin` / `admin123`
- Ou créez un nouveau compte via l'API

### 2. Création d'une zone

1. Cliquez sur "Nouvelle Zone"
2. Entrez le nom de domaine (ex: `example.com`)
3. Cliquez sur "Créer la zone"

### 3. Ajout d'enregistrements

1. Dans l'éditeur de zone, cliquez sur "Ajouter un enregistrement"
2. Remplissez les champs :
   - **Nom** : `@` (racine) ou `www` (sous-domaine)
   - **Type** : A, AAAA, CNAME, MX, TXT, etc.
   - **Contenu** : IP, nom de domaine, texte, etc.
   - **TTL** : Durée de vie en secondes
   - **Priorité** : Pour les enregistrements MX

### 4. Validation et déploiement

1. **Valider** : Cliquez sur "Valider" pour vérifier la syntaxe
2. **Déployer** : Cliquez sur "Déployer" pour envoyer sur le serveur DNS

## 🔧 Types d'enregistrements supportés

| Type | Description | Exemple |
|------|-------------|---------|
| A | Adresse IPv4 | `192.168.1.1` |
| AAAA | Adresse IPv6 | `2001:db8::1` |
| CNAME | Alias | `www.example.com` |
| MX | Serveur de mail | `mail.example.com` (priorité: 10) |
| TXT | Texte libre | `v=spf1 include:_spf.example.com ~all` |
| NS | Serveur de noms | `ns1.example.com` |
| PTR | Pointeur inverse | `1.1.168.192.in-addr.arpa` |
| SRV | Service | `_sip._tcp.example.com` |

## 🚀 Déploiement en production

### Avec Docker

```bash
# Production
docker-compose -f docker-compose.yml up -d

# Avec le script automatisé
./scripts/deploy.sh production
```

### Avec Gunicorn

```bash
gunicorn --bind 0.0.0.0:5000 --workers 4 --timeout 120 app:app
```

### Avec Nginx (reverse proxy)

```nginx
server {
    listen 80;
    server_name dns-editor.yourdomain.com;
    
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## 🧪 Tests

### Tests manuels

1. **Créer une zone de test**
2. **Ajouter quelques enregistrements**
3. **Valider la zone**
4. **Tester le déploiement**

### Tests automatisés

```bash
# Lancer les tests (à implémenter)
python -m pytest tests/

# Tests de linting
flake8 app.py
black app.py
```

## 🔒 Sécurité

- **Authentification** : Système de connexion avec sessions
- **Validation** : Vérification locale avant déploiement
- **SSH** : Connexions sécurisées pour le déploiement
- **HTTPS** : Recommandé en production avec certificats SSL

## 📊 Monitoring

### Logs

```bash
# Logs de l'application
tail -f logs/app.log

# Logs Docker
docker-compose logs -f dns-editor

# Logs système
journalctl -u dns-zone-editor -f
```

### Métriques

- Nombre de zones gérées
- Fréquence des déploiements
- Taux de succès des validations
- Temps de réponse des opérations

## 🐛 Dépannage

### Problèmes courants

1. **kzonecheck non trouvé**
   ```bash
   sudo apt-get install knot-dnsutils
   ```

2. **Erreur SSH**
   - Vérifiez les permissions de la clé privée
   - Testez la connexion manuellement
   - Vérifiez la configuration SSH

3. **Base de données corrompue**
   ```bash
   # Restaurer depuis une sauvegarde
   cp backups/YYYYMMDD_HHMMSS/dns_zones.db data/
   ```

4. **Port déjà utilisé**
   ```bash
   # Changer le port dans .env
   PORT=5001
   ```

## 🤝 Contribution

1. Fork le projet
2. Créer une branche feature (`git checkout -b feature/AmazingFeature`)
3. Commit les changements (`git commit -m 'Add AmazingFeature'`)
4. Push vers la branche (`git push origin feature/AmazingFeature`)
5. Ouvrir une Pull Request

## 📝 Licence

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.

## 🙏 Remerciements

- [Knot DNS](https://www.knot-dns.cz/) pour l'outil de validation
- [Flask](https://flask.palletsprojects.com/) pour le framework web
- [Tailwind CSS](https://tailwindcss.com/) pour le design
- [Font Awesome](https://fontawesome.com/) pour les icônes

## 📞 Support

- **Issues** : [GitHub Issues](https://github.com/your-repo/issues)
- **Documentation** : [Wiki](https://github.com/your-repo/wiki)
- **Email** : support@yourdomain.com

---

**Note** : Ce projet est un MVP fonctionnel. Pour la production, considérez l'ajout de fonctionnalités comme l'audit, la journalisation avancée, et la haute disponibilité.
