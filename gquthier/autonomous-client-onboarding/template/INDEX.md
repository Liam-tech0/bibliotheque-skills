# Dossier d'onboarding · {{nom_public}}

Client `{{client}}` · niche : {{niche}} · collecte lue le {{date}} · révision {{revision}}

Ce fichier est la porte d'entrée du dossier. Il dit ce qui est prêt à relire, ce qui est prêt à utiliser en local et ce qui attend encore une décision du client. Les liens sont relatifs.

## État

| Étape | Livrable | État | Version | Décision attendue |
| --- | --- | --- | --- | --- |
| 0. Collecte | [État des réponses](00-collecte/etat-des-reponses.md) · [À confirmer](00-collecte/a-confirmer.md) | préparé | r{{revision}} | {{contradictions}} contradiction(s), {{manquants}} réponse(s) manquante(s) |
| 1. Marché | [01-etudes-marche/](01-etudes-marche/) | [À REMPLIR] | | |
| 2. Veille pub | [02-veille-pub/](02-veille-pub/) | [À REMPLIR] | | |
| 2b. Offre | [02b-offre/](02b-offre/) | [À REMPLIR] | | |
| 3. Proposition | [03-proposition/](03-proposition/) | [À REMPLIR] | | |
| 4. VSL | [Décision](04-vsl/decision.md) | [À REMPLIR] | | |
| 5. Annonces | [05-annonces/](05-annonces/) | [À REMPLIR] | | |
| 6. Setting | [06-setting/](06-setting/) | [À REMPLIR] | | |

États possibles : `préparé` (le fichier existe), `testé en local` (fournisseurs simulés), `déployé`, `observé` (constaté sur un vrai événement). Ne jamais écrire un état supérieur à ce qui a été constaté.

## Hypothèses utilisées

[À REMPLIR] Chaque hypothèse, sa source, et ce qui change si elle tombe.

## Points à confirmer avec le client

[À REMPLIR] Repris de `00-collecte/a-confirmer.md` : responsable, échéance, effet sur la suite. Rien de ce qui figure ici n'est diffusé.

## Résultats des tests

[À REMPLIR] Commandes lancées et résultat : `check_dossier.py`, rejeu des scénarios de l'agent de setting.

## Fichiers internes, à ne jamais envoyer au client

`00-collecte/`, `02b-offre/offre-diagnostic.md`, `06-setting/faits.json` (faits internes compris), toute note de prix entre l'agence et le client.
