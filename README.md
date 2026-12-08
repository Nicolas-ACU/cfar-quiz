# CFAR Quiz

Application de quiz pour les engagés du CFAR : gestion des risques et recommandations SFAR, SRLF et HAS, SSP, flash sécurité patient, aides cognitives CAMR, Debriefings CFAR.

Auteur : Nicolas BLANCHARD pour le CFAR. Contact : contact@cfar.org

Questions vérifiées sur leurs textes de référence et validées par le comité du CFAR. Aucune donnée personnelle n'est collectée : les résultats restent dans le navigateur de chaque engagé.

## Contenu du dépôt

| Fichier | Rôle |
| --- | --- |
| `index.html` | L'application complète (un seul fichier). |
| `version.json` | Numéro de la version en ligne. L'appli le consulte pour proposer « Nouvelle version disponible ». |
| `contributeurs.json` | Pseudonymes déjà attribués, pour éviter les doublons. |
| `.nojekyll` | Demande à GitHub Pages de servir les fichiers tels quels. |

## Publier une mise à jour

1. Remplacer `index.html` par la nouvelle version.
2. Dans `version.json`, mettre le même numéro que celui affiché dans l'appli (ex. `{"v":"0.11.3","date":"2026-12-09"}`).
3. Valider (« Commit changes »). La mise en ligne prend 1 à 10 minutes.

Toujours mettre à jour les deux fichiers ensemble.

## Enregistrer un contributeur

À la première proposition ou au premier signalement d'un engagé, ajouter son pseudonyme et son code (les 4 caractères après `#` dans le message reçu) :

```json
[
  {"p": "Morphee_84", "c": "7K2Q", "depuis": "2026-12-08"}
]
```

L'appli refuse alors ce pseudonyme à tout autre appareil.
