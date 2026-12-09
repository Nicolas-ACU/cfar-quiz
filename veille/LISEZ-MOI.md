# Veille des RFE et RPP de la SFAR

Chaque lundi matin, GitHub relève la liste des fiches RFE et RPP publiées sur sfar.org et la compare à la semaine précédente.

- **Rien de nouveau** : une ligne s'ajoute à `journal.md`.
- **Fiche nouvelle, modifiée ou retirée** : GitHub ouvre une alerte (onglet *Issues*) et vous envoie un courriel. L'alerte indique les textes et les questions du quiz concernés.
- **La SFAR ne répond pas** : GitHub vous prévient que la tâche a échoué ; le relevé précédent est conservé.

| Fichier | Rôle |
| --- | --- |
| `veille_sfar.py` | Le programme de relevé. |
| `quiz-textes.json` | Les textes de référence du quiz et leur nombre de questions (mis à jour avec chaque version de l'appli). |
| `sfar-fiches.json` | Le dernier relevé (créé au premier lancement). |
| `journal.md` | L'historique des relevés. |

Lancer un relevé à la main : onglet **Actions** → **Veille SFAR** → **Run workflow**.
