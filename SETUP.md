# SmartEval — Guide d'installation

## Prérequis
- Python 3.11+
- pip

## Installation rapide

```bash
# 1. Environnement virtuel
python3 -m venv venv
source venv/bin/activate       # Mac/Linux
venv\Scripts\activate          # Windows

# 2. Dépendances
pip install -r requirements.txt

# 3. Configuration
cp .env.example .env
# Éditez .env si nécessaire (email, base de données, etc.)

# 4. Base de données
python manage.py migrate

# 5. Données de démo (optionnel)
python manage.py seed_demo

# 6. Lancer le serveur
python manage.py runserver
```

Accédez à : http://127.0.0.1:8000

## Comptes de démo (mot de passe : `demo1234`)

| Utilisateur       | Niveau | Rôle                        |
|-------------------|--------|-----------------------------|
| `louis.tanoe`     | N      | Employé                     |
| `manager.direct`  | N-1    | Manager direct              |
| `manager.senior`  | N-2    | Directeur régional          |
| `dg.olanipekun`   | N-3    | Directeur Général (admin)   |

## Fonctionnalités

### Workflow d'évaluation
1. L'employé (N) crée son évaluation et saisit ses objectifs SMART
2. Il la soumet → son manager N-1 reçoit une notification
3. N-1 valide/refuse → notification à N-2
4. N-2 valide/refuse → notification à N-3
5. N-3 approuve → l'évaluation est finalisée, l'employé notifié

### Structure des évaluations (basée sur le GPA Shell)
- **Indicateurs Business (T&R)** : Cibles vs Résultats
- **Objectifs SMART** par catégorie :
  - Client
  - HSSE (Santé, Sécurité, Sûreté, Environnement)
  - Excellence Opérationnelle
  - Portfolio & Développement durable
  - Personnes & Développement
- **Suivi trimestriel** : T1, T2, T3, Résultat final
- **Plan de développement** individuel (IDP)
- **Résumé global** avec note finale

### Tableau de bord BI
- Répartition des évaluations par statut (graphique)
- Distribution des notes (graphique)
- Performance par catégorie d'objectif
- Performance par département

## Production
Pour déployer en production :
```bash
DEBUG=False
DATABASE_URL=postgres://user:pass@host:5432/smarteval
SECRET_KEY=votre-clé-secrète-longue
python manage.py collectstatic
```
