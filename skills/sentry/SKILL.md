---
name: sentry
description: Status Sentry d'un projet selon un gabarit fixe, via le MCP Sentry, en lecture seule. Utiliser quand l'utilisateur demande « sentry », « status sentry » ou « statut sentry ».
---

# Status Sentry

Quand je suis dans un projet et que je demande « sentry », « status sentry » ou « statut sentry », utiliser le MCP
Sentry (jamais la CLI ni l'API à la main) et produire **exactement** le gabarit ci-dessous : mêmes titres, même ordre,
mêmes colonnes, mêmes libellés, d'une exécution à l'autre. Aucun texte hors gabarit (ni intro, ni conclusion, ni
emoji). Seules les valeurs changent. Lecture seule : ne rien résoudre, ignorer, assigner ni commenter dans Sentry.

**Projet Sentry** : `find_projects`, puis retenir le projet dont le slug ou le nom correspond au nom du dépôt (dossier
racine, sans suffixe de worktree). Si plusieurs correspondent, les prendre tous (une ligne `Projet` par projet). Si
aucun ne correspond, ne produire que l'en-tête et la ligne `Projet` avec `introuvable`, puis s'arrêter.

**Collecte** (rien d'autre) : `search_issues` sur ce projet, issues non résolues (`is:unresolved`), vues sur les 14
derniers jours, triées par dernière occurrence, 25 au plus.

**Gabarit** :

```
# Sentry — <nom du dépôt>

## Projet
| Organisation | Projet | Non résolues | Nouvelles (24 h) | Escaladées |
|---|---|---|---|---|
| <org> | <projet> | <N> | <N> | <N> |

## Issues
| ID | Niveau | Titre | Événements | Utilisateurs | Première vue | Dernière vue | Statut |
|---|---|---|---|---|---|---|---|
| <SHORT-ID> | <niveau> | <titre> | <N> | <N> | <date> | <date> | <statut> |
```

**Valeurs autorisées** (aucune autre) :

- `ID` : le short ID Sentry (ex. `MONAPP-1A`), en lien markdown vers l'issue.
- `Niveau` : `fatal`, `error`, `warning`, `info`, `debug`.
- `Titre` : titre Sentry, tronqué à 60 caractères avec `…`, sans `|`.
- `Statut` : `nouvelle` (première vue < 24 h), `escaladée`, `en régression`, `en cours`.
- Dates : `AAAA-MM-JJ HH:MM`, heure de Paris.
- `Nouvelles (24 h)` et `Escaladées` : comptés sur les issues collectées.

**Tri** : `fatal` puis `error`, `warning`, `info`, `debug` ; à niveau égal, dernière vue la plus récente d'abord.

**Règles** :

- Une section sans ligne garde son titre et son en-tête, avec une unique ligne `| Aucun | | |…`.
- Si la limite de 25 est atteinte, la colonne `Non résolues` vaut `25+`.
