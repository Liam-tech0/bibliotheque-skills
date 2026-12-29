# Design — typography, frame, images

The format is native: nothing is composed in Figma or Canva, everything is typed inside Instagram. So the design lives entirely in **the text tool settings** and **the choice of photo**.

---

## The Instagram settings

1. Story → import the photo (vertical) → **Text** tool (Aa).
2. Font: **Classic**. It has the best legibility-to-neutrality ratio — the others date the story.
3. Turn on the **highlight** (the Aa icon with a solid background) → black text on a rounded white box.
4. Alignment: **left**.
5. Size: the default, or one notch down if the box exceeds three lines.
6. **One box, confirm, open a new one.** Never type everything into a single text field: separate fields are what create the stacked blocks and the visual rhythm.
7. Stack the boxes top to bottom, with real space between each.

Why white highlight rather than bare text: it guarantees legibility over any background, it gives a consistent editorial look across stories, and it survives Instagram's compression. White text with no background becomes unreadable the moment the photo has a bright area.

---

## The frame

Format: **1080 × 1920** (9:16).

Zones:

| Zone | Height | Use |
|---|---|---|
| **Top** | 0-15% | ⛔ off limits — avatar, account name, progress bar |
| **Text** | 15-55% | ✅ where the boxes stack |
| **Subject** | 55-85% | ✅ the product, the person, the scene |
| **Bottom** | 85-100% | ⛔ off limits — "Send message" bar, swipe up |

Direct consequence for photo selection: **you need emptiness at the top and subject at the bottom.** A photo with a centred subject will not work — the text lands on it.

---

## Choosing the photo

**Visually verify every image.** Open it and look. Never trust the filename, the alt text, or a catalogue description: that's how a photo ships with protective film still on the product, or a third party's logo in frame.

Criteria, in order of importance:

1. **Natively vertical.** A crop from a horizontal photo always shows — clipped edges, cut subject, off-balance composition.
2. **Quiet top third.** Sky, light foliage, wall, blur, water. A busy top makes white boxes look dirty and unreadable.
3. **Subject in the bottom third**, whole and recognisable under the text.
4. **Never text over a face.** If the face sits high in frame, change photo or move the boxes down.
5. **Natural light**, golden hour where possible. Studio shots read as "catalogue" and break the intimacy of the format.
6. **Series coherence.** All six photos must look like they come from the same world — same palette, same kind of light. Mixing studio, lifestyle and screenshots makes the sequence feel disorganised.
7. **Visual loop**: reuse the story 1 photo (or a variant of the same place) for the last story. It creates a sense of ending.

**Discard — and document the reason for** any image that:
- contradicts the narrative (a setting that undercuts "handmade in our workshop", a vehicle that undercuts "accessible to anyone")
- shows an unfinished product: packaging, protective film, labels, workshop dust
- has **third-party branding** visible in frame
- carries burned-in text (it will fight the boxes)

Write those exclusions into the `README.txt` of the image folder so they don't come back next sequence.

---

## The proof story, specifically

The best social proof image isn't a photo: it's a **hand-built mosaic** of review screenshots, customer DMs, comments and video testimonial thumbnails, laid over a blurred or dark photo background.

Mosaic rules:
- **Raw screenshots**, never re-typeset quotes. The screenshot look *is* the proof.
- High density: the quantity *is* the message, individual legibility is secondary.
- Mix the sources (reviews, DMs, video, comments) — it proves it isn't fabricated.
- **One single text box** on top, at the top.
- Leave a quiet strip at the top of the mosaic to seat that box.

This is the only screen in the sequence that needs composing. Flag it as an asset to produce if it doesn't exist.

---

## Preparing the files

**Instagram rejects WebP.** Convert systematically:

```bash
# one image
sips -s format jpeg -s formatOptions 92 in.webp --out out.jpg

# a whole folder
for f in *.webp; do sips -s format jpeg -s formatOptions 92 "$f" --out "${f%.webp}.jpg"; done
```

Quality 92: above it, file size climbs with no visible gain after Instagram's own recompression; below it, flat sky gradients start banding.

Name files by their role, not by their source:

```
01-hook-<subject>.jpg
02-confrontation-<subject>.jpg
03-resolution-<subject>.jpg
04-proof-mosaic.jpg
05-scarcity-<subject>.jpg
06-cta-<subject>.jpg
```

Ship the folder with a `README.txt`: image → story mapping, alternates, and the list of discarded assets with reasons.

---

## Final check

Before delivering, run each story past these five questions:

1. Does the text land inside the 15-55% band?
2. Does the subject stay visible and whole beneath the boxes?
3. Does any box run past three lines?
4. Do the six photos look like they belong to the same series?
5. Is there anything in frame that contradicts what the text says?
