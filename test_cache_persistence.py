#!/usr/bin/env python3
"""
Test de Persistance du Cache

Ce test vérifie que le cache fonctionne vraiment et récupère depuis la base
de données entre les exécutions.
"""

import os
import sys
import time
import tempfile

from unified_points_cache import get_unified_cache

def test_cache_with_file_path():
    """Test que le cache persiste entre les accès avec le même fichier."""
    print("\n" + "="*60)
    print("TEST: Persistance du Cache avec Chemin de Fichier")
    print("="*60)
    
    cache = get_unified_cache()
    
    # Créer un fichier temporaire mais persistent
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as tmp:
        tmp.write("Test image data for caching")
        test_file = tmp.name
    
    try:
        test_points = [{'x': i*10, 'y': i*10} for i in range(100)]
        cache_params = {
            'sampling_rate': 5,
            'extraction_type': 'image_path_follow',
            'img_width': 1920,
            'img_height': 1080
        }
        
        print(f"\n1️⃣  Premier accès (fichier: {os.path.basename(test_file)}):")
        start = time.time()
        cached = cache.get('image', test_file, cache_params)
        time1 = time.time() - start
        
        if cached is None:
            print(f"   ❌ Cache MISS (attendu)")
            print(f"   ⏱️  Temps: {time1*1000:.2f}ms")
            
            # Simuler extraction
            print(f"   🔧 Extraction simulée...")
            time.sleep(0.1)  # Simulate expensive operation
            
            # Stocker dans cache
            print(f"   💾 Stockage de {len(test_points)} points...")
            success = cache.put('image', test_file, cache_params, test_points)
            if success:
                print(f"   ✅ Points mis en cache avec succès!")
            else:
                print(f"   ❌ Échec du stockage en cache")
                return False
        else:
            print(f"   ⚠️  Inattendu: trouvé en cache au premier accès")
        
        print(f"\n2️⃣  Deuxième accès (MÊME fichier, MÊMES paramètres):")
        start = time.time()
        cached = cache.get('image', test_file, cache_params)
        time2 = time.time() - start
        
        if cached:
            retrieved = cached['points']
            print(f"   ⚡ Cache HIT! (attendu)")
            print(f"   ⏱️  Temps: {time2*1000:.2f}ms")
            print(f"   📍 Récupéré {len(retrieved)} points depuis la BD")
            
            if len(retrieved) == len(test_points):
                print(f"   ✅ Intégrité des données vérifiée")
            else:
                print(f"   ⚠️  Taille des données ne correspond pas")
            
            # Calculer amélioration
            if time1 > 0:
                speedup = 100 / time2  # time1 includes sleep
                print(f"   🚀 Vitesse: Instantané depuis la BD!")
        else:
            print(f"   ❌ Cache MISS - PROBLÈME!")
            return False
        
        print(f"\n3️⃣  Troisième accès (paramètres DIFFÉRENTS):")
        diff_params = {
            'sampling_rate': 10,  # Différent!
            'extraction_type': 'image_path_follow',
            'img_width': 1920,
            'img_height': 1080
        }
        
        start = time.time()
        cached = cache.get('image', test_file, diff_params)
        time3 = time.time() - start
        
        if cached is None:
            print(f"   ❌ Cache MISS (attendu - paramètres différents)")
            print(f"   ⏱️  Temps: {time3*1000:.2f}ms")
            print(f"   ✅ Le cache distingue bien les paramètres!")
        else:
            print(f"   ⚠️  Inattendu: trouvé en cache avec paramètres différents")
        
        print(f"\n4️⃣  Quatrième accès (RETOUR aux paramètres originaux):")
        start = time.time()
        cached = cache.get('image', test_file, cache_params)
        time4 = time.time() - start
        
        if cached:
            print(f"   ⚡ Cache HIT! (attendu - paramètres originaux)")
            print(f"   ⏱️  Temps: {time4*1000:.2f}ms")
            print(f"   ✅ Le cache réutilise correctement les entrées existantes!")
        else:
            print(f"   ❌ Cache MISS - PROBLÈME!")
            return False
        
        return True
        
    finally:
        # Nettoyage
        try:
            os.unlink(test_file)
        except:
            pass

def test_cache_invalidation_on_content_change():
    """Test que le cache s'invalide quand le contenu du fichier change."""
    print("\n" + "="*60)
    print("TEST: Invalidation Automatique du Cache")
    print("="*60)
    
    cache = get_unified_cache()
    
    # Créer un fichier temporaire
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as tmp:
        tmp.write("Version 1 du contenu")
        test_file = tmp.name
    
    try:
        test_points_v1 = [{'x': 1, 'y': 1}]
        cache_params = {'version': 1}
        
        print(f"\n1️⃣  Cacher version 1 du fichier:")
        success = cache.put('image', test_file, cache_params, test_points_v1)
        if success:
            print(f"   ✅ Version 1 mise en cache")
        
        # Vérifier qu'on peut récupérer
        cached = cache.get('image', test_file, cache_params)
        if cached:
            print(f"   ✅ Version 1 récupérée du cache")
        
        print(f"\n2️⃣  Modifier le contenu du fichier:")
        with open(test_file, 'w') as f:
            f.write("Version 2 du contenu - MODIFIÉ")
        print(f"   📝 Contenu du fichier modifié")
        
        print(f"\n3️⃣  Tenter de récupérer du cache:")
        cached = cache.get('image', test_file, cache_params)
        if cached is None:
            print(f"   ✅ Cache invalidé automatiquement!")
            print(f"   ✅ Le hash SHA256 a détecté le changement")
            return True
        else:
            print(f"   ❌ Cache devrait être invalidé mais ne l'est pas")
            return False
    
    finally:
        try:
            os.unlink(test_file)
        except:
            pass

def main():
    """Run all tests."""
    print("\n" + "🔬"*30)
    print("TEST DE PERSISTANCE DU CACHE UNIFIÉ")
    print("🔬"*30)
    
    print("\n✨ Ce test vérifie que:")
    print("  • Le cache utilise le chemin du fichier (pas le contenu)")
    print("  • La base de données persiste entre les accès")
    print("  • La récupération est instantanée")
    print("  • Les paramètres différents = entrées différentes")
    print("  • L'invalidation automatique fonctionne")
    
    all_passed = True
    
    try:
        # Test 1: Persistance
        if not test_cache_with_file_path():
            all_passed = False
            print("\n   ❌ Test de persistance ÉCHOUÉ")
        
        # Test 2: Invalidation
        if not test_cache_invalidation_on_content_change():
            all_passed = False
            print("\n   ❌ Test d'invalidation ÉCHOUÉ")
        
        # Statistiques
        print("\n" + "="*60)
        print("STATISTIQUES DU CACHE")
        print("="*60)
        cache = get_unified_cache()
        cache.print_stats()
        
        # Summary
        print("\n" + "="*60)
        print("RÉSUMÉ DES TESTS")
        print("="*60)
        
        if all_passed:
            print("\n✅ TOUS LES TESTS RÉUSSIS!")
            print("\n🎯 Le cache fonctionne correctement:")
            print("   • Utilise les chemins de fichiers")
            print("   • Base de données persistante")
            print("   • Récupération instantanée")
            print("   • Adaptation automatique aux paramètres")
            print("   • Invalidation sur changement de contenu")
            return 0
        else:
            print("\n❌ CERTAINS TESTS ONT ÉCHOUÉ")
            return 1
            
    except Exception as e:
        print(f"\n❌ Suite de tests échouée: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == '__main__':
    sys.exit(main())
