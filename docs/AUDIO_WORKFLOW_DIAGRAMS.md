# 📊 Workflow Audio - Diagrammes et Schémas

> Guide visuel pour comprendre le processus d'intégration audio dans Griboo Engine

---

## 🔄 Workflow Complet - Vue d'Ensemble

```
┌─────────────────────────────────────────────────────────────────┐
│                    CRÉATION VIDÉO AVEC AUDIO                    │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────────┐
        │   PHASE 1: PRÉPARATION                  │
        │                                         │
        │  • Storyboard / Script                  │
        │  • Collecte fichiers audio              │
        │  • Enregistrement narration             │
        │  • Téléchargement musique/effets        │
        └─────────────────────────────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────────┐
        │   PHASE 2: CRÉATION VIDÉO (sans audio)  │
        │                                         │
        │  • Créer configuration slides.json      │
        │  • Définir animations et durées         │
        │  • Générer vidéo de test               │
        │  • Noter durées et timings              │
        └─────────────────────────────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────────┐
        │   PHASE 3: CONFIGURATION AUDIO          │
        │                                         │
        │  • Créer audio_config.json              │
        │  • Définir musique de fond              │
        │  • Ajouter effets sonores               │
        │  • Planifier narration                  │
        │  • Configurer sons auto-générés         │
        └─────────────────────────────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────────┐
        │   PHASE 4: GÉNÉRATION                   │
        │                                         │
        │  • Exécuter griboo-engine.py            │
        │  • AudioManager charge les fichiers     │
        │  • Mixage automatique des pistes        │
        │  • Synchronisation avec vidéo           │
        │  • Export vidéo finale avec audio       │
        └─────────────────────────────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────────┐
        │   PHASE 5: VALIDATION                   │
        │                                         │
        │  • Visionner résultat                   │
        │  • Vérifier synchronisation             │
        │  • Tester sur différents appareils      │
        │  • Ajuster si nécessaire                │
        └─────────────────────────────────────────┘
                              │
                              ▼
                    ✅ VIDÉO FINALE PRÊTE
```

---

## 🎵 Architecture du Système Audio

```
┌────────────────────────────────────────────────────────────────┐
│                         INPUT                                  │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│  ┌─────────────┐  ┌──────────────┐  ┌─────────────────────┐  │
│  │ Musique de  │  │ Effets       │  │ Narration /         │  │
│  │ Fond        │  │ Sonores      │  │ Voice-Over          │  │
│  │ (MP3/WAV)   │  │ (WAV/MP3)    │  │ (MP3/M4A)           │  │
│  └─────────────┘  └──────────────┘  └─────────────────────┘  │
│         │                 │                    │               │
│         └─────────────────┴────────────────────┘               │
│                           │                                    │
└───────────────────────────┼────────────────────────────────────┘
                            │
                            ▼
┌────────────────────────────────────────────────────────────────┐
│                   AUDIO MANAGER                                │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│  ┌──────────────────────────────────────────────────────────┐ │
│  │  Chargement et Traitement                                │ │
│  │  • load_background_music()                               │ │
│  │  • add_sound_effect()                                    │ │
│  │  • add_voice_over()                                      │ │
│  │  • generate_typewriter_sound()                           │ │
│  │  • generate_drawing_sound()                              │ │
│  └──────────────────────────────────────────────────────────┘ │
│                           │                                    │
│                           ▼                                    │
│  ┌──────────────────────────────────────────────────────────┐ │
│  │  Mixage Multi-Pistes                                     │ │
│  │  • Synchronisation temporelle                            │ │
│  │  • Ajustement volumes                                    │ │
│  │  • Application fondus                                    │ │
│  │  • Mix automatique                                       │ │
│  │  • Prévention saturation                                 │ │
│  └──────────────────────────────────────────────────────────┘ │
│                           │                                    │
└───────────────────────────┼────────────────────────────────────┘
                            │
                            ▼
┌────────────────────────────────────────────────────────────────┐
│                      FFMPEG                                    │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│  ┌──────────────┐         ┌──────────────┐                    │
│  │   Vidéo      │    +    │    Audio     │                    │
│  │   (MP4)      │         │    (WAV)     │                    │
│  └──────────────┘         └──────────────┘                    │
│         │                        │                             │
│         └────────────┬───────────┘                             │
│                      ▼                                         │
│            ┌──────────────────┐                                │
│            │  Encodage Final  │                                │
│            │  MP4 + AAC       │                                │
│            └──────────────────┘                                │
│                      │                                         │
└──────────────────────┼─────────────────────────────────────────┘
                       │
                       ▼
             ┌──────────────────┐
             │  VIDÉO FINALE    │
             │  avec Audio      │
             │  Intégré         │
             └──────────────────┘
```

---

## ⏱️ Timeline Audio - Exemple Visuel

```
Durée Vidéo: 0s ─────────────────────────── 24s
             │                              │

Musique:     ├══════════════════════════════┤
             │ Fade 2s          Fade 3s     │
             │ ↗↗↗↗↗↗           ↘↘↘↘↘↘↘    │

Narration:   │ ●────────────                │
             │ Intro (0.5s)                 │
             │         ●─────────           │
             │         Section1 (8.5s)      │
             │                   ●─────     │
             │                   Section2   │
             │                   (16.5s)    │

Effets:      │   ☆                          │
             │   Whoosh (2.5s)              │
             │           ☆                  │
             │           Pop (7.0s)         │
             │                     ☆        │
             │                     Ding     │
             │                     (18.0s)  │

Typewriter:  │     ⌨⌨⌨⌨⌨⌨⌨⌨⌨⌨⌨             │
             │     (1.0s - 5.0s)            │

Drawing:     │              ✏✏✏✏✏✏✏✏✏✏✏   │
             │              (12.0s - 20.0s) │

Légende:
═══ Musique continue
●── Narration (segments)
☆   Effet sonore (instant)
⌨   Son typewriter
✏   Son dessin
```

---

## 🎛️ Hiérarchie des Volumes

```
Volume (0.0 ─────────────────────────────── 1.0)

Narration        ████████████████████████  1.0  ◄─ PRIORITAIRE
                                                    (Toujours clair)

Effets Sonores   ████████████████          0.7
                                                    (Perceptible)

Musique de Fond  ██████████                0.4
                                                    (En arrière-plan)

Typewriter       ██████                    0.3
                                                    (Subtil)

Drawing Sound    ████                      0.2
                                                    (Très subtil)


Règle d'Or: Narration + Musique + Effets < 2.0 pour éviter saturation
```

---

## 🔀 Flux de Mixage Audio

```
┌──────────────────────────────────────────────────────────────┐
│                    PISTES AUDIO SÉPARÉES                     │
└──────────────────────────────────────────────────────────────┘

Piste 1: Musique de Fond
├─ Chargement fichier MP3
├─ Application loop (si nécessaire)
├─ Ajustement durée → durée_vidéo
├─ Fade-in (2.0s)
├─ Fade-out (3.0s)
└─ Volume × 0.4
        │
        ▼
Piste 2: Narration (segments multiples)
├─ Segment 1: intro.mp3 @ 0.5s, volume × 1.0
├─ Segment 2: section1.mp3 @ 8.5s, volume × 1.0
└─ Segment 3: conclusion.mp3 @ 20.0s, volume × 1.0
        │
        ▼
Piste 3: Effets Sonores
├─ whoosh.wav @ 2.5s, volume × 0.7
├─ pop.wav @ 7.0s, volume × 0.8
└─ ding.wav @ 18.0s, volume × 0.9
        │
        ▼
Piste 4: Sons Générés
├─ Typewriter: 1.0s → 5.0s, volume × 0.3
└─ Drawing: 12.0s → 20.0s, volume × 0.2
        │
        ▼
┌──────────────────────────────────────────────────────────────┐
│                    MIXAGE AUTOMATIQUE                        │
│  • Overlay de toutes les pistes                              │
│  • Normalisation si nécessaire                               │
│  • Prévention clipping (-1 dB max)                           │
└──────────────────────────────────────────────────────────────┘
        │
        ▼
┌──────────────────────────────────────────────────────────────┐
│                    AUDIO FINAL MIXÉ                          │
│  Format: WAV (temporaire) ou MP3                             │
│  Durée: Exactement = durée_vidéo                             │
│  Canaux: Stéréo (2)                                          │
│  Sample Rate: 44100 Hz                                       │
└──────────────────────────────────────────────────────────────┘
```

---

## 📁 Structure de Projet Recommandée

```
mon_projet/
│
├── config/
│   ├── slides.json              ← Configuration vidéo
│   └── audio_config.json        ← Configuration audio
│
├── audio/
│   ├── musique/
│   │   ├── fond_calme.mp3
│   │   ├── fond_energique.mp3
│   │   └── corporate.mp3
│   │
│   ├── effets/
│   │   ├── whoosh.wav
│   │   ├── pop.wav
│   │   ├── ding.wav
│   │   ├── transition.wav
│   │   └── complete.wav
│   │
│   └── narration/
│       ├── intro.mp3
│       ├── section1.mp3
│       ├── section2.mp3
│       ├── section3.mp3
│       └── conclusion.mp3
│
├── images/
│   ├── slide1.jpg
│   ├── slide2.jpg
│   └── logo.png
│
├── output/
│   ├── video_sans_audio.mp4    ← Première génération
│   ├── audio_mixe.wav          ← Audio seul (optionnel)
│   └── video_finale.mp4        ← Résultat final
│
└── README.md                    ← Documentation projet
```

---

## 🎯 Décisions de Configuration

```
┌────────────────────────────────────────────────────────────┐
│           QUEL TYPE D'AUDIO UTILISER ?                     │
└────────────────────────────────────────────────────────────┘
                          │
        ┌─────────────────┼─────────────────┐
        ▼                 ▼                 ▼
┌───────────────┐  ┌──────────────┐  ┌────────────────┐
│ VIDÉO         │  │ VIDÉO        │  │ VIDÉO          │
│ MARKETING     │  │ ÉDUCATIVE    │  │ CORPORATE      │
└───────────────┘  └──────────────┘  └────────────────┘
        │                 │                 │
        ▼                 ▼                 ▼
Musique           Narration         Narration
énergique         principale        professionnelle
(0.5-0.6)         (1.0)             (0.95)
   +                 +                  +
Nombreux          Musique           Musique
effets            discrète          élégante
sonores           (0.25-0.3)        (0.35)
(0.7-0.9)            +                 +
   +              Sons              Effets
Pas de            typewriter        très
narration         (0.3)             discrets
                                    (0.5)

Durée:            Durée:            Durée:
15-30s            3-10min           2-5min

Rythme:           Rythme:           Rythme:
Rapide            Modéré            Posé
```

---

## ⚙️ Processus de Synchronisation

```
CALCUL DU TIMING

Slide 0: durée = 8 secondes
┌────────────────────────────────────┐
│ 0s                              8s │
│ ├──────────────────────────────┤  │
│ Début                          Fin │
└────────────────────────────────────┘
         │
         ├─ Typewriter @ 1.0s (dans le slide)
         │  → start_time global = 0 + 1.0 = 1.0s
         │
         └─ Effet sonore @ 7.5s (fin du slide)
            → start_time global = 0 + 7.5 = 7.5s

Slide 1: durée = 10 secondes
┌────────────────────────────────────┐
│ 8s                             18s │
│ ├──────────────────────────────┤  │
│ Début                          Fin │
└────────────────────────────────────┘
         │
         ├─ Narration @ 0.5s (dans le slide)
         │  → start_time global = 8 + 0.5 = 8.5s
         │
         └─ Drawing sound @ 1.0s, durée 8s
            → start_time global = 8 + 1.0 = 9.0s

Slide 2: durée = 6 secondes
┌────────────────────────────────────┐
│ 18s                            24s │
│ ├──────────────────────────────┤  │
│ Début                          Fin │
└────────────────────────────────────┘
         │
         └─ Effet final @ 5.5s
            → start_time global = 18 + 5.5 = 23.5s

FORMULE GÉNÉRALE:
start_time = Σ(durées_slides_précédents) + offset_dans_slide
```

---

## 🧪 Workflow de Test

```
┌─────────────────────────────────────────────────────────────┐
│                    STRATÉGIE DE TEST                        │
└─────────────────────────────────────────────────────────────┘

1. TEST MINIMAL (10-15 secondes)
   ┌──────────────────────────────────┐
   │ • 1-2 slides courts              │
   │ • Musique de fond                │
   │ • 1 effet sonore                 │
   │ • Vérifier synchronisation       │
   └──────────────────────────────────┘
            │
            ▼ ✓ OK
   
2. TEST PARTIEL (30-60 secondes)
   ┌──────────────────────────────────┐
   │ • 3-4 slides                     │
   │ • Musique + narration            │
   │ • Effets multiples               │
   │ • Sons générés                   │
   │ • Vérifier volumes               │
   └──────────────────────────────────┘
            │
            ▼ ✓ OK

3. TEST COMPLET (durée totale)
   ┌──────────────────────────────────┐
   │ • Tous les slides                │
   │ • Configuration complète         │
   │ • Test sur différents devices    │
   │ • Vérification finale            │
   └──────────────────────────────────┘
            │
            ▼ ✓ OK

   PRODUCTION FINALE ✅
```

---

## 🎨 Cas d'Usage Visuels

### Tutoriel Éducatif
```
0s ──────────────────────────────── 60s
│                                   │
Musique: ░░░░░░░░░░░░░░░░░░░░░░░░░░░ (vol: 0.3)
         [fond calme et discret]

Narration: █████   █████   █████   ██ (vol: 1.0)
          Intro  Étape1  Étape2  Concl

Typewriter:   ⌨⌨⌨           ⌨⌨⌨       (vol: 0.3)
              Titre        Titre2

Drawing:         ✏✏✏✏✏✏✏✏✏           (vol: 0.2)
                 Diagram
```

### Vidéo Marketing
```
0s ──────────────────────────────── 20s
│                                   │
Musique: ████████████████████████████ (vol: 0.6)
         [énergique et dynamique]

Effets:  ☆    ☆    ☆    ☆    ☆    ☆ (vol: 0.8)
         Pop  Swsh Pop  Swsh Ding Pop

Pas de narration (message visuel uniquement)
```

### Présentation Corporate
```
0s ──────────────────────────────── 120s
│                                    │
Musique: ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓ (vol: 0.35)
         [élégant et professionnel]

Narration: ███      ███      ███      (vol: 0.95)
          Intro   Valeurs  Services

Effets:         ☆        ☆        ☆   (vol: 0.5)
             Trans    Trans    Trans
```

---

## 📊 Métriques de Qualité

```
┌────────────────────────────────────────────────────────────┐
│              CHECKLIST QUALITÉ AUDIO                       │
├────────────────────────────────────────────────────────────┤
│                                                            │
│  ✓ Narration audible et claire                            │
│  ✓ Musique ne couvre pas la voix                          │
│  ✓ Aucune distorsion (saturation)                         │
│  ✓ Synchronisation précise (±0.2s)                        │
│  ✓ Fondus doux et naturels                                │
│  ✓ Volumes cohérents sur toute la durée                   │
│  ✓ Pas de clics ou pops audibles                          │
│  ✓ Bonne qualité sur tous les appareils                   │
│                                                            │
└────────────────────────────────────────────────────────────┘

NIVEAUX AUDIO TECHNIQUES
┌────────────────────────────────────────────────────────────┐
│  Peak Narration:     -6 dB à -3 dB                         │
│  RMS Narration:      -18 dB à -12 dB                       │
│  Musique de fond:    -30 dB à -24 dB                       │
│  Effets sonores:     -15 dB à -9 dB                        │
│  Master final:       Ne JAMAIS dépasser -1 dB              │
└────────────────────────────────────────────────────────────┘
```

---

## 🔧 Dépannage Visuel

```
PROBLÈME: Audio Désynchronisé

Diagnostic:
┌────────────────────────────────────────┐
│ Vidéo:  ├──────┼──────┼──────┤        │
│         0s     8s    18s    24s        │
│                                        │
│ Audio:  ├───┼───┼───┤                 │
│         0s  6s 12s 18s                 │
│         ▲                              │
│         └─ DÉCALAGE !                  │
└────────────────────────────────────────┘

Solution:
1. Vérifier durées réelles des slides
2. Recalculer start_time
3. Utiliser formule: start_time = Σ(durées_précédents) + offset


PROBLÈME: Volume Trop Bas

Diagnostic:
┌────────────────────────────────────────┐
│ Narration: ▌   (vol: 0.3) ← TROP BAS  │
│ Musique:   ███ (vol: 0.8) ← TROP HAUT │
└────────────────────────────────────────┘

Solution:
┌────────────────────────────────────────┐
│ Narration: ████ (vol: 1.0) ← CORRECT  │
│ Musique:   ▌    (vol: 0.3) ← CORRECT  │
└────────────────────────────────────────┘
```

---

## 💡 Récapitulatif en Une Page

```
╔════════════════════════════════════════════════════════════╗
║                  GUIDE AUDIO - SYNTHÈSE                    ║
╠════════════════════════════════════════════════════════════╣
║                                                            ║
║  INSTALLATION                                              ║
║  $ pip install pydub                                       ║
║  $ ffmpeg -version                                         ║
║                                                            ║
║  VOLUMES RECOMMANDÉS                                       ║
║  • Narration:      1.0                                     ║
║  • Effets:         0.7                                     ║
║  • Musique:        0.4                                     ║
║  • Typewriter:     0.3                                     ║
║  • Drawing:        0.2                                     ║
║                                                            ║
║  FORMATS AUDIO                                             ║
║  • Musique:        MP3 (192+ kbps)                         ║
║  • Narration:      MP3 ou M4A                              ║
║  • Effets:         WAV (meilleure qualité)                 ║
║                                                            ║
║  TIMING                                                    ║
║  start_time = Σ(durées_slides_précédents) + offset        ║
║                                                            ║
║  COMMANDE SIMPLE                                           ║
║  $ python griboo-engine.py image.jpg \                     ║
║      --background-music audio/music.mp3 \                  ║
║      --music-volume 0.5                                    ║
║                                                            ║
║  COMMANDE COMPLÈTE                                         ║
║  $ python griboo-engine.py \                               ║
║      --config slides.json \                                ║
║      --audio-config audio.json                             ║
║                                                            ║
║  CHECKLIST                                                 ║
║  ☑ pydub installé                                          ║
║  ☑ FFmpeg installé                                         ║
║  ☑ Fichiers audio existants                                ║
║  ☑ Volumes équilibrés                                      ║
║  ☑ Timings calculés                                        ║
║  ☑ Test sur 10-15s                                         ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝
```

---

**Pour plus de détails, consultez :**
- [Guide Complet](GUIDE_AUDIO_EDITEUR.md) - Documentation complète
- [Mémento](AUDIO_MEMENTO_FR.md) - Référence rapide

