"""Son : extraction, enveloppe en dB, assemblage à l'échantillon près avec micro-fondus, loudness en deux passes.

numpy n'est importé qu'à l'appel (le mode à blanc et le plan n'en ont pas besoin).
"""
import json
import wave


def _np():
    try:
        import numpy as np  # noqa: WPS433
    except ImportError:
        raise SystemExit("numpy est nécessaire pour cette étape : pip install numpy")
    return np


def lire_wav(chemin):
    np = _np()
    w = wave.open(str(chemin))
    sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
    if w.getsampwidth() != 2:
        raise SystemExit("%s : WAV 16 bits attendu" % chemin)
    x = np.frombuffer(w.readframes(n), np.int16).astype(np.float32) / 32768
    w.close()
    return x.reshape(-1, ch), sr


def ecrire_wav(chemin, y, sr):
    np = _np()
    if y.ndim == 1:
        y = y[:, None]
    w = wave.open(str(chemin), "wb")
    w.setnchannels(y.shape[1])
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
    w.close()


def enveloppe(x, sr, fenetre_s=0.02, pas_s=0.005):
    """Niveau en dB (énergie moyenne sur 20 ms), un point toutes les 5 ms."""
    np = _np()
    if x.ndim > 1:
        x = x.mean(axis=1)
    hop, win = max(1, int(sr * pas_s)), max(1, int(sr * fenetre_s))
    e = np.convolve(x.astype(np.float64) ** 2, np.ones(win) / win, "same")[::hop]
    return 10 * np.log10(e + 1e-12)


def assembler(x, sr, fps, morceaux, fondus=(), fondu_ms=6):
    """Recolle les morceaux gardés. Fondu de fondu_ms à chaque raccord, plus long là où edits.json le demande."""
    np = _np()
    F = int(sr * fondu_ms / 1000)
    longs = {int(round(t * fps)): int(sr * ms / 1000) for t, ms in fondus}
    out = []
    for i, p in enumerate(morceaux):
        a, b = int(round(p["a"] * sr / fps)), int(round(p["b"] * sr / fps))
        seg = x[a:b].copy()
        n = len(seg)
        if i > 0:
            fi = min(longs.get(p["a"], F), n)
            seg[:fi] *= np.linspace(0, 1, fi)[:, None]
        if i < len(morceaux) - 1:
            fo = min(F, n)
            seg[n - fo:] *= np.linspace(1, 0, fo)[:, None]
        out.append(seg)
    return np.concatenate(out) if out else x[:0]


def filtre_loudnorm(a, mesure=None):
    base = "highpass=f=%d,loudnorm=I=%s:TP=%s:LRA=%s" % (a["passe_haut_hz"], a["lufs"], a["true_peak"], a["lra"])
    if mesure is None:
        return base + ":print_format=json"
    return base + (":measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:"
                   "measured_thresh={input_thresh}:offset={target_offset}:linear=true").format(**mesure)


def lire_mesure_loudnorm(texte):
    j = texte[texte.rfind("{"):texte.rfind("}") + 1]
    return json.loads(j)


def lire_lufs_ebur128(texte):
    """Valeur « I: » du résumé de ffmpeg -af ebur128."""
    i = texte.rfind("Integrated loudness")
    zone = texte[i:] if i >= 0 else texte
    for ligne in zone.splitlines():
        ligne = ligne.strip()
        if ligne.startswith("I:"):
            return float(ligne.split()[1])
    return None


def extrait_entoure(src, dst, a, b, silence_s=0.6):
    """Copie [a, b] d'un WAV et l'entoure de silence (sans numpy). Un mot collé au bord se transcrit mal."""
    w = wave.open(str(src))
    sr, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
    a = max(0.0, a)
    w.setpos(min(w.getnframes(), int(a * sr)))
    data = w.readframes(max(0, int((b - a) * sr)))
    w.close()
    vide = b"\x00" * (int(silence_s * sr) * ch * sw)
    o = wave.open(str(dst), "wb")
    o.setnchannels(ch)
    o.setsampwidth(sw)
    o.setframerate(sr)
    o.writeframes(vide + data + vide)
    o.close()
