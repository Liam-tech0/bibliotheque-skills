# Configuration

Deux fichiers par montage, hors du dépôt, à côté de vos médias :

- `projet.json` : chemins, mise en page de l'enregistrement, réglages. Change peu.
- `edits.json` : les décisions de montage (retraits, pauses, diapos tenues, fondus). Change à chaque passe.

Copiez `exemple/projet.json` et `exemple/edits.json` (une coach sportive fictive), puis remplacez tout. Les chemins relatifs partent du dossier de `projet.json`. Toute clé absente prend la valeur par défaut de `scripts/vslcut_lib/config.py`.

## projet.json

| Clé | Défaut | Rôle |
|---|---|---|
| `source` | — | Enregistrement principal : diapos + bulle caméra, avec la voix. Remplaçable par `VSLCUT_SOURCE` |
| `capture_hd` | — | Capture brute de l'écran en haute définition, pour le 16:9. Remplaçable par `VSLCUT_CAPTURE_HD` |
| `montage` | `edits.json` | Fichier des décisions |
| `dossier_travail` | `travail` | Fichiers intermédiaires (son, enveloppe, mots, plan, rapports) |
| `sortie`, `sortie_169` | `sorties/montage.mp4`, `sorties/montage-16x9.mp4` | Jamais écrasés : `-v2`, `-v3`… |
| `fps` | 30 | Entier. Une source à 29,97 i/s se convertit d'abord |
| `langue` | `fr` | Langue de transcription |
| `piste_son` | 0 | Piste de la voix si l'enregistrement en a plusieurs |

### transcription

| Clé | Défaut | Rôle |
|---|---|---|
| `mots` | `faster-whisper` | Moteur des mots horodatés (`transcrire`, `fenetre --retranscrire`) |
| `moteur` | `whisper.cpp` | Moteur des petits morceaux transcrits seuls (`coupes`, `relecture`, `raccords`) |
| `second_moteur` | aucun | Moteur croisé avec `--deux-modeles` |
| `invite_initiale` | `Euh, ok, pardon, voilà, donc.` | Invite faster-whisper qui l'incite à garder les hésitations |
| `faster_whisper` | `large-v3`, `int8`, 8 threads | Modèle et réglages |
| `whisper_cpp` | 6 threads | Binaire et modèle : `WHISPER_CPP_BIN`, `WHISPER_CPP_MODEL` |

Un seul moteur installé ? Mettez le même nom dans `mots` et `moteur`.

### blancs

| Clé | Défaut | Rôle |
|---|---|---|
| `seuil_db` | −45 | En dessous : silence |
| `min_s` | 0,40 | Blancs plus courts laissés tels quels |
| `garde_avant_s` + `garde_apres_s` | 0,14 + 0,10 | Silence gardé à chaque blanc raccourci (0,24 s) |
| `marge_diapo_s` | 0,8 | Un changement de diapo à moins de 0,8 s de la fin d'un blanc est préservé |
| `avance_diapo_s` | 0,1 | Retard de la détection sur le vrai changement |

### reperage

Listes propres à la langue : `mots_reprise` (pardon, enfin, euh, bref, voilà, ok, non, attendez), `doublons_permis` (« nous nous », « vous vous »), `mots_vides` (ignorés pour les reprises de groupe). Seuils : `mot_long_s` (1,0 s), `s_par_lettre` (0,22), `proba_min` (0,35), `ecart_max_s` (3 s entre deux prises).

### audio

`lufs` −14, `true_peak` −1,5, `lra` 11, `passe_haut_hz` 70, `fondu_ms` 6 (fondu à chaque raccord), `frequence` 48 000.

### image

`largeur`, `hauteur` de l'enregistrement principal, et en pixels de celui-ci : `bulle`, `flous` (liste), `zone_diapos`, `zone_controle`, chacun `{"x", "y", "l", "h"}`. `rayon_flou` 6. Voir [image.md](image.md).

### diapos

`images_s` 10 (images analysées par seconde), `seuil` 6 (écart moyen sur 255 pour compter un changement), `ecart_min_s` 0,3, `rafale_n` 3, `rafale_ecart_s` 1,5.

### verification

`contexte_s` 1,6 (avant/après de `coupes`), `silence_s` 0,6 (silence autour de chaque morceau), `morceau_min_s` 4 et `morceau_max_s` 9 (relecture), `raccord_s` 2,4 (fenêtre de `raccords`).

### controle

`taille` [60, 22] (réduction avant comparaison), `seuil` 2,0, `seuil_169` 3,0, `ecart_lufs` 1,0.

### encodage

`crf` 17, `preset` `medium`, `audio_kbps` 256, `empecher_veille` vrai (`caffeinate -i` sur macOS), `progression` vrai (`-stats`).

### format_169 (facultatif)

| Clé | Défaut | Rôle |
|---|---|---|
| `largeur`, `hauteur` | 1920, 1080 | Sortie |
| `x0` | 0 | Bord gauche de la bande gardée, en pixels de la source |
| `echelle_hd` | 2 | Capture HD = source × 2 (écran Retina) |
| `decalage_hd` | [0, 0] | `[dx, dy]` mesurés par `calage` |
| `retard_images` | 0 | Images de retard à donner à la capture HD (mesuré par `calage`) |
| `bulle_position`, `bulle_echelle` | place et échelle d'origine | Pour déplacer ou agrandir la bulle |
| `flous` | [] | Flous supplémentaires, en pixels de la sortie 16:9 |
| `marge_flou`, `rayon_flou` | 6, 10 | Marge ajoutée aux flous recalculés, intensité |
| `taille_hd` | lue par ffprobe | Taille de la capture HD, si vous travaillez à blanc |
| `crf` | 18 | |

## edits.json

```json
{
 "debut": 0.45,
 "fin": 50.3,
 "retraits": [[17.40, 19.45, "reprise : « Le programme dure, »"]],
 "pauses": [[44.97, 46.23, 0.6, "suspense avant le mot-clé"]],
 "diapos_tenues": [[36.35, 37.70, 36.20, "fenêtre de l'enregistreur ouverte par erreur"]],
 "fondus": [[40.95, 20]]
}
```

Tous les temps sont en secondes de la **source**.

| Clé | Format | Règle |
|---|---|---|
| `debut`, `fin` | secondes | Ce qui précède et suit est retiré |
| `retraits` | `[début, fin, note]` | Dans des silences, sans chevauchement, entre `debut` et `fin` |
| `pauses` | `[début, fin, garde, note]` | Un blanc voulu : `garde` secondes gardées au lieu de 0,24 |
| `diapos_tenues` | `[début, fin, instant_image, note]` | L'image de la source à `instant_image` couvre l'écran de `début` à `fin`, bulle vivante |
| `fondus` | `[instant, ms]` | Fondu d'entrée plus long au raccord qui commence à `instant` (fin d'un retrait) |

Les erreurs (chevauchement, retrait hors bornes, pause plus longue que son blanc) sont toutes listées d'un coup.

## Fichiers produits dans `travail/`

| Fichier | Par | Contenu |
|---|---|---|
| `audio48.wav`, `audio16.wav`, `enveloppe.npy` | `preparer` | Son de la source, enveloppe en dB toutes les 5 ms |
| `mots.json`, `transcription.txt` | `transcrire` | Mots horodatés, texte lisible |
| `diapos.json` | `diapos` | Changements de diapo, rafales |
| `candidats.txt` | `reperer` | Pistes de reprises |
| `timeline.json` | `plan` | Morceaux gardés en numéros d'image |
| `coupes.txt`, `relecture.txt`, `relecture-source.txt`, `raccords.txt` | contrôles | Rapports à lire |
| `coupe.wav`, `voix.wav`, `filtre.txt`, `filtre169.txt` | `rendu`, `rendu169` | Son monté et normalisé, graphes ffmpeg |
| `derniere_sortie.json` | `rendu`, `rendu169` | Quelle sortie vérifier, et si c'est un aperçu |
| `planches/` | `planche`, `raccords --planche` | Planches d'images |
