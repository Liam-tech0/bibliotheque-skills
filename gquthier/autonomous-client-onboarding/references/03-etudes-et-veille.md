# Études de marché et veille publicitaire

Les deux avancent en parallèle, chacune avec son sous-agent si votre environnement le permet. Les deux s'appuient sur `00-collecte/` et ne citent que des sources datées.

## Trois études de marché · `01-etudes-marche/`

Identifiez le service prioritaire, son prix connu, la zone desservie et la personne qui décide. Pour chaque affirmation qui change une recommandation : la source, sa date, sa portée géographique. Donnez un poids distinct à une observation, une déclaration du client et une hypothèse.

**1. Demande et niveau de conscience** · `01-demande-et-conscience.md`
Indicateurs disponibles dans la zone : statistiques officielles, intention de recherche, offre locale, saisonnalité. Classez les signaux : besoin diffus, problème reconnu, recherche de solutions, comparaison des offres, décision. Si les données restent qualitatives, présentez le niveau dominant comme une hypothèse. Une taille de marché exige un dénominateur défendable, et un chiffre national garde son périmètre. Terminez par une implication pour le message et une pour le parcours.

**2. Concurrence et parcours** · `02-concurrence-et-parcours.md`
Alternatives directes et indirectes de la zone. Pour chaque acteur vérifié : aire de service, prestation, tarifs affichés ou inconnus, promesse, preuves montrées, bouton d'action, chemin vers le rendez-vous. La parole commerciale d'un concurrent ne prouve aucun résultat. Les publicités relèvent de la veille.

**3. Motivations et objections** · `03-motivations-et-objections.md`
Situations qui déclenchent la démarche, résultats recherchés, efforts redoutés, doutes, solutions déjà essayées, mots employés. Chaque citation courte est attribuée à sa source, une paraphrase est signalée comme telle, les particuliers sont anonymisés. Sans matériau local, des hypothèses à vérifier aux premiers échanges, une question pour chacune. Tirez-en des questions de qualification et des réponses pour la FAQ et l'agent de setting.

Chaque rapport s'ouvre sur le constat utile au client et se ferme sur les décisions qu'il permet et les données encore manquantes.

## Veille publicitaire · `02-veille-pub/`

Partez des concurrents cités dans le questionnaire. Sinon, des acteurs qui vendent le même service à la même clientèle, avec l'origine de la sélection. Résolvez la page officielle de chaque enseigne par son site, pour écarter les homonymes.

1. Cherchez dans la Bibliothèque publicitaire Meta (ou une source autorisée). Notez pays, page, période, requête, date de consultation. Fenêtre de 90 jours si l'interface la couvre. Notez les limites : annonces passées, pays, accès aux créations.
2. Pour chaque annonce réellement vue, une ligne de `registre.csv` (colonnes en configuration) : marque, page, identifiant d'annonce, lien permanent, format, dates, statut, angle, extrait d'accroche, bouton, page d'arrivée, média, date de collecte, et une colonne `historique`. Dédupliquez les variantes qui partagent un identifiant.
3. Analysez dans `analyse.md` : accroches, formats, démonstrations, preuves, objections traitées. Classez les angles (besoin, désir, preuve, parti pris, urgence, autre) avec la fréquence et le dénominateur. La durée de diffusion est un indice de persistance, pas de performance : sans chiffres partagés, la performance reste inconnue.
4. Proposez des tests différenciés pour le client : une variable par test, et la source du choix.

**Cas réels à prévoir.**
- Les annonces d'une ancienne page de l'enseigne remontent avec les nouvelles : marquez-les `historique` au lieu de les compter.
- Des annonces hors zone ou impossibles à attribuer avec certitude aux concurrents cités : dites-le, ne les attribuez pas.
- Recherche inaccessible ou vide : un CSV avec ses en-têtes, un constat précis par enseigne, et une comparaison séparée des pages publiques.
- Archivez un média seulement si la source le permet. La publicité d'un tiers reste un document de recherche, jamais un modèle à copier.
