"""Fonctions partagées par les scripts du skill. Bibliothèque standard, Python 3.9+."""
import datetime
import hashlib
import json
import os
import re
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXAMPLE_CONFIG = os.path.join(ROOT, "config", "onboarding.example.json")
TEMPLATE_DIR = os.path.join(ROOT, "template")

STATUTS_FAIT = ("diffusable", "a_valider", "interne")
STATUTS_REPONSE = (
    "repondu",
    "a_completer",
    "vide_facultatif",
    "masque",
    "fichier_indisponible",
    "contradiction",
)

# Motifs de secrets. Les classes [x] évitent d'écrire le préfixe en clair dans ce fichier,
# pour que les détecteurs de fuites ne le signalent pas.
SECRET_PATTERNS = [
    re.compile(r"\bs[k]-[A-Za-z0-9_-]{16,}"),
    re.compile(r"\bE[A]A[A-Za-z0-9]{20,}"),
    re.compile(r"\bg[h]p_[A-Za-z0-9]{20,}"),
    re.compile(r"\bx[o]x[abprs]-[A-Za-z0-9-]{10,}"),
    re.compile(r"\bB[e]arer\s+[A-Za-z0-9._~+/-]{16,}"),
    re.compile(r"[?&](token|signature|sig|key|access_token)=[^\s&\"')]{8,}", re.I),
]


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def write_json(path, data):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


def write_text(path, text):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text if text.endswith("\n") else text + "\n")


def read_text(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def normalize(text):
    """Minuscules, sans accents, apostrophes droites, espaces réduits."""
    text = (text or "").replace("’", "'").replace(" ", " ").lower()
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", text).strip()


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", normalize(text)).strip("-") or "client"


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def today(clock=None):
    """Date du jour, injectable : un test qui dépend de « aujourd'hui » casse à minuit."""
    return (clock or datetime.date.today)().isoformat()


def find_secrets(text):
    return [m.group(0)[:12] + "..." for p in SECRET_PATTERNS for m in p.finditer(text or "")]


def load_config(path=None):
    config = load_json(path or EXAMPLE_CONFIG)
    missing = [k for k in ("roles", "canaux_internes", "dossiers", "livrables", "niches", "questionnaire_commun") if k not in config]
    if missing:
        raise ValueError("Configuration incomplète, clés absentes : " + ", ".join(missing))
    for key in ("leads", "projets", "alertes", "agent"):
        if key not in config["canaux_internes"]:
            raise ValueError("Canal interne non configuré : " + key)
    return config


def questionnaire(config, niche):
    """Questions communes puis questions propres à la niche. Niche inconnue : ValueError."""
    if niche not in config["niches"]:
        raise ValueError(
            "Niche « %s » non configurée : aucun questionnaire n'est envoyé, créez la tâche pour l'équipe." % niche
        )
    return list(config["questionnaire_commun"]) + list(config["niches"][niche].get("questions", []))
