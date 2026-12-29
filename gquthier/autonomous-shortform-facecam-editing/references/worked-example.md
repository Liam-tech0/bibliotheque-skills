# Exemple de bout en bout (anonymisé)

Marque fictive **Nova** (`nova.example`), un CRM pour restaurants. Prise de 40 s, français, une personne face caméra.

## 0. Projet
```bash
SK=~/skills/autonomous-facecam-editing; P=~/ads/nova-hook-a; mkdir -p $P && cd $P && npm init -y >/dev/null && npm i playwright
bash $SK/scripts/setup_assets.sh $P
```

## 1. Pré-cut + crops
```bash
python3 $SK/scripts/prep.py ~/rushes/nova-take-3.mp4 $P --square --mirror
# [prep] nova-take-3.mp4 3840x2160 41.8s → 40.02s · 3 segment(s) · face cv2 (9/10 frames) cx=0.51 cy=0.47 · band 1000x1000 crop 1404x1404@1256,388 · vert crop 996x1770@1460,220 · mirror
ffmpeg -y -ss 3 -i media/band.mp4 -frames:v 1 media/check.jpg      # regarder : visage ≈ 40 % de la largeur, rien de gênant sur les bords
```
Deux silences (1,1 s à 12,4 s et 0,7 s à 27,9 s) ont été coupés : `metadata.json → keep` = `[[0,12.4],[13.5,27.9],[28.6,41.8]]`
→ raccords à **12,4 s** et **26,8 s** dans la timeline finale (il faudra un changement de mode sur chacun).

## 2. Transcript
```bash
python3 $SK/scripts/words_from_whisper.py $P --lang fr --prompt "Nova, CRM pour restaurants, réservations, no-show, TheFork, Zenchef" --print
```
```
0@0.12 Si  1@0.28 tu  2@0.41 gères  3@0.70 un  4@0.78 restaurant,  5@1.40 tu  6@1.52 perds  7@1.80 20 %
8@2.35 de  9@2.45 tes  10@2.60 réservations  11@3.20 en  12@3.30 no-show.  13@4.10 20 %.  14@5.02 Chaque  15@5.30 soir,
16@5.60 des  17@5.75 tables  18@6.05 vides,  19@6.60 du  20@6.72 staff  21@6.95 payé  22@7.30 pour  23@7.45 rien.  24@8.20 Les
25@8.35 plateformes  26@8.90 te  27@9.02 prennent  28@9.35 3  29@9.60 euros  30@9.90 par  31@10.05 couvert,  32@10.80 et  33@10.95 elles
34@11.15 gardent  35@11.55 tes  36@11.70 clients.  37@12.45 Nova,  38@13.00 c'est  39@13.20 ton  40@13.40 CRM,  41@13.95 chez
42@14.10 toi.  43@14.80 Rappel  44@15.15 SMS  45@15.55 automatique,  46@16.30 acompte  47@16.80 en  48@16.95 un  49@17.05 clic,
50@17.60 liste  51@17.85 d'attente  52@18.30 qui  53@18.45 se  54@18.60 remplit  55@19.00 toute  56@19.25 seule.  57@20.10 Résultat
58@20.75 chez  59@20.90 nos  60@21.05 clients  61@21.50 :  62@21.80 moins  63@22.05 70 %  64@22.70 de  65@22.80 no-show
66@23.40 en  67@23.55 30  68@23.80 jours.  69@24.60 Pas  70@24.80 de  71@24.90 commission,  72@25.60 pas  73@25.75 d'engagement,
74@26.40 tes  75@26.55 clients  76@26.85 restent  77@27.20 tes  78@27.35 clients.  79@28.20 La  80@28.35 Brasserie  81@28.80 Lumière
82@29.30 a  83@29.40 récupéré  84@29.90 4 200  85@30.50 euros  86@30.85 le  87@30.95 premier  88@31.30 mois.  89@32.10 Essaie
90@32.45 Nova  91@32.85 gratuitement  92@33.50 pendant  93@33.80 30  94@34.05 jours,  95@34.60 clique  96@34.90 sur  97@35.05 le
98@35.15 lien,  99@35.40 on  100@35.55 installe  101@35.95 tout  102@36.20 pour  103@36.35 toi  104@36.70 en  105@36.85 24  106@37.10 heures.
```
Corrections : aucune ici (les noms propres étaient dans le prompt). Sinon → `corrections.json` puis relancer.

## 3. Marque
```bash
node $SK/scripts/capture_site.mjs https://nova.example assets      # → assets/site/00-hero.png, 01-features.png, 02-pricing.png, 03-reviews.png …
bash $SK/scripts/make_broll.sh assets/broll/page-1080.png assets/broll hero:0:600:5 features:900:1500:5 reviews:2100:2700:4
cp $SK/examples/brand.example.json brand.json     # accent #e0562b, navy #1b1b2f, paper #fbf7f2, cta {"title":"Zéro no-show avec *Nova*.","offer":"30 jours gratuits","button":"Essayer Nova"}
ELEVENLABS_API_KEY=… bash $SK/scripts/make_sfx.sh assets --music 45
```

## 4. Storyboard — raisonnement beat par beat
| # | mots | phrase | mode | carte | pourquoi |
|---|---|---|---|---|---|
| 1 | 0-13 | « tu perds 20 % de tes réservations en no-show. 20 %. » | `split` | `countup` 0→20 % rouge à `w:7`, sub « en no-show » à `w:12` | un chiffre = count-up ; rouge = douleur ; le « 20 %. » répété (w:13) = punch |
| 2 | 14-23 | « tables vides, staff payé pour rien » | `fullhim` | `chips` rouges « Tables vides » `w:17`, « Staff payé pour rien » `w:21` | énumération courte et rapide → chips sur le visage serré |
| 3 | 24-36 | « les plateformes te prennent 3 € par couvert et gardent tes clients » | `split` | `countup` 0→3 € rouge à `w:28`, sub « …et gardent tes clients » `w:34` | deuxième chiffre ; raccord de pré-cut à 12,4 s juste après → le beat 4 change de mode |
| 4 | 37-42 | « Nova, c'est ton CRM, chez toi. » | `solo` | `title` « *Nova*, ton CRM. Chez toi. » | le pivot produit ; cercle + bannière = respiration ; cache le raccord 12,4 s |
| 5 | 43-56 | « rappel SMS, acompte en un clic, liste d'attente » | `split` | `list` 3 lignes bleues `w:43`, `w:46`, `w:50`, glow `w:54` | 3 features = liste qui pop mot par mot |
| 6 | 57-68 | « moins 70 % de no-show en 30 jours » | `full` | `takeover` « −70 %. » vert à `w:63`, after « de no-show en 30 jours » `w:66` | le chiffre émotionnel → plein écran, 4 s |
| 7 | 69-78 | « pas de commission, pas d'engagement, tes clients restent tes clients » | `split` | `list` : « Commission » rouge `w:71` barrée `w:72`… puis « Tes clients restent *tes clients* » vert `w:76` glow `w:78` | liste à barrer ; raccord 26,8 s couvert par le changement fullhim→split ? non : split→split — on met `"start": 26.8` sur ce beat avec mode `solo` |
| 8 | 79-88 | « la Brasserie Lumière a récupéré 4 200 € le premier mois » | `split` | `proof` to 4 200 € à `w:84`, label « récupérés le 1er mois », img `03-reviews`, stars `w:87` | preuve sociale chiffrée + vraie page avis |
| 9 | 89-94 | « essaie Nova gratuitement 30 jours » | `solo` | `countup` 0→30 « jours » bleu à `w:93`, label « gratuits » | chiffre + respiration avant le CTA |
| 10 | 95-106 | « clique sur le lien, on installe tout en 24 h » | `split` | `cta` à `w:95` | les 3 dernières secondes, toujours |

```json
{"name": "nova-hook-a", "beats": [
 {"start": 0, "mode": "split", "punch": ["w:7", "w:13"],
  "card": {"type": "countup", "kicker": "Si tu gères un restaurant", "from": 0, "to": 20, "suffix": "%", "at": "w:7", "dur": 0.9, "tone": "red",
           "label": "de tes réservations", "sub": "perdues en _no-show_", "sub_at": "w:12"}},
 {"start": "w:14", "mode": "fullhim", "punch": ["w:18"],
  "card": {"type": "chips", "chips": [{"text": "Tables _vides_", "tone": "red", "at": "w:17"}, {"text": "Staff _payé pour rien_", "tone": "red", "at": "w:21"}]}},
 {"start": "w:24", "mode": "split", "punch": ["w:28"],
  "card": {"type": "countup", "kicker": "Les plateformes", "from": 0, "to": 3, "suffix": "€", "at": "w:28", "dur": 0.7, "tone": "red",
           "label": "par couvert", "sub": "…et elles _gardent tes clients_", "sub_at": "w:34"}},
 {"start": "w:37", "mode": "solo",
  "card": {"type": "title", "kicker": "Le pivot", "title": "*Nova*, ton CRM. Chez toi.", "detail": "Tes réservations, tes clients, ta base", "detail_at": "w:41"}},
 {"start": "w:43", "mode": "split",
  "card": {"type": "list", "kicker": "Ce que Nova fait tout seul", "rows": [{"text": "Rappel *SMS* automatique", "at": "w:43"}, {"text": "Acompte en *un clic*", "at": "w:46"},
           {"text": "Liste d'attente qui se +remplit seule+", "tone": "green", "at": "w:50", "glow_at": "w:54"}]}},
 {"start": "w:57", "mode": "full",
  "card": {"type": "takeover", "kicker": "Résultat chez nos clients", "word": "−70 %.", "at": "w:63", "tone": "green", "after": "de no-show en 30 jours", "after_at": "w:66"}},
 {"start": 26.8, "mode": "solo",
  "card": {"type": "list", "kicker": "Zéro piège", "rows": [{"text": "_Commission_", "tone": "red", "at": "w:71", "strike_at": "w:72"}, {"text": "_Engagement_", "tone": "red", "at": "w:73", "strike_at": "w:74"},
           {"text": "Tes clients restent +tes clients+", "tone": "green", "at": "w:76", "glow_at": "w:78"}]}},
 {"start": "w:79", "mode": "split", "punch": ["w:84"],
  "card": {"type": "proof", "kicker": "La Brasserie Lumière", "to": 4200, "suffix": "€", "at": "w:84", "dur": 1.2, "label": "récupérés le premier mois", "note": "4,9 / 5", "img": "03-reviews", "stars_at": "w:87"}},
 {"start": "w:89", "mode": "solo", "punch": ["w:93"],
  "card": {"type": "countup", "kicker": "Essaie Nova", "from": 0, "to": 30, "suffix": "jours", "at": "w:93", "dur": 0.7, "tone": "blue", "label": "gratuits", "sub": "installé pour toi en *24 h*", "sub_at": "w:105"}},
 {"start": "w:95", "mode": "split", "punch": ["w:95"], "card": {"type": "cta", "at": "w:95"}}
]}
```
Note : le beat 9 est écrasé par le beat 10 dès `w:95` (le CTA gagne) — c'est voulu : le count-up « 30 jours » vit 2,6 s.

## 5. Build → check → look → render → verify
```bash
python3 $SK/scripts/build.py $P
# [build] 40.02s · 10 beats · 10 cards · 61 caption chunks · 34 SFX → public/index.html
export PRODUCER_BROWSER_GPU_MODE=hardware
npx hyperframes check public            # doit finir par "Check passed" avec 0 error(s)
npx hyperframes snapshot public --at 0.05,2.4,6,9.6,13.6,17,22.3,27.5,30,33.5,38 --no-end
open public/snapshots/contact-sheet.jpg  # LOOK : première frame pleine ? chips sur le visage ? takeover dans la largeur ? CTA complet ?
npx hyperframes render public -o out-draft.mp4 --fps 30 --quality draft && bash $SK/scripts/qa.sh out-draft.mp4
npx hyperframes render public -o nova-hook-a-v1.mp4 --fps 30 --quality high     # après validation des snapshots
```
Livraison : `nova-hook-a-v1.mp4` + le dossier (brand.json, storyboard.json, assets/, media/). Une retouche = éditer le
storyboard → `build` → `check` → `render`, 3 minutes.
