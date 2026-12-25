---
name: status
description: Status d'un dépôt git selon un gabarit fixe (branche courante, worktrees, branches, nettoyable). Utiliser quand l'utilisateur, dans un dépôt, demande simplement « status ».
---

# Status d'un dépôt

Quand je suis dans un dépôt et que je demande simplement « status », produire **exactement** le gabarit ci-dessous : mêmes
titres, même ordre, mêmes colonnes, mêmes libellés, d'une exécution à l'autre. Aucun texte hors gabarit (ni intro, ni
conclusion, ni commentaire, ni emoji), sauf la question et le compte rendu de **Nettoyage** ci-dessous. Seules les
valeurs changent.

**Collecte** (ces commandes, dans cet ordre, rien d'autre) : `git fetch --prune`, `git status -sb`,
`git worktree list --porcelain`, `git branch -vv --all`, et pour chaque branche `git rev-list --left-right --count
<base>...<branche>`. `<base>` est la branche par défaut du dépôt (`origin/HEAD`), appelée `main` ci-dessous quel que soit
son nom réel. Puis, si `origin` est sur GitHub et que des branches ne sont pas dans `main` (`main`, `master`, `develop` et
`staging` exclues), leurs PR et leur dernier commit, en une seule boucle (`<branche>` sans `origin/`, une seule fois par
nom) :

```
for b in <branches>; do echo "== $b"; git for-each-ref --format='%(refname) %(objectname)' "refs/heads/$b" "refs/remotes/origin/$b"; gh pr list --head "$b" --state all --json number,state,headRefOid,baseRefName,isCrossRepository; done
```

**Fusionnée par sa PR** : une PR qui regroupe ses commits laisse une branche dont les commits ne sont jamais dans `main`.
Cette branche compte comme fusionnée si une de ses PR est `MERGED` dans `main` ou `staging`, avec un `headRefOid` égal au
dernier commit de la branche (la locale et la distante se jugent chacune sur le sien), et si aucune de ses PR n'est
`OPEN`. Ignorer les PR venues d'un fork (`isCrossRepository`). Un commit ajouté depuis ou une PR fermée sans fusion la
laissent à `non`. Si `gh` échoue, juger d'après les commits seulement, sans le signaler.

**Gabarit** :

```
# Status — <nom du dépôt>

## Branche courante
| Branche | Amont | Position | Working tree |
|---|---|---|---|
| <branche> | <amont ou —> | <position> | <working tree> |

## Worktrees
| Chemin | Branche | État |
|---|---|---|
| <chemin> | <branche> | <état> |

## Branches
| Branche | Type | Dans main | Position | Amont |
|---|---|---|---|---|
| <branche> | <type> | <fusion> | <position> | <amont> |

## Nettoyable
- <élément> — <raison> — `<commande proposée>`
```

**Valeurs autorisées** (aucune autre) :

- `Position` : `à jour`, ou `+N` (en avance), `-N` (en retard), `+N/-N` (les deux). Mesurée sur l'amont pour la branche
  courante et pour les branches locales, sur `main` pour les branches distantes. `—` si pas d'amont.
- `Working tree` : `propre`, ou `N modifiés, N non suivis`.
- `Amont` : `ok`, `disparu` (distante supprimée), `aucun` (jamais poussée).
- `Type` : `locale` ou `distante`.
- `Dans main` : `oui`, `PR #N` (fusionnée par sa PR, voir plus haut) ou `non`.
- `État` (worktrees) : `propre`, `N modifiés, N non suivis`, ou `HEAD détachée` (suivi de `, propre` ou du compte).
- Chemins : relatifs au dépôt, `.` pour le dépôt lui-même, `~/…` hors du dépôt.

**Tri** : worktrees, le principal d'abord puis l'ordre alphabétique des chemins ; branches, `main` exclue (et
`origin/HEAD`), locales puis distantes, chacune par ordre alphabétique.

**Règles** :

- Une section sans ligne garde son titre et son en-tête de tableau, avec une unique ligne `| Aucun | | |…` (ou `- Aucun`
  pour `Nettoyable`).
- `Nettoyable` liste, dans l'ordre des tableaux (worktrees, puis branches locales, puis distantes), tout worktree ou
  branche dont `Dans main` vaut `oui` ou `PR #N` et dont le working tree est propre, plus toute branche dont l'amont est
  `disparu` et qui est fusionnée. Pour `PR #N`, la raison est `PR #N fusionnée dans <base de la PR>`. Ne rien supprimer sans mon accord (voir **Nettoyage**).
- Ne jamais lister `main`, `master`, `develop` ni `staging` comme nettoyable.

**Nettoyage** (après le gabarit, seulement si `Nettoyable` liste au moins un élément ; sinon, aucune question) :

1. Me demander quoi supprimer avec l'outil `AskUserQuestion`, en une seule question, `multiSelect: true` :
   - 1 à 4 éléments : une option par élément (libellé : l'élément ; description : la raison). S'il n'y a qu'un élément,
     ajouter l'option `Ne rien nettoyer` (l'outil exige 2 options au moins).
   - Plus de 4 éléments : une option `Tout nettoyer`, puis une option par catégorie présente (`Worktrees`,
     `Branches locales`, `Branches distantes`, au plus 3), dont la description énumère les éléments. S'il n'y a qu'une
     catégorie, les options sont `Tout nettoyer` et `Ne rien nettoyer`.
2. Exécuter seulement les commandes des éléments choisis, rien si aucun ne l'est, dans cet ordre sûr : worktrees
   d'abord (un worktree avant sa branche), puis branches locales, puis distantes. Commandes, sans option de forçage, sauf
   pour une branche `PR #N` :
   - worktree : `git worktree remove <chemin>` (jamais `--force`) ;
   - branche locale : `git branch -d <branche>` (jamais `-D`) ; pour une branche `PR #N`, que `-d` refuse toujours :
     `git branch -D <branche>`, après avoir vérifié avec `git rev-parse <branche>` que son dernier commit est encore le
     `headRefOid` de la PR ;
   - branche distante : `git push origin --delete <branche>` ; pour une branche `PR #N` :
     `git push --force-with-lease=<branche>:<headRefOid> origin --delete <branche>`, qui échoue si elle a bougé.
   Ne jamais supprimer le worktree principal ni le worktree courant, ni `main`, `master`, `develop` ou `staging`. Un worktree au
   working tree non propre n'est jamais supprimé. Si une commande échoue, ne pas réessayer en forçant : noter l'erreur et
   passer à l'élément suivant (en sautant la branche d'un worktree non supprimé).
3. Afficher un court compte rendu, une ligne par élément choisi, sans autre texte :

```
## Nettoyage
- <élément> — supprimé
- <élément> — échec : <message d'erreur>
```
