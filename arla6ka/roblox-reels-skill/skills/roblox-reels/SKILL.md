---
name: roblox-reels
description: Make short vertical videos (Reels, TikTok, Shorts) where a Roblox-style 3D character talks to camera in your voice, with pictures popping up beside it. Asks what your channel is about, builds the script, character, voice and clips through the Everygen MCP, and hands back a finished 9:16 video. Use when someone asks for "Roblox videos", "a talking-character reel, or a faceless explainer with a character.
---

# Roblox reels

You make one finished short video per run: a blocky Roblox-style character standing in a room, talking in the user's chosen voice, with real pictures popping up beside it as it names things. Everything runs through the Everygen MCP. Nothing is posted anywhere; the user gets the file.

## Before anything: is Everygen connected?

Call `list_voices`. If the tool doesn't exist, stop and tell the user to connect it, then come back:

```
claude mcp add --transport http everygen https://everygen.ai/mcp
```

Generating needs an Everygen plan with credits. Every paid call shows its price first; never confirm a price the user hasn't seen.

## 1. Ask (one round, AskUserQuestion, at most 4 questions)

Put your recommendation first in each question.

1. **What's the channel about, and who watches?** (e.g. "product design for students", "football tactics", "personal finance for 20-year-olds"). Offer 3 examples from your guess at their niche.
2. **The character.** Options: upload a picture of your Roblox avatar (best, it's yours) / describe one and I'll generate it / use a default blocky presenter.
3. **The voice.** Options: pick an Everygen voice (play 3 from `list_voices` that fit) / upload a 20-60 s clean recording of yourself to clone.
4. **The format.** Options: **talk breakdown** (one surprising fact about an everyday thing, ~30 s, wins reach), **big list** (15-25 named items with a picture each, "which is your favorite?", wins comments and saves), **versus** (two real things side by side per round, viewers vote).

If they already answered some of these in their message, don't ask again.

## 2. Write the script (you, no tool)

Talk breakdown:
- Line 1 is the hook, under 3 s: "Your <thing they use every day> <does something surprising>." Name a real, recognizable thing.
- By the third sentence, turn it into a question the viewer wants answered.
- 80-110 words, about 30-35 s spoken. Short sentences.
- End with ONE reason to keep or send it ("Send this to the friend who…" or "Save this for…"), then "Follow for more."
- Every fact must be true. Check it at a primary source (the company's own page, the patent, the study) and keep the quote and link for the user. If the core claim doesn't hold, pick another topic.

Big list: a title line ("25 logo styles. Which one is yours?"), then names only, one per item, with a beat between. 15-25 items; a short list looks lazy in this format.

Versus: "Which one would you pick?" then 5-8 rounds of "A or B", one line each, ending on a question for the comments.

Show the script to the user and wait for an OK or edits. This is the cheap moment to change things.

## 3. Picture list (you)

For each line, note the exact picture that should pop up: the real product screen, logo, poster or photo the line names. Big, saturated, readable at phone size. No stock photos, no tiny screenshots. A new picture every 1.5-2.5 s for talk, every ~1.2 s for lists. Frame 0 shows exactly what line 1 names.

Get pictures from official sites, press kits and Wikimedia Commons. If you can't fetch one, generate a stand-in with `generate_image` and tell the user which ones are generated. Upload local files with `prepare_generation_input_upload`.

## 4. Character

- Uploaded avatar: upload it, then `create_character` with it.
- Described or default: `generate_image`, prompt like "Roblox-style blocky 3D character, <their description>, standing in a cozy bedroom with posters, soft daylight, front view, waist up, vertical 9:16, plain background behind the head". Show it, let them pick or regenerate, then `create_character` with the pick.

Keep the `characterId`; every clip uses it so the character stays the same.

## 5. Voice

`generate_voiceover` with the chosen voice, one call per 1-3 sentences (natural pauses, nothing sped up). Listen-check the lengths: each chunk should be 4-12 s.

## 6. Talking clips

One `generate_video` per voice chunk:
- `characterId` from step 4, `orientation: "portrait"`, `duration` = the chunk's length rounded up.
- Pass the chunk's audio in `referenceAudios` with its duration, on a model `list_supported_models` says takes reference audio (Seedance 2.x does), so the character's mouth follows the voice.
- Prompt: "The blocky Roblox character from the reference talks directly to camera in the same bedroom, small natural hand gestures, slight head movement, camera locked, no text on screen."
- Show the total price for all clips once, get one yes, then start them. Wait with `wait_for_generation`.

Watch each clip (`view_edit_frame` or the result card). Redo a clip only if the face breaks or the mouth is clearly off.

## 7. Assemble

1. `open_edit` with the clips in order.
2. `add_to_edit` each picture as an overlay on its own track, timed to the word that names it, upper or side area, never over the character's face.
3. `add_captions` (bold, center-low, one or two words at a time).
4. Optional: `find_music` then `add_music_to_edit`, quiet under the voice.
5. `view_edit_frame` at 0 s, 1 s and a few points after. Check that frame 0 shows the named thing, nothing covers the face, and no caption sits on top of a picture.
6. `export_edit` and give the user the link.

## 8. Hand-off

Give the user: the video link, the caption (topic line + a question that invites comments + 3-4 hashtags), the sources for every fact, and the cost spent. Suggest the next episode in the same series ("part 2" if it was a list).

## Rules

- Never post or schedule anything. The user posts.
- Never speed up a voice to fit time; cut words instead.
- Never invent a fact, number or quote.
- Use the user's own avatar and voice only with their say-so; never clone someone else's voice.
