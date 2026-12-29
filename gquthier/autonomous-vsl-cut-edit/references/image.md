# L'image : diapos tenues, flous fixes, version 16:9

Le montage ne rajoute rien à l'image. Il en cache seulement ce qui ne devait pas s'y trouver.

## L'enregistrement type

Un enregistrement OBS (ou équivalent) où l'écran de diapos occupe tout le cadre et la caméra est une **bulle** incrustée dans un coin. Souvent, l'écran est capturé réduit (par exemple 1720×720 pour un écran 3440×1440) et l'outil garde à côté une **capture brute de l'écran en haute définition**. Le montage travaille sur l'enregistrement principal ; la version 16:9 va chercher l'écran dans la capture HD.

Décrivez la mise en page dans `projet.json → image` (pixels de l'enregistrement principal) :

| Clé | Rôle |
|---|---|
| `bulle` | Rectangle de la bulle caméra. Reposée vivante par-dessus les diapos tenues, reprise pour le 16:9 |
| `flous` | Rectangles floutés sur toute la durée |
| `zone_diapos` | Zone lue pour détecter les changements de diapo, sans la bulle |
| `zone_controle` | Zone comparée image par image, sans la bulle ni les flous |

Pour mesurer ces rectangles : `planche --de 60 --a 61 --pas 1` sort une image, ouvrez-la dans n'importe quel éditeur qui affiche les coordonnées.

## Accidents de navigation : la diapo tenue

Une diapo qui avance puis revient, un onglet du navigateur ouvert par erreur, la fenêtre de l'outil d'enregistrement qui passe devant, un site affiché trop tôt. La voix, elle, continue et est bonne. On ne coupe pas : on **tient la diapo** qui était à l'écran juste avant (ou juste après) pendant l'accident, et la bulle reste vivante par-dessus.

1. `diapos` liste les changements de diapo et signale les **rafales** (au moins trois changements espacés de moins de 1,5 s) : c'est là que se cachent les allers-retours et les fausses manipulations. Une vraie suite rapide de diapos se garde.
2. Regardez chaque rafale image par image : `planche --de 34 --a 39 --pas 0.2`.
3. Déclarez la diapo tenue dans `edits.json → diapos_tenues` : `[début, fin, instant_de_l_image_propre, "note"]`, en secondes de la source.

Le jour du montage d'origine, quatre accidents ont été masqués ainsi : un aller-retour de diapos, des onglets ouverts par erreur pendant plusieurs secondes, un site affiché en passant, la fenêtre de l'enregistreur. Quand l'accident s'accompagne d'une phrase sans suite (« regardez, je vous montre » sans démo), on retire plutôt le passage entier.

## Un élément privé sur toute la durée : le flou fixe

La barre de menu affiche le prochain événement d'agenda, avec le nom d'une personne. Une notification, un nom de compte, un onglet. S'il reste à la même place, un **flou fixe sur toute la durée** suffit (`image.flous`), même là où l'élément n'apparaît pas : c'est plus sûr qu'un flou par moments.

Pour le trouver, il faut chercher : `planche --pas 10` sur toute la prise, puis regarder chaque vignette, y compris les toutes premières secondes et le premier essai raté s'il est dans le fichier. Un onglet peut n'apparaître en entier que 0,2 s pendant un changement d'espace : une planche toutes les 10 s le rate, inspectez les rafales.

## La version 16:9 depuis la capture HD

Un enregistrement très large (2,39:1) se regarde mal sur un lecteur 16:9. La demande typique : « format normal, coupe les côtés, qu'on voie la caméra ».

`rendu169` refait l'image, avec **les mêmes coupes et le même son** que le montage principal :

1. Une bande de la source de H × 16/9 pixels de large à partir de `x0` (par exemple 1280 px sur 720 de haut), choisie pour contenir l'essentiel des diapos et la bulle.
2. **L'écran est pris dans la capture HD**, pas agrandi depuis la source : les diapos restent nettes en 1920×1080.
3. La **bulle est reprise de la source** et replacée à sa position, à la même échelle (elle est un peu moins nette que l'écran : c'est normal, elle n'existe qu'en basse définition).
4. Les diapos tenues sont refaites depuis la capture HD, les flous recalculés dans la nouvelle géométrie (avec une marge), plus les flous propres au 16:9 si besoin.

### Caler la capture HD : `calage`

La capture HD n'est pas exactement la source × 2 : l'outil d'enregistrement rogne et décale l'écran, et la capture HD peut avoir une image d'avance. Il faut mesurer :

- `decalage_hd = [dx, dy]` tel que le pixel (x, y) de la source corresponde au pixel (2x − dx, 2y − dy) de la capture HD ;
- `retard_images` : de combien d'images retarder la capture HD (positif si elle est en avance).

```bash
python3 scripts/vslcut.py projet.json diapos          # il faut un changement de diapo isolé
python3 scripts/vslcut.py projet.json calage --t 120  # un instant où l'écran est immobile
```

```text
  decalage_hd : [60, 40] (écart moyen 1.9 sur 255 ; au-delà de 8, essayez un autre instant --t)
  retard_images : 1 (changement de diapo vu à l'image 15 dans la source, 14 dans la capture HD, vers 2:03.10)
```

Reportez les deux valeurs dans `format_169`, faites un aperçu (`rendu169 --limite 60`), puis `controle169`. Un écart systématique d'une image dans le contrôle = `retard_images` faux.

### Ce que le recadrage fait perdre

Les côtés. Une capture d'écran large (un tableau de bord, une liste de campagnes) perd sa colonne de gauche ou de droite. Si la voix commente ce qui est coupé (« regardez la colonne de gauche »), déplacez `x0` pour ce passage ou gardez la version large.
