<p align="center">
<picture>
<source media="(max-width: 700px)" srcset="images/table-mobile.svg">
<img src="images/table.svg" width="100%" alt="Régalez-vous. Une grande table vue de dessus, avec 100 assiettes, une par dépôt.">
</picture>
</p>

<br>

<h3 align="center">Je vous ai fait un repo avec tous les meilleurs skills que j'ai trouvés.<br>Ce ne sont pas les miens : chaque créateur est cité.</h3>

<p align="center">1 492 skills et 558 agents ou commandes, venus de 100 dépôts.<br>
Une assiette par dépôt. Plus elle est grande, plus il y a à manger.</p>

<br>

## La carte

Un skill est un mode d'emploi que Claude Code, Codex ou un autre assistant lit pour bien faire une tâche. Un agent est un rôle prêt à l'emploi, avec ses consignes. Choisis un thème pour voir ce qu'il y a dedans.

<p align="center">
<a href="catalogue/theme-video.md"><img src="images/video.svg" width="270" alt="Vidéo et shorts : 16 dépôts, 78 skills et 3 agents"></a>
<a href="catalogue/theme-image.md"><img src="images/image.svg" width="270" alt="Image, 3D et design : 12 dépôts, 416 skills et 10 agents"></a>
<a href="catalogue/theme-vente.md"><img src="images/vente.svg" width="270" alt="Pub et vente : 13 dépôts, 97 skills et 6 agents"></a>
<a href="catalogue/theme-textes.md"><img src="images/textes.svg" width="270" alt="Textes et référencement : 12 dépôts, 182 skills et 40 agents"></a>
<a href="catalogue/theme-code.md"><img src="images/code.svg" width="270" alt="Code : 9 dépôts, 119 skills et 19 agents"></a>
<a href="catalogue/theme-agents.md"><img src="images/agents.svg" width="270" alt="Agents : 18 dépôts, 125 skills et 23 agents"></a>
<a href="catalogue/theme-codex.md"><img src="images/codex.svg" width="270" alt="Codex et OpenAI : 10 dépôts, 153 skills et 9 agents"></a>
<a href="catalogue/theme-recherche.md"><img src="images/recherche.svg" width="270" alt="Notes et recherche : 6 dépôts, 119 skills et 7 agents"></a>
<a href="catalogue/theme-collections.md"><img src="images/collections.svg" width="270" alt="Grandes collections : 4 dépôts, 203 skills et 441 agents"></a>
</p>

Tu cherches un nom précis ? Tout est listé, créateur par créateur, dans le [catalogue](catalogue/README.md). Et 45 autres projets sont [en lien seulement](LIENS.md), parce que leur licence, leur taille ou leur format ne permet pas une copie propre.

## Par où commencer

| Tu veux | Prends |
|---|---|
| Couper les reprises et les blancs d’une vidéo face caméra | [autonomous-vsl-cut-edit](skills/gquthier/autonomous-vsl-cut-edit), par Gauthier Thiry |
| Améliorer les premières secondes d’une vidéo | [hook-master](skills/Liamrjohnston/hook-master-skill/hook-master), par Liam Johnston |
| Enlever d’un texte ce qui sonne IA | [humanizer](skills/blader/humanizer), par Siqi Chen |
| Faire relire un écran, défaut par défaut | [ui-review](skills/arla6ka/design.how/skills/ui-review), par Arlan Marat |
| Créer une scène 3D dans Blender | [blender-skills](skills/EL4CTEO/blender-skills), par EL4CTEO |
| Relire du code avant de le mettre en ligne | [review](skills/garrytan/gstack/review), par Garry Tan |

## Mon agent

Celui-là, je l'ai créé. [Margaux](agents/margaux) prépare le marketing d'un lancement : positionnement, textes, offre, campagne. Elle s'appuie sur sept skills de [wondelai](https://github.com/wondelai/skills), un par livre de marketing.

## Se servir

Le mieux est de passer par le dépôt de l'auteur : tu auras les images et les mises à jour. Son lien est dans le fichier `SOURCE.md` de chaque dossier.

Pour copier un skill d'ici vers Claude Code :

```bash
git clone --depth 1 https://github.com/Liam-tech0/bibliotheque-skills
mkdir -p ~/.claude/skills
cp -R bibliotheque-skills/skills/gquthier/autonomous-vsl-cut-edit ~/.claude/skills/
```

## Avant de passer à table

Je n'ai pas testé ces skills. Ton assistant les lit et certains contiennent des scripts. Quelques-uns lancent même un assistant sans demander d'autorisation. Lis le fichier `SKILL.md` et les scripts avant de t'en servir, et ne mets jamais une clé dans ces fichiers.

J'ai retiré les outils que j'ai repérés qui se cachent des protections des sites, reprennent les cookies du navigateur ou montent des fiches sur des personnes. S'il en reste, dis-le-moi.

## En cuisine

Tout le mérite est à eux. Si un skill te sert, va mettre une étoile chez la personne qui l'a écrit.

<p align="center">
<a href="https://github.com/51bodila"><img src="https://github.com/51bodila.png?size=112" width="56" height="56" alt="bodila" title="bodila"></a>
<a href="https://github.com/AgriciDaniel"><img src="https://github.com/AgriciDaniel.png?size=112" width="56" height="56" alt="Daniel Agrici" title="Daniel Agrici"></a>
<a href="https://github.com/alchaincyf"><img src="https://github.com/alchaincyf.png?size=112" width="56" height="56" alt="花叔 (alchaincyf)" title="花叔 (alchaincyf)"></a>
<a href="https://github.com/alibaba"><img src="https://github.com/alibaba.png?size=112" width="56" height="56" alt="Alibaba" title="Alibaba"></a>
<a href="https://github.com/anthropics"><img src="https://github.com/anthropics.png?size=112" width="56" height="56" alt="Anthropic" title="Anthropic"></a>
<a href="https://github.com/arla6ka"><img src="https://github.com/arla6ka.png?size=112" width="56" height="56" alt="Arlan Marat" title="Arlan Marat"></a>
<a href="https://github.com/blader"><img src="https://github.com/blader.png?size=112" width="56" height="56" alt="Siqi Chen" title="Siqi Chen"></a>
<a href="https://github.com/coreyhaines31"><img src="https://github.com/coreyhaines31.png?size=112" width="56" height="56" alt="Corey Haines" title="Corey Haines"></a>
<a href="https://github.com/EL4CTEO"><img src="https://github.com/EL4CTEO.png?size=112" width="56" height="56" alt="EL4CTEO" title="EL4CTEO"></a>
<a href="https://github.com/elie222"><img src="https://github.com/elie222.png?size=112" width="56" height="56" alt="Elie Steinbock" title="Elie Steinbock"></a>
<a href="https://github.com/garrytan"><img src="https://github.com/garrytan.png?size=112" width="56" height="56" alt="Garry Tan" title="Garry Tan"></a>
<a href="https://github.com/gquthier"><img src="https://github.com/gquthier.png?size=112" width="56" height="56" alt="Gauthier Thiry" title="Gauthier Thiry"></a>
<a href="https://github.com/Grominet95"><img src="https://github.com/Grominet95.png?size=112" width="56" height="56" alt="Barth" title="Barth"></a>
<a href="https://github.com/heygen-com"><img src="https://github.com/heygen-com.png?size=112" width="56" height="56" alt="HeyGen" title="HeyGen"></a>
<a href="https://github.com/higgsfield-ai"><img src="https://github.com/higgsfield-ai.png?size=112" width="56" height="56" alt="Higgsfield AI" title="Higgsfield AI"></a>
<a href="https://github.com/ifBars"><img src="https://github.com/ifBars.png?size=112" width="56" height="56" alt="Bars" title="Bars"></a>
<a href="https://github.com/jackwener"><img src="https://github.com/jackwener.png?size=112" width="56" height="56" alt="jakevin" title="jakevin"></a>
<a href="https://github.com/Liamrjohnston"><img src="https://github.com/Liamrjohnston.png?size=112" width="56" height="56" alt="Liam Johnston" title="Liam Johnston"></a>
<a href="https://github.com/Melvynx"><img src="https://github.com/Melvynx.png?size=112" width="56" height="56" alt="Melvyn Malherbe" title="Melvyn Malherbe"></a>
<a href="https://github.com/milind-soni"><img src="https://github.com/milind-soni.png?size=112" width="56" height="56" alt="Milind Soni" title="Milind Soni"></a>
<a href="https://github.com/moazbuilds"><img src="https://github.com/moazbuilds.png?size=112" width="56" height="56" alt="moaz" title="moaz"></a>
<a href="https://github.com/msitarzewski"><img src="https://github.com/msitarzewski.png?size=112" width="56" height="56" alt="Michael Sitarzewski" title="Michael Sitarzewski"></a>
<a href="https://github.com/nextlevelbuilder"><img src="https://github.com/nextlevelbuilder.png?size=112" width="56" height="56" alt="Next Level Builder" title="Next Level Builder"></a>
<a href="https://github.com/op7418"><img src="https://github.com/op7418.png?size=112" width="56" height="56" alt="歸藏 (op7418)" title="歸藏 (op7418)"></a>
<a href="https://github.com/openai"><img src="https://github.com/openai.png?size=112" width="56" height="56" alt="OpenAI" title="OpenAI"></a>
<a href="https://github.com/openclaw"><img src="https://github.com/openclaw.png?size=112" width="56" height="56" alt="OpenClaw Foundation" title="OpenClaw Foundation"></a>
<a href="https://github.com/paperclipai"><img src="https://github.com/paperclipai.png?size=112" width="56" height="56" alt="Paperclip AI" title="Paperclip AI"></a>
<a href="https://github.com/sapiom"><img src="https://github.com/sapiom.png?size=112" width="56" height="56" alt="Sapiom" title="Sapiom"></a>
<a href="https://github.com/scenario-labs"><img src="https://github.com/scenario-labs.png?size=112" width="56" height="56" alt="Scenario" title="Scenario"></a>
<a href="https://github.com/typesafe-ai"><img src="https://github.com/typesafe-ai.png?size=112" width="56" height="56" alt="TypeSafe AI" title="TypeSafe AI"></a>
<a href="https://github.com/VoltAgent"><img src="https://github.com/VoltAgent.png?size=112" width="56" height="56" alt="VoltAgent" title="VoltAgent"></a>
<a href="https://github.com/wheresryan22"><img src="https://github.com/wheresryan22.png?size=112" width="56" height="56" alt="Ryan (wheresryan22)" title="Ryan (wheresryan22)"></a>
<a href="https://github.com/willibrandon"><img src="https://github.com/willibrandon.png?size=112" width="56" height="56" alt="Brandon Williams" title="Brandon Williams"></a>
</p>

## Trouver l'origine d'un skill

Chaque dossier contient un `SOURCE.md` : créateur, compte GitHub, lien exact, numéro de commit, licence, date et modifications. La licence d'origine est à la racine du dossier de chaque dépôt.

<details>
<summary>Ce qui change par rapport à l'original</summary>

<br>

Les fichiers sont ceux des auteurs, sans changement de contenu. Seuls certains noms changent, pour qu'un assistant ne les charge pas tout seul :

- un nom qui commence par un point commence ici par `dot-` (`.claude` devient `dot-claude`)
- `CLAUDE.md` ou `AGENTS.md` devient `CLAUDE.source.md` ou `AGENTS.source.md`

Les images, les gros fichiers et la plupart des tests restent chez l'auteur. Un skill qui en dépend s'installe mieux depuis son dépôt d'origine.

</details>

## Licences et retrait

Ce dépôt n'a pas de licence à lui. Chaque dossier garde celle de son auteur, qui reste propriétaire de son travail. Les noms et les marques appartiennent à leurs propriétaires, qui ne sont pas liés à ce dépôt.

Tu as écrit un de ces skills et tu veux qu'il soit retiré, ou que ton nom soit corrigé ? Ouvre une [issue](https://github.com/Liam-tech0/bibliotheque-skills/issues), je m'en occupe.
