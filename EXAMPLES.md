# Exemples d'utilisation - DNS Zone Editor

Ce document contient des exemples pratiques d'utilisation de l'interface DNS Zone Editor.

## 🚀 Démarrage rapide

### 1. Installation et configuration

```bash
# Cloner le projet
git clone <repository-url>
cd dns-zone-editor

# Démarrer avec le script automatique
./start.sh

# Ou manuellement
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

### 2. Première connexion

- Ouvrez votre navigateur sur `http://localhost:5000`
- Utilisez le compte de test : `admin` / `admin123`
- Vous arrivez sur le tableau de bord

## 📝 Exemples de zones DNS

### Zone simple (exemple.com)

```
# Créer la zone
Nom: exemple.com

# Ajouter les enregistrements
@ IN A 192.168.1.100
@ IN AAAA 2001:db8::100
www IN CNAME @
mail IN A 192.168.1.101
mail IN MX 10 mail.exemple.com
```

### Zone avec sous-domaines multiples

```
# Zone: entreprise.com
@ IN A 203.0.113.10
@ IN AAAA 2001:db8::10

# Services web
www IN CNAME @
app IN A 203.0.113.20
api IN A 203.0.113.30

# Services de mail
mail IN A 203.0.113.40
mail IN MX 10 mail.entreprise.com
smtp IN CNAME mail.entreprise.com

# Services internes
intranet IN A 10.0.0.100
vpn IN A 10.0.0.200
```

### Zone avec DNSSEC (validation uniquement)

```
# Zone: secure-domain.org
@ IN A 198.51.100.50
@ IN AAAA 2001:db8::50

# Services critiques
www IN CNAME @
api IN A 198.51.100.51
db IN A 198.51.100.52

# Configuration mail
@ IN MX 10 mail.secure-domain.org
mail IN A 198.51.100.60
```

## 🔧 Cas d'usage courants

### 1. Migration d'un serveur DNS

```bash
# 1. Créer la nouvelle zone dans l'éditeur
# 2. Copier les enregistrements existants
# 3. Valider la zone
# 4. Déployer sur le nouveau serveur
# 5. Tester la résolution
# 6. Basculer le trafic
```

### 2. Ajout d'un nouveau service

```bash
# 1. Éditer la zone existante
# 2. Ajouter l'enregistrement A/AAAA
# 3. Ajouter l'alias CNAME si nécessaire
# 4. Valider la zone
# 5. Déployer
# 6. Tester la résolution
```

### 3. Gestion des serveurs de mail

```bash
# 1. Ajouter l'enregistrement A pour le serveur mail
# 2. Configurer l'enregistrement MX avec priorité
# 3. Ajouter l'enregistrement SPF (TXT)
# 4. Valider et déployer
```

## 🧪 Tests et validation

### Test de validation locale

```bash
# Dans l'interface web
1. Cliquer sur "Valider"
2. Vérifier les messages d'erreur
3. Corriger les problèmes
4. Revalider jusqu'à succès
```

### Test de résolution DNS

```bash
# Après déploiement
dig @your-dns-server example.com
nslookup example.com your-dns-server
```

### Test de connectivité

```bash
# Test SSH vers le serveur DNS
ssh user@your-dns-server.com

# Test de la commande knotc
knotc zone-status example.com
```

## 🔒 Sécurité et bonnes pratiques

### 1. Gestion des utilisateurs

```bash
# Créer des comptes avec permissions limitées
# Utiliser des mots de passe forts
# Implémenter la rotation des clés SSH
```

### 2. Validation des zones

```bash
# Toujours valider avant déploiement
# Vérifier la syntaxe des enregistrements
# Tester avec différents outils DNS
```

### 3. Sauvegarde et récupération

```bash
# Sauvegarder régulièrement la base de données
# Documenter les changements
# Avoir un plan de rollback
```

## 🐛 Dépannage

### Problèmes courants

#### 1. Erreur de validation

```bash
# Vérifier la syntaxe des enregistrements
# S'assurer que les noms de domaine sont valides
# Vérifier les TTL et priorités
```

#### 2. Échec de déploiement SSH

```bash
# Tester la connexion SSH manuellement
# Vérifier les permissions des clés
# Contrôler la configuration du serveur
```

#### 3. Zone non accessible

```bash
# Vérifier la configuration du serveur DNS
# Contrôler les logs du serveur
# Tester la résolution depuis différents endroits
```

## 📊 Monitoring et maintenance

### Logs à surveiller

```bash
# Logs de l'application
tail -f logs/app.log

# Logs du serveur DNS
tail -f /var/log/knot/knot.log

# Logs SSH
tail -f /var/log/auth.log
```

### Métriques importantes

- Nombre de zones gérées
- Fréquence des déploiements
- Taux de succès des validations
- Temps de réponse des opérations

## 🚀 Déploiement en production

### Configuration recommandée

```bash
# Variables d'environnement critiques
SECRET_KEY=your-super-secret-key-here
SSH_HOST=your-dns-server.com
SSH_USER=dns-admin
SSH_KEY_PATH=/path/to/private/key

# Sécurité
FLASK_ENV=production
FLASK_DEBUG=0
```

### Reverse proxy avec Nginx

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

### Service systemd

```ini
[Unit]
Description=DNS Zone Editor
After=network.target

[Service]
Type=simple
User=dns-editor
WorkingDirectory=/opt/dns-zone-editor
Environment=PATH=/opt/dns-zone-editor/venv/bin
ExecStart=/opt/dns-zone-editor/venv/bin/gunicorn --bind 0.0.0.0:5000 --workers 4 app:app
Restart=always

[Install]
WantedBy=multi-user.target
```

## 📚 Ressources supplémentaires

- [Documentation Knot DNS](https://www.knot-dns.cz/docs/)
- [RFC 1035 - Domain Names](https://tools.ietf.org/html/rfc1035)
- [Guide DNS BIND](https://bind9.readthedocs.io/)
- [Best Practices DNS](https://www.ietf.org/rfc/rfc2181.txt)

---

**Note** : Ces exemples sont fournis à titre indicatif. Adaptez-les à votre environnement et vos besoins spécifiques.