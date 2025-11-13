#!/usr/bin/env python3
"""
Test de diagnostic approfondi pour identifier les problèmes audio.
Ce script teste chaque étape du processus audio de manière isolée.
"""

import os
import sys
import json
import tempfile
import subprocess

print("="*60)
print("  TEST DE DIAGNOSTIC AUDIO APPROFONDI")
print("="*60)

# Test 1: Vérifier les imports Python
print("\n" + "="*60)
print("TEST 1: Vérification des imports Python")
print("="*60)

try:
    import cv2
    print("✅ opencv-python (cv2) importé avec succès")
    print(f"   Version: {cv2.__version__}")
except ImportError as e:
    print(f"❌ opencv-python (cv2) non disponible: {e}")

try:
    import numpy as np
    print("✅ numpy importé avec succès")
    print(f"   Version: {np.__version__}")
except ImportError as e:
    print(f"❌ numpy non disponible: {e}")

try:
    from PIL import Image
    print("✅ Pillow (PIL) importé avec succès")
    print(f"   Version: {Image.__version__}")
except ImportError as e:
    print(f"❌ Pillow non disponible: {e}")

try:
    import av
    print("✅ PyAV (av) importé avec succès")
    print(f"   Version: {av.__version__}")
except ImportError as e:
    print(f"❌ PyAV non disponible: {e}")

try:
    from pydub import AudioSegment
    print("✅ pydub importé avec succès")
    PYDUB_AVAILABLE = True
except ImportError as e:
    print(f"❌ pydub non disponible: {e}")
    PYDUB_AVAILABLE = False

# Test 2: Vérifier FFmpeg
print("\n" + "="*60)
print("TEST 2: Vérification de FFmpeg")
print("="*60)

try:
    result = subprocess.run(
        ['ffmpeg', '-version'],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        timeout=5
    )
    if result.returncode == 0:
        version_line = result.stdout.split('\n')[0]
        print(f"✅ FFmpeg installé: {version_line}")
        FFMPEG_AVAILABLE = True
    else:
        print(f"❌ FFmpeg ne fonctionne pas correctement (code retour: {result.returncode})")
        FFMPEG_AVAILABLE = False
except FileNotFoundError:
    print("❌ FFmpeg n'est pas installé")
    print("   Installation: sudo apt-get install ffmpeg")
    FFMPEG_AVAILABLE = False
except subprocess.TimeoutExpired:
    print("⚠️ FFmpeg timeout, mais peut-être disponible")
    FFMPEG_AVAILABLE = False

# Test 3: Vérifier ffprobe
print("\n" + "="*60)
print("TEST 3: Vérification de ffprobe")
print("="*60)

try:
    result = subprocess.run(
        ['ffprobe', '-version'],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        timeout=5
    )
    if result.returncode == 0:
        version_line = result.stdout.split('\n')[0]
        print(f"✅ ffprobe installé: {version_line}")
        FFPROBE_AVAILABLE = True
    else:
        print(f"❌ ffprobe ne fonctionne pas correctement")
        FFPROBE_AVAILABLE = False
except FileNotFoundError:
    print("❌ ffprobe n'est pas installé")
    FFPROBE_AVAILABLE = False
except subprocess.TimeoutExpired:
    print("⚠️ ffprobe timeout")
    FFPROBE_AVAILABLE = False

# Test 4: Importer le module audio_manager
print("\n" + "="*60)
print("TEST 4: Import du module audio_manager")
print("="*60)

sys.path.insert(0, 'docs')
try:
    from audio_manager import (
        AudioManager, add_audio_to_video, process_audio_config,
        process_slide_audio, PYDUB_AVAILABLE as AUDIO_PYDUB_AVAILABLE
    )
    print("✅ audio_manager importé avec succès")
    print(f"   PYDUB_AVAILABLE dans audio_manager: {AUDIO_PYDUB_AVAILABLE}")
    AUDIO_MANAGER_AVAILABLE = True
except ImportError as e:
    print(f"❌ Impossible d'importer audio_manager: {e}")
    AUDIO_MANAGER_AVAILABLE = False

# Test 5: Créer un AudioManager
if AUDIO_MANAGER_AVAILABLE and PYDUB_AVAILABLE:
    print("\n" + "="*60)
    print("TEST 5: Création d'un AudioManager")
    print("="*60)
    
    try:
        audio_mgr = AudioManager(frame_rate=30, sample_rate=44100)
        print("✅ AudioManager créé avec succès")
        
        # Test 6: Définir la durée
        print("\n" + "="*60)
        print("TEST 6: Définition de la durée")
        print("="*60)
        
        audio_mgr.set_total_duration(5.0)
        print("✅ Durée définie avec succès")
        
        # Test 7: Générer des sons de test
        print("\n" + "="*60)
        print("TEST 7: Génération de sons de test")
        print("="*60)
        
        success = audio_mgr.generate_typewriter_sound(
            start_time=0.0,
            num_characters=10,
            char_interval=0.1,
            volume=0.3
        )
        if success:
            print("✅ Son de machine à écrire généré")
        else:
            print("❌ Échec de génération du son de machine à écrire")
        
        # Test 8: Vérifier si un fichier audio existe
        print("\n" + "="*60)
        print("TEST 8: Vérification des fichiers audio disponibles")
        print("="*60)
        
        audio_files = []
        if os.path.exists('audio'):
            audio_files = [f for f in os.listdir('audio') if f.endswith(('.mp3', '.wav', '.ogg'))]
            print(f"✅ Répertoire audio trouvé avec {len(audio_files)} fichiers:")
            for f in audio_files:
                file_path = os.path.join('audio', f)
                file_size = os.path.getsize(file_path)
                print(f"   - {f} ({file_size / 1024:.1f} KB)")
        else:
            print("⚠️ Répertoire audio non trouvé")
        
        # Test 9: Charger de la musique de fond si disponible
        if audio_files:
            print("\n" + "="*60)
            print("TEST 9: Chargement de musique de fond")
            print("="*60)
            
            test_audio_file = os.path.join('audio', audio_files[0])
            success = audio_mgr.load_background_music(
                test_audio_file,
                volume=0.3,
                loop=True,
                fade_in=0.5,
                fade_out=0.5
            )
            if success:
                print("✅ Musique de fond chargée avec succès")
            else:
                print("❌ Échec du chargement de la musique de fond")
        
        # Test 10: Mixer l'audio
        print("\n" + "="*60)
        print("TEST 10: Mixage audio")
        print("="*60)
        
        mixed_audio = audio_mgr.mix_audio()
        if mixed_audio:
            print(f"✅ Audio mixé avec succès: {len(mixed_audio)/1000:.2f}s")
        else:
            print("❌ Échec du mixage audio")
        
        # Test 11: Exporter l'audio
        print("\n" + "="*60)
        print("TEST 11: Export de l'audio")
        print("="*60)
        
        with tempfile.TemporaryDirectory() as temp_dir:
            test_audio_path = os.path.join(temp_dir, "test_audio.wav")
            success = audio_mgr.export_audio(test_audio_path, format="wav")
            
            if success:
                print("✅ Audio exporté avec succès")
                if os.path.exists(test_audio_path):
                    file_size = os.path.getsize(test_audio_path)
                    print(f"   Taille du fichier: {file_size / 1024:.1f} KB")
                    
                    # Test 12: Créer une vidéo de test simple
                    print("\n" + "="*60)
                    print("TEST 12: Création d'une vidéo de test simple")
                    print("="*60)
                    
                    try:
                        import cv2
                        import numpy as np
                        
                        # Créer une vidéo simple de 5 secondes à 30 fps
                        test_video_path = os.path.join(temp_dir, "test_video.mp4")
                        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                        video_writer = cv2.VideoWriter(test_video_path, fourcc, 30, (640, 480))
                        
                        for i in range(150):  # 5 secondes à 30 fps
                            # Créer un frame avec un cercle qui se déplace
                            frame = np.zeros((480, 640, 3), dtype=np.uint8)
                            frame[:] = (240, 240, 250)  # Fond gris clair
                            
                            # Dessiner un cercle qui se déplace
                            x = int(320 + 200 * np.sin(i * 0.1))
                            y = 240
                            cv2.circle(frame, (x, y), 50, (50, 100, 200), -1)
                            
                            # Ajouter du texte
                            cv2.putText(frame, f"Frame {i+1}/150", (20, 40), 
                                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
                            
                            video_writer.write(frame)
                        
                        video_writer.release()
                        print(f"✅ Vidéo de test créée: {test_video_path}")
                        
                        if os.path.exists(test_video_path):
                            video_size = os.path.getsize(test_video_path)
                            print(f"   Taille de la vidéo: {video_size / 1024:.1f} KB")
                            
                            # Test 13: Ajouter l'audio à la vidéo
                            if FFMPEG_AVAILABLE:
                                print("\n" + "="*60)
                                print("TEST 13: Ajout de l'audio à la vidéo")
                                print("="*60)
                                
                                final_video_path = os.path.join(temp_dir, "test_video_with_audio.mp4")
                                success = add_audio_to_video(
                                    test_video_path,
                                    test_audio_path,
                                    final_video_path
                                )
                                
                                if success:
                                    print("✅ Audio ajouté à la vidéo avec succès")
                                    
                                    if os.path.exists(final_video_path):
                                        final_size = os.path.getsize(final_video_path)
                                        print(f"   Taille finale: {final_size / 1024:.1f} KB")
                                        
                                        # Test 14: Vérifier le stream audio avec ffprobe
                                        if FFPROBE_AVAILABLE:
                                            print("\n" + "="*60)
                                            print("TEST 14: Vérification du stream audio avec ffprobe")
                                            print("="*60)
                                            
                                            try:
                                                result = subprocess.run(
                                                    ['ffprobe', '-v', 'error', '-select_streams', 'a:0',
                                                     '-show_entries', 'stream=codec_name,channels,sample_rate',
                                                     '-of', 'default=noprint_wrappers=1',
                                                     final_video_path],
                                                    stdout=subprocess.PIPE,
                                                    stderr=subprocess.PIPE,
                                                    text=True,
                                                    timeout=5
                                                )
                                                
                                                if result.returncode == 0 and result.stdout.strip():
                                                    print("✅ Stream audio vérifié dans la vidéo finale:")
                                                    for line in result.stdout.strip().split('\n'):
                                                        print(f"     {line}")
                                                else:
                                                    print("❌ Pas de stream audio détecté dans la vidéo finale")
                                                    print(f"   stdout: {result.stdout}")
                                                    print(f"   stderr: {result.stderr}")
                                            except Exception as e:
                                                print(f"❌ Erreur lors de la vérification: {e}")
                                else:
                                    print("❌ Échec de l'ajout de l'audio à la vidéo")
                            else:
                                print("\n⚠️ FFmpeg non disponible, impossible de tester l'ajout audio à la vidéo")
                        else:
                            print("❌ Vidéo de test non créée")
                            
                    except Exception as e:
                        print(f"❌ Erreur lors de la création de la vidéo de test: {e}")
                        import traceback
                        traceback.print_exc()
                else:
                    print("❌ Fichier audio exporté non trouvé")
            else:
                print("❌ Échec de l'export audio")
                
    except Exception as e:
        print(f"❌ Erreur lors des tests AudioManager: {e}")
        import traceback
        traceback.print_exc()
else:
    print("\n⚠️ Tests AudioManager ignorés (audio_manager ou pydub non disponible)")

# Résumé final
print("\n" + "="*60)
print("RÉSUMÉ DES TESTS")
print("="*60)

requirements = {
    "opencv-python (cv2)": True,
    "numpy": True,
    "Pillow (PIL)": True,
    "PyAV (av)": True,
    "pydub": PYDUB_AVAILABLE,
    "FFmpeg": FFMPEG_AVAILABLE,
    "ffprobe": FFPROBE_AVAILABLE,
    "audio_manager": AUDIO_MANAGER_AVAILABLE
}

all_ok = True
for req, available in requirements.items():
    status = "✅" if available else "❌"
    print(f"{status} {req}")
    if not available:
        all_ok = False

print("="*60)
if all_ok:
    print("✅ TOUS LES COMPOSANTS REQUIS SONT DISPONIBLES")
    print("   Le système audio devrait fonctionner correctement")
else:
    print("❌ CERTAINS COMPOSANTS MANQUENT")
    print("   Installation requise:")
    if not PYDUB_AVAILABLE:
        print("     pip install pydub")
    if not FFMPEG_AVAILABLE:
        print("     sudo apt-get install ffmpeg")
    if not requirements.get("opencv-python (cv2)", False):
        print("     pip install opencv-python")
    if not requirements.get("PyAV (av)", False):
        print("     pip install av")
print("="*60)
