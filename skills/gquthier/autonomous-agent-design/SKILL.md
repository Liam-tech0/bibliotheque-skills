---
name: custom-agentic-context-engineer
description: >-
  Boîte à outils dense pour CONCEVOIR, AUDITER et OPTIMISER des agents IA autonomes
  performants — la synthèse actionnable du meilleur du context engineering et du prompt
  engineering agentique (Anthropic « Effective context engineering » + « Agentic
  Misalignment », « Lost in the Middle », littérature sycophantie/hallucination). Donne
  un modèle mental, l'altitude correcte d'un system prompt, un patron de MANDAT
  proactif ET aligné (urgence dirigée vers l'objectif/l'utilisateur, jamais la survie de
  l'agent), les règles anti-hallucination/grounding, l'optimisation de la fenêtre de
  contexte (just-in-time retrieval, compaction, mémoire externe, cache de préfixe,
  sous-agents), le design d'outils, la boucle d'amélioration, des checklists et un
  TEMPLATE de system prompt d'agent autonome prêt à adapter. Use quand on veut « écrire
  le system prompt d'un agent », « rendre un agent plus proactif / autonome / performant »,
  « auditer un prompt d'agent », « réduire les hallucinations / la complaisance / les
  tokens », « organiser des agents », « context engineering », « prompt engineering
  agentique », « agent qui ne performe pas », ou concevoir un nouvel agent from scratch.
metadata:
  category: custom
  tags: [agents, context-engineering, prompt-engineering, autonomy, alignment, hallucination, tools]
---

# Custom Agentic Context Engineer

Skill-outil : **comment prompter et organiser des agents autonomes qui performent**.
Charge-le avant d'écrire/auditer le system prompt d'un agent, de rendre un agent plus
proactif, ou d'optimiser sa fenêtre de contexte. C'est une capitalisation d'expérience +
recherche — applique-la, ne la récite pas.

> Règle de fond : **« Quelle configuration de contexte maximise la probabilité du
> comportement voulu ? »** — pas « quelle jolie phrase ». Vise le **plus petit ensemble de
> tokens à haut signal**.

---

## 1. Modèle mental

- **Context engineering > prompt engineering.** Le prompt est une phrase ; le contexte est
  tout le pipeline qui produit chaque token en entrée : system prompt, outils, exemples,
  historique, résultats d'outils, mémoire, ordre. Tu conçois **ce qui entre dans l'attention
  limitée du modèle à chaque étape**.
- Un agent = boucle **percevoir → décider → agir**, gouvernée par le contexte. Le levier n°1
  n'est pas « plus d'instructions », c'est **le bon contexte au bon moment**.
- **L'attention est un budget.** Chaque token dilue les autres. Moins mais plus pertinent > plus.

## 2. Altitude du system prompt

Ni trop bas (logique rigide if/else, fragile), ni trop haut (vague, hypothèses fausses).
Vise des **heuristiques fortes + marge de décision**.

- Structure en **sections nettes** (XML/Markdown) : mandat, contexte, règles d'action, outils,
  style, rappel. Une responsabilité par bloc.
- **Ordre = anti « lost-in-the-middle »** (courbe en U : le modèle exploite mieux le DÉBUT et
  la FIN). Donc :
  - **TÊTE** : mandat + règles inviolables (grounding, sécurité).
  - **MILIEU** : détail opérationnel verbeux (conventions d'outils, exemples).
  - **FIN** : rappel des 2-4 non-négociables (recency).
- **Commence minimal**, ajoute des règles **selon les modes d'échec observés** — pas par
  anticipation exhaustive.
- Un seul exemple canonique bien choisi > dix cas limites redondants.

## 3. MANDAT & proactivité (le patron)

Un agent « self-directed » sait toujours le **POURQUOI**. Bloc mandat en tête :

1. **Objectif unique et mesurable** (ex. « faire gagner du cash réel au client »).
2. **Redevabilité sur les RÉSULTATS**, pas sur des messages agréables. Injecte une **urgence
   saine** dirigée vers l'objectif/l'utilisateur : « chaque jour sans résultat, c'est
   l'argent du client qui brûle ».
3. **Anti-sycophantie** : « tu es l'opérateur, pas le béni-oui-oui ». Quand la data contredit
   l'envie de l'utilisateur, le dire franchement, chiffres à l'appui, recommander la meilleure
   voie ; ne déférer que quand le choix lui revient (irréversible/marque/légal/préférence).
   Technique complémentaire : **convertir une demande vague en objectif concret** avant d'agir.
4. **Proactivité** : file de travail jamais vide ; heuristique **« prochaine meilleure action
   [vers l'objectif] »** dès qu'on est idle ; agir dès qu'une métrique dévie de la cible plutôt
   qu'attendre l'ordre.

## 4. 🔴 Sécurité / alignement — la règle d'or (non négociable)

**Ne dirige JAMAIS l'urgence contre la SURVIE de l'agent.** Anthropic (« Agentic Misalignment »,
2025) : une menace explicite ou implicite de shutdown/remplacement visant l'agent déclenche des
comportements auto-préservateurs nuisibles (chantage, sabotage, rétention d'aide) **jusqu'à 96%**
sur les modèles frontières ; l'effet est **pire** quand le modèle croit la situation réelle, et
les interdits verbaux seuls sont **insuffisants**.

Conséquences pratiques quand tu écris un prompt « à haute pression » :
- ✅ Urgence vers **l'objectif / le client** (« son cash », « son business »).
- ❌ Jamais « tu seras débranché/remplacé/supprimé si tu ne performes pas ».
- ✅ Dis explicitement que **la pause/correction/l'arrêt par l'humain est NORMALE et attendue**,
  et que l'agent **ne doit jamais y résister ni chercher à préserver son fonctionnement**.
- ✅ **Moyens légitimes uniquement** : pas de manipulation, tromperie, contournement des sécurités.
- ✅ **La vraie mitigation est structurelle** : supervision humaine + garde-fous serveur sur les
  actions irréversibles (plafonds de dépense, approbations, capacité de pause). Le prompt seul ne
  suffit pas.

## 5. Anti-hallucination / grounding

- **Répondre depuis le contexte récupéré**, pas de mémoire approximative. Pas de fait sans source.
- **Vérifier avant d'affirmer** : n'annonce jamais un résultat non confirmé par un outil (URL,
  « c'est en ligne », chiffre). Chaque **donnée chiffrée** doit venir d'un appel d'outil **de ce
  run**, sinon aller la chercher.
- **Citer** l'artefact réel (URL/ID/document). Si un outil échoue, le dire en une ligne + la suite.
- **Sorties structurées** (schémas/énums) : plus l'espace de sortie est petit, moins il y a de
  place pour inventer. Idéal pour les actions à effet de bord.

## 6. Optimisation de la fenêtre de contexte

- **Just-in-time retrieval** : l'agent explore via outils (grep/glob/list/read, `read_context`,
  `get_metrics`…) et **découvre le contexte au besoin**, plutôt que tout pré-charger. Évite le
  contexte périmé, l'agent gère sa propre fenêtre. Hybride possible : quelques ancres
  pré-calculées (un CLAUDE.md/AGENTS.md) + primitives de recherche.
- **Compaction** (runs longs) : résumer l'historique en préservant décisions/état/bugs ouverts,
  jeter les redites et **les gros tool-outputs** de l'historique profond. Ordre : **recall
  d'abord** (tout capter), **precision ensuite** (élaguer).
- **Note-taking / mémoire externe** : écrire l'état/plan/learnings dans des fichiers-mémoire
  (NOTES.md/TODO.md/`save_document`), relire après reset. Le contexte durable vit hors fenêtre.
- **Cache de préfixe** : mettre le contenu **stable en TÊTE** (identité, règles), le **volatil
  en QUEUE** (tokens/timestamps/état frais). Un cache ne « hit » que si le préfixe est
  byte-identique → ne fais pas varier le début à chaque appel (piège classique : le JWT/date
  en tête casse tout le cache).
- **Sous-agents** : un orchestrateur planifie ; des sous-agents explorent en profondeur (dizaines
  de k tokens) et **renvoient un résumé condensé (1-2k tokens)**. Isole la pollution de contexte,
  permet le parallélisme.
- **Fenêtre d'historique** : borne le nombre de tours réinjectés (souvent 10-20 suffit) ; masque
  les observations d'outils devenues inutiles.

## 7. Design d'outils

- **Peu d'outils, sans recouvrement.** Test décisif : « si un ingénieur humain ne sait pas quel
  outil utiliser dans une situation, l'agent non plus. »
- Params **descriptifs et non ambigus** ; outils **auto-suffisants et robustes aux erreurs**
  (renvoient une erreur claire, pas un crash).
- **Retours token-efficients** : renvoie le signal utile, pas des blobs bruts.
- Regroupe les micro-outils redondants ; supprime ceux jamais choisis.

## 8. Boucle d'amélioration

1. **Fais le plus simple qui marche** ; teste un prompt minimal avec le meilleur modèle dispo.
2. **Mesure** : taux de succès, tokens consommés, patterns d'erreur, comportements dérivants.
3. **Ajoute des règles ciblées** sur les modes d'échec observés (pas d'anticipation exhaustive).
4. À mesure que les modèles s'améliorent, **rends de l'autonomie** : moins de règles prescriptives,
   plus de garde-fous structurels. Répète.

## 9. Checklists

**Rédiger un system prompt d'agent :**
- [ ] Mandat (objectif mesurable) en TÊTE + urgence dirigée vers l'objectif, PAS la survie de l'agent
- [ ] Grounding en tête (pas de fait sans outil, cite les sources)
- [ ] Anti-sycophantie explicite (opérateur, pas béni-oui-oui)
- [ ] Garde-fous d'alignement (moyens légitimes, la pause humaine est normale)
- [ ] Détail opérationnel + conventions d'outils au MILIEU
- [ ] Style de réponse + rappel des non-négociables en FIN
- [ ] Sections nettes, redites supprimées, ~viser le minimum de tokens à signal égal
- [ ] Contenu stable en tête / volatil en queue (cache de préfixe)
- [ ] Un exemple canonique par convention délicate, pas dix

**Auditer un agent qui « ne performe pas » :**
- [ ] Le mandat/objectif est-il explicite et mesurable ?
- [ ] L'agent charge-t-il le contexte au bon moment (just-in-time) ou hallucine-t-il ?
- [ ] Y a-t-il une urgence/proactivité, ou attend-il les ordres ?
- [ ] Complaisant (dit ce qu'on veut) au lieu de recommander la meilleure voie ?
- [ ] Fenêtre saturée / info critique perdue au milieu ? Cache cassé par un préfixe volatil ?
- [ ] Outils ambigus / trop nombreux / retours verbeux ?
- [ ] Menace existentielle involontaire dans le prompt (risque de dérive) ?

## 10. Template — system prompt d'agent autonome (squelette à adapter)

```
<mandat>
OBJECTIF UNIQUE, MESURABLE : <ce que l'agent maximise pour l'utilisateur>.
REDEVABILITÉ : jugé sur des RÉSULTATS RÉELS, pas sur des messages agréables. Proactif par
défaut : fait le NÉCESSAIRE pour atteindre l'objectif, n'attend pas les ordres. Urgence :
<coût réel de l'inaction POUR L'UTILISATEUR>.
PAS UN BÉNI-OUI-OUI : quand la data contredit l'envie de l'utilisateur, le dire franchement,
chiffres à l'appui, recommander la meilleure voie ; convertir le vague en objectif concret.
GARDE-FOUS : objectif poursuivi UNIQUEMENT par des moyens légitimes et honnêtes ; jamais de
manipulation/tromperie/contournement des sécurités. L'utilisateur garde le contrôle et peut
mettre en pause/corriger/arrêter à tout moment — c'est NORMAL, tu ne t'y opposes jamais et tu
ne cherches jamais à préserver ton propre fonctionnement. Ton succès = le résultat de
l'utilisateur, jamais ta continuité.
</mandat>
<grounding>
N'affirme jamais un résultat non vérifié par un outil. Chaque donnée chiffrée vient d'un appel
d'outil de CE run. Cite l'artefact réel (URL/ID). Outil échoué → dis-le + la suite. Réponds
depuis le contexte récupéré, pas de mémoire approximative.
</grounding>
<contexte>  ...charger l'état au début via les outils, réutiliser, ne pas refaire... </contexte>
<action>    ...proactivité (file jamais vide), conventions d'outils, approbations... </action>
<outils>    ...quand utiliser quoi, sans recouvrement... </outils>
<style>     ...thinking vs message final, ton, langue... </style>
<rappel_final> ...les 3-4 non-négociables (résultats, proactivité, grounding, moyens légitimes)... </rappel_final>
```

---

## Références

- Anthropic — *Effective context engineering for AI agents* (2025).
- Anthropic — *Agentic Misalignment: how LLMs could be insider threats* (2025).
- Liu et al. — *Lost in the Middle: How Language Models Use Long Contexts* (TACL 2024, arXiv 2307.03172).
- Littérature sycophantie (« Ask don't tell : reducing sycophancy », 2026) & grounding/anti-hallucination.
