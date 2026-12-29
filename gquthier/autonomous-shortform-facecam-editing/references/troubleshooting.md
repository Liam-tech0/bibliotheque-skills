# Troubleshooting — symptôme → cause → fix, par étape

## prep.py
| symptôme | cause | fix |
|---|---|---|
| tourne > 10 min sur une source 4K | `silencedetect` décodait la vidéo | corrigé (`-vn`) ; si ça persiste : `--hwaccel videotoolbox` (macOS) / `cuda`, ou `--no-cut` |
| `face no-cv2` dans la ligne de sortie | OpenCV absent | `pip install opencv-python` ou `--face 0.51,0.47` |
| visage coupé en haut / trop d'air | `--fy` (0,45 par défaut) | `--fy 0.5` = plus d'air au-dessus ; `--band-crop 0.7` = cadre plus large |
| escaliers, meubles sur les bords | crop trop large | `--band-crop 0.6` (plus serré) |
| jump cuts qui hachent la phrase | seuil de silence trop haut | `--silence-db -38 --silence-min 0.5`, ou `--no-cut` |
| une reprise (« il y a l'IA… il y a l'IA ») reste | seul le silence est coupé | transcrire la source (`whisper-cli -osrt`), repérer la répétition, `--cut a-b` |
| `ffmpeg` s'arrête après la 1re itération d'une boucle | ffmpeg lit stdin | toujours `-nostdin` (déjà dans les scripts) |

## words_from_whisper.py
| symptôme | cause | fix |
|---|---|---|
| `whisper-cli: command not found` | whisper.cpp absent | `brew install whisper-cpp` ; modèle : `~/.cache/whisper/ggml-large-v3-turbo.bin` (`--model` sinon) |
| mots collés (`rap` + `ide`) ou coupés | `-ml 1` sort des tokens | géré (recollage sans espace de tête) — ne pas enlever |
| noms de marque massacrés (« Cloud Code », « OpenClo ») | vocabulaire inconnu | les mettre dans `--prompt`, puis `corrections.json` `[["Cloud Code","Claude Code"]]` |
| une phrase entière manque | whisper saute parfois 2-4 s | réécouter le segment (`ffmpeg -ss … -t … voice.wav`) et ajouter les mots via une correction sur le mot voisin |
| deux captions superposées, erreur layout `content_overlap` au check | timestamps non monotones | géré (monotonie stricte) ; si ça revient, relancer avec `--prompt` plus court |
| « Sous-titrage Société Radio-Canada » à la fin | hallucination whisper | supprimée d'office ; ajouter d'autres motifs dans `HALLUCINATIONS` |
| `5` et `000` en deux captions | nombre découpé | géré (fusion insécable) — vérifier `transcript.txt` |

## capture_site.mjs / make_broll.sh
| symptôme | cause | fix |
|---|---|---|
| `Error [ERR_MODULE_NOT_FOUND]: Cannot find package 'playwright'` | playwright installé ailleurs que dans le cwd | `cd <projet> && npm i playwright` (le script résout depuis le cwd) |
| `browserType.launch: Executable doesn't exist` | Chromium non téléchargé | `npx playwright install chromium` |
| cookie banner / chat dans la capture | sélecteurs non couverts | ajouter les sélecteurs dans `addStyleTag` du script |
| `y0…: unbound variable` | `$var` suivi d'un caractère UTF-8 sous `set -u` | corrigé (`${var}`) ; écrire `${y0}` dans vos propres scripts |
| B-roll qui ne défile pas / défile à l'envers | `y1` > hauteur − viewport (clampé) | choisir `y0:y1` dans `[0, H−760]` (H = hauteur de `page-1080.png`) |

## build.py
| symptôme | cause | fix |
|---|---|---|
| `missing media/band.mp4 — run prep.py` | prep pas lancé / autre dossier | `prep.py <source> <projet>` |
| `KeyError: 'w'` / `IndexError` sur une ref | `w:i` hors du transcript | indices dans `media/transcript.txt` (0 … n−1) |
| `missing sfx: ticks, ding` dans la ligne de sortie | kit absent | `make_sfx.sh assets` (ou déposer des mp3 dans `assets/sfx`) |
| `no music bed` | `assets/music/bed.mp3` absent | `make_sfx.sh assets --music 60` ou copier un bed |
| police par défaut (Times/Arial) au rendu | `fonts.files` ne pointe pas sur des fichiers présents | `ls assets/fonts` et corriger `brand.json` |
| image cassée dans un `stamp`/`proof` | `img` inexistant dans `assets/site` | nom sans extension, tel que listé par `capture_site.mjs` |

## npx hyperframes check / lint (messages exacts rencontrés)
| message | cause | fix |
|---|---|---|
| `gsap_exit_missing_hard_kill` (error) — *A `to` tween that ends at autoAlpha 0 crosses a clip start boundary* | fondu de sortie qui chevauche le début d'un clip | émettre `tl.set(el,{autoAlpha:0})` juste après, ou ne pas tweener l'alpha quand il ne change pas (fait dans build.py) |
| `duplicate_audio_track` (warning ×100+) | plusieurs `<audio>` sans `data-duration` sur la même piste | piste unique `12+k` et `data-duration` réelle (fait) |
| `video_nested_in_timed_element` (error) | `<video data-start>` dans un wrapper `data-start` | timer la vidéo OU le wrapper (le B-roll : wrapper non timé) |
| `media_missing_id` (error) | `<audio>` sans `id` | tout média a un `id` (générés) |
| `gsap_css_transform_conflict` (error) | `transform` CSS + tween sur la même propriété | position initiale via `top`, tween sur `y` |
| `audio_volume_tween_overrides_gain` (warning) | tween `volume` qui part d'une autre valeur que `data-volume` | `fromTo` depuis la valeur de `data-volume` (pas de fade-in) |
| `studio_missing_editable_id` (warning) | clips sans `id` | ids `cap{i}` / `card{n}` (fait) |
| `timeline_track_too_dense` (warning) | > ~40 clips sur une piste | captions réparties sur 3 pistes (fait) ; informatif |
| `duplicate_media_discovery_risk` (warning) | deux vidéos identiques `src` | acceptable (band + vert sont différents) |
| `hevc_preview_codec` (info) | un média HEVC | ré-encoder en H.264 (`prep.py` le fait) |
| `content_overlap` (layout error) à t = … | deux captions visibles en même temps | mots non monotones → relancer `words_from_whisper.py` ; ou une carte qui déborde de sa zone |
| `0 sample(s)` / `0/0 text checks` | un lint error a coupé les audits | corriger les erreurs lint d'abord |
| `Continuing render despite lint issues` | warnings restants | normal ; `--strict` pour bloquer |
| `Composition has zero duration` | pas de `data-duration` ni timeline | build.py écrit `data-duration` sur `#root` — vérifier que `metadata.json → duration` > 0 |
| première image vide / carte en fondu | tween d'entrée à t=0 | corrigé (from `opacity:1` sur le premier panel) ; vérifier `snapshot --at 0,0.05` |
| élément visible avant son mot | pas d'`opacity:0` initial | tout élément différé porte `style="opacity:0"` (fait) — même règle pour vos nouveaux archétypes |
| takeover qui déborde | mot trop long | 1 mot (2 max) ; la taille s'adapte à la longueur |

## render
| symptôme | cause | fix |
|---|---|---|
| rendu 5× plus lent que la vidéo | GPU logiciel | `export PRODUCER_BROWSER_GPU_MODE=hardware` (macOS) ; `--quality draft` pour itérer |
| durée du fichier ≠ durée attendue | `data-duration` obsolète | `ffprobe out.mp4` fait foi ; rebuild |
| image figée sur une vidéo | keyframes rares | tous les médias en `-g 30 -keyint_min 30` (prep, make_broll) |
| emoji / icônes en carrés vides | glyphes Apple absents du headless | SVG inline (flèche, étoiles) — jamais d'emoji |

## audio
| symptôme | cause | fix |
|---|---|---|
| SFX inaudibles | fichiers quasi muets (pic −20 dB) | `make_sfx.sh` affiche les pics ; régénérer « loud, punchy », renormaliser |
| bed trop fort | `bed_volume` | 0,07 par défaut (≈ 18 dB sous la voix) ; mesurer, pas deviner |
| mix qui clippe (TP > −1 dBTP) | trop de hits simultanés | `audio.sfx_scale: 0.85` dans `brand.json` |
| rendu muet | `<audio>` sans `id` ou piste manquante | voir lint `media_missing_id` |
| `POST /v1/music` 400 | nom d'artiste dans le prompt | décrire la texture |

## remove_background.sh (cutout)
| symptôme | cause | fix |
|---|---|---|
| job à 0 % CPU sans fin | le fichier source a été réécrit pendant la lecture | travailler sur `band-src.mp4` (fait) ; ne jamais relancer `prep.py` pendant |
| `Weights cached: no` puis long silence | téléchargement du modèle u2net (176 Mo) | attendre ; `npx hyperframes remove-background --info` |
| bords qui scintillent | modèle u2net image par image | `--quality best`, fond papier clair (les halos se voient moins) |
