# Les pièges rencontrés

Tout ce qui suit est arrivé le jour où ce workflow a tourné de bout en bout sur un vrai client, puis dans l'audit du soir. Les noms et les chiffres ont été retirés, les leçons sont restées.

## Le passage « Gagné » rejoué

Deux personnes ont déplacé la même opportunité vers « Gagné », et le webhook de paiement a été reçu deux fois. Sans clé d'idempotence, on obtient deux canaux, deux messages d'accueil et deux factures.

**Ce qu'on en a tiré** : chaque effet porte une clé (`client:canal`, `client:accueil`...). Le premier événement crée, les suivants retrouvent. L'ordre ne compte pas non plus : « Gagné » avant le paiement met le canal en attente, le paiement arrivé l'ouvre. Testé dans `tests/` et visible dans `assets/example-events.json`.

## Deux validations simultanées

Le client valide la revue finale depuis son téléphone pendant qu'un associé clique sur ordinateur. Deux requêtes, au même moment, sur la même version.

**Ce qu'on en a tiré** : un verrou par client autour du traitement, et une clé d'invitation **sans version** (`client:invitation_lancement`). Résultat attendu et testé avec deux fils d'exécution concurrents : une seule invitation, dans le bon canal. Rejouez aussi le webhook après coup.

## Un compte créé à l'arrivée dans le canal

Le CRM créait automatiquement un compte client dès que la personne rejoignait le canal de messagerie. Ce n'était voulu par personne, et c'est un accès de plus à gérer.

**Ce qu'on en a tiré** : l'arrivée est notée, rien d'autre. Le réglage a été coupé en production et vérifié **après redémarrage** du service : un réglage changé à chaud peut revenir au déploiement suivant.

## La facture en double

Le paiement du client était déjà enregistré (virement à la signature, facture déjà émise). Le CRM gardait la date et le moyen de paiement, mais ni montant obligatoire, ni devise, ni référence de facture. Créer une facture « pour avoir un lien à mettre dans le mail de bienvenue » aurait fait un doublon comptable.

**Ce qu'on en a tiré** : jamais de facture créée quand un paiement est enregistré. Le mail de bienvenue qui doit porter le lien de facture est **retenu** tant que la référence de la facture existante n'est pas rattachée, avec une alerte. Et le constat remonte : le CRM doit garder montant, devise et référence.

## « Testé » n'est pas « en service »

Le premier compte rendu disait que tout marchait. L'audit du soir a séparé : préparé (le fichier ou le code existe), testé en local avec des fournisseurs simulés, déployé, observé sur un vrai événement. Verdict honnête : testé de bout en bout, mais pas prêt à accueillir un client automatiquement, faute d'accès en écriture au dépôt du CRM, de serveur acheté pour le worker et de compte de messagerie du responsable connecté. L'agent a reconnu que sa première vérification « était trop affirmative ».

**Ce qu'on en a tiré** : chaque effet de la trace porte un statut (`prepare`, `simule`, `retenu`, `execute`, `observe`), et `check_trace.py --rapport` les compte. « Exécuté » exige un reçu du fournisseur. Le compte rendu final reprend ce tableau, composant par composant.

## Les navigateurs headless tués par macOS

Pour tester les clics de validation et la lecture de la vidéo, Chromium, Chrome et WebKit en mode headless ont été tués par le système (codes de sortie 141 et 134), et Docker n'était pas disponible sur le poste.

**Ce qu'on en a tiré** : tester les routes HTTP directement (envoi d'une décision, rejeu, version périmée) contre une base jetable, puis rejouer à la main un refus dans un vrai navigateur visible sur un dossier fictif. Ce qui n'a pas pu être cliqué est écrit « jamais testé en navigateur », pas « testé ». Le même système a refusé de lancer la synchronisation périodique depuis la session de l'agent : installez le planificateur depuis la session de l'utilisateur et vérifiez qu'il tourne.

## Les réponses contradictoires du client

Le questionnaire disait le premier rendez-vous offert, l'appel de vente disait l'inverse. Les annonces auraient pu promettre une gratuité que le client ne pratique pas.

**Ce qu'on en a tiré** : la contradiction est détectée à la collecte, les textes emploient une formulation neutre, l'agent de setting répond qu'il fait confirmer, et le feu vert est refusé tant que la réponse écrite du client n'est pas notée. Même traitement pour le nom public, la zone, le budget, le tarif et les droits sur les visuels : à confirmer avant diffusion.

## Rien n'est diffusé sans feu vert

Tout a été préparé ce jour-là, rien n'a été diffusé, et c'était le bon résultat. Une campagne parente réactivée pendant la préparation a bloqué la confirmation : elle doit rester en pause comme le reste.

**Ce qu'on en a tiré** : objets créés en pause et relus, parent compris. Aucun script n'active. Le feu vert est un geste humain, d'un rôle habilité, pendant ou après le rendez-vous de lancement.

## Une destination de vidéo qui contredit l'offre

Lors du même audit, une vidéo de vente affichait une adresse qui menait à une page dont l'offre différait de celle annoncée dans la vidéo, et le formulaire de réservation restait blanc au test.

**Ce qu'on en a tiré** : avant toute publicité, ouvrez chaque lien final et faites une réservation de bout en bout. Une destination incohérente interdit la diffusion vers cette vidéo.

## Les autres

- **Le jeton partagé venait d'un autre espace de travail.** Vérifiez l'identité de chaque jeton par l'API avant d'activer les envois au client. Un jeton mal placé se révoque.
- **Le CRM en ligne gardait l'ancien routage des alertes** alors que les canaux venaient d'être réorganisés. L'audit vérifie la configuration en production, pas seulement le code.
- **La synchronisation du dépôt privé s'est arrêtée** sur une clé détectée dans une copie de page web. On a retiré la clé de la source, pas le contrôle.
- **Le PDF vide.** Le worker ne trouvait pas l'outil de conversion PDF et produisait des fichiers illisibles sans erreur. Ouvrez chaque export.
- **Des échecs de tests existaient déjà** sur la version de référence. Lancez la suite sur la référence avant de juger un patch, et listez les échecs identiques des deux côtés.
- **Un test de date a cassé au passage de minuit.** Injectez l'horloge (`common.today(clock)`) au lieu de lire la date du système dans la logique.
- **Pas d'accès en écriture au dépôt du CRM.** Le patch est resté local, avec un export de secours (patch ou bundle Git). Le compte rendu dit exactement quelle partie est en production : ce soir-là, un seul réglage.
- **Le moteur d'agent n'a pas pu tourner sur le poste** (préférences système administrées). La commande de question sur un dossier a été testée avec un modèle simulé seulement. Testez le parcours complet sur la machine qui servira.
- **Les annonces d'une ancienne page** remontaient dans la veille avec celles de la nouvelle. Marquez-les historiques.
- **Le formulaire conditionnel** n'a pu être livré qu'en spécification. L'intervention restante est inscrite pour le responsable, au lieu d'être pilotée à l'écran.
