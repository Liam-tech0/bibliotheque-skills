"""Deux moteurs de transcription interchangeables : faster-whisper (Python) et whisper.cpp (binaire).

Règle tirée du montage d'origine : pour vérifier une coupe, on transcrit chaque petit morceau SEUL et sans
contexte (whisper.cpp -mc 0, faster-whisper condition_on_previous_text=False). Sur un long fichier, le modèle
« avale » les reprises et les mots coupés : il écrit la phrase qu'il attendait, pas celle qui a été dite.
"""
import json
import os
import pathlib
import tempfile
import wave


class FasterWhisper:
    nom = "faster-whisper"

    def __init__(self, reglages, langue, invite, executeur):
        self.r, self.langue, self.invite, self.ex = reglages, langue, invite, executeur
        self._m = None

    def _modele(self):
        if self._m is None:
            try:
                from faster_whisper import WhisperModel
            except ImportError:
                raise SystemExit("faster-whisper absent : pip install faster-whisper (ou passez transcription.moteur à whisper.cpp). "
                                 "Ne lancez pas python avec -I : il masque les paquets installés avec --user.")
            self._m = WhisperModel(self.r["modele"], device="cpu", compute_type=self.r["compute_type"],
                                   cpu_threads=int(self.r["threads"]))
        return self._m

    def _transcrire(self, audio, mots):
        # l'invite (« euh, pardon… ») aide à garder les hésitations dans les mots horodatés ;
        # les morceaux de vérification se transcrivent sans rien : ni contexte, ni invite
        segs, _ = self._modele().transcribe(
            audio, language=self.langue, word_timestamps=mots, vad_filter=False,
            condition_on_previous_text=False, beam_size=int(self.r["beam_size"]),
            initial_prompt=(self.invite or None) if mots else None)
        return list(segs)

    def textes(self, fichiers):
        if self.ex.a_blanc:
            self.ex.dire("  [à blanc] faster-whisper %s sans contexte sur %d fichiers" % (self.r["modele"], len(fichiers)))
            return {f: "[à blanc]" for f in fichiers}
        return {f: " ".join(s.text.strip() for s in self._transcrire(str(f), False)) for f in fichiers}

    def mots(self, wav16, a=None, b=None):
        if self.ex.a_blanc:
            self.ex.dire("  [à blanc] faster-whisper %s, mots horodatés, %s" % (self.r["modele"], wav16))
            return []
        if a is None:
            audio, decal = str(wav16), 0.0
        else:
            from .audio import lire_wav
            x, sr = lire_wav(wav16)
            audio, decal = x[int(a * sr):int(b * sr), 0], a
        out = []
        for s in self._transcrire(audio, True):
            for w in s.words or []:
                out.append([round(decal + w.start, 3), round(decal + w.end, 3), w.word.strip(), round(w.probability, 3)])
        return out


class WhisperCpp:
    nom = "whisper.cpp"

    def __init__(self, reglages, langue, invite, executeur):
        self.r, self.langue, self.invite, self.ex = reglages, langue, invite, executeur
        self.bin = os.environ.get("WHISPER_CPP_BIN") or reglages.get("binaire") or "whisper-cli"
        self.modele = os.environ.get("WHISPER_CPP_MODEL") or reglages.get("modele")
        if self.modele:
            self.modele = os.path.expanduser(self.modele)

    def _base(self):
        if not self.modele and not self.ex.a_blanc:
            raise SystemExit("whisper.cpp : indiquez le modèle ggml dans WHISPER_CPP_MODEL (ex. ggml-large-v3-turbo.bin)")
        return [self.bin, "-m", self.modele or "$WHISPER_CPP_MODEL", "-l", self.langue, "-t", str(self.r["threads"]), "-mc", "0", "-np"]

    def textes(self, fichiers):
        # un seul processus pour tous les fichiers : le modèle n'est chargé qu'une fois
        self.ex.lancer(self._base() + ["-otxt"] + [str(f) for f in fichiers], capture="texte")
        if self.ex.a_blanc:
            return {f: "[à blanc]" for f in fichiers}
        out = {}
        for f in fichiers:
            t = pathlib.Path(str(f) + ".txt")
            out[f] = t.read_text(encoding="utf-8").replace("\n", " ").strip() if t.exists() else "??"
        return out

    def mots(self, wav16, a=None, b=None):
        if self.ex.a_blanc:
            self.ex.lancer(self._base() + ["-ml", "1", "-sow", "-oj", "-of", "<sortie>", str(wav16)])
            return []
        with tempfile.TemporaryDirectory() as tmp:
            src, decal = str(wav16), 0.0
            if a is not None:
                src, decal = os.path.join(tmp, "fenetre.wav"), a
                _extrait(wav16, src, a, b)
            pref = os.path.join(tmp, "mots")
            self.ex.lancer(self._base() + ["-ml", "1", "-sow", "-oj", "-of", pref, src], capture="texte")
            j = json.loads(pathlib.Path(pref + ".json").read_text(encoding="utf-8"))
        out = []
        for seg in j.get("transcription", []):
            mot = seg.get("text", "").strip()
            if mot:
                o = seg["offsets"]
                out.append([round(decal + o["from"] / 1000, 3), round(decal + o["to"] / 1000, 3), mot, None])
        return out


def _extrait(src, dst, a, b):
    w = wave.open(str(src))
    sr, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
    w.setpos(int(a * sr))
    data = w.readframes(int((b - a) * sr))
    w.close()
    o = wave.open(dst, "wb")
    o.setnchannels(ch)
    o.setsampwidth(sw)
    o.setframerate(sr)
    o.writeframes(data)
    o.close()


def moteur(projet, executeur, nom=None):
    t = projet.c["transcription"]
    nom = nom or t["moteur"]
    if nom == "faster-whisper":
        return FasterWhisper(t["faster_whisper"], projet.c["langue"], t["invite_initiale"], executeur)
    if nom == "whisper.cpp":
        return WhisperCpp(t["whisper_cpp"], projet.c["langue"], t["invite_initiale"], executeur)
    raise SystemExit("moteur de transcription inconnu : %s" % nom)
