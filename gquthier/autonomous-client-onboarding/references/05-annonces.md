# Le pack d'annonces · `05-annonces/`

Lisez la collecte, l'offre avec ses statuts, les études, la veille, la proposition retenue et le script si une VSL est dans le parcours. Relevez le vocabulaire du public, les modalités confirmées, les visuels dont le client dispose réellement. Une offre trop vague ou un bouton qui promet une action indisponible se corrige en amont, pas dans l'annonce.

## Trois angles

Trois préoccupations distinctes. Pour chacun : le besoin ou la preuve source, ce qui peut être montré à l'image, l'hypothèse testée. On peut partir d'une démonstration, du déroulé du premier rendez-vous ou d'une objection récurrente. Un angle sans fait diffusable pour le soutenir est écarté.

Exemple fictif, un paysagiste :

| Angle | Source | À l'image | Hypothèse testée |
| --- | --- | --- | --- |
| « Un jardin qu'on n'entretient plus le week-end » | Objection « je n'ai pas le temps » dans l'étude 3 | Avant/après d'un chantier autorisé | Le gain de temps attire plus que l'esthétique |
| « La visite conseil, ce qui s'y passe » | Déroulé du questionnaire | Le gérant sur place, croquis en main | Expliquer le premier rendez-vous lève la peur du devis |
| « Un budget tenu, écrit avant le premier coup de pelle » | Peur du dépassement (questionnaire) | Un devis détaillé flouté | La transparence sur le prix rassure plus qu'une remise |

## Ce que contient le pack

| Livrable | Contenu |
| --- | --- |
| Scripts face caméra | Un par angle en 30, 60 et 90 secondes, soit neuf. Accroche prononçable dans les trois premières secondes, une seule idée, un seul bouton. Lus à voix haute pour la durée |
| Textes | Par angle : texte principal court, moyen et long, titre, description |
| Concepts d'images fixes | Pour les créations retenues dans la proposition : texte sur image, visuel disponible ou à produire, légende. Une image générée reste une illustration, jamais une fausse réalisation |
| Formulaire | Le formulaire instantané de rappel : introduction, questions, branches, texte de fin, consentement au rappel |
| Plan de suivi | De la demande au rendez-vous tenu : qui lit quoi, quand |
| `campagne.json` | Le manifeste de ce qui sera préparé en brouillon : objets, statuts (tous `PAUSED`), formulaire, interventions manuelles restantes |

Nommez chaque fichier par angle, format et version (`entretien-60s-v2.md`) pour relier chaque demande au test qui l'a produite.

## Règles

- Le client parle à ses propres clients : sa voix, sa zone, les règles publicitaires de son secteur. Les promesses de l'agence ne deviennent jamais les siennes.
- Aucune caractéristique personnelle ou médicale attribuée au lecteur (« Vous souffrez de... »).
- Un témoignage, un avant/après, un prix ou une garantie exige une autorisation et un justificatif. L'argument hypothétique reste dans les notes internes.
- Un fait encore contradictoire (gratuité, délai, zone) s'écrit de façon neutre jusqu'à la confirmation écrite du client.
- Avant de livrer, suivez chaque bouton jusqu'au bout : la page, le formulaire, la première réponse de l'agent. Prix, disponibilité et déroulé doivent dire la même chose partout.

## Exemple de `campagne.json` (fictif)

```json
{
  "version_proposition": 2,
  "objets": [
    {"type": "campagne", "nom": "Paysages Martin · test", "statut": "PAUSED"},
    {"type": "ensemble", "nom": "Valbourg 25 km · large", "statut": "PAUSED"},
    {"type": "annonce", "nom": "entretien-30s-v1", "statut": "PAUSED"}
  ],
  "formulaire": "specification",
  "interventions_manuelles": ["Logique conditionnelle du formulaire à régler dans l'outil publicitaire"]
}
```

`formulaire` vaut `api` quand l'outil publicitaire permet de créer et relire la logique conditionnelle par son API, `specification` sinon. Dans ce cas l'intervention restante apparaît au responsable.
