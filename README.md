## Initialisation de la base de données (PostgreSQL)

1. **Installer PostgreSQL**

    - Téléchargez PostgreSQL depuis [le site officiel](https://www.postgresql.org/download/) et installez-le selon votre système d'exploitation.
    - Sur Windows, l'installeur inclut pgAdmin pour une gestion graphique.
    - Sur Linux (Debian/Ubuntu), utilisez :
        ```bash
        sudo apt update
        sudo apt install postgresql postgresql-contrib
        ```

2. **Créer la base de données PostgreSQL**
    - Lancez le terminal ou "SQL Shell (psql)" :
        ```bash
        psql -U postgres
        CREATE DATABASE epicevents_db;
        ```
    - Remplacez `postgres` par votre nom d'utilisateur PostgreSQL si nécessaire.

3. **Configurer la connexion et les variables d'environnement dans `.env`**
    ```env
    DATABASE_URL=postgresql+psycopg2://<user>:<password>@localhost:5432/epicevents_db
    SECRET_KEY=<votre_secret_key>
    TOKEN_EXPIRE_MINUTES=60
    SENTRY_DSN=<votre_sentry_dsn>
    SENTRY_ENVIRONMENT=production
    ```

4. **Migrer les tables avec le script du projet**
    - Exécutez la commande suivante à la racine du projet :
        ```bash
        python -m app.database.initialize_db
        ```
    - Ce script initialise et migre la structure des tables dans la base `epicevents_db` selon les modèles SQLAlchemy définis dans le projet.

---

## Rôles existants

- **Gestion** : Accès complet à toutes les fonctionnalités et gestion des utilisateurs.
- **Commercial** : Gestion des clients et des contrats.
- **Support** : Gestion des événements et suivi des clients.

---

## Commandes disponibles

- `log-in` : Se connecter au CRM.
- `log-out` : Se déconnecter.
- `display-lists` : Affiche la liste, au choix, des clients, contracts ou événement.
- `create-employee` : Créer un nouvel utilisateur.
- `update-employee` : Modifier un utilisateur existant.
- `delete-employee` : Supprimer un utilisateur.
- `display-employees` : Affiche la liste des employés
- `create-contract` : Créer un nouveau contrat.
- `update-contract` : Modifier un contrat existant.
- `display-event-with-no-support` : Affiche la liste des événements avec aucun support associés.
- `update-event-support` : Modifier un événement existant pour lui ajouter un support.
- `create-client` : Créer un nouveau client.
- `update-self-client` : Modifier un client existant lié a l'employé connecté.
- `display-self-contracts` : Afficher la liste des contrats lié a l'employé connecté.
- `update-self-contract` : Modifier un contrat existant lié a l'employé connecté.
- `create-event` : Créer un nouvel événement.
- `display-self-events` : Afficher la liste des événements lié a l'employé connecté.
- `update-self-event` : Modifier un événement existant lié a l'employé connecté.

---

## Structure des dossiers du projet

```
P12_EpicEvents/
├── commands/
│   ├── general.py
│   ├── management.py
│   ├── sales.py
│   └── support.py
├── database/
│   ├── initialize_db.py
│   └── database.py
├── models/
│   ├── base.py
│   ├── user.py
│   ├── client.py
│   ├── contract.py
│   └── event.py
├── test/
│   └── ...
└── utils/
│   ├── token.py
│   ├── permissions.py
│   └── validators.py
├── .env
├── README.md
├── main.py
├── config.py
└── requirements.txt
```

---

## Copyright

© EpicEvents. Tous droits réservés.
