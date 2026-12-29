"""projet.json : chemins, réglages et mise en page de l'enregistrement. Tout le reste a une valeur par défaut."""
import copy
import json
import os
import pathlib

DEFAUTS = {
    "nom": "VSL",
    "source": None,             # enregistrement principal : diapos + bulle caméra, son de la voix
    "capture_hd": None,          # facultatif : capture brute de l'écran en haute définition (pour le 16:9)
    "montage": "edits.json",     # décisions de montage (retraits, pauses, diapos tenues, fondus)
    "dossier_travail": "travail",
    "sortie": "sorties/montage.mp4",
    "sortie_169": "sorties/montage-16x9.mp4",
    "fps": 30,
    "langue": "fr",
    "piste_son": 0,              # OBS peut enregistrer plusieurs pistes : celle de la voix
    "transcription": {
        "mots": "faster-whisper",            # mots horodatés (transcrire, fenetre) : horaires de mots plus fiables
        "moteur": "whisper.cpp",             # petits morceaux transcrits seuls (coupes, relecture, raccords) : rapide
        "second_moteur": None,               # pour croiser deux modèles sur les raccords douteux
        "invite_initiale": "Euh, ok, pardon, voilà, donc.",
        "faster_whisper": {"modele": "large-v3", "compute_type": "int8", "threads": 8, "beam_size": 5},
        "whisper_cpp": {"binaire": None, "modele": None, "threads": 6},  # sinon WHISPER_CPP_BIN / WHISPER_CPP_MODEL
    },
    "blancs": {
        "seuil_db": -45.0,        # en dessous : silence
        "min_s": 0.40,            # blancs plus courts : laissés tels quels
        "garde_avant_s": 0.14,    # silence gardé après le dernier mot
        "garde_apres_s": 0.10,    # silence gardé avant le mot suivant (0,24 s au total)
        "marge_diapo_s": 0.8,
        "avance_diapo_s": 0.1,    # retard de la détection de diapo sur le vrai changement
    },
    "fenetre": {"seuil_db": -42.0, "min_s": 0.04},
    "reperage": {
        "mots_reprise": ["pardon", "enfin", "euh", "bref", "voilà", "ok", "non", "attendez"],
        "doublons_permis": ["nous", "vous", "très", "si", "bien", "là"],
        "mots_vides": ["le", "la", "les", "l", "de", "des", "du", "d", "un", "une", "et", "à", "en", "que", "qu",
                        "qui", "on", "a", "il", "elle", "je", "j", "vous", "nous", "est", "c", "ce", "ça", "se",
                        "s", "ne", "n", "pas", "pour", "dans", "sur", "au", "aux", "y"],
        "mot_long_s": 1.0,
        "s_par_lettre": 0.22,
        "proba_min": 0.35,
        "ecart_max_s": 3.0,
    },
    "audio": {"lufs": -14.0, "true_peak": -1.5, "lra": 11.0, "passe_haut_hz": 70, "fondu_ms": 6, "frequence": 48000},
    "image": {
        "largeur": 1720,
        "hauteur": 720,
        "bulle": None,             # {"x","y","l","h"} : zone de la bulle caméra, gardée vivante sur les diapos tenues
        "flous": [],               # [{"x","y","l","h","note"}] : flous fixes, sur toute la durée
        "rayon_flou": 6,
        "zone_diapos": None,       # zone lue pour détecter les changements de diapo (sans la bulle)
        "zone_controle": None,     # zone comparée image par image (sans la bulle ni les flous)
    },
    "diapos": {"images_s": 10, "seuil": 6.0, "ecart_min_s": 0.3, "rafale_n": 3, "rafale_ecart_s": 1.5},
    "verification": {"contexte_s": 1.6, "silence_s": 0.6, "morceau_min_s": 4.0, "morceau_max_s": 9.0, "raccord_s": 2.4},
    "controle": {"taille": [60, 22], "seuil": 2.0, "seuil_169": 3.0, "ecart_lufs": 1.0},
    "encodage": {"crf": 17, "preset": "medium", "audio_kbps": 256, "empecher_veille": True, "progression": True},
    "format_169": None,
}

DEFAUTS_169 = {
    "largeur": 1920,
    "hauteur": 1080,
    "x0": 0,                    # bord gauche du recadrage, en pixels de la source
    "echelle_hd": 2,            # capture HD = source × echelle_hd (écran Retina)
    "decalage_hd": [0, 0],      # X_hd = echelle × x − dx ; Y_hd = echelle × y − dy (mesuré par `calage`)
    "retard_images": 0,         # la capture HD est en retard de n images sur la source
    "bulle_position": None,     # [x, y] dans la sortie ; sinon la place d'origine
    "bulle_echelle": None,      # sinon la même échelle que l'écran
    "flous": [],                # flous supplémentaires, en pixels de la sortie 16:9
    "marge_flou": 6,
    "rayon_flou": 10,
    "crf": 18,
}


class ErreurConfig(ValueError):
    pass


def fusion(base, ajout):
    out = copy.deepcopy(base)
    for k, v in (ajout or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = fusion(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


def boite(d, nom="boîte"):
    try:
        x, y, l, h = int(d["x"]), int(d["y"]), int(d["l"]), int(d["h"])
    except (KeyError, TypeError, ValueError):
        raise ErreurConfig(nom + " : il faut x, y, l, h en pixels")
    if l <= 0 or h <= 0:
        raise ErreurConfig(nom + " : largeur et hauteur doivent être positives")
    return x, y, l, h


class Projet:
    def __init__(self, chemin):
        self.chemin = pathlib.Path(os.path.expanduser(str(chemin))).resolve()
        if not self.chemin.is_file():
            raise ErreurConfig("projet introuvable : " + str(self.chemin))
        brut = json.loads(self.chemin.read_text(encoding="utf-8"))
        self.dir = self.chemin.parent
        self.c = fusion(DEFAUTS, brut)
        if self.c.get("format_169"):
            self.c["format_169"] = fusion(DEFAUTS_169, self.c["format_169"])
        self.valider()

    # --- chemins -------------------------------------------------------------
    def chemin_de(self, valeur):
        if not valeur:
            return None
        p = pathlib.Path(os.path.expanduser(os.path.expandvars(str(valeur))))
        return p if p.is_absolute() else (self.dir / p)

    @property
    def travail(self):
        return self.chemin_de(self.c["dossier_travail"])

    def f(self, nom):
        return self.travail / nom

    @property
    def source(self):
        return self.chemin_de(os.environ.get("VSLCUT_SOURCE") or self.c["source"])

    @property
    def capture_hd(self):
        return self.chemin_de(os.environ.get("VSLCUT_CAPTURE_HD") or self.c["capture_hd"])

    @property
    def fichier_montage(self):
        return self.chemin_de(self.c["montage"])

    @property
    def sortie(self):
        return self.chemin_de(self.c["sortie"])

    @property
    def sortie_169(self):
        return self.chemin_de(self.c["sortie_169"])

    @property
    def fps(self):
        return self.c["fps"]

    # --- contrôles -------------------------------------------------------------
    def valider(self):
        c = self.c
        err = []
        if not isinstance(c["fps"], int) or c["fps"] <= 0:
            err.append("fps : un entier positif (30, 25, 60). Convertissez d'abord une source à 29,97 i/s.")
        L, H = c["image"]["largeur"], c["image"]["hauteur"]
        boites = []
        for nom in ("bulle", "zone_diapos", "zone_controle"):
            if c["image"].get(nom):
                boites.append((nom, c["image"][nom]))
        for k, d in enumerate(c["image"].get("flous") or []):
            boites.append(("flous[%d]" % k, d))
        for nom, d in boites:
            try:
                x, y, l, h = boite(d, nom)
            except ErreurConfig as e:
                err.append(str(e))
                continue
            if x < 0 or y < 0 or x + l > L or y + h > H:
                err.append("%s sort de l'image %dx%d" % (nom, L, H))
        for cle in ("mots", "moteur", "second_moteur"):
            v = c["transcription"].get(cle)
            if (v or cle != "second_moteur") and v not in ("faster-whisper", "whisper.cpp"):
                err.append("transcription.%s : faster-whisper ou whisper.cpp" % cle)
        f = c.get("format_169")
        if f:
            cw = int(round(H * f["largeur"] / f["hauteur"]))
            if f["x0"] < 0 or f["x0"] + cw > L:
                err.append("format_169.x0 : le recadrage de %d px de large doit tenir dans la source (x0 entre 0 et %d)" % (cw, L - cw))
            if not c["image"].get("bulle"):
                err.append("format_169 demande image.bulle (la bulle caméra est reprise de la source)")
        if err:
            raise ErreurConfig("projet.json :\n  - " + "\n  - ".join(err))
