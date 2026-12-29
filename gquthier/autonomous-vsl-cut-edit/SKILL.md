---
name: autonomous-vsl-cut-edit
description: Monte une VSL (ou toute vidéo face caméra + diapos enregistrée d'une seule prise, OBS ou équivalent) en coupes seules, sans animation ni sous-titres ni zoom. Repère les reprises, faux départs et doublons, même ceux que Whisper avale sur un long fichier, coupe dans les silences, ramène les blancs à 0,24 s en gardant les pauses voulues, vérifie chaque raccord en retranscrivant à part l'avant, le retiré et l'après, masque les accidents de navigation en tenant la diapo, floute un élément privé sur toute la durée, met la voix à -14 LUFS, contrôle la sortie image par image, puis la décline en 16:9 en reprenant l'écran dans la capture haute définition. Utilise ce skill dès qu'on demande de monter, couper, nettoyer ou « faire juste les coupes » d'une VSL, d'une vidéo de vente, d'une présentation filmée, d'un module de formation ou d'une démo face caméra + écran, d'enlever les reprises, les blancs ou les « pardon », de vérifier des raccords, de flouter un nom dans la barre de menu, de cacher une fausse manipulation à l'écran, ou de passer une vidéo très large en 16:9 sans perdre la caméra, même si la personne ne nomme pas le skill. Pas pour un montage avec animations, sous-titres ou b-rolls, ni pour écrire le script de la VSL.
---

# Monter une VSL en coupes seules

Une prise unique d'environ 17 minutes, un écran de diapos et une bulle caméra. La personne veut « juste des coupes correctes » : pas d'animation, pas de sous-titres, pas de zoom, pas de musique. Le spectateur doit croire à une prise propre. Ce skill reproduit le montage réel d'une VSL de novembre 2026 : une vingtaine de reprises retirées en trois passes, quatre accidents d'écran masqués, un nom flouté pendant toute la vidéo, la voix remontée à −14 LUFS, puis une version 16:9 contrôlée image par image.

Tout passe par un seul outil :

```bash
python3 scripts/vslcut.py <projet.json> <commande> [options] [--dry-run]
```

Lisez au moment où vous en avez besoin :

| Fichier | Pour |
|---|---|
| [references/coupes.md](references/coupes.md) | Ce qu'on enlève, ce qu'on laisse, où couper |
| [references/verification.md](references/verification.md) | Les quatre contrôles et comment les lire |
| [references/image.md](references/image.md) | Diapos tenues, flous fixes, version 16:9, calage |
| [references/pieges.md](references/pieges.md) | Ce qui a mal tourné le jour du montage d'origine |
| [references/config.md](references/config.md) | Chaque clé de `projet.json` et `edits.json` |

## Règles non négociables

1. **Rien n'est ajouté.** Ni carton, ni texte, ni zoom, ni musique, ni b-roll. Si la personne en demande, ce n'est plus ce skill.
2. **La source est en lecture seule.** Tout s'écrit dans le dossier de travail et dans `sorties/`. Aucune sortie n'est écrasée (`-v2`, `-v3`…).
3. **On coupe dans les silences.** Pas de silence, pas de coupe : la reprise reste et on le dit.
4. **Chaque retrait est vérifié par `coupes`** (avant, retiré, après, transcrits séparément) avant d'être livré. Une transcription du film entier ne prouve rien : Whisper y avale les reprises et répare les mots coupés.
5. **La sortie livrée a passé `controle`** : même nombre d'images que le plan, chaque image identique à la source hors diapos tenues, loudness à ±1 LU.
6. **Les médias et le dossier de travail ne vont jamais dans un dépôt public.** Ils contiennent la voix, le visage et parfois des données privées.

## Avant de commencer

- **Prérequis** : `ffmpeg` 5.1 ou plus et `ffprobe`, Python 3.9+, `numpy`, et au moins un moteur de transcription : `faster-whisper` (`pip install faster-whisper`) ou `whisper.cpp` (binaire `whisper-cli` + modèle ggml, chemins dans `WHISPER_CPP_BIN` et `WHISPER_CPP_MODEL`). Les deux, c'est mieux : l'un donne les horaires des mots, l'autre transcrit vite les petits morceaux, et ils se croisent sur les raccords douteux.
- **Le projet** : copiez `exemple/projet.json` et `exemple/edits.json` à côté des médias. Remplissez `source`, `capture_hd` (si 16:9), la taille de l'image et les rectangles `bulle`, `flous`, `zone_diapos`, `zone_controle` ([image.md](references/image.md)). Videz les `retraits`, `pauses`, `diapos_tenues` et `fondus` de l'exemple.
- **Ne demandez à la personne que** : ce qui est privé à l'écran (nom, agenda, onglets, comptes), le format final (large, 16:9 ou les deux), le mot-clé ou la pause à garder, et, à la fin, si une phrase retirée comptait. Le reste, décidez-le et dites-le.

## Le parcours

Commencez par voir tout l'enchaînement sans média ni écriture :

```bash
python3 scripts/vslcut.py exemple/projet.json parcours --dry-run
```

### 1. Vérifier et préparer

```bash
python3 scripts/vslcut.py projet.json verifier
python3 scripts/vslcut.py projet.json preparer
```

`verifier` contrôle les outils, la taille et la cadence de la source (constante, entière), la présence du son, et que `edits.json` tient dans la durée. `preparer` extrait le son (48 kHz et 16 kHz), calcule l'enveloppe en dB toutes les 5 ms, donne la loudness de la source (souvent −25 à −30 LUFS en OBS) et le nombre de silences. Une source sous −30 LUFS : descendez `blancs.seuil_db` vers −50.

### 2. Transcrire, détecter les diapos, repérer

```bash
python3 scripts/vslcut.py projet.json transcrire
python3 scripts/vslcut.py projet.json diapos
python3 scripts/vslcut.py projet.json reperer
python3 scripts/vslcut.py projet.json relecture --source
```

- `transcrire` : mots horodatés de toute la prise (`mots.json`) et texte lisible (`transcription.txt`).
- `diapos` : changements de diapo et **rafales** (allers-retours, fausses manipulations probables).
- `reperer` : doublons, reprises de groupe, mots de reprise, mots anormalement longs, mots incertains.
- `relecture --source` : la prise en morceaux de 4 à 9 s, chacun transcrit seul. **C'est là que sortent les reprises avalées.** Lisez `relecture-source.txt` en entier, puis `transcription.txt` comme un spectateur (faux départs, annonces sans suite).

Faites aussi une planche de toute la prise pour l'image : `planche --pas 10`, puis regardez chaque rafale de `diapos` avec `planche --de A --a B --pas 0.2`. Notez les accidents d'écran et tout élément privé, y compris dans les premières secondes.

### 3. Décider les coupes

Pour chaque reprise, regardez la fenêtre et ses silences :

```bash
python3 scripts/vslcut.py projet.json fenetre 17:20.5 21.3:22.8
python3 scripts/vslcut.py projet.json fenetre 40:42 --retranscrire --deux-modeles
```

Écrivez dans `edits.json` ([coupes.md](references/coupes.md)) :

- `retraits` : `[début, fin, "ce qui est retiré, mot pour mot"]`, ~0,15 s après le dernier mot gardé jusqu'à juste avant le mot repris ; on garde la dernière prise ;
- `pauses` : la pause avant le mot-clé (0,6 s gardées) ;
- `diapos_tenues` : `[début, fin, instant d'une image propre, "note"]` pour chaque accident d'écran ([image.md](references/image.md)) ;
- `fondus` : 20 ms sur les coupes dans un mot répété.

Dans `projet.json → image.flous`, le rectangle de chaque élément privé fixe : il sera flouté sur toute la durée.

### 4. Planifier et vérifier chaque coupe

```bash
python3 scripts/vslcut.py projet.json plan
python3 scripts/vslcut.py projet.json coupes
python3 scripts/vslcut.py projet.json coupes --deux-modeles --seulement 3,7   # les retraits douteux
```

`plan` écrit `timeline.json` : retraits appliqués, blancs ≥ 0,40 s ramenés à 0,24 s, pauses voulues gardées, débuts de changement de diapo préservés. Il signale un retrait fondu dans un blanc voisin. `coupes` affiche pour chaque retrait l'avant, le retiré et l'après transcrits séparément : l'avant finit sur un mot entier, le retiré ne contient que la reprise, l'après commence par un mot entier. Quand une ligne est douteuse, croisez avec le second modèle sur ce retrait seulement (sur processeur, il est lent). Corrigez `edits.json`, relancez `plan` et `coupes` jusqu'à ce que tout soit propre.

### 5. Rendre, d'abord un aperçu

```bash
python3 scripts/vslcut.py projet.json rendu --limite 60
python3 scripts/vslcut.py projet.json controle
python3 scripts/vslcut.py projet.json rendu
```

Le rendu assemble le son à l'échantillon près avec un fondu de 6 ms à chaque raccord, normalise la voix en deux passes (passe-haut 70 Hz, −14 LUFS, true peak −1,5 dB), pose les diapos tenues (bulle vivante par-dessus) et les flous sur le temps de la source, garde les images du plan, puis encode en H.264 avec la durée exacte du plan. Sur une machine chargée, l'aperçu de 60 s évite de perdre une heure sur un réglage faux.

### 6. Relire la sortie, puis repasser

```bash
python3 scripts/vslcut.py projet.json relecture
python3 scripts/vslcut.py projet.json raccords --deux-modeles --planche
python3 scripts/vslcut.py projet.json controle
```

Lisez `relecture.txt` en entier. Chaque reprise trouvée devient un retrait : retour à l'étape 4. **Comptez trois passes** sur une prise de 15 à 20 minutes. Arrêtez quand une relecture complète ne trouve plus rien et que `controle` est conforme.

### 7. Version 16:9 (si demandée)

```bash
python3 scripts/vslcut.py projet.json calage --t 120
python3 scripts/vslcut.py projet.json rendu169 --limite 60
python3 scripts/vslcut.py projet.json controle169
python3 scripts/vslcut.py projet.json rendu169
python3 scripts/vslcut.py projet.json controle169
```

`calage` mesure `decalage_hd` et `retard_images` entre la source et la capture HD ; reportez-les dans `format_169`. `rendu169` reprend les mêmes coupes et le même son (`voix.wav` du rendu complet), prend l'écran dans la capture HD pour des diapos nettes, replace la bulle de la source, recalcule les flous. Regardez une planche : le recadrage coupe les côtés des captures larges.

### 8. Livrer

Donnez à la personne, en quelques lignes :

- le chemin de la version livrée (la dernière **vérifiée**) et sa durée, avant → après ;
- le nombre de reprises retirées et de blancs raccourcis, la loudness mesurée ;
- les accidents d'écran masqués et les éléments floutés ;
- ce qui a été **laissé** exprès (reprise sans silence, hésitations) ;
- le résultat de `controle` (images identiques / attendues).

Gardez `edits.json`, `projet.json` et les rapports de `travail/` : une retouche demandée plus tard ne prend que `plan`, `coupes`, `rendu`, `controle`.

## Ce qui a pris du temps le jour d'origine

- Trois passes de coupes, parce que la transcription du film entier avait avalé la moitié des reprises.
- Deux raccords ratés (un mot coupé en fin de retrait, un retrait qui mordait sur le mot suivant), invisibles dans une transcription en contexte, rattrapés par les triplets avant / retiré / après et un second modèle.
- Des encodages plusieurs fois plus longs que le film sur une machine saturée par d'autres sessions, et une mise en veille en plein travail.

Le détail et les parades sont dans [pieges.md](references/pieges.md).
