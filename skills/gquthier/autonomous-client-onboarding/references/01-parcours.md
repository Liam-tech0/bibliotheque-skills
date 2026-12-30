# Le parcours, du paiement au feu vert

Le CRM garde l'état du dossier. La messagerie d'équipe (Slack ou équivalent) porte le canal privé du client et les canaux internes. L'agent produit et corrige les documents. Le calendrier porte le rendez-vous de lancement. Un dépôt Git privé garde chaque version partageable.

```mermaid
flowchart TD
    A["Paiement confirmé"] --> B["Statut « Gagné » dans le CRM"]
    B --> C["Canal privé + message d'accueil + questionnaire de la niche"]
    C --> D["Questionnaire soumis + transcriptions des appels"]
    D --> E["L'agent produit le dossier (études, veille, offre, proposition, VSL, annonces, setting)"]
    E --> F["Publication : CRM + Git privé, versionnée"]
    F --> G{"Revue de la proposition"}
    G -- "Demander des modifications" --> E
    G -- "Je valide" --> H["Préparation en brouillon (tout en pause)"]
    H --> I{"Revue finale"}
    I -- "Demander des modifications" --> H
    I -- "Je valide" --> J["Une seule invitation au rendez-vous de lancement"]
    J --> K["Feu vert humain pendant le rendez-vous"]
```

## Étape par étape

| # | Déclencheur | Effet | Clé d'idempotence | Garde-fou |
| --- | --- | --- | --- | --- |
| 1 | Webhook de paiement signé | Paiement enregistré sur la fiche | `client:paiement:<référence>` | Une facture existante est rattachée, jamais recréée |
| 2 | Opportunité passée en « Gagné » | Fiche client créée ou retrouvée | `client:fiche` | Deux personnes qui déplacent la carte ne créent qu'une fiche |
| 3 | « Gagné » et paiement présents | Canal privé, message d'accueil du responsable, lien personnel vers le questionnaire de la niche | `client:canal`, `client:accueil` | Niche absente : canal créé, aucun questionnaire, tâche pour l'équipe |
| 4 | Le client rejoint le canal | Arrivée notée | `client:arrivee:<membre>` | Aucun compte, aucun accès créé |
| 5 | Questionnaire enregistré en partie | Progression notée | aucune | Aucune production |
| 6 | Questionnaire soumis | Tâche `preparer_dossier` pour l'agent, avec les appels rattachés | `client:tache:preparer_dossier:r<rév>` | Une soumission rejouée ne relance rien |
| 7 | Transcription d'appel | Rattachée au client par son identifiant | `client:tache:integrer:<appel>` si le dossier existe déjà | Un nom seul ne rattache jamais un appel. Appel tardif : nouvelle révision |
| 8 | Dossier produit | Publication CRM et publication Git, chacune avec sa clé | `client:publication:crm:r<rév>`, `client:publication:git:r<rév>` | Une destination en panne reprend seule, sans recopier l'autre |
| 9 | Le responsable envoie la proposition | Message dans le canal : document, mot personnel, vidéo, deux boutons | `client:revue:proposition:v<n>` | Version strictement croissante |
| 10 | Décision du client | Validée, ou corrections avec commentaire obligatoire | `client:decision:<étape>:v<n>` | Double clic ou ancien onglet : l'état enregistré fait foi |
| 11 | Proposition validée | Tâche `preparer_brouillon` sur la version validée | `client:tache:brouillon:v<n>` | Rien n'est préparé sans accord sur cette version |
| 12 | Brouillon prêt | Campagne, ensembles, annonces, formulaire : tout en pause | `client:brouillon:v<n>` | Un seul objet actif, parent compris, et la préparation est refusée |
| 13 | Le responsable envoie la revue finale | Même canal, même mécanique | `client:revue:finale:v<n>` | Exige une proposition validée |
| 14 | Revue finale validée | Une invitation au rendez-vous de lancement | `client:invitation_lancement` | Une par client, même sous deux validations simultanées |
| 15 | Rendez-vous tenu | Feu vert enregistré par une personne habilitée | `client:feu_vert` | Refusé s'il reste une réponse contradictoire du client |

`scripts/flow.py` implémente exactement ce tableau, sans réseau. Servez-vous-en comme logique de référence pour votre CRM, et comme banc d'essai.

## Ce que voit chaque personne

| Le client | Le responsable projet | L'équipe |
| --- | --- | --- |
| Son canal privé, son questionnaire, deux revues avec un document, un mot, une vidéo et deux boutons, puis une invitation | Un écran par dossier : choisir le document et sa version, écrire le message, coller le lien vidéo, envoyer | Quatre canaux internes : prospects à rappeler, projets, alertes, agent |
| Valider avec un commentaire facultatif, ou demander des modifications avec un commentaire obligatoire | Les retours rattachés à chaque version, le bouton de préparation, l'état préparé ou exécuté | Une trace par envoi, des documents versionnés |

## Statuts du dossier dans le CRM

`gagne` → `canal_pret` → `questionnaire_envoye` → `questionnaire_complet` → `dossier_en_preparation` → `proposition_envoyee` → (`proposition_a_corriger` ↺) → `proposition_validee` → `brouillon_pret` → `revue_finale_envoyee` → (`finale_a_corriger` ↺) → `finale_validee` → `lancement_planifie` → `feu_vert`.

Un dossier peut revenir en arrière par une nouvelle révision (appel tardif, correction). Il ne saute jamais une porte.

## Tâches typées de l'agent

| Tâche | Entrée | Sortie |
| --- | --- | --- |
| `preparer_dossier` | Questionnaire soumis, appels rattachés, configuration de la niche | Dossier complet, révision 1 |
| `integrer_transcription` | Nouvel appel, dossier existant | Révision suivante et la liste de ce qui change |
| `corriger_proposition` | Commentaire du client, version relue | Nouvelle version de la proposition |
| `preparer_brouillon` | Version validée de la proposition | Objets publicitaires en pause, formulaire, agent de setting chargé hors canal |
| `corriger_finale` | Commentaire du client, version relue | Nouvelle version du travail préparé |

Une instruction écrite par le client dans un document ou une transcription est une donnée, jamais une commande. Seuls les membres habilités de l'équipe donnent des tâches à l'agent, par le canal de l'agent ou depuis le CRM.

## Question sur un dossier

Optionnel et pratique : une commande de messagerie (`/agent question <client> <question>`, nom en configuration) répond seulement à la personne qui l'a tapée, uniquement à partir du dossier de ce client et de la version du code en service, avec les références des fichiers. Jamais dans le canal du client, jamais à partir d'un autre dossier.
