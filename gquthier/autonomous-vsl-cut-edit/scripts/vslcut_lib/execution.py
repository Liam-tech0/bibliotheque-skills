"""Lancer ffmpeg, ffprobe et whisper, ou seulement les afficher en mode à blanc."""
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile


def outil(nom):
    """ffmpeg, ffprobe : chemin pris dans FFMPEG / FFPROBE, sinon dans le PATH."""
    return os.environ.get(nom.upper()) or nom


def court(texte):
    """Chemins affichés relatifs au dossier courant, dossiers temporaires abrégés."""
    texte = str(texte)
    ici = os.getcwd().rstrip(os.sep) + os.sep
    for tmp in {tempfile.gettempdir(), os.path.realpath(tempfile.gettempdir())}:
        texte = re.sub(re.escape(tmp.rstrip(os.sep)) + r"/tmp[\w]+", "<tmp>", texte)
    return texte.replace(ici, "")


def montrer(cmd, largeur=220):
    morceaux = []
    for x in cmd:
        x = court(x)
        if len(x) > 120:
            x = x[:100] + "…(" + str(len(x)) + " car.)"
        morceaux.append(shlex.quote(x))
    texte = " ".join(morceaux)
    return texte if len(texte) <= largeur * 3 else texte[: largeur * 3] + " …"


class Executeur:
    """Toutes les commandes externes passent par ici.

    a_blanc : rien n'est lancé ni écrit, chaque commande est affichée.
    empecher_veille : sur macOS, les encodages longs passent sous `caffeinate -i`
    (le Mac s'est mis en veille en plein travail le jour du montage d'origine).
    """

    def __init__(self, a_blanc=False, empecher_veille=False):
        self.a_blanc = a_blanc
        self.empecher_veille = bool(empecher_veille and sys.platform == "darwin" and shutil.which("caffeinate"))

    def dire(self, texte):
        print(court(texte), flush=True)

    def lancer(self, cmd, long=False, capture=None, check=True, entree=None):
        """capture : None, "texte" ou "octets". Renvoie stdout capturé, stderr si texte demandé et stdout vide."""
        cmd = [str(c) for c in cmd]
        if long and self.empecher_veille:
            cmd = ["caffeinate", "-i"] + cmd
        if self.a_blanc:
            self.dire("  [à blanc] " + montrer(cmd))
            return None
        if capture is None:
            subprocess.run(cmd, check=check, input=entree)
            return None
        r = subprocess.run(cmd, check=check, capture_output=True, input=entree)
        if capture == "octets":
            return r.stdout
        return r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace")

    def ffmpeg(self, *args, long=False, capture=None, check=True):
        return self.lancer([outil("ffmpeg"), "-nostdin", "-hide_banner", *args], long=long, capture=capture, check=check)


def sonder(fichier):
    """Largeur, hauteur, images/s, durée et présence du son, par ffprobe. Lancé même à blanc (lecture seule)."""
    r = subprocess.run(
        [outil("ffprobe"), "-v", "error", "-show_streams", "-show_format", "-of", "json", str(fichier)],
        capture_output=True, check=True,
    )
    j = json.loads(r.stdout.decode("utf-8"))
    video = next((s for s in j.get("streams", []) if s.get("codec_type") == "video"), None)
    audio = next((s for s in j.get("streams", []) if s.get("codec_type") == "audio"), None)

    def frac(x):
        if not x or x == "0/0":
            return 0.0
        a, _, b = x.partition("/")
        return float(a) / float(b or 1)

    return {
        "largeur": int(video["width"]) if video else 0,
        "hauteur": int(video["height"]) if video else 0,
        "fps": frac(video.get("r_frame_rate")) if video else 0.0,
        "fps_moyen": frac(video.get("avg_frame_rate")) if video else 0.0,
        "duree": float(j.get("format", {}).get("duration", 0) or 0),
        "son": bool(audio),
        "pistes_son": sum(1 for s in j.get("streams", []) if s.get("codec_type") == "audio"),
    }


def present(nom):
    chemin = outil(nom)
    return bool(shutil.which(chemin) or (os.path.isfile(chemin) and os.access(chemin, os.X_OK)))
