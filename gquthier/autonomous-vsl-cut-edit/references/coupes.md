# Repérer les reprises et placer les coupes

Le brief d'un montage « coupes seules » tient en une phrase : on ne rajoute rien, on enlève ce qui accroche. Pas d'animation, pas de sous-titres, pas de zoom, pas de musique. Le spectateur doit croire à une prise propre.

## Ce qu'on enlève

| Genre | Exemple (fictif) | Décision |
|---|---|---|
| Faux départ | « Et il faudra, » … « Dans cette vidéo, je vais… » | Retirer le faux départ et son silence |
| Reprise | « Le programme dure, le programme dure douze semaines. » | Garder la **dernière** prise, la plus propre |
| Doublon | « donc donc », « on a, on a » | Retirer le premier |
| Reprise avec excuse | « Ce que vous mangez compte, pardon, ce que vous mangez compte… » | Retirer jusqu'à « pardon, » compris |
| Mot de liaison raté | « les séances, enfin, les entraînements… » | Retirer « les séances, enfin, » |
| Annonce sans suite | « Regardez, je vous montre. » et aucune démo derrière | Retirer l'annonce et les diapos qui sautent avec |
| Commentaire de tournage | « voilà, super, », « mais ok, », un « pardon » murmuré | Retirer |
| Blanc | 1,2 s de silence entre deux phrases | Ramené à 0,24 s automatiquement |

## Ce qu'on laisse

- **Une reprise sans silence pour couper.** « Ce programme, pardon, nous l'adaptons à vous » enchaîné d'un souffle : couper ferait un saut audible. On laisse, et on le dit dans le compte rendu.
- **Les petites hésitations** qui font naturel. Un « euh » isolé ne se coupe que s'il s'entend vraiment.
- **Une pause voulue.** Le silence avant le mot-clé, avant un chiffre, avant la promesse. Déclarez-la dans `pauses` (0,6 s gardées), sinon le raccourcissement des blancs la mange.
- **Le début d'un changement de diapo.** Le plan garde automatiquement l'instant où la diapo change quand il tombe dans un blanc (voir `marge_diapo_s`).

## Trouver les reprises : trois lectures, pas une

Whisper ne transcrit pas ce qui a été dit. Il écrit la phrase la plus probable. Sur un fichier de 17 minutes, avec le contexte des phrases précédentes, il **efface les reprises** : « le programme dure, le programme dure » devient « le programme dure ». Il réécrit aussi un mot tronqué en mot entier. Une seule transcription laisse donc passer la moitié des reprises. Le jour du montage d'origine, il a fallu trois passes de coupes pour les trouver toutes.

1. **`transcrire` puis `reperer`.** Mots horodatés de toute la prise, puis une liste de pistes : doublons, reprises de groupe (« le programme … le programme »), mots de reprise (`pardon`, `enfin`, `voilà`…), **mots anormalement longs** (un mot de 1,3 s cache souvent une reprise avalée) et mots incertains. Ce sont des pistes, pas des coupes.
2. **`relecture --source`.** La prise découpée en morceaux de 4 à 9 s, coupés aux creux d'énergie, chacun transcrit **seul, sans contexte** (whisper.cpp `-mc 0`, faster-whisper `condition_on_previous_text=False`). Sans la phrase d'avant, le modèle n'a plus de quoi « corriger » : les doublons ressortent. Lisez tout le fichier, du début à la fin.
3. **Lire `transcription.txt` en entier** comme un spectateur : phrases abandonnées, annonces sans suite, passages hors sujet.

Même en morceaux, le modèle peut encore avaler un doublon prononcé d'un souffle (« Donc donc chaque semaine » rendu « Donc chaque semaine »). Ce qui le trahit alors : un mot trop long, un minuscule silence dans `fenetre`, ou le triplet de `coupes` une fois la coupe posée.

## Placer une coupe

Chaque retrait de `edits.json` est `[début, fin, "note"]` en secondes de la **source**. Pour trouver les bons instants :

```bash
python3 scripts/vslcut.py projet.json fenetre 17:20.5 21.3:22.8
```

```text
== 0:17.00 – 0:20.50
   mots : [17.01]fin. [18.39]Le [18.62]programme [19.16]dure, [19.48]le [19.71]programme [20.26]dure
   silences < -42 dB : 17.23-18.37(-61) 19.42-19.47(-48)
== 0:21.30 – 0:22.80
   mots : [21.38]semaines. [22.04]Donc [22.36]donc [22.68]chaque
   silences < -42 dB : 21.40-22.02(-63) 22.31-22.35(-46)
```

Ici : retrait `[17.40, 19.45]` (0,17 s gardées après « fin. », coupe dans le micro-silence avant le second « le ») et `[21.55, 22.33]` (premier « Donc »).

Les horaires des mots servent à se repérer. **Les silences servent à couper** : les horaires de mots de Whisper sont approximatifs (ceux de whisper.cpp sans DTW encore plus). Règles :

- **Couper dans un silence**, jamais dans un mot. `--retranscrire` retranscrit la fenêtre seule pour confirmer.
- **Un retrait commence ~0,15 s après le dernier mot gardé et finit juste avant le mot repris.** Le silence qui reste de part et d'autre fait le raccord (0,2 à 0,3 s). Un blanc collé à un retrait n'est pas raccourci par le plan : c'est le retrait qui le règle.
- **Garder la dernière prise.** La personne se reprend parce que la première était mauvaise.
- **Un mot répété sans silence** (« combien ça cou-, ça coûte ») se coupe dans l'**occlusion du même phonème** : du silence de fermeture du « t » de la première prise à celui de la seconde. Ajoutez un fondu plus long à cet endroit (`fondus : [[fin_du_retrait, 20]]`).
- **Pas de silence, pas de coupe.** Laissez et notez-le.

## Blancs et pauses

`plan` réduit tout silence de plus de `min_s` (0,40 s) sous `seuil_db` (−45 dB) à `garde_avant_s` + `garde_apres_s` = 0,24 s : 0,14 s après le dernier mot, 0,10 s avant le suivant. Assez pour respirer, trop court pour qu'on remarque la coupe. Une pause déclarée garde sa durée (60 % avant la coupe, 40 % après).

Si la prise est très basse (−30 LUFS ou moins, voir `preparer`), le seuil de −45 dB confond souffle et silence : descendez vers −50 dB et réécoutez un raccord.

## Le fichier de décisions

```json
{
 "debut": 0.45, "fin": 50.3,
 "retraits": [[17.40, 19.45, "reprise : « Le programme dure, »"]],
 "pauses": [[44.97, 46.23, 0.6, "suspense avant le mot-clé"]],
 "diapos_tenues": [[36.35, 37.70, 36.20, "fenêtre de l'enregistreur ouverte par erreur → diapo tenue"]],
 "fondus": [[40.95, 20]]
}
```

L'exemple complet est dans [`exemple/edits.json`](../exemple/edits.json).

`debut` et `fin` retirent ce qui précède la première phrase et suit la dernière. Chaque note dit ce qui a été retiré, mot pour mot : c'est elle qui s'affiche dans `coupes`, `raccords` et le compte rendu.
