# Suivi de stage

> ⚠️ **Application d'entraînement, volontairement vulnérable.** À lancer seulement en local. Ne pas la mettre en ligne et ne pas y saisir de vrai mot de passe.

Petite application web pour suivre ses candidatures : compte utilisateur, ajout, recherche, notes et suppression.

**Technologies :** Python, FastAPI, SQLite, Docker, GitHub Actions.

## Lancer l'application

```bash
docker compose up --build
```

Puis ouvrir http://localhost:8000.

## Lancer les tests

```bash
pip install -r requirements-dev.txt
pytest -q
```

## Origine du projet

Application de départ générée avec un assistant IA pour servir de support d'entraînement. Le pipeline de sécurité, l'analyse des résultats et les corrections sont mon travail.

## Résultats

| Outil | Avant | Après |
|---|---|---|
| Gitleaks (secrets) | 1 secret | à compléter |
| Semgrep (code) | à compléter | à compléter |
| Trivy (dépendances et image) | 11 dépendances, 1 Dockerfile, 87 image | à compléter |
| OWASP ZAP (application lancée) | à compléter | à compléter |
