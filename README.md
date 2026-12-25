# enneade

Plugin Claude Code qui regroupe quelques skills personnels, en français : un status de dépôt git, un status Sentry et un
aiguillage vers les bons skills de design pour le travail front. Les status suivent un gabarit fixe, pour que la sortie
soit identique d'une exécution à l'autre et que seules les valeurs changent.

## Installation

Le dépôt est lui-même une marketplace Claude Code (voir `.claude-plugin/marketplace.json`). Dans Claude Code :

```
/plugin marketplace add jbmaisner/enneade-claude-plugin
/plugin install enneade@enneade-claude-plugin
```

Les skills sont ensuite disponibles sous le préfixe `enneade:` (`enneade:status`, `enneade:sentry`, `enneade:front`).

## Skills

### `status` — status d'un dépôt git

Déclenché quand on tape simplement « status » dans un dépôt. Collecte l'état du dépôt avec des commandes git en lecture
(`git fetch --prune`, `git status`, `git worktree list`, `git branch -vv --all`, `git rev-list`), et les PR des branches
avec `gh` sur GitHub, puis le restitue dans un gabarit fixe :

- la branche courante, son amont, son avance ou son retard et l'état du working tree ;
- les worktrees et leur état ;
- les branches locales et distantes, fusionnées ou non dans la branche par défaut, y compris par une PR aux commits regroupés ;
- les éléments nettoyables (worktrees ou branches déjà fusionnés, amont disparu), avec la commande proposée pour chacun.

S'il y a des éléments nettoyables, le skill propose ensuite un nettoyage interactif : il demande lesquels supprimer
(choix multiple), puis supprime seulement ceux qui sont choisis et affiche un court compte rendu. Le forçage ne sert
qu'à une branche fusionnée par une PR aux commits regroupés, si elle finit encore sur le dernier commit de cette PR. Rien n'est supprimé sans accord ; la branche par défaut, le worktree principal et le worktree courant ne sont
jamais touchés.

### `sentry` — status Sentry d'un projet

Déclenché par « sentry », « status sentry » ou « statut sentry ». Retrouve le projet Sentry dont le nom correspond au
dépôt courant, puis liste ses issues non résolues des 14 derniers jours (25 au plus) dans un gabarit fixe : un tableau
de synthèse (non résolues, nouvelles, escaladées) et un tableau des issues triées par niveau puis par dernière
occurrence. Strictement en lecture seule : rien n'est résolu, ignoré, assigné ni commenté.

Prérequis : le serveur MCP Sentry doit être connecté à Claude Code.

### `front` — aiguillage front, UI et design

Point d'entrée de toute demande front, UI, UX ou design (site, landing, app, dashboard, composant, design system,
animation, écran mobile, revue d'un site). Choisit le skill installé le plus adapté à la demande et le lance :
`awwwards`, `taste-skill`, `impeccable`, `genjutsu` ou `jury`. Il donne aussi quelques ressources sans skill (shaders
`@paper-design/shaders`, fichiers `DESIGN.md` de marques).

Prérequis : les plugins vers lesquels il aiguille doivent être installés ; ce plugin ne les fournit pas.

## Hook `prompt_router`

`hooks/prompt_router.py` est un hook `UserPromptSubmit`. Quand le message se réduit exactement à « status », « sentry »,
« status sentry » ou « statut sentry » (casse et espaces ignorés), il demande à Claude de charger le skill
correspondant et d'en suivre le gabarit. Pour tout autre message, il n'ajoute rien. Une erreur dans le hook ne bloque
jamais le prompt. Il nécessite `python3`.

Tests :

```
cd hooks && python3 test_prompt_router.py
```
