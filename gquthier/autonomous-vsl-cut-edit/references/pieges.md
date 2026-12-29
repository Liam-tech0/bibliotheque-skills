# Pièges rencontrés

Tous ont été vécus en montant une vraie VSL : une prise unique d'environ 17 minutes (écran de diapos + bulle caméra), ramenée à un peu plus de 16 minutes avec une vingtaine de reprises retirées, puis déclinée en 16:9. Ce sont eux qui font la valeur du skill.

## Transcription

**Whisper avale les reprises sur un long fichier.** C'est le piège principal. Transcrit d'un bloc, avec le contexte des phrases précédentes, « trois séances, trois séances, pardon, trois séances » devient une phrase propre. faster-whisper comme whisper.cpp le font. Conséquence vécue : **trois passes de coupes** (une dizaine de retraits, puis six de plus, puis quatre) avant que la relecture ne trouve plus rien. Parade : `relecture --source` avant la première passe (morceaux de 4 à 9 s transcrits sans contexte), `reperer` pour les mots anormalement longs, puis `relecture` sur chaque sortie.

**Un contrôle de raccord en contexte répare le mot coupé.** Transcrire 5 s autour d'un raccord dans la sortie peut écrire « questions » alors que le « qu » a été coupé. Deux raccords ratés sont passés ainsi au premier contrôle. Parade : `coupes` (avant, retiré, après, chacun seul) et un second modèle sur les cas douteux (`--deux-modeles`).

**Même en morceaux, un doublon prononcé d'un souffle peut disparaître.** « Donc donc chaque semaine » sans silence entre les deux « donc » ressort « Donc chaque semaine » même seul. Ce qui le trahit : un micro-silence de 40 ms dans `fenetre`, un mot trop long, ou le triplet de `coupes`.

**Les horaires de mots ne sont pas des points de coupe.** Ceux de whisper.cpp sans DTW sont souvent faux de plusieurs centaines de millisecondes (plusieurs mots au même instant). Ceux de faster-whisper sont meilleurs mais restent approximatifs. On coupe dans les silences de l'enveloppe (`fenetre`), pas sur un horaire de mot.

**Whisper invente du texte dans le silence et sur les morceaux très courts** (« Sous-titres réalisés par… », « Sous-titrage Société Radio-Canada »). Un « retiré » d'un seul mot (« Donc », 0,2 s) ressort ainsi dans `coupes` : ce n'est pas une erreur de coupe. Confirmez avec `fenetre` (niveau et silences) avant de croire à une reprise ou à un mot mangé.

**`python3 -I` masque les paquets installés avec `--user`** : faster-whisper « disparaît ». Lancez le script sans `-I`.

## Coupes

**Un retrait emporte le silence qui le touche.** Le plan ne raccourcit que les blancs entièrement à l'intérieur d'un morceau gardé. Un retrait qui commence 1 s après le dernier mot laisse 1 s de blanc au raccord. Commencez ~0,15 s après le dernier mot gardé.

**Une coupe dans un mot répété se fait dans l'occlusion du même son.** « combien ça cou-, ça coûte » : du silence de fermeture du « t » au silence de fermeture du « t ». Fondu de 20 ms à cet endroit.

**Une coupe qui tombe sur un changement de diapo saute visiblement.** Le plan garde le début du changement quand il tombe dans un blanc ; pour un retrait, vérifiez la planche de `raccords --planche`.

**Une annonce sans suite se coupe avec ce qui la suit.** « Regardez, je vous montre… » puis cinq secondes de diapos qui défilent sans démo : retirer l'annonce seule laisse les diapos qui sautent.

**Ce qu'on ne peut pas couper proprement, on le laisse.** Une reprise enchaînée sans aucun silence (« ce programme, pardon, nous l'adaptons ») reste, et on le dit à la personne.

## Image

**`select` + `setpts` et la cadence.** Avec `-fps_mode passthrough`, la dernière image du MP4 reçoit une durée nulle et disparaît à la lecture (une image de moins que le plan). Sans `-r`, ffmpeg peut dupliquer ou jeter des images. La bonne combinaison : `setpts=N/(fps*TB)` puis `-fps_mode cfr -r fps`, et `controle` qui compte les images.

**`-shortest` coupe la dernière image** si la voix normalisée est plus courte d'un souffle que la vidéo. Le rendu complète le son par du silence (`apad`) et fixe la durée exacte du plan (`-t`).

**`-loop 1` redécode le PNG à chaque image.** Quatre diapos tenues en `-loop 1` sur un film de 16 min = quatre décodages PNG par image pendant tout l'encodage. Une seule image en entrée, et `overlay=eof_action=repeat`, suffit.

**En yuv420p, `pad` arrondit les décalages au pixel pair.** Un décalage impair mesuré à la main sera faux d'un pixel ; `calage` mesure sur les vraies images.

**Le recadrage 16:9 coupe les côtés des captures larges.** Une colonne de tableau de bord disparaît. À regarder sur la planche avant de livrer.

**La bulle de la version 16:9 est moins nette que l'écran.** Elle vient de l'enregistrement principal, en basse définition. Ne l'agrandissez pas plus que l'écran (échelle par défaut = celle de l'écran).

## Machine et encodages

**Les encodages sont lents sur une machine saturée.** Le jour du montage, d'autres sessions tournaient en parallèle : un encodage de 16 minutes prenait plusieurs fois la durée du film, et une transcription faster-whisper sur processeur encore plus. Parades :

- un aperçu d'abord : `rendu --limite 60`, contrôlé, avant le film entier ;
- un seul encodage à la fois, les transcriptions de vérification avec whisper.cpp (GPU Metal sur Mac) plutôt que faster-whisper sur processeur ;
- le second modèle seulement sur les raccords douteux : `coupes --deux-modeles --seulement 3,7`. Sur une machine saturée, faster-whisper sur processeur a mis plus de 20 minutes sans finir pour six morceaux de deux secondes ;
- garder `audio48.wav`, `audio16.wav` et `enveloppe.npy` d'une passe à l'autre (`preparer` une seule fois) ;
- `preset` plus rapide pour les passes intermédiaires (`veryfast`), `medium` pour la livraison.

**Le Mac s'est mis en veille en plein travail.** Les encodages longs passent sous `caffeinate -i` sur macOS (`encodage.empecher_veille`).

**Ne jamais écraser une sortie.** Chaque rendu prend un nom libre (`-v2`, `-v3`…) et `derniere_sortie.json` dit lequel vérifier. La version livrée est la dernière **vérifiée**, pas la dernière rendue.

**Un plan périmé.** Modifier `edits.json` sans relancer `plan` fait rendre l'ancien montage. Les commandes refusent de rendre ou de vérifier si `edits.json` est plus récent que `timeline.json`.

## Après le montage

**Une VSL dit où elle doit être placée.** Une vidéo qui commence par « vous venez de réserver un appel » va sur la page d'après réservation, pas sur l'accueil. Relisez la première phrase avant de choisir la page.

**Le lecteur vidéo a ses propres réglages** (langue du bouton « activer le son », lecture automatique) : à vérifier sur la page publiée, pas dans le fichier.
