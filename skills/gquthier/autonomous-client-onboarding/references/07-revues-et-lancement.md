# Revues client, préparation en brouillon, lancement

Deux revues, une même mécanique. La première porte sur la proposition de campagne, la seconde sur le travail préparé. Seule la validation de la seconde ouvre le rendez-vous de lancement.

## Envoyer une revue

Depuis la fiche projet du CRM, le responsable :

1. choisit le livrable **et sa version** (le document affiché est celui qui sera validé) ;
2. relit le document ;
3. écrit son mot personnel ;
4. colle le lien de sa vidéo (Loom ou autre), facultatif ;
5. envoie dans le canal privé enregistré sur la fiche du client.

Le message part sous l'identité personnelle du responsable. Il contient le document, le mot, la vidéo (lecteur intégré si la messagerie le permet, sinon un lien) et deux boutons : **Je valide** et **Demander des modifications**. L'équipe projet reçoit un résumé et des liens internes dans son canal.

## Recevoir la décision

| Bouton | Formulaire | Effet |
| --- | --- | --- |
| Je valide | Commentaire facultatif | Version acceptée. Proposition : tâche `preparer_brouillon`. Finale : invitation au lancement |
| Demander des modifications | Commentaire obligatoire | Tâche de correction rattachée à la version relue, puis nouvelle version et nouvelle revue |

- Chaque décision vise un triplet client, livrable, version. Elle se donne une fois.
- Le deuxième clic, ou un webhook rejoué, retourne l'état déjà enregistré.
- Un ancien onglet qui vise une version dépassée est refusé et affiche la nouvelle version.
- Deux validations simultanées (téléphone et ordinateur, ou deux personnes chez le client) ne produisent qu'un effet : verrou par client et clé d'idempotence, testés ensemble.
- Le client ne voit que les pièces choisies pour son dossier, jamais un fichier interne.

## Préparer en brouillon

Après la validation de la proposition, l'agent prépare **ce que la version validée décrit, rien de plus** :

- campagne, ensembles et annonces créés **en pause**, sur le compte publicitaire lu sur la fiche du client, puis **relus** chez le fournisseur ;
- le formulaire instantané avec sa logique conditionnelle, par l'API quand elle le permet, sinon livré en spécification avec l'intervention manuelle inscrite pour le responsable ;
- l'agent de setting chargé hors canal ;
- un manifeste `05-annonces/campagne.json` et l'état de chaque objet.

La préparation est refusée si un seul objet n'est pas en pause, **parent compris**. Relisez l'état de la campagne parente après chaque création : un parent réactivé pendant la préparation (par un autre outil, une règle automatique ou un collègue) bloque tout.

Les créations se font par l'API avec un jeton dédié, pas en pilotant l'interface à l'écran.

## Revue finale

Même écran, même formulaire : le travail préparé (annonces, formulaire, réponses de l'agent), tout en pause, avec un mot et une vidéo qui montre ce qui partira après l'accord.

## Une seule invitation au lancement

La validation de la revue finale envoie **une** invitation, dans le canal du client, vers le calendrier de lancement du responsable (20 à 30 minutes). La clé `client:invitation_lancement` ne porte pas de version : même une deuxième revue finale validée plus tard ne renvoie pas d'invitation.

Le rendez-vous sert à présenter le travail, donner ensemble le feu vert et remettre les accès, le suivi des demandes et l'agent selon l'offre. Vérifiez la durée, le propriétaire du calendrier et le lien final avant d'activer l'envoi. Un lien absent est une action à reprendre, pas un message envoyé sans lien.

## Le feu vert

Le feu vert est un geste humain, enregistré avec son auteur et son rôle (`roles.feu_vert` en configuration). Il est refusé :

- avant la validation finale et l'invitation ;
- par un rôle non habilité, l'agent compris ;
- tant qu'une réponse contradictoire du client n'est pas confirmée par écrit.

Le passage des annonces de « pause » à « active », et la première dépense, se font par cette personne dans l'outil publicitaire. Aucun script de ce dépôt n'active quoi que ce soit.

## Messages

Les modèles d'accueil, de revue, d'invitation et de notification interne sont dans [template/messages.md](../template/messages.md).
