# Offre, proposition de campagne, décision VSL

## Analyse de l'offre · `02b-offre/`

Après les études et la veille. On travaille l'offre que le client fait à **son** public. Le forfait que l'agence facture au client n'y figure jamais.

| Phase | À consigner |
| --- | --- |
| Diagnostic | L'offre actuelle, la marge ou la capacité si connues, le problème que l'acheteur veut résoudre, ses alternatives, les contraintes qui limitent vraiment l'acquisition |
| Valeur perçue | Résultat recherché, confiance dans l'issue, délai, effort perçu. Chaque appréciation s'appuie sur un fait client ou une source. Le frein le plus décisif, et une différence observable dans le service |
| Prix et modèle | Tarif public, conditions internes, hypothèse de test, budget média, revenus espérés. Hypothèses écrites si l'on simule un coût par rendez-vous |
| Renforcement | Améliorations livrables : explication du premier rendez-vous, dossier préparatoire, confirmation pratique, suivi inclus. Coût, responsable, capacité. Une contrainte de disponibilité est datée avant d'être utilisée |
| Adaptation | Bénéfice, vocabulaire et format confrontés au niveau de conscience, aux alternatives et aux objections. Les promesses impossibles à étayer sont écartées |
| Variantes | Au moins trois angles : public, objection traitée, preuve mobilisable, bouton, signal à mesurer |

Deux fichiers. `offre-diagnostic.md` (interne) justifie chaque changement avant/après. `offre-reconstruite.md` donne la formulation courte, la prestation réellement disponible, ce qu'elle implique pour la personne, les modalités publiques et les trois variantes. Chaque élément porte un statut : **diffusable**, **à valider**, **interne**, avec son fondement. Seuls les éléments diffusables, ou explicitement marqués brouillon, passent aux étapes de rédaction. Une hypothèse de garantie, de résultat ou de remise ne devient jamais un argument par répétition.

## Proposition de campagne · `03-proposition/`

Le document que le client relit et valide. Modèle : [template/proposition-campagne.md](../template/proposition-campagne.md).

**Première page, en langage client** : la cible locale, l'offre annoncée, le trajet du prospect jusqu'au rappel, et la décision attendue de lui.

1. **Brief et objectif de test.** Métier, zone, service, audience, angle, point de conversion et raison du choix. Période d'observation, budget autorisé ou à confirmer, personne qui traite les demandes. Une cible de coût ou de volume montre son hypothèse. Dépense média et rémunération de l'agence sont distinctes, et la seconde n'a rien à faire dans ce document s'il est montré au-delà du dirigeant.
2. **Parcours et qualification.** Pour un formulaire instantané : introduction, chaque question avec son type et ses réponses, la logique d'orientation, le texte de fin, l'action suivante. Des critères que le client peut utiliser et que le prospect comprend. Où la personne accepte un rappel ou l'usage de son numéro. La correspondance entre les réponses du formulaire et la première question de l'agent de setting. Pour un parcours VSL : rôle, emplacement, bouton et prochain pas de la vidéo.
3. **Organisation des campagnes.** Objectif, zone, budget quotidien proposé, nombre d'ensembles, audiences, angles. Départ conseillé pour un petit budget : une campagne consolidée, jusqu'à deux ensembles de test, cinq à dix concepts. Moins si la capacité l'exige. Chaque ensemble supplémentaire a sa question de test.
4. **Pour chaque angle** : l'annonce prévue, la promesse qu'elle tient, la preuve disponible. **Pour chaque branche du formulaire** : un exemple de réponse, la destination, la consigne de l'agent.
5. **Mesure.** De la demande au rendez-vous tenu et à son issue : pour chaque indicateur, le dénominateur, la source du comptage, le responsable, le moment de lecture.
6. **Ce qui fait passer de la proposition au lancement** : la liste des décisions du client.

Livrez une version datée, son export Word ou PDF, et une trame de vidéo de deux minutes ([template/messages.md](../template/messages.md)). Un refus revient avec les corrections, un accord peut porter des remarques. Chaque retour est consigné avec sa version, et seule la campagne de la version validée est préparée.

Une proposition de prix ou de promesse reste interne jusqu'à sa validation. Un budget non confirmé permet de décrire un test, pas de fixer une dépense. Un parcours commercial inconnu : comparez-le aux contraintes du formulaire et écrivez sous une hypothèse explicite et réversible.

## Décision VSL · `04-vsl/`

Toujours une décision écrite dans `decision.md` ([modèle](../template/decision-vsl.md)) :

```text
Décision : non
Raison : parcours par formulaire instantané et rappel du gérant ; la visite conseil fait le travail d'explication.
Effet : aucune vidéo à tourner ; les scripts face caméra des annonces portent l'explication du déroulé.
```

Si la vidéo est retenue (`Décision : oui`), écrivez `strategy.md` puis `script-v1.md` :

- **Stratégie** : public, situation qui motive la recherche, croyance à éclaircir, bénéfice compréhensible, mécanisme réel, preuves disponibles, objectif de la vidéo.
- **Script en cinq parties** : une situation concrète et ce que la vidéo va permettre de comprendre ; le déroulé de la prestation et sa différence avec le chemin habituel ; les objections tirées des sources (reconnaître, clarifier, répondre, appuyer ; prix, modalités et garanties ici s'ils sont publiables ; trois au moins en format court, six en format long) ; une seule action et une question de personnalisation facile, cohérente avec le formulaire ; les preuves autorisées pour finir. Une visite des lieux ou le déroulé filmé remplace des témoignages chiffrés qui manquent.
- Durée : trois à cinq minutes en format conseil, huit à douze en version narrative longue, moins pour un commerce local.
- Distinguez voix, texte à l'écran, durée estimée et indications de tournage. Une preuve encore à obtenir reste une note de production, jamais une phrase de voix off.
- Avant de livrer : lecture à voix haute, **lien final ouvert et suivi jusqu'au bout**, accord avec la première réponse de l'agent de setting. Une adresse affichée dans la vidéo qui mène à une page dont l'offre diffère, ou un formulaire de réservation qui reste blanc, suffit à interdire toute publicité vers cette vidéo.

Pour une VSL complète et filmable, le skill [autonomous-vsl-script](https://github.com/gquthier/autonomous-vsl-script) prend le relais.
