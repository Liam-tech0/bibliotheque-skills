# Brancher le parcours sur vos outils

Commencez par lire, sans rien écrire : le CRM, ses événements et sa file d'envoi, la messagerie et ses réglages, le dépôt privé, le calendrier. Repérez qui saisit le client, qui l'invite dans son canal, qui présente le travail et qui décide du lancement. Montrez un plan avec les noms de vos vrais outils et responsables, puis exécutez seulement le périmètre autorisé. La production reste en lecture seule tant que ce plan n'est pas validé.

## Fiche d'intégration

| Décision | Donnée à recueillir | Contrôle avant la première livraison |
| --- | --- | --- |
| Départ | Webhook signé de paiement, étape « Gagné », identifiant durable du client | Un paiement rejoué ouvre le même dossier. Une opportunité sans paiement ne déclenche rien côté client |
| Facturation | Montant, devise, référence de la facture existante | Le CRM sait-il garder ces trois champs ? Sinon, le dire et ne rien créer (voir pièges) |
| Accueil | Questionnaire par niche, modèle de message, signature, personne qui invite | Message prêt avant l'invitation, lien propre au client. Une niche non configurée devient une tâche |
| Sources | Identifiants CRM du contact et du projet, réunions autorisées, participants | Un nom seul ne rattache pas un appel. Une réunion ambiguë part en rattachement manuel |
| Messagerie | Espace de travail, canal de chaque client, utilisateur responsable, bot, quatre canaux internes | Identité du jeton vérifiée par l'API (`auth.test` sur Slack), canal privé, appartenance de l'expéditeur, cas du canal renommé |
| Revue | Document, version, message, lien vidéo, destinataire | Envoi avec un identifiant durable. Lecture des pièces et décision autorisées pour ce client et cette version seulement |
| Calendrier | Type de rendez-vous, calendrier effectif du responsable | Durée, propriétaire, lien final |
| Publicité | Compte publicitaire du client, droits du jeton | Création en pause et relecture possibles par l'API. Sinon, intervention manuelle inscrite |

## Les canaux

Quatre canaux internes, en configuration (`canaux_internes`) :

| Clé | Rôle |
| --- | --- |
| `leads` | Prospects à rappeler, pour la personne qui appelle |
| `projets` | Événements des dossiers clients |
| `alertes` | Notifications générales, hors projets et hors prospects |
| `agent` | Commandes et comptes rendus de l'agent |

Plus un canal privé par client. Enregistrez le couple espace de travail et **identifiant** du canal sur la fiche client, jamais son nom : un canal renommé garde sa destination. Les messages au client partent avec le jeton personnel du responsable, les notifications internes avec le bot. Sur un envoi client, une identité personnelle invalide (jeton d'un autre espace de travail, utilisateur absent du canal) **retient l'envoi** avec une alerte interne.

Quand vous réorganisez les canaux, vérifiez aussi le routage **en production** : un CRM en ligne peut garder l'ancienne destination unique des alertes alors que le code de la branche a changé.

## Le worker

Le CRM garde l'état métier. Un worker (VPS, Mac mini ou poste dédié) traite les tâches typées.

| Étape | Écriture durable | Reprise |
| --- | --- | --- |
| Webhook | Événement vérifié, dédupliqué par fournisseur et identifiant, puis tâche liée au client | Accuser réception après persistance. Vérifier que la soumission est complète |
| Prise de tâche | Bail limité, propriétaire, empreinte des entrées, version du dossier | Renouveler le bail. Un worker dépassé ne peut plus publier après réattribution |
| Exécution | Dossier isolé, configuration de la niche, sources datées, retours du client | Monter seulement les ressources nécessaires |
| Livraison | Manifeste : chemin, type, visibilité, version, empreinte SHA-256 de chaque document | Publication CRM et publication Git dédupliquées séparément. Une panne de l'une reprend la destination manquante |
| Revue | Document choisi et décision rattachée à la version | Un brouillon reste distinct de la version approuvée. Une révision n'active jamais rien |
| Notification | Une entrée de file d'envoi par événement et destinataire | Garder le reçu et la raison d'un blocage. Issue réseau incertaine : rapprocher avant de renvoyer |

Le webhook à la soumission se double d'un rattrapage périodique (toutes les 5 à 15 minutes) qui reprend les soumissions manquées, avec les mêmes clés d'idempotence.

## Double publication : CRM et Git privé

Les fichiers autorisés vont dans les documents de la fiche CRM. Leur version partageable va dans un dépôt Git **privé** (le « second cerveau » de l'équipe). Notez empreinte, révision et résultat dans chaque système. Les transcriptions brutes, les coordonnées et les secrets suivent les droits de votre organisation.

Une copie locale par poste se met à jour par un planificateur (launchd, systemd) en **fast-forward uniquement** : une modification locale ou une divergence reste intacte et remonte à l'équipe. Gardez le contrôle anti-fuite du dépôt actif. S'il bloque une synchronisation, retirez le secret de la source au lieu de couper le contrôle. Vérifiez le même commit sur deux postes avant d'annoncer la synchronisation.

## Achats et ressources payantes

Un serveur, un abonnement, un budget : toujours en deux temps. Un `plan` lisible (prix vérifié, projet, plafond mensuel), une approbation humaine, puis une création qui exige l'empreinte du plan approuvé. Sans jeton valide pour le bon projet, rien n'est acheté et le compte rendu le dit.

## Exports Word et PDF

Les documents client se rédigent en Markdown puis s'exportent (pandoc, LibreOffice ou votre outil). Embarquez les polices de la marque dans le Word, ouvrez chaque PDF page par page, contrôlez tableaux et liens. Un outil de conversion introuvable sur le worker peut produire un PDF vide sans erreur visible.

## Variables d'environnement

Les noms attendus sont dans [.env.example](../.env.example). Les scripts de ce dépôt n'en lisent aucune : ils tournent hors ligne. Vos adaptateurs les lisent depuis le coffre de votre organisation.
