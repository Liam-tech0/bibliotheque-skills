<div align="center">

<img src="https://img.shields.io/badge/VID%C3%89O-MONTAGE%20VSL-C2410C?style=flat-square&labelColor=C2410C&color=0A0A0A" alt="VIDÉO · MONTAGE VSL">

# Autonomous VSL Cut Edit

### Une prise de 17 minutes, seulement des coupes, et chaque raccord vérifié.

Les reprises, les faux départs et les blancs retirés, sans rien ajouter.<br>
Chaque coupe retranscrite à part, parce que Whisper avale les reprises.<br>
Une version 16:9 nette, contrôlée image par image.

**[Installer le skill](#installation)** · **[Lire le playbook](SKILL.md)** · **[Voir les pièges](references/pieges.md)**

<sub>Claude Code + Codex · ffmpeg · faster-whisper ou whisper.cpp · reprises repérées · blancs à 0,24 s · avant / retiré / après transcrits séparément · diapos tenues · flou fixe · −14 LUFS · 16:9 depuis la capture HD · contrôle image par image · tout à blanc sans média · MIT</sub>

<br><br>

<a href="https://bizos.cc"><img src="https://img.shields.io/badge/BizOS-build%20autonomous%20companies-0A0A0A?style=for-the-badge&labelColor=0A0A0A" alt="BizOS — build autonomous companies"></a>

<br><br>

<a href="https://x.com/gauthierthiry"><img src="https://img.shields.io/badge/@gauthierthiry-0A0A0A?style=flat-square&logo=x&logoColor=white" alt="X"></a>
<a href="https://youtube.com/@gquthier"><img src="https://img.shields.io/badge/@gquthier-FF0000?style=flat-square&logo=youtube&logoColor=white" alt="YouTube"></a>

</div>

---

## Ce que ça fait

Vous avez filmé votre VSL d'une traite : vos diapos à l'écran, votre visage dans une bulle, 17 minutes. Il y a des « pardon », des phrases reprises deux fois, une diapo qui avance puis revient, un onglet ouvert par erreur, et le nom d'un client dans la barre de menu. Vous ne voulez ni animation ni sous-titres : juste une prise propre.

Ce skill donne à un agent de code le montage complet, en coupes seules :

- **Les reprises trouvées, même celles que Whisper efface.** Sur un long fichier, Whisper écrit la phrase attendue, pas celle qui a été dite : « le programme dure, le programme dure » devient « le programme dure ». Le skill relit la prise en morceaux de 4 à 9 secondes transcrits sans contexte, et repère doublons, reprises de groupe, « pardon » et mots anormalement longs.
- **Des coupes posées dans les silences.** Une fenêtre affiche les mots et les silences au centième près. On garde la dernière prise, on coupe un mot répété dans l'occlusion du même son, on laisse ce qui ne se coupe pas proprement.
- **Les blancs ramenés à 0,24 s**, sauf la pause voulue avant le mot-clé, et sans jamais manger le début d'un changement de diapo.
- **Chaque raccord vérifié à part.** Pour chaque retrait, l'avant, le retiré et l'après sont transcrits séparément, par un ou deux modèles. Un mot coupé à moitié ne peut plus se cacher derrière une transcription qui le « répare ».
- **Les accidents d'écran masqués sans couper.** La diapo propre est tenue pendant l'accident, et la bulle caméra reste vivante par-dessus. Les rafales de changements de diapo sont signalées pour qu'aucune fausse manipulation n'échappe.
- **Un élément privé flouté sur toute la durée.** Événement d'agenda, notification, nom de compte.
- **La voix à −14 LUFS**, son assemblé à l'échantillon près avec un fondu à chaque raccord.
- **Un contrôle image par image.** Même nombre d'images que le plan, chaque image identique à la source hors diapos tenues, loudness mesurée.
- **Une version 16:9 nette.** L'écran repris dans la capture haute définition de l'enregistreur, la bulle replacée, les mêmes coupes et le même son, et le même contrôle image par image.

## Installation

**Claude Code** :

```bash
git clone https://github.com/gquthier/autonomous-vsl-cut-edit.git ~/.claude/skills/autonomous-vsl-cut-edit
```

**Codex** :

```bash
git clone https://github.com/gquthier/autonomous-vsl-cut-edit.git ~/.codex/skills/autonomous-vsl-cut-edit
```

Ouvrez une nouvelle session, puis demandez :

> Monte ma VSL en coupes seules : enlève les reprises et les blancs, garde la pause avant le mot-clé, floute l'agenda dans la barre de menu. La prise est dans ~/Videos/vsl. Ensuite fais-en une version 16:9.

## Prérequis et clés

Aucune clé d'API : tout tourne sur votre machine.

- **ffmpeg 5.1 ou plus** et `ffprobe`.
- **Python 3.9 ou plus** et `numpy` (`pip install numpy`).
- **Un moteur de transcription**, idéalement les deux :
  - [faster-whisper](https://github.com/SYSTRAN/faster-whisper) (`pip install faster-whisper`) pour les mots horodatés ;
  - [whisper.cpp](https://github.com/ggml-org/whisper.cpp) pour transcrire vite les petits morceaux (GPU Metal sur Mac), avec un modèle ggml (par exemple `ggml-large-v3-turbo.bin`).
- **Un enregistrement à cadence constante** (30 ou 60 i/s), avec la voix. Pour la version 16:9 : la capture brute de l'écran en haute définition que l'enregistreur garde à côté.

Variables, listées dans [`.env.example`](.env.example) :

| Variable | Pour |
|---|---|
| `WHISPER_CPP_BIN`, `WHISPER_CPP_MODEL` | Binaire `whisper-cli` et modèle ggml de whisper.cpp |
| `FFMPEG`, `FFPROBE` | Facultatif, si ffmpeg n'est pas dans le PATH |
| `VSLCUT_SOURCE`, `VSLCUT_CAPTURE_HD` | Facultatif, remplace les chemins de `projet.json` |

## Utilisation

Essayez d'abord tout l'enchaînement à blanc, sans média, sur l'exemple fictif (une coach sportive qui tourne sa VSL) :

```bash
cd ~/.claude/skills/autonomous-vsl-cut-edit
python3 scripts/vslcut.py exemple/projet.json parcours --dry-run
```

```text
### reperer
  0:18.39–0:20.52  doublon                            « Le programme dure, le programme dure »
  0:22.04–0:22.62  doublon                            « Donc donc »
  0:27.96–0:31.10  reprise                            « vous mangez compte, pardon, ce que vous mangez compte »
  0:29.10–0:29.45  mot de reprise                     « pardon, »
  0:40.20–0:41.50  mot trop long (reprise avalée ?)   « vraie »
### plan
  6 retraits, 4 blancs raccourcis, 11 morceaux, durée 0:37.5 (37.5 s) sur 49.9 s de source
  pause gardée 0.60 s à 0:44.97 : suspense avant le mot-clé
### rendu
  [à blanc] ffmpeg … -filter_complex_script exemple/travail/filtre.txt -map '[vout]' -map '[aout]' -fps_mode cfr -r 30 …
...
parcours à blanc terminé : 14 étapes, aucun fichier écrit
```

Sur votre prise, copiez `exemple/projet.json` et `exemple/edits.json` à côté de vos médias, puis :

| Commande | Effet |
|---|---|
| `verifier` | Outils, taille, cadence et son de la source, cohérence des décisions |
| `preparer` | Son 48 kHz et 16 kHz, enveloppe en dB, loudness et silences de la source |
| `transcrire` | Mots horodatés et texte lisible de toute la prise |
| `diapos` | Changements de diapo et rafales suspectes |
| `planche` | Planches d'images pour chercher accidents et éléments privés |
| `reperer` | Pistes de reprises : doublons, reprises de groupe, « pardon », mots trop longs |
| `relecture --source` | La prise en morceaux de 4 à 9 s, chacun transcrit seul |
| `fenetre A:B` | Mots et silences d'une fenêtre, `--retranscrire` pour la transcrire seule |
| `plan` | Retraits + blancs raccourcis → `timeline.json` en numéros d'image |
| `coupes` | Chaque retrait : avant, retiré, après transcrits séparément (`--deux-modeles`) |
| `rendu` | Le montage (`--limite 60` pour un aperçu) |
| `relecture` | Toute la sortie en morceaux transcrits seuls |
| `raccords` | Chaque raccord écouté dans la sortie, `--planche` pour les images |
| `controle` | Compte d'images, identité image par image, loudness |
| `calage` | Décalage et retard de la capture HD sur la source |
| `rendu169`, `controle169` | Version 16:9 et son contrôle |

Le playbook complet est dans [SKILL.md](SKILL.md). Les règles de coupe sont dans [coupes.md](references/coupes.md), les contrôles dans [verification.md](references/verification.md), l'image dans [image.md](references/image.md), et chaque clé dans [config.md](references/config.md).

Les tests :

```bash
python3 -m unittest discover -s tests -v                               # sans média : faux plan de coupes, parcours à blanc
VSLCUT_INTEGRATION=1 python3 -m unittest tests.test_integration_ffmpeg -v   # bout en bout sur des médias synthétiques
```

## Dans le dépôt

```text
SKILL.md                       Le playbook de l'agent, de la prise à la livraison
references/coupes.md           Ce qu'on enlève, ce qu'on laisse, où couper
references/verification.md     Les quatre contrôles et leur lecture
references/image.md            Diapos tenues, flous, 16:9, calage
references/pieges.md           Ce qui a mal tourné le jour du vrai montage
references/config.md           projet.json et edits.json, clé par clé
scripts/vslcut.py              L'outil, une commande par étape
scripts/vslcut_lib/            Plan de coupes, son, image, transcription
exemple/                       Projet fictif : décisions, mots, diapos (aucun média)
tests/                         Faux plan de coupes, parcours à blanc, bout en bout synthétique
```

## Limites honnêtes

- **Le dépôt généralise des scripts qui ont monté une vraie VSL** de 17 minutes en novembre 2026. Sous sa forme publiée, il a été testé à blanc, par des tests unitaires sur un faux plan de coupes, de bout en bout sur des médias synthétiques (mire et bip : rendu, contrôle, calage, 16:9 conformes image par image), et sur une prise de 18 s en voix de synthèse française avec une reprise et un doublon : la transcription du fichier entier a avalé le doublon, les deux retraits sont sortis propres, 351 images sur 351 conformes, −14,1 LUFS. Pas encore sur une nouvelle prise réelle de 17 minutes, et le croisement avec faster-whisper n'a pas pu finir sur la machine de test, trop chargée.
- **Les décisions restent du jugement.** L'outil repère des pistes et vérifie des coupes ; il ne décide pas qu'une phrase est une reprise. Un agent attentif ou une personne doit lire la relecture en entier.
- **La transcription se trompe**, dans les deux sens : elle avale des reprises et en invente dans le silence. Les contrôles réduisent le risque, ils ne l'annulent pas. Écoutez au casque les raccords délicats.
- **Le repérage automatique est réglé pour le français.** Pour une autre langue, changez `langue` et les listes de `reperage` (mots de reprise, mots vides).
- **Le contrôle image par image tolère un pixel de décalage** et ne voit pas un élément privé mal flouté : regardez les planches.
- **La version 16:9 suppose une capture HD de l'écran** à une échelle entière de l'enregistrement principal. Sans elle, recadrez simplement l'enregistrement principal (moins net).
- **Les encodages sont longs** : sur une machine chargée, un film de 16 minutes peut prendre plusieurs fois sa durée. Faites des aperçus.
- **L'exemple est fictif** : la coach, son programme, ses phrases et ses minutages sont inventés pour montrer le format.

## Licence

MIT. ffmpeg, faster-whisper, whisper.cpp et les modèles Whisper ont leurs propres licences et ne sont pas inclus.
