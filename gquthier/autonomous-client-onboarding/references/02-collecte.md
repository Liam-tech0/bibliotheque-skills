# La collecte : questionnaire de la niche et appels

Tout part de la réponse réelle au questionnaire, même incomplète, et des transcriptions des appels de vente et d'onboarding de ce client. `scripts/init_client.py` fait la partie mécanique. Le jugement reste à l'agent.

## Un questionnaire par niche

La configuration contient un tronc commun et des questions propres à chaque niche (`config/onboarding.example.json` : paysagistes et salles de sport, fictifs). Chaque question a un identifiant stable, une section, un libellé, un type, son caractère obligatoire et, si besoin, une condition d'affichage.

| Bloc | Ce qui nourrit la suite |
| --- | --- |
| Identité | Nom affiché dans les annonces, service à mettre en avant, communes ou rayon, registre (vous ou tu) |
| Offre au public | Prestation réellement disponible, premier rendez-vous et ses conditions, tarif annonçable, preuves et droits sur les visuels |
| Public | Meilleurs clients, hésitations, concurrents comparés |
| Acquisition | Budget publicitaire envisagé, capacité de rendez-vous par semaine, saisonnalité |
| Traitement des demandes | Lien de réservation, personne qui rappelle et quand |
| Pièces | Logo, photos, avec ce qu'on a le droit d'en faire |

Le contrat entre l'agence et le client n'est pas l'offre du client à son public. Le budget et la rémunération de l'agence ne passent jamais dans une annonce ni dans une réponse de l'agent.

## Normaliser sans rien perdre

Pour chaque question : identifiant, section, libellé, valeur originale (y compris un « Non »), valeur normalisée, source, statut.

| Statut | Sens |
| --- | --- |
| `repondu` | Valeur présente, dans le questionnaire ou dans un appel rattaché |
| `a_completer` | Obligatoire et vide |
| `vide_facultatif` | Facultatif et vide |
| `masque` | Caché par la logique conditionnelle. Ce n'est pas une question en attente |
| `fichier_indisponible` | Fichier annoncé mais pas accessible |
| `contradiction` | Deux sources disent deux choses différentes |

Gardez les deux mesures d'avancement : le pourcentage affiché par l'outil de formulaire et le nombre de champs réellement remplis. Un pourcentage ne permet pas de déduire l'autre.

Les réponses sans libellé vont dans « champs supplémentaires ». Une remarque libre du client y est souvent précieuse.

## Les appels

- Rattachez une transcription par l'identifiant du client dans le CRM (ou de la réunion liée à sa fiche). **Un nom seul ne suffit jamais** : un homonyme fait fuiter un dossier dans un autre. Un appel ambigu part en « à rattacher » pour un humain.
- Une déclaration d'appel complète une réponse vide, avec sa source.
- Une déclaration qui contredit une réponse crée une contradiction, visible avec ses deux sources et son responsable.
- Un appel qui arrive après la production ouvre une nouvelle révision, avec ce qu'elle change. La décision déjà prise par le client reste attachée à sa version.

## Contradictions

Le cas typique : le questionnaire dit que le premier rendez-vous est offert, l'appel de vente dit qu'il est facturé puis déduit. Tant que le client n'a pas confirmé par écrit :

- les annonces et la proposition emploient une formulation neutre (« visite conseil », sans « gratuite ») ;
- le fait est `a_valider` dans la base de l'agent de setting, qui répond « je fais confirmer » au lieu d'affirmer ;
- `check_dossier.py --etape diffusion` bloque ;
- la question au client part avec la revue de la proposition.

La réponse se note dans `00-collecte/resolutions.json` :

```json
{"premier_rdv_offert": {"valeur": "Facturée, déduite du devis signé", "source": "réponse écrite du client dans son canal", "date": "2026-01-20"}}
```

## Public ou interne

Pour chaque fait destiné à l'agent ou aux annonces : une référence de source, sa portée, et si le client autorise l'usage public. Une déclaration peut être exacte sans être publiable. Les dépenses, accords, coordonnées personnelles de l'équipe et propos d'autres prospects restent internes. Dans un secteur de santé, la voix du prospect est un besoin déclaré, jamais une preuve d'efficacité.

Ne recopiez jamais dans un livrable un lien signé, un lien de questionnaire à jeton, une clé ou une invitation qui donne accès à la fiche. `check_dossier.py` cherche ces motifs dans tout le dossier.
