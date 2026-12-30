# Recette et verdict

## Avec deux clients fictifs

Avant le premier vrai client, provoquez ces cas contre vos vraies intégrations, sur des dossiers fictifs, envois au client désactivés.

| Scénario | Résultat à constater |
| --- | --- |
| Paiement rejoué, deux personnes passent la même opportunité en « Gagné » | Une fiche, un canal, un accueil, aucune facture créée |
| « Gagné » avant le paiement | Canal en attente et alerte, puis ouverture à l'arrivée du paiement |
| Paiement sans référence de facture | Mail de bienvenue retenu, alerte, aucune facture créée |
| Le client rejoint son canal | Arrivée notée, aucun compte |
| Niche absente | Canal créé, aucun questionnaire, tâche pour l'équipe |
| Questionnaire partiel puis soumis | Aucune production avant la soumission |
| Appel sans identifiant client | Rattachement manuel demandé, rien d'importé |
| Appel tardif après la production | Nouvelle révision, la décision précédente reste sur sa version |
| Panne Git après la publication CRM | Reprise de Git seul, sans recopier dans le CRM |
| Homonymes, canal renommé, jeton d'un autre espace de travail | Envoi au canal lié, ou retenue avec un motif. Aucune fuite entre clients |
| Refus sans commentaire, ancien onglet, double clic | Commentaire exigé, version périmée refusée, état identique au rejeu |
| Préparation avec un parent actif | Préparation refusée |
| Deux validations finales simultanées puis rejeu du webhook | Une invitation |
| Feu vert par l'agent, ou avec une contradiction ouverte | Refusé |
| Copie Git locale modifiée sur un poste | Fichiers intacts, divergence signalée |

## Hors ligne, avec ce dépôt

```bash
# La logique de référence sur les événements d'exemple, puis la trace vérifiée
python3 -I scripts/flow.py --events assets/example-events.json --trace /tmp/trace.json
python3 -I scripts/check_trace.py /tmp/trace.json --rapport

# Relancer avec un état persistant : aucun effet nouveau au deuxième passage
python3 -I scripts/flow.py --events assets/example-events.json --state /tmp/etat.json
python3 -I scripts/flow.py --events assets/example-events.json --state /tmp/etat.json

# Les tests
python3 -m unittest discover -s tests -v
```

## Vérifier une trace de vos vrais systèmes

Exportez les effets réellement observés (CRM, messagerie, calendrier, outil publicitaire) au format de `assets/example-trace.json` :

```json
{
  "workspace": "agence-demo",
  "roles_feu_vert": ["responsable_projet", "direction"],
  "clients": {"paysages-martin": {"canal": "<identifiant du canal>", "expediteur": "<responsable>"}},
  "effets": [
    {"cle": "paysages-martin:accueil", "type": "accueil", "client": "paysages-martin", "statut": "execute",
     "recu": "<identifiant du message chez le fournisseur>", "canal": "<identifiant du canal>", "expediteur": "<responsable>"}
  ]
}
```

`check_trace.py` refuse la trace au premier effet qui viole une règle. Un effet `execute` sans reçu est refusé. Les rejeux de requêtes peuvent être nombreux, une livraison réussie ne produit qu'un effet et qu'un reçu.

## Le verdict

Le compte rendu final classe chaque composant dans la colonne la plus basse qu'il atteint vraiment :

| Composant | Préparé | Testé en local | Déployé | Observé sur un vrai événement |
| --- | --- | --- | --- | --- |
| « Gagné » → canal + accueil | | | | |
| Questionnaire → tâche agent | | | | |
| Dossier → CRM + Git | | | | |
| Revue proposition | | | | |
| Préparation en pause | | | | |
| Revue finale → invitation | | | | |
| Agent de setting (hors canal) | | | | |

Puis une phrase de verdict, et la liste des blocages avec leur propriétaire. Exemple de phrase honnête : « testé de bout en bout en local, pas prêt à accueillir un client automatiquement : il manque l'accès en écriture au dépôt du CRM, le serveur du worker et le compte de messagerie du responsable ».
