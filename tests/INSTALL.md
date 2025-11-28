# 📦 Guide d'Installation - Griboo Engine

Ce guide vous accompagnera étape par étape pour installer et configurer le moteur Griboo sur votre machine.

## 📋 Prérequis Système

Avant de commencer, assurez-vous d'avoir :

1.  **Python 3.8** ou supérieur
2.  **FFmpeg** (Essentiel pour l'encodage vidéo)
3.  **Git** (Pour cloner le dépôt)

---

## 🐧 Installation sur Linux (Ubuntu/Debian)

### 1. Installer les dépendances système

```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv ffmpeg git
```

### 2. Cloner le projet

```bash
git clone https://github.com/votre-repo/griboo-engine.git
cd griboo-engine
```

### 3. Créer un environnement virtuel

```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Installer les dépendances Python

```bash
pip install -r requirements.txt
```

---

## 🍎 Installation sur macOS

### 1. Installer les dépendances (via Homebrew)

Si vous n'avez pas Homebrew : https://brew.sh/

```bash
brew install python ffmpeg git
```

### 2. Cloner et installer

```bash
git clone https://github.com/votre-repo/griboo-engine.git
cd griboo-engine
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

---

## 🪟 Installation sur Windows

### 1. Installer Python

Téléchargez et installez Python depuis [python.org](https://www.python.org/downloads/).
**Important:** Cochez la case "Add Python to PATH" lors de l'installation.

### 2. Installer FFmpeg

1.  Téléchargez FFmpeg depuis [ffmpeg.org](https://ffmpeg.org/download.html).
2.  Extrayez l'archive.
3.  Ajoutez le dossier `bin` de FFmpeg à votre variable d'environnement PATH.

### 3. Cloner et installer

Ouvrez PowerShell ou Command Prompt :

```powershell
git clone https://github.com/votre-repo/griboo-engine.git
cd griboo-engine
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

---

## ✅ Vérification de l'Installation

Pour vérifier que tout fonctionne correctement, lancez la commande d'aide :

```bash
python griboo-engine.py --help
```

Si vous voyez la liste des commandes, l'installation est réussie ! 🎉

### Test de Rendu Rapide

```bash
# Télécharger une image de test si nécessaire, ou utiliser une image locale
python griboo-engine.py votre_image.png --fast --output-dir test_output
```

---

## 🛠️ Dépannage

### Erreur "ModuleNotFoundError: No module named 'av'"
Le module `av` (PyAV) nécessite parfois des bibliothèques système supplémentaires.
*   **Linux:** `sudo apt install libavdevice-dev libavfilter-dev libopus-dev libvpx-dev pkg-config`
*   **macOS:** `brew install ffmpeg pkg-config`

### Erreur "ffmpeg not found"
Assurez-vous que FFmpeg est bien installé et accessible dans votre PATH. Tapez `ffmpeg -version` dans votre terminal pour vérifier.
