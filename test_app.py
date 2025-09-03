#!/usr/bin/env python3
"""
Script de test simple pour DNS Zone Editor
Vérifie le fonctionnement de base de l'application
"""

import os
import sys
import subprocess
import tempfile
import json
from pathlib import Path

def test_imports():
    """Test des imports Python"""
    print("🔍 Test des imports...")
    
    try:
        import flask
        print("  ✓ Flask importé")
    except ImportError:
        print("  ✗ Flask non installé")
        return False
    
    try:
        import flask_sqlalchemy
        print("  ✓ Flask-SQLAlchemy importé")
    except ImportError:
        print("  ✗ Flask-SQLAlchemy non installé")
        return False
    
    try:
        import paramiko
        print("  ✓ Paramiko importé")
    except ImportError:
        print("  ✗ Paramiko non installé")
        return False
    
    return True

def test_kzonecheck():
    """Test de la présence de kzonecheck"""
    print("🔍 Test de kzonecheck...")
    
    try:
        result = subprocess.run(['kzonecheck', '--version'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print("  ✓ kzonecheck disponible")
            return True
        else:
            print("  ✗ kzonecheck retourne une erreur")
            return False
    except FileNotFoundError:
        print("  ✗ kzonecheck non trouvé")
        print("    Installez-le avec: sudo apt-get install knot-dnsutils")
        return False
    except subprocess.TimeoutExpired:
        print("  ✗ Timeout lors de l'exécution de kzonecheck")
        return False

def test_database_creation():
    """Test de la création de la base de données"""
    print("🔍 Test de la base de données...")
    
    try:
        # Importer l'application Flask
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from app import app, db
        
        with app.app_context():
            # Créer les tables
            db.create_all()
            print("  ✓ Base de données créée avec succès")
            
            # Vérifier que les tables existent
            from app import User, Zone, DNSRecord
            # Utiliser inspect pour obtenir les noms des tables
            from sqlalchemy import inspect
            inspector = inspect(db.engine)
            tables = inspector.get_table_names()
            expected_tables = ['user', 'zone', 'dns_record']
            
            for table in expected_tables:
                if table in tables:
                    print(f"    ✓ Table {table} créée")
                else:
                    print(f"    ✗ Table {table} manquante")
                    return False
            
            return True
            
    except Exception as e:
        print(f"  ✗ Erreur lors de la création de la base: {e}")
        return False

def test_zone_validation():
    """Test de la validation d'une zone DNS"""
    print("🔍 Test de validation de zone...")
    
    try:
        # Zone DNS de test valide
        test_zone = """$TTL 300
@ IN SOA example.com. admin.example.com. (
    1234567890 ; serial
    3600        ; refresh
    1800        ; retry
    1209600     ; expire
    300         ; minimum
)

@ IN NS ns1.example.com.
@ IN A 192.168.1.1
www IN CNAME @
mail IN MX 10 mail.example.com.
"""
        
        # Créer un fichier temporaire
        with tempfile.NamedTemporaryFile(mode='w', suffix='.zone', delete=False) as f:
            f.write(test_zone)
            temp_file = f.name
        
        try:
            # Tester avec kzonecheck
            result = subprocess.run(['kzonecheck', temp_file], 
                                  capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                print("  ✓ Zone de test validée avec succès")
                return True
            else:
                print(f"  ✗ Erreur de validation: {result.stderr}")
                return False
                
        finally:
            # Nettoyer le fichier temporaire
            os.unlink(temp_file)
            
    except Exception as e:
        print(f"  ✗ Erreur lors du test de validation: {e}")
        return False

def test_ssh_connection():
    """Test de la configuration SSH"""
    print("🔍 Test de la configuration SSH...")
    
    # Vérifier les variables d'environnement
    ssh_host = os.getenv('SSH_HOST')
    ssh_user = os.getenv('SSH_USER')
    ssh_port = os.getenv('SSH_PORT', '22')
    
    if not ssh_host or ssh_host == 'localhost':
        print("  ⚠ Configuration SSH non définie ou locale")
        print("    Définissez SSH_HOST, SSH_USER dans .env pour tester")
        return True  # Pas d'erreur critique
    
    print(f"  ℹ Configuration SSH: {ssh_user}@{ssh_host}:{ssh_port}")
    
    # Test de connectivité basique
    try:
        result = subprocess.run(['ssh', '-o', 'ConnectTimeout=5', 
                               '-o', 'BatchMode=yes',
                               f'{ssh_user}@{ssh_host}',
                               'echo "SSH connection successful"'],
                              capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            print("  ✓ Connexion SSH réussie")
            return True
        else:
            print("  ✗ Échec de la connexion SSH")
            print("    Vérifiez votre configuration SSH et vos clés")
            return False
            
    except Exception as e:
        print(f"  ⚠ Impossible de tester SSH: {e}")
        return True  # Pas d'erreur critique

def test_web_server():
    """Test du serveur web"""
    print("🔍 Test du serveur web...")
    
    try:
        # Importer l'application
        from app import app
        
        # Vérifier que l'application peut être créée
        with app.test_client() as client:
            # Test de la route d'accueil
            response = client.get('/')
            if response.status_code == 200:
                print("  ✓ Route d'accueil accessible")
            else:
                print(f"  ✗ Route d'accueil retourne {response.status_code}")
                return False
            
            # Test de la route de connexion
            response = client.get('/login')
            if response.status_code == 200:
                print("  ✓ Route de connexion accessible")
            else:
                print(f"  ✗ Route de connexion retourne {response.status_code}")
                return False
        
        print("  ✓ Serveur web fonctionnel")
        return True
        
    except Exception as e:
        print(f"  ✗ Erreur lors du test du serveur web: {e}")
        return False

def main():
    """Fonction principale de test"""
    print("🚀 Démarrage des tests DNS Zone Editor")
    print("=" * 50)
    
    tests = [
        ("Imports Python", test_imports),
        ("kzonecheck", test_kzonecheck),
        ("Base de données", test_database_creation),
        ("Validation de zone", test_zone_validation),
        ("Configuration SSH", test_ssh_connection),
        ("Serveur web", test_web_server)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n📋 {test_name}")
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"  ✗ Erreur lors du test: {e}")
            results.append((test_name, False))
    
    # Résumé des tests
    print("\n" + "=" * 50)
    print("📊 Résumé des tests")
    print("=" * 50)
    
    passed = 0
    total = len(results)
    
    for test_name, success in results:
        status = "✓ PASS" if success else "✗ FAIL"
        print(f"{status} {test_name}")
        if success:
            passed += 1
    
    print(f"\n🎯 Résultat: {passed}/{total} tests réussis")
    
    if passed == total:
        print("🎉 Tous les tests sont passés! L'application est prête.")
        return 0
    else:
        print("⚠️ Certains tests ont échoué. Vérifiez la configuration.")
        return 1

if __name__ == '__main__':
    exit_code = main()
    sys.exit(exit_code)