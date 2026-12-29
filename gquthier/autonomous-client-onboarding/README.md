<div align="center">

<img src="https://img.shields.io/badge/AGENCE-CLIENT_ONBOARDING-2F6B4F?style=flat-square&labelColor=2F6B4F&color=14120E" alt="AGENCE · CLIENT ONBOARDING">

# Autonomous Client Onboarding

### Du paiement au rendez-vous de lancement : un dossier client complet, deux validations, rien de diffusé avant le feu vert.

Le client paie, passe en « Gagné », reçoit son canal et son questionnaire.<br>
Un agent produit études, offre, proposition, annonces et agent de setting,<br>
le client valide une version précise, et une seule invitation part pour le lancement.

**[Installer le skill](#installation)** · **[Lire le playbook](SKILL.md)** · **[Les pièges du jour](references/09-pieges.md)**

<sub>Claude Code + Codex · n'importe quel métier, niches en configuration · clés d'idempotence sur chaque effet · publicités en pause jusqu'au feu vert humain · tests hors ligne sur données fictives · MIT</sub>

<br><br>

<a href="https://bizos.cc"><img src="https://img.shields.io/badge/BizOS-build%20autonomous%20companies-14120E?style=for-the-badge&labelColor=14120E" alt="BizOS — build autonomous companies"></a>

<br><br>

<a href="https://x.com/gauthierthiry"><img src="https://img.shields.io/badge/@gauthierthiry-14120E?style=flat-square&logo=x&logoColor=white" alt="X"></a>
<a href="https://youtube.com/@gquthier"><img src="https://img.shields.io/badge/@gquthier-FF0000?style=flat-square&logo=youtube&logoColor=white" alt="YouTube"></a>

</div>

---

## Ce que ça fait

Une agence de génération de prospects signe un client. Entre le paiement et la première publicité, il y a une semaine de travail que personne n'a envie de refaire à la main pour chaque client : le questionnaire, l'étude du marché local, la veille des concurrents, l'offre à retravailler, la proposition de campagne à faire valider, les annonces, l'assistant qui répondra aux prospects, la campagne à préparer, le rendez-vous de lancement.

Ce skill donne tout ce parcours à un agent de code, avec les garde-fous qui comptent quand de vrais clients et de vrais budgets sont en jeu.

```mermaid
flowchart LR
    A["Paiement confirmé · Gagné"] --> B["Canal privé + questionnaire de la niche"]
    B --> C["Questionnaire + appels"]
    C --> D["L'agent produit le dossier → CRM + Git privé"]
    D --> E{"Proposition validée ?"}
    E -- "Corrections" --> D
    E -- "Oui" --> F["Préparation en pause"]
    F --> G{"Revue finale validée ?"}
    G -- "Corrections" --> F
    G -- "Oui" --> H["Une invitation · rendez-vous · feu vert humain"]
```

| Étape | Livrable | Garde-fou |
| --- | --- | --- |
| Collecte | Réponses normalisées, état des réponses, contradictions, appels à rattacher | Un nom seul ne rattache jamais un appel |
| Marché | Trois études : demande et conscience, concurrence et parcours, motivations et objections | Chaque chiffre a sa source, sa date, son périmètre |
| Veille | Registre des annonces concurrentes et analyse des angles | La durée de diffusion n'est pas une performance |
| Offre | Diagnostic, offre reconstruite, trois variantes | Chaque élément : diffusable, à valider ou interne |
| Proposition | Le document que le client valide, avec trame de vidéo | Le budget de l'agence n'y figure pas |
| VSL | Une décision écrite, un script si oui | Le lien final est suivi jusqu'au bout |
| Annonces | 9 scripts face caméra, textes, concepts d'images, formulaire, manifeste en pause | Formulation neutre sur tout point contradictoire |
| Setting | Faits, fiches de réponse, reprise humaine, scénarios rejouables | L'opposition coupe tout, pour de bon |
| Revues | Document + mot + vidéo + « Je valide » / « Demander des modifications » | Une décision par version, commentaire obligatoire pour corriger |
| Lancement | Une invitation au rendez-vous, le feu vert humain | Refusé tant qu'une contradiction n'est pas confirmée |

Le métier n'est nulle part dans le code : agence, rôles, canaux, niches et questionnaires vivent dans un fichier de configuration, à partir d'un [exemple fictif](config/onboarding.example.json) (un paysagiste et une salle de sport).

## Les règles sont le produit

| Règle | Ce que fait le code |
| --- | --- |
| « Gagné » rejoué, webhook reçu deux fois | Clé d'idempotence par effet : un canal, un accueil |
| Deux validations simultanées | Verrou par client, clé d'invitation sans version : une invitation |
| Arrivée du client dans son canal | Notée, aucun compte créé |
| Paiement déjà enregistré | Aucune facture créée, mail de bienvenue retenu si la référence manque |
| Décision sur une ancienne version | Refusée, la page affiche la nouvelle |
| Préparation | Refusée si un seul objet, parent compris, n'est pas en pause |
| Réponses contradictoires du client | Détectées à la collecte, feu vert bloqué jusqu'à confirmation écrite |
| Feu vert | Rôle habilité seulement, jamais l'agent, après le rendez-vous |
| Compte rendu | Chaque effet est préparé, simulé, retenu, exécuté (avec reçu) ou observé |

| Script | Rôle |
| --- | --- |
| `init_client.py` | Dossier du client, collecte, contradictions, révisions |
| `check_dossier.py` | Contrôle avant chaque porte : revue, préparation, diffusion |
| `setting_agent.py` | Valide la base de l'agent de setting et rejoue ses scénarios, ou essai en direct |
| `flow.py` | Logique de référence du parcours, idempotente, sans réseau |
| `check_trace.py` | Vérifie une trace d'effets, de la recette ou de vos vrais systèmes |

## Installation

**Claude Code** :

```bash
git clone https://github.com/gquthier/autonomous-client-onboarding.git \
  ~/.claude/skills/client-onboarding
```

**Codex** :

```bash
git clone https://github.com/gquthier/autonomous-client-onboarding.git \
  ~/.codex/skills/client-onboarding
```

Démarrez une nouvelle session, puis demandez :

> Avec le skill client-onboarding, prépare le dossier du paysagiste qu'on vient de signer. Son questionnaire et les transcriptions des deux appels sont dans ce dossier. Produis tout jusqu'à l'agent de setting, contrôle le dossier et dis-moi ce qui reste à confirmer avec lui.

Ou, pour le parcours CRM :

> Avec le skill client-onboarding, branche notre CRM et notre Slack sur le parcours : Gagné, canal privé, questionnaire par niche, revues avec vidéo et deux boutons, invitation au lancement. Lis d'abord nos outils sans rien écrire et montre-moi le plan.

## Prérequis et clés

- Python 3.9 ou plus, bibliothèque standard uniquement.
- **Aucune clé** pour les scripts : ils tournent hors ligne, sur des fichiers.
- Pour brancher vos outils (CRM, messagerie, calendrier, outil publicitaire, Git privé, modèle de l'agent de setting), les noms de variables attendus sont dans [.env.example](.env.example). Vos adaptateurs les lisent depuis le coffre de votre organisation.

## Utilisation

Travaillez dans un dossier client **privé, hors de tout dépôt public** : il contient les réponses du client.

```bash
export S=~/.claude/skills/client-onboarding P=~/clients/paysages-martin
cp $S/config/onboarding.example.json $S/config/onboarding.json   # remplacez tout

# 1. Collecte : questionnaire + appels
python3 -I $S/scripts/init_client.py --config $S/config/onboarding.json \
  --reponses $S/assets/exemple-paysagiste/reponses.json \
  --transcriptions $S/assets/exemple-paysagiste/transcriptions.json --projet $P

# 2. L'agent produit les livrables (études, veille, offre, proposition, VSL, annonces, setting)

# 3. Agent de setting : base et scénarios
python3 -I $S/scripts/setting_agent.py --faits $P/06-setting/faits.json \
  --fiches $P/06-setting/fiches.json --scenarios $P/06-setting/scenarios.json

# 4. Contrôle avant la revue client, puis avant la préparation, puis avant la diffusion
python3 -I $S/scripts/check_dossier.py --config $S/config/onboarding.json --projet $P --etape revue
```

`init_client.py` accepte `--dry-run`. Le [playbook complet](SKILL.md) donne l'ordre, les sous-agents et les messages.

### Essayer sans réseau

```bash
python3 -m unittest discover -s tests -v
python3 -I scripts/flow.py --events assets/example-events.json --trace /tmp/trace.json
python3 -I scripts/check_trace.py /tmp/trace.json --rapport
python3 -I scripts/setting_agent.py --faits assets/exemple-paysagiste/setting/faits.json \
  --fiches assets/exemple-paysagiste/setting/fiches.json --chat
```

Tests sur des clients entièrement fictifs. Une tentative de connexion fait échouer le test.

## Limites honnêtes

- **Le workflow vient d'un vrai passage, le code a été généralisé ensuite.** Le dossier a été produit pour de vrai sur un client signé la veille, et le parcours CRM a été recetté en local avec des fournisseurs simulés. Il n'avait pas encore accueilli un client automatiquement : ni clics en vrai navigateur, ni vrais messages, ni création réelle de campagne.
- **Ce dépôt ne contient pas de CRM.** `flow.py` est une logique de référence et un banc d'essai. À vous de la reproduire dans votre outil, puis de vérifier ses traces avec `check_trace.py`.
- **Le banc de l'agent de setting est volontairement simple.** Il valide la base et les règles de conduite. Votre modèle de production doit passer les mêmes scénarios, sur la machine qui le servira.
- **Les études et la veille restent un travail d'agent.** Les scripts contrôlent la forme, les statuts et les secrets, ils ne jugent pas la qualité d'une analyse.
- **Les règles publicitaires de votre secteur** (santé, finance, garanties, avant/après) demandent une relecture qualifiée avant diffusion.

## Structure du dépôt

```text
SKILL.md                         Point d'entrée de l'agent, étape par étape
references/                      Parcours, collecte, études, offre, annonces, setting, revues, intégration, pièges, recette
scripts/                         init_client, check_dossier, setting_agent, flow, check_trace
config/onboarding.example.json   Exemple fictif, à remplacer
template/                        INDEX, proposition, messages, décision VSL, fiche de reprise
assets/                          Événements et trace d'exemple, client fictif et son agent de setting
tests/                           Tests hors ligne
```

Licence MIT. Gardez les exemples fictifs dans vos contributions, sans donnée réelle.

---

<div align="center">

<sub>Par [Gauthier Thiry](https://x.com/gauthierthiry)</sub>

</div>
