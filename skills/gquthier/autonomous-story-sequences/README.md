<div align="center">

<img src="https://img.shields.io/badge/MARKETING-CONTENT-6E56CF?style=flat-square&labelColor=6E56CF&color=1A1A1A" alt="MARKETING · CONTENT">

# Autonomous Story Sequences

### Instagram stories you type in ten minutes instead of rewriting at 11pm.

Most AI copy comes back as a slide deck that doesn't fit the app.<br>This returns the exact text, cut into the exact boxes,<br>in the order you will type them.

<br>

<a href="https://bizos.cc">
<img src="https://img.shields.io/badge/BizOS-build%20autonomous%20companies-0A0A0A?style=for-the-badge&labelColor=0A0A0A" alt="BizOS — build autonomous companies">
</a>

<br><br>

<a href="https://x.com/gauthierthiry"><img src="https://img.shields.io/badge/@gauthierthiry-0A0A0A?style=flat-square&logo=x&logoColor=white" alt="X"></a>
<a href="https://youtube.com/@gquthier"><img src="https://img.shields.io/badge/@gquthier-FF0000?style=flat-square&logo=youtube&logoColor=white" alt="YouTube"></a>

<br>

<sub>Claude Code skill · 6-story narrative framework · copywriting recipes per story · the arithmetic test for honest scarcity · 9:16 safe zones and image selection · one line of output = one Instagram text box</sub>

</div>

---

## The problem this solves

Most AI-written stories come back as a slide deck: a headline, a subhead, a bullet list, a call-to-action button. Then you sit in front of Instagram and realise none of it fits. The text is too long for a text box. The layout assumes a design tool. The sticker suggestions clutter the frame. You end up rewriting everything at 11pm.

This skill outputs the only thing that is actually useful: **the exact text, cut into the exact boxes, in the order you will type them.**

```
Almost 400.

That's how many <products> are parked in <places> right now.

Four hundred people who decided their weekends were worth more…
```

Three lines. Three text boxes. You open Instagram, pick the photo, tap the text tool, and type. That's the whole workflow.

---

## What you get

**A narrative framework.** Six roles, one per story — hook, confrontation, resolution, proof, scarcity, call to action. Each with a job stated in one sentence, a structure template, and the specific way it usually fails.

**A copywriting method.** How to cut prose into boxes that survive a phone screen. The three hook types ranked by strength. Why story two must never mention the product. The sandwich structure for the resolution. Verbatim-or-nothing for social proof.

**The arithmetic test for scarcity.** If you cannot write the sentence *"it takes X weeks to make, we can only do Y at a time, so what we start this month is what's ready by <the deadline that matters to them>"*, then there is no scarcity. Don't invent one. It is the single mistake a brand does not recover from.

**Design rules for the frame.** The 9:16 canvas split into zones — 0-15% belongs to Instagram's chrome, 15-55% is where the boxes stack, 55-85% is where your subject lives, 85-100% is the reply bar. Which follows a photo selection rule most people get backwards: **you need empty space at the top and your subject at the bottom.** A centred subject is disqualified before you even open the text tool.

**A delivery format.** One markdown file, one code block per story, one line per text box — so the person publishing can copy from top to bottom without thinking.

---

## Install

```bash
git clone https://github.com/gquthier/autonomous-story-sequences.git ~/.claude/skills/story-sequence
```

Then, in Claude Code:

```
/story-sequence
```

Or just ask for what you want — *"write me a story sequence about X"* — and the skill loads itself.

---

## How to use it

Point it at your brand material first. It reads before it writes, and it will refuse to invent a number.

```
Write a 6-story sequence on the theme of <emotion>.
Brand context is in <path or URL>.
The offer is <offer>. The real constraint is <constraint>.
```

It comes back with a markdown file: six stories, each with the copy cut into boxes, plus a primary and an alternate image recommendation per story. If a figure appears in two contradictory versions across your site and your internal docs, it stops and flags it at the top of the document instead of picking one silently.

---

## Repo layout

```
SKILL.md                      the process, the framework, the revision loop
references/
  COPYWRITING.md              recipes story by story, phrase library, fatal errors
  DESIGN.md                   typography, safe zones, image selection and prep
  OUTPUT-FORMAT.md            the exact deliverable template
```

`SKILL.md` is the entry point. The three reference files load on demand, so the skill stays cheap in context until it actually needs them.

---

## The rules it will not break

- Never invent a figure. Contradictions get escalated, not resolved silently.
- Never reformulate a customer testimonial. Verbatim or it doesn't ship.
- Never manufacture urgency that fails the arithmetic test.
- Never recommend an image without looking at it.
- Never put two actions in the call to action.
- Never comment on its own honesty. *"This isn't a sales tactic"* weakens the constraint it's attached to. State the fact and stop.

---

<div align="center">

<br>

### Building something that runs itself?

**[bizos.cc](https://bizos.cc)** — build autonomous companies.

<br>

<a href="https://x.com/gauthierthiry"><img src="https://img.shields.io/badge/@gauthierthiry-0A0A0A?style=flat-square&logo=x&logoColor=white" alt="X"></a>
<a href="https://youtube.com/@gquthier"><img src="https://img.shields.io/badge/@gquthier-FF0000?style=flat-square&logo=youtube&logoColor=white" alt="YouTube"></a>

<br><br>

<sub>Built by <a href="https://x.com/gauthierthiry">Gauthier Thiry</a> · MIT License</sub>

</div>
