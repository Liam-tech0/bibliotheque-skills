# Vérifier chaque raccord, puis chaque image

Un montage en coupes seules se rate en silence : un mot coupé à moitié, une reprise oubliée, une image en trop. Rien ne plante, le fichier sort, et c'est le spectateur qui l'entend. D'où quatre contrôles, dans cet ordre, à chaque passe de coupes.

## 1. `coupes` : chaque retrait en trois morceaux séparés

```bash
python3 scripts/vslcut.py projet.json coupes --deux-modeles
```

Pour chaque retrait, trois morceaux de la source sont transcrits **chacun seul**, entourés de 0,6 s de silence : 1,6 s avant, la partie retirée, 1,6 s après.

```text
01  0:17.40–0:19.45  [reprise : « Le programme dure, »]
    whisper.cpp     …à m'envoyer à la fin.  ||RETIRÉ : Le programme dure,||  Le programme dure douze…
    faster-whisper  …à m'envoyer à la fin.  ||RETIRÉ : Le programme dure.||  le programme dure douze…
```

Lisez chaque ligne :

- l'**avant** finit sur un mot entier ;
- le **retiré** ne contient que la reprise (pas un mot utile, pas la moitié d'un mot) ;
- l'**après** commence par un mot entier. « …estions » au lieu de « questions » : le retrait mord sur le mot suivant, reculez sa fin.

Pourquoi trois morceaux et pas une transcription du résultat ? Parce qu'un modèle qui lit le raccord dans son contexte **répare** le mot coupé : il entend « …our les » et écrit « pour les ». Le jour du montage d'origine, deux raccords ratés (un mot coupé en fin de retrait, un « on a » qui mordait sur le mot suivant) n'ont été vus qu'ainsi, puis tranchés en croisant un second modèle.

Un retiré très court (un seul mot) sort parfois une phrase inventée (« Sous-titrage… ») : le modèle hallucine sur moins d'une demi-seconde. Ce n'est pas un problème de coupe ; `fenetre` le confirme.

`--deux-modeles` ajoute `transcription.second_moteur`. Quand les deux modèles divergent sur un raccord, c'est ce raccord qu'on réécoute et qu'on élargit de quelques centièmes.

## 2. `relecture` : toute la sortie en petits morceaux

```bash
python3 scripts/vslcut.py projet.json relecture
```

Le son de la dernière sortie, découpé en morceaux de 4 à 9 s aux creux d'énergie, chaque morceau transcrit seul. Le fichier `travail/relecture.txt` se lit **en entier**, comme un spectateur :

```text
  0:15.30  Le programme dure douze semaines.
  0:17.37  Donc chaque semaine, trois séances de trente minutes, pas une de plus.
```

C'est là qu'on trouve les reprises que la première lecture avait avalées. Chaque trouvaille devient un retrait de plus, puis `plan`, `coupes`, `rendu`, `relecture` : c'est une passe. Comptez-en trois sur une prise de 15 à 20 minutes.

## 3. `raccords` : chaque coupe écoutée dans la sortie

```bash
python3 scripts/vslcut.py projet.json raccords --deux-modeles --planche
```

Pour chaque retrait, 2,4 s de part et d'autre du raccord, dans la sortie, transcrites seules. On vérifie que la phrase recollée a un sens et une seule prise. `--tous` ajoute les blancs raccourcis. `--planche` fait une planche des images juste avant et juste après chaque raccord : un saut de diapo ou de cadrage se voit d'un coup d'œil.

## 4. `controle` : image par image

```bash
python3 scripts/vslcut.py projet.json controle
```

- **Le compte** : la sortie doit avoir exactement le nombre d'images du plan. Une image de moins ou de plus = un problème de cadence (voir les pièges sur `-fps_mode`).
- **L'identité** : chaque image de la sortie, réduite à 60×22 en gris sur `zone_controle`, est comparée à l'image de la source qu'elle est censée être. Les diapos tenues sont exclues. Un écart > 2 sur 255 est signalé, avec le décalage d'images qui irait mieux : un décalage constant de +1 ou −1 trahit une erreur de cadence ou de retard.
- **La loudness** : mesure EBU R128 de la sortie, à ±1 LU de la cible (−14 LUFS par défaut).

Le contrôle tolère un décalage d'un pixel (la réduction l'absorbe). Il ne voit ni un flou mal placé ni un élément privé : ça se regarde sur les planches.

`controle169` fait la même chose pour la version 16:9 : la zone de contrôle de la source est ramenée dans la bande recadrée, puis comparée à la même zone de la sortie, seuil 3.

## Ce qu'aucun contrôle ne remplace

Écoutez au casque les cinq raccords les plus délicats (mots répétés sans silence, coupes dans une occlusion) et regardez les planches. Puis faites relire la liste des retraits à la personne qui a parlé : elle seule sait si une phrase retirée comptait.
