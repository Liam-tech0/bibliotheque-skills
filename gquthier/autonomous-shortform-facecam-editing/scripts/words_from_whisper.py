#!/usr/bin/env python3
"""words_from_whisper.py — step 2: word-level transcript of the pre-cut voice (whisper.cpp), corrected and strictly monotonic.

usage:
  words_from_whisper.py <project_dir> [--model ~/.cache/whisper/ggml-large-v3-turbo.bin] [--lang fr]
                        [--prompt "brand vocabulary, names, product terms"] [--corrections corrections.json] [--print]

  corrections.json : [["heard phrase", "correct phrase"], ["hallucinated line", ""]]  (case/punctuation-insensitive, "" deletes)

outputs (in <project_dir>/media):
  words.json       [{"text","start","end"}, …]  seconds, strictly increasing — the backbone of every card, caption and SFX
  sentences.json   sentences split on . ! ? …
  transcript.txt   indexed words  "i@start text"  → what you read to write the storyboard (refs "w:i" / "we:i")
"""
import json, subprocess, sys, pathlib, re, os
def arg(name, default=None, flag=False):
    if flag: return name in sys.argv
    if name in sys.argv: return sys.argv[sys.argv.index(name) + 1]
    return default
PROJ = pathlib.Path(sys.argv[1]).resolve(); M = PROJ / 'media'
MODEL = os.path.expanduser(arg('--model', '~/.cache/whisper/ggml-large-v3-turbo.bin')); LANG = arg('--lang', 'fr'); PROMPT = arg('--prompt', '')
D = json.load(open(M / 'metadata.json'))['duration']
HALLUCINATIONS = ['Sous-titrage Société Radio-Canada', 'Sous-titrage ST\' 501', 'Amara.org', 'Merci d\'avoir regardé', 'Thanks for watching']
wav = M / 'voice.wav'
if not wav.exists():
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', str(M / 'voice.mp3'), '-ac', '1', '-ar', '16000', '-c:a', 'pcm_s16le', str(wav)], check=True)
cmd = ['whisper-cli', '-m', MODEL, '-f', str(wav), '-l', LANG, '-oj', '-of', str(M / 'whisper'), '-ml', '1', '-np']
if PROMPT: cmd += ['--prompt', PROMPT]
subprocess.run(cmd, check=True, capture_output=True)
d = json.load(open(M / 'whisper.json'))
# tokens → words (a continuation token has no leading space)
words = []
for s in d['transcription']:
    raw = s['text']; w = raw.strip()
    if not w: continue
    if words and not raw.startswith((' ', '\t')): words[-1]['text'] += w; words[-1]['end'] = s['offsets']['to'] / 1000
    else: words.append({'text': w, 'start': s['offsets']['from'] / 1000, 'end': s['offsets']['to'] / 1000})
# thousands groups "5 000" → one unbreakable word
i = 0
while i < len(words) - 1:
    if re.fullmatch(r'\d{1,3}', words[i]['text']) and re.fullmatch(r'\d{3}[.,!?;:…]*', words[i + 1]['text']):
        words[i]['text'] += ' ' + words[i + 1]['text']; words[i]['end'] = words[i + 1]['end']; del words[i + 1]
    else: i += 1
# corrections (phrase level, normalized match, keeps trailing punctuation)
norm = lambda w: re.sub(r"[^\w']", '', w.lower())
def replace_seq(old, new):
    o = [norm(x) for x in old.split()]; n = len(o); i = 0; c = 0
    while i <= len(words) - n:
        if [norm(w['text']) for w in words[i:i + n]] == o:
            m = re.search(r'[.,!?;:…]+$', words[i + n - 1]['text']); trail = m.group(0) if m else ''
            toks = new.split(); a = words[i]['start']; b = words[i + n - 1]['end']
            if toks and re.search(r'[.,!?;:…]$', toks[-1]): trail = ''
            dur = (b - a) / max(1, len(toks))
            words[i:i + n] = [{'text': t + (trail if k == len(toks) - 1 else ''), 'start': a + k * dur, 'end': a + (k + 1) * dur} for k, t in enumerate(toks)]
            i += len(toks); c += 1
        else: i += 1
    return c
corr = [[h, ''] for h in HALLUCINATIONS]
if arg('--corrections'): corr += json.load(open(arg('--corrections')))
applied = [(o, n, replace_seq(o, n)) for o, n in corr]
# strict monotonic timeline (whisper sometimes stamps words out of order or freezes timestamps)
n = len(words); bad = [False] * n; last = 0.0
for i in range(n):
    if words[i]['start'] < last - 0.02 or words[i]['end'] <= words[i]['start']: bad[i] = True
    else: last = words[i]['end']
i = 0
while i < n:
    if bad[i]:
        j = i
        while j < n and bad[j]: j += 1
        t0 = words[i - 1]['end'] if i > 0 else 0.0
        t1 = words[j]['start'] if j < n else min(D, t0 + 0.35 * (j - i))
        if t1 <= t0: t1 = t0 + 0.3 * (j - i)
        tot = sum(len(words[k]['text']) + 1 for k in range(i, j)); tt = t0
        for k in range(i, j):
            dd = (t1 - t0) * (len(words[k]['text']) + 1) / tot; words[k]['start'] = tt; words[k]['end'] = tt + dd; tt += dd
        i = j
    else: i += 1
for i in range(len(words)):
    if i and words[i]['start'] < words[i - 1]['start'] + 0.05: words[i]['start'] = words[i - 1]['start'] + 0.05
    if words[i]['end'] < words[i]['start'] + 0.05: words[i]['end'] = words[i]['start'] + 0.05
    if i and words[i - 1]['end'] > words[i]['start']: words[i - 1]['end'] = words[i]['start']
    words[i]['start'] = round(min(words[i]['start'], D), 3); words[i]['end'] = round(min(words[i]['end'], D), 3)
sents, cur = [], []
for w in words:
    cur.append(w)
    if re.search(r'[.!?…]$', w['text']): sents.append({'text': ' '.join(x['text'] for x in cur), 'start': cur[0]['start'], 'end': cur[-1]['end']}); cur = []
if cur: sents.append({'text': ' '.join(x['text'] for x in cur), 'start': cur[0]['start'], 'end': cur[-1]['end']})
json.dump(words, open(M / 'words.json', 'w'), ensure_ascii=False, indent=0)
json.dump(sents, open(M / 'sentences.json', 'w'), ensure_ascii=False, indent=1)
lines = []
for i, w in enumerate(words): lines.append(f"{i}@{w['start']:.2f} {w['text']}" + ('\n' if i % 7 == 6 else '  '))
(M / 'transcript.txt').write_text(''.join(lines) + '\n')
print(f"[words] {len(words)} words · {len(sents)} sentences · corrections: {[(o, n, c) for o, n, c in applied if c]}")
if arg('--print', flag=True): print((M / 'transcript.txt').read_text())
