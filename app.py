#!/usr/bin/env python3
"""
DNS Zone Editor - Backend Flask Application
Interface web pour éditer des zones DNS avec validation et déploiement
"""

import os
import json
import subprocess
import tempfile
from datetime import datetime
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import paramiko
from dotenv import load_dotenv

# Configuration
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///dns_zones.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialisation des extensions
db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Configuration SSH pour le déploiement
SSH_CONFIG = {
    'hostname': os.getenv('SSH_HOST', 'localhost'),
    'username': os.getenv('SSH_USER', 'root'),
    'port': int(os.getenv('SSH_PORT', '22')),
    'key_filename': os.getenv('SSH_KEY_PATH', None),
    'password': os.getenv('SSH_PASSWORD', None)
}

# Modèles de base de données
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    twofa_secret = db.Column(db.String(32), nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    zones = db.relationship('Zone', backref='owner', lazy=True)

class Zone(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    content = db.Column(db.Text, nullable=False)
    last_modified = db.Column(db.DateTime, default=datetime.utcnow)
    last_deployed = db.Column(db.DateTime, nullable=True)
    deployment_status = db.Column(db.String(20), default='NOT_DEPLOYED')
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    records = db.relationship('DNSRecord', backref='zone', lazy=True, cascade='all, delete-orphan')

class DNSRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    record_type = db.Column(db.String(10), nullable=False)
    content = db.Column(db.Text, nullable=False)
    ttl = db.Column(db.Integer, default=300)
    priority = db.Column(db.Integer, nullable=True)  # Pour MX records
    zone_id = db.Column(db.Integer, db.ForeignKey('zone.id'), nullable=False)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Utilitaires DNS
def validate_zone_with_kzonecheck(zone_content):
    """Valide une zone DNS avec kzonecheck"""
    try:
        with tempfile.NamedTemporaryFile(mode='w', suffix='.zone', delete=False) as f:
            f.write(zone_content)
            temp_file = f.name
        
        result = subprocess.run(['kzonecheck', temp_file], 
                              capture_output=True, text=True, timeout=30)
        
        os.unlink(temp_file)
        
        if result.returncode == 0:
            return True, "Zone valide"
        else:
            return False, f"Erreur de validation: {result.stderr}"
    
    except subprocess.TimeoutExpired:
        return False, "Timeout lors de la validation"
    except FileNotFoundError:
        return False, "kzonecheck non trouvé sur le système"
    except Exception as e:
        return False, f"Erreur lors de la validation: {str(e)}"

def generate_zone_file(zone_name, records):
    """Génère un fichier zone au format Knot DNS"""
    zone_content = f"$TTL 300\n"
    zone_content += f"@ IN SOA {zone_name}. admin.{zone_name}. (\n"
    zone_content += f"    {int(datetime.now().timestamp())} ; serial\n"
    zone_content += f"    3600        ; refresh\n"
    zone_content += f"    1800        ; retry\n"
    zone_content += f"    1209600     ; expire\n"
    zone_content += f"    300         ; minimum\n"
    zone_content += f")\n\n"
    
    for record in records:
        if record.record_type == 'MX':
            zone_content += f"{record.name} IN {record.record_type} {record.priority} {record.content}\n"
        else:
            zone_content += f"{record.name} IN {record.record_type} {record.content}\n"
    
    return zone_content

def deploy_zone_via_ssh(zone_name, zone_content):
    """Déploie une zone via SSH"""
    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        
        # Connexion SSH
        if SSH_CONFIG['key_filename']:
            ssh.connect(
                hostname=SSH_CONFIG['hostname'],
                username=SSH_CONFIG['username'],
                port=SSH_CONFIG['port'],
                key_filename=SSH_CONFIG['key_filename']
            )
        else:
            ssh.connect(
                hostname=SSH_CONFIG['hostname'],
                username=SSH_CONFIG['username'],
                port=SSH_CONFIG['port'],
                password=SSH_CONFIG['password']
            )
        
        # Création du script de déploiement temporaire
        deploy_script = f"""#!/bin/bash
set -e
cd /etc/knot/zones
echo '{zone_content}' > {zone_name}.zone
knotc zone-reload {zone_name}
echo "Zone {zone_name} déployée avec succès"
"""
        
        # Exécution du script
        stdin, stdout, stderr = ssh.exec_command(f"bash -s", get_pty=True)
        stdin.write(deploy_script)
        stdin.channel.shutdown_write()
        
        exit_status = stdout.channel.recv_exit_status()
        output = stdout.read().decode()
        error = stderr.read().decode()
        
        ssh.close()
        
        if exit_status == 0:
            return True, f"Zone déployée avec succès: {output}"
        else:
            return False, f"Erreur de déploiement: {error}"
    
    except Exception as e:
        return False, f"Erreur SSH: {str(e)}"

# Routes de l'application
@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return jsonify({'success': True, 'redirect': url_for('dashboard')})
        
        return jsonify({'success': False, 'error': 'Identifiants invalides'})
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    zones = Zone.query.filter_by(user_id=current_user.id).all()
    return render_template('dashboard.html', zones=zones)

@app.route('/zone/new', methods=['GET', 'POST'])
@login_required
def new_zone():
    if request.method == 'POST':
        data = request.get_json()
        zone_name = data.get('name')
        
        # Vérifier si la zone existe déjà
        existing_zone = Zone.query.filter_by(name=zone_name, user_id=current_user.id).first()
        if existing_zone:
            return jsonify({'success': False, 'error': 'Une zone avec ce nom existe déjà'})
        
        # Créer la nouvelle zone
        zone = Zone(name=zone_name, content='', user_id=current_user.id)
        db.session.add(zone)
        db.session.commit()
        
        return jsonify({'success': True, 'zone_id': zone.id, 'redirect': url_for('edit_zone', zone_id=zone.id)})
    
    return render_template('new_zone.html')

@app.route('/zone/<int:zone_id>/edit')
@login_required
def edit_zone(zone_id):
    zone = Zone.query.get_or_404(zone_id)
    if zone.user_id != current_user.id:
        return redirect(url_for('dashboard'))
    
    return render_template('edit_zone.html', zone=zone)

@app.route('/api/zone/<int:zone_id>/records', methods=['GET', 'POST', 'PUT', 'DELETE'])
@login_required
def zone_records(zone_id):
    zone = Zone.query.get_or_404(zone_id)
    if zone.user_id != current_user.id:
        return jsonify({'error': 'Accès non autorisé'}), 403
    
    if request.method == 'GET':
        records = [{
            'id': r.id,
            'name': r.name,
            'type': r.record_type,
            'content': r.content,
            'ttl': r.ttl,
            'priority': r.priority
        } for r in zone.records]
        return jsonify(records)
    
    elif request.method == 'POST':
        data = request.get_json()
        record = DNSRecord(
            name=data['name'],
            record_type=data['type'],
            content=data['content'],
            ttl=data.get('ttl', 300),
            priority=data.get('priority'),
            zone_id=zone_id
        )
        db.session.add(record)
        db.session.commit()
        
        return jsonify({'success': True, 'record_id': record.id})
    
    elif request.method == 'PUT':
        data = request.get_json()
        record_id = data.get('id')
        record = DNSRecord.query.get_or_404(record_id)
        
        if record.zone_id != zone_id:
            return jsonify({'error': 'Enregistrement invalide'}), 400
        
        record.name = data['name']
        record.record_type = data['type']
        record.content = data['content']
        record.ttl = data.get('ttl', 300)
        record.priority = data.get('priority')
        
        db.session.commit()
        return jsonify({'success': True})
    
    elif request.method == 'DELETE':
        record_id = request.args.get('id')
        record = DNSRecord.query.get_or_404(record_id)
        
        if record.zone_id != zone_id:
            return jsonify({'error': 'Enregistrement invalide'}), 400
        
        db.session.delete(record)
        db.session.commit()
        return jsonify({'success': True})

@app.route('/api/zone/<int:zone_id>/validate', methods=['POST'])
@login_required
def validate_zone(zone_id):
    zone = Zone.query.get_or_404(zone_id)
    if zone.user_id != current_user.id:
        return jsonify({'error': 'Accès non autorisé'}), 403
    
    # Générer le contenu de la zone
    zone_content = generate_zone_file(zone.name, zone.records)
    
    # Valider avec kzonecheck
    is_valid, message = validate_zone_with_kzonecheck(zone_content)
    
    return jsonify({
        'valid': is_valid,
        'message': message,
        'zone_content': zone_content
    })

@app.route('/api/zone/<int:zone_id>/deploy', methods=['POST'])
@login_required
def deploy_zone(zone_id):
    zone = Zone.query.get_or_404(zone_id)
    if zone.user_id != current_user.id:
        return jsonify({'error': 'Accès non autorisé'}), 403
    
    # Générer le contenu de la zone
    zone_content = generate_zone_file(zone.name, zone.records)
    
    # Valider d'abord
    is_valid, message = validate_zone_with_kzonecheck(zone_content)
    if not is_valid:
        return jsonify({'success': False, 'error': f'Zone invalide: {message}'})
    
    # Déployer via SSH
    success, deploy_message = deploy_zone_via_ssh(zone.name, zone_content)
    
    if success:
        zone.last_deployed = datetime.utcnow()
        zone.deployment_status = 'DEPLOYED'
        db.session.commit()
    
    return jsonify({
        'success': success,
        'message': deploy_message
    })

# Création des tables
with app.app_context():
    db.create_all()
    
    # Créer un utilisateur de test si la base est vide
    if not User.query.first():
        test_user = User(
            username='admin',
            password_hash=generate_password_hash('admin123'),
            email='admin@example.com'
        )
        db.session.add(test_user)
        db.session.commit()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)