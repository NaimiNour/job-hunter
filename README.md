# 🎯 Job Hunter — PhD & DevOps International

Automatise la recherche quotidienne d'offres **PhD/Doctorat** et **DevOps/SRE/Cloud** dans le monde entier.  
Génère un rapport HTML + JSON et l'envoie par email chaque matin.

---

## 📁 Structure

```
job-hunter/
├── scripts/
│   └── job_search.py       # Script principal
├── .github/
│   └── workflows/
│       └── job_hunter.yml  # Automatisation GitHub Actions
├── reports/                # Rapports générés (créé automatiquement)
├── requirements.txt
└── README.md
```

---

## 🚀 Installation & Configuration

### 1. Créer le repo GitHub

```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/VOTRE_USERNAME/job-hunter.git
git push -u origin main
```

### 2. Configurer les secrets GitHub

Dans votre repo GitHub → **Settings → Secrets and variables → Actions** → **New repository secret** :

| Nom du secret     | Valeur                                   |
|-------------------|------------------------------------------|
| `EMAIL_SENDER`    | Votre adresse Gmail (ex: vous@gmail.com) |
| `EMAIL_PASSWORD`  | Mot de passe d'application Gmail (\*)    |
| `EMAIL_RECIPIENT` | Email de destination                     |

> **(\*) Mot de passe d'application Gmail** (pas votre vrai mot de passe) :  
> Google Account → Sécurité → Validation en 2 étapes → Mots de passe des applications → Créer

### 3. Activer les Actions

Dans le repo → onglet **Actions** → activer les workflows.

---

## ⏰ Planning

Le script tourne automatiquement chaque jour à **08h00** (Paris/Alger).  
Pour lancer manuellement : **Actions → Job Hunter Daily → Run workflow**

---

## 📧 Email reçu

Chaque matin vous recevrez un email HTML avec :
- Nombre d'offres PhD et DevOps trouvées
- Titre, entreprise, localisation de chaque offre
- Lien direct **"Voir l'offre →"** pour postuler

---

## 🔧 Personnalisation

Dans `scripts/job_search.py`, section `CONFIG` :

```python
"keywords": {
    "phd": ["PhD position", "Doctoral researcher", ...],   # Ajoutez vos mots-clés
    "devops": ["DevOps engineer", "SRE", ...],
}
```

---

## 🖥️ Lancer en local

```bash
pip install -r requirements.txt

# Sans email (rapport HTML uniquement)
python scripts/job_search.py

# Avec email
EMAIL_SENDER="vous@gmail.com" EMAIL_PASSWORD="xxxx" EMAIL_RECIPIENT="vous@gmail.com" \
python scripts/job_search.py
```

Le rapport HTML sera dans `reports/jobs_YYYY-MM-DD.html` — ouvrez-le dans votre navigateur.

---

## 📊 Sources scrappées

| Source            | PhD | DevOps |
|-------------------|-----|--------|
| LinkedIn          | ✅  | ✅     |
| Indeed            | ✅  | ✅     |
| FindAPhD          | ✅  | —      |
| EuroScienceJobs   | ✅  | —      |
| We Work Remotely  | —   | ✅     |
