"""Le cœur du montage, sans média ni dépendance : décisions → plan de coupes en numéros d'image.

Toutes les fonctions prennent des listes Python. L'enveloppe sonore est une suite de niveaux en dB,
un toutes les `pas` secondes (5 ms par défaut), calculée par audio.enveloppe() ou simulée à blanc.
"""
import re
import unicodedata


class ErreurMontage(ValueError):
    pass


# --- décisions de montage ------------------------------------------------------

def lire_montage(d):
    """Valide et normalise edits.json. Les temps sont en secondes de la source."""
    err = []
    try:
        debut, fin = float(d["debut"]), float(d["fin"])
    except (KeyError, TypeError, ValueError):
        raise ErreurMontage("edits.json : il faut « debut » et « fin » en secondes")
    if not debut < fin:
        err.append("debut doit précéder fin")

    def liste(nom, n):
        out = []
        for k, x in enumerate(d.get(nom) or []):
            if not isinstance(x, (list, tuple)) or len(x) < n:
                err.append("%s[%d] : %d valeurs attendues" % (nom, k, n))
                continue
            try:
                vals = [float(v) for v in x[: n - 1]] if nom != "fondus" else [float(x[0]), float(x[1])]
            except (TypeError, ValueError):
                err.append("%s[%d] : valeurs numériques attendues" % (nom, k))
                continue
            note = str(x[n - 1]) if nom != "fondus" else ""
            out.append(tuple(vals) + ((note,) if nom != "fondus" else ()))
        return out

    retraits = sorted(liste("retraits", 3))
    pauses = sorted(liste("pauses", 4))
    tenues = sorted(liste("diapos_tenues", 4))
    fondus = liste("fondus", 2)
    for k, (a, b, note) in enumerate(retraits):
        if not a < b:
            err.append("retrait « %s » : début %.2f après fin %.2f" % (note, a, b))
        if a < debut or b > fin:
            err.append("retrait « %s » (%.2f-%.2f) hors de debut-fin" % (note, a, b))
        if k and a < retraits[k - 1][1]:
            err.append("retraits qui se chevauchent : « %s » et « %s »" % (retraits[k - 1][2], note))
    for a, b, garde, note in pauses:
        if not (a < b and 0 < garde < b - a):
            err.append("pause « %s » : il faut debut < fin et 0 < garde < durée" % note)
    for a, b, t, note in tenues:
        if not a < b or t < 0:
            err.append("diapo tenue « %s » : il faut debut < fin et un instant d'image positif" % note)
    for t, ms in fondus:
        if ms <= 0 or ms > 200:
            err.append("fondu à %.2f : durée entre 1 et 200 ms" % t)
    if err:
        raise ErreurMontage("edits.json :\n  - " + "\n  - ".join(err))
    return {"debut": debut, "fin": fin, "retraits": retraits, "pauses": pauses,
            "diapos_tenues": tenues, "fondus": fondus}


def segments_gardes(m):
    keep, t = [], m["debut"]
    for a, b, _ in m["retraits"]:
        if a > t:
            keep.append((t, a))
        t = max(t, b)
    if t < m["fin"]:
        keep.append((t, m["fin"]))
    return keep


# --- enveloppe sonore ------------------------------------------------------------

def silences(db, pas, a, b, seuil, min_s):
    """Plages sous `seuil` dB d'au moins `min_s` s entre a et b : [(debut, fin, niveau max)]."""
    i, e = max(0, int(a / pas)), min(len(db), int(b / pas))
    out = []
    while i < e:
        if db[i] < seuil:
            j = i
            while j < e and db[j] < seuil:
                j += 1
            if (j - i) * pas >= min_s:
                out.append((i * pas, j * pas, max(db[i:j])))
            i = j
        else:
            i += 1
    return out


def enveloppe_simulee(mots, duree, pas=0.005, parole=-20.0, silence=-60.0):
    """À blanc seulement : une enveloppe tirée des horaires des mots (parole entre début et fin de mot)."""
    n = int(duree / pas) + 1
    db = [silence] * n
    for m in mots:
        s, e = float(m[0]), float(m[1])
        for i in range(max(0, int(s / pas)), min(n, int(e / pas) + 1)):
            db[i] = parole
    return db


# --- plan de coupes -----------------------------------------------------------------

def planifier(m, db, pas, diapos, r, fps):
    """Retraits à la main + blancs ≥ min_s ramenés à garde_avant + garde_apres, sans manger un changement de diapo.

    Renvoie la timeline : morceaux de source gardés, en numéros d'image [a, b), et leur position dans la sortie.
    """
    gardes = segments_gardes(m)
    changements = [t - r["avance_diapo_s"] for t in (diapos or [])[1:]]
    coupes = []
    if db is not None:
        for s, e in gardes:
            for g0, g1, _ in silences(db, pas, s, e, r["seuil_db"], r["min_s"]):
                if not (g0 > s + .02 and g1 < e - .02):
                    continue  # un blanc collé à un retrait est déjà traité par le retrait
                ha, tb = g0 + r["garde_avant_s"], g1 - r["garde_apres_s"]
                for p0, p1, garde, _ in m["pauses"]:
                    if g0 < p1 and p0 < g1:  # pause voulue (suspense avant un mot-clé)
                        ha, tb = g0 + garde * .6, g1 - garde * .4
                c = [x for x in changements if ha - .05 < x < tb + .05]
                if c and g1 - c[0] <= r["marge_diapo_s"]:
                    tb = min(tb, c[0] - .03)  # garder le début du changement de diapo
                if tb - ha > .06:
                    coupes.append((ha, tb))
    pieces = []
    for s, e in gardes:
        cur = s
        for ha, tb in coupes:
            if s <= ha and tb <= e:
                pieces.append((cur, ha))
                cur = tb
        pieces.append((cur, e))
    morceaux, pos = [], 0
    for a, b in pieces:
        fa, fb = int(round(a * fps)), int(round(b * fps))
        if fb - fa < 2:
            continue
        if morceaux and fa <= morceaux[-1]["b"]:
            morceaux[-1]["b"] = max(morceaux[-1]["b"], fb)
            pos = morceaux[-1]["debut"] + morceaux[-1]["b"] - morceaux[-1]["a"]
            continue
        morceaux.append({"a": fa, "b": fb, "debut": pos})
        pos += fb - fa
    return {
        "fps": fps,
        "images": pos,
        "morceaux": morceaux,
        "diapos_tenues": [list(x) for x in m["diapos_tenues"]],
        "fondus": [list(x) for x in m["fondus"]],
        "retraits": len(m["retraits"]),
        "blancs_raccourcis": len(coupes),
        "duree_source": round(m["fin"] - m["debut"], 3),
    }


def resume_plan(tl):
    d = tl["images"] / tl["fps"]
    return "%d retraits, %d blancs raccourcis, %d morceaux, durée %d:%04.1f (%.1f s) sur %.1f s de source" % (
        tl["retraits"], tl["blancs_raccourcis"], len(tl["morceaux"]), int(d // 60), d % 60, d, tl["duree_source"])


def expression_select(morceaux):
    return "+".join("between(n,%d,%d)" % (p["a"], p["b"] - 1) for p in morceaux)


def images_attendues(morceaux):
    out = []
    for p in morceaux:
        out.extend(range(p["a"], p["b"]))
    return out


def vers_sortie(morceaux, fps, t):
    """Instant de la source → instant de la sortie (début du morceau suivant si l'instant a été coupé)."""
    f = int(round(t * fps))
    for p in morceaux:
        if p["a"] <= f < p["b"]:
            return (p["debut"] + f - p["a"]) / fps
        if p["a"] > f:
            return p["debut"] / fps
    if not morceaux:
        return 0.0
    q = morceaux[-1]
    return (q["debut"] + q["b"] - q["a"]) / fps


def dans_diapo_tenue(n, fps, tenues):
    t = n / fps
    return any(a <= t <= b for a, b, _, _ in tenues)


def raccords(tl, m=None):
    """Chaque discontinuité de la sortie : instant de sortie, instants de source avant/après, ce qui a été retiré."""
    fps = tl["fps"]
    notes = {}
    if m:
        for a, b, note in m["retraits"]:
            notes[int(round(b * fps))] = note
    out = []
    P = tl["morceaux"]
    for i in range(1, len(P)):
        p, q = P[i], P[i - 1]
        out.append({
            "sortie_s": p["debut"] / fps,
            "source_avant_s": q["b"] / fps,
            "source_apres_s": p["a"] / fps,
            "retire_s": (p["a"] - q["b"]) / fps,
            "note": notes.get(p["a"], "blanc raccourci"),
            "retrait": p["a"] in notes,
        })
    return out


def retraits_absorbes(tl, m):
    """Retraits dont la fin ne tombe sur aucun début de morceau (fusionnés avec un blanc voisin) : à vérifier à la main."""
    debuts = {p["a"] for p in tl["morceaux"]}
    return [(a, b, n) for a, b, n in m["retraits"] if int(round(b * tl["fps"])) not in debuts]


# --- relecture par petits morceaux ------------------------------------------------

def decouper_morceaux(db, pas, duree, mn=4.0, mx=9.0, lissage=20):
    """Coupe une piste en morceaux de mn à mx secondes, chaque coupe au creux d'énergie le plus bas.

    Transcrits un par un, sans contexte, ces morceaux font ressortir les reprises que Whisper avale sur un long fichier.
    """
    if duree <= mx:
        return [0.0, duree]
    cuts, t = [0.0], 0.0
    while t < duree - mx:
        a, b = int((t + mn) / pas), min(len(db), int((t + mx) / pas))
        seg = db[a:b]
        if not seg:
            break
        cs = [0.0]
        for v in seg:
            cs.append(cs[-1] + v)
        h = lissage // 2
        best, k_best = None, 0
        for k in range(len(seg)):
            i0, i1 = max(0, k - h), min(len(seg), k + h)
            moy = (cs[i1] - cs[i0]) / (i1 - i0)
            if best is None or moy < best:
                best, k_best = moy, k
        t = (a + k_best) * pas
        cuts.append(t)
    cuts.append(duree)
    return cuts


# --- repérage des reprises -----------------------------------------------------------

_PONCT = re.compile(r"[^\w']+", re.UNICODE)


def normaliser(mot):
    m = unicodedata.normalize("NFC", str(mot)).lower().replace("’", "'").strip()
    m = _PONCT.sub("", m).strip("'")
    return m


def candidats_reprises(mots, r):
    """Moments à réécouter : doublons, reprises de groupe, mots de reprise, mots trop longs, mots incertains.

    mots : [[debut, fin, texte, proba ou None], ...] dans l'ordre.
    Ce sont des pistes, pas des coupes : chaque candidat se vérifie en retranscrivant la fenêtre seule.
    """
    W = []
    for x in mots:
        n = normaliser(x[2])
        if n:
            W.append((float(x[0]), float(x[1]), str(x[2]).strip(), x[3] if len(x) > 3 else None, n))
    vides = set(r.get("mots_vides", []))
    permis = set(r.get("doublons_permis", []))
    reprise = set(r.get("mots_reprise", []))
    ecart = r.get("ecart_max_s", 3.0)
    out = []

    def texte(i, j):
        return " ".join(w[2] for w in W[i:j])

    def ajouter(i, j, genre):
        out.append({"i": i, "j": j, "genre": genre})

    N = len(W)
    for i in range(N):
        for n in (3, 2, 1):
            if i + 2 * n > N:
                continue
            A = [w[4] for w in W[i:i + n]]
            B = [w[4] for w in W[i + n:i + 2 * n]]
            if A == B and W[i + n][0] - W[i][0] <= ecart and not (n == 1 and A[0] in permis):
                ajouter(i, i + 2 * n, "doublon")
                break
        for j in range(i + 3, min(N - 1, i + 9)):
            paire = (W[i][4], W[i + 1][4])
            if (W[j][4], W[j + 1][4]) == paire and W[j][0] - W[i][0] <= ecart \
                    and any(len(x) >= 4 and x not in vides for x in paire):
                ajouter(i, j + 2, "reprise")
                break
        if W[i][4] in reprise:
            ajouter(i, i + 1, "mot de reprise")
        duree = W[i][1] - W[i][0]
        if duree > r.get("mot_long_s", 1.0) and duree > r.get("s_par_lettre", .22) * max(1, len(W[i][4])):
            ajouter(i, i + 1, "mot trop long (reprise avalée ?)")
        p = W[i][3]
        if p is not None and p < r.get("proba_min", .35):
            ajouter(i, i + 1, "mot incertain")
    # doublons et reprises qui se chevauchent = un seul moment à réécouter
    out.sort(key=lambda c: (c["i"], -c["j"]))
    fusion = []
    for c in out:
        g = fusion[-1] if fusion else None
        if g and c["genre"] in ("doublon", "reprise") and g["genre"] in ("doublon", "reprise") and c["i"] < g["j"]:
            g["j"] = max(g["j"], c["j"])
            continue
        if g and c["genre"] == g["genre"] and c["i"] == g["i"]:
            continue
        fusion.append(dict(c))
    propre = []
    for c in fusion:
        i, j = c["i"], c["j"]
        propre.append({"debut": round(W[i][0], 2), "fin": round(W[j - 1][1], 2), "genre": c["genre"], "texte": texte(i, j),
                       "contexte": texte(max(0, i - 6), min(N, j + 6))})
    propre.sort(key=lambda c: (c["debut"], c["genre"]))
    return propre


# --- diapos ----------------------------------------------------------------------------

def changements_diapos(ecarts, images_s, seuil, ecart_min_s):
    """ecarts[i] : différence moyenne entre l'image i et l'image i-1 de la zone des diapos (0 à 255)."""
    temps = [0.0]
    for i, d in enumerate(ecarts):
        if i and d > seuil:
            t = i / images_s
            if t - temps[-1] >= ecart_min_s:
                temps.append(round(t, 2))
    return temps


def rafales(temps, n=3, ecart_s=1.5):
    """Suites d'au moins n changements de diapo espacés de moins de ecart_s : aller-retour, onglet ouvert par erreur,
    démo qui saute. À regarder image par image ; une vraie suite rapide de diapos se garde."""
    t = list(temps[1:])
    out, i = [], 0
    while i < len(t):
        j = i
        while j + 1 < len(t) and t[j + 1] - t[j] <= ecart_s:
            j += 1
        if j - i + 1 >= n:
            out.append((t[i], t[j], j - i + 1))
        i = j + 1
    return out


def horodatage(t):
    t = max(0.0, t)
    return "%d:%05.2f" % (int(t // 60), t % 60)
