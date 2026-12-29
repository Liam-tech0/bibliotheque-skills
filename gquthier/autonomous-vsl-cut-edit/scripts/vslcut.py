#!/usr/bin/env python3
"""vslcut : monter une VSL face caméra + diapos en coupes seules, avec chaque raccord vérifié.

    python3 scripts/vslcut.py <projet.json> <commande> [options] [--dry-run]

Ordre habituel : verifier, preparer, transcrire, diapos, reperer, (fenetre), plan, coupes, rendu --limite 60,
rendu, relecture, raccords, controle, puis calage, rendu169, controle169 pour la version 16:9.
`parcours --dry-run` montre tout l'enchaînement sans média et sans rien écrire.
"""
import argparse
import json
import os
import pathlib
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from vslcut_lib import audio, montage, video  # noqa: E402
from vslcut_lib.config import ErreurConfig, Projet, boite  # noqa: E402
from vslcut_lib.execution import Executeur, present, sonder  # noqa: E402
from vslcut_lib.montage import ErreurMontage, horodatage  # noqa: E402
from vslcut_lib.transcription import moteur  # noqa: E402

DERNIERE = "derniere_sortie.json"


# --- chargements communs ---------------------------------------------------------------

def lire_json(p, defaut=None):
    p = pathlib.Path(p)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else defaut


def ecrire(ex, chemin, contenu):
    if ex.a_blanc:
        ex.dire("  [à blanc] écrirait %s" % chemin)
        return
    pathlib.Path(chemin).parent.mkdir(parents=True, exist_ok=True)
    if not isinstance(contenu, str):
        contenu = json.dumps(contenu, ensure_ascii=False, indent=1)
    pathlib.Path(chemin).write_text(contenu, encoding="utf-8")


def preparer_dossier(ex, *chemins):
    if not ex.a_blanc:
        for c in chemins:
            pathlib.Path(c).mkdir(parents=True, exist_ok=True)


def charger_montage(pj):
    d = lire_json(pj.fichier_montage)
    if d is None:
        raise SystemExit("décisions de montage introuvables : %s (copiez exemple/edits.json)" % pj.fichier_montage)
    return montage.lire_montage(d)


def charger_mots(pj):
    return lire_json(pj.f("mots.json"), [])


def charger_diapos(pj):
    d = lire_json(pj.f("diapos.json"), {})
    return d.get("changements", []) if isinstance(d, dict) else d


def charger_enveloppe(pj, ex, m=None):
    f = pj.f("enveloppe.npy")
    if f.exists():
        import numpy as np
        return np.load(str(f)).tolist(), 0.005
    if ex.a_blanc:
        mots = charger_mots(pj)
        if mots:
            fin = (m["fin"] if m else 0) or float(mots[-1][1])
            ex.dire("  [à blanc] pas d'enveloppe : simulée à partir des horaires de mots.json")
            return montage.enveloppe_simulee(mots, max(fin, float(mots[-1][1])) + 1), 0.005
        ex.dire("  [à blanc] pas d'enveloppe ni de mots : les blancs ne sont pas raccourcis")
        return None, 0.005
    raise SystemExit("enveloppe absente : lancez d'abord `preparer`")


def charger_timeline(pj, ex):
    f = pj.f("timeline.json")
    if f.exists():
        if pj.fichier_montage.exists() and pj.fichier_montage.stat().st_mtime > f.stat().st_mtime:
            if not ex.a_blanc:
                raise SystemExit("edits.json a changé depuis le dernier plan : relancez `plan` avant de rendre ou vérifier")
        return lire_json(f)
    if ex.a_blanc:
        m = charger_montage(pj)
        db, pas = charger_enveloppe(pj, ex, m)
        ex.dire("  [à blanc] timeline calculée en mémoire")
        return montage.planifier(m, db, pas, charger_diapos(pj), pj.c["blancs"], pj.fps)
    raise SystemExit("timeline absente : lancez d'abord `plan`")


def limiter(tl, limite):
    if not limite:
        return tl
    tl = dict(tl)
    tl["morceaux"] = [p for p in tl["morceaux"] if p["b"] <= limite * tl["fps"]]
    tl["images"] = sum(p["b"] - p["a"] for p in tl["morceaux"])
    return tl


def version_libre(p):
    p = pathlib.Path(p)
    if not p.exists():
        return p
    k = 2
    while True:
        q = p.with_name("%s-v%d%s" % (p.stem, k, p.suffix))
        if not q.exists():
            return q
        k += 1


def derniere_sortie(pj, genre, fichier=None):
    if fichier:
        return {"chemin": str(fichier), "limite": None}
    d = lire_json(pj.f(DERNIERE), {}).get(genre)
    if d:
        return d
    return {"chemin": str(pj.sortie if genre == "principal" else pj.sortie_169), "limite": None}


def source_requise(pj, ex):
    if not pj.source or not pj.source.exists():
        if ex.a_blanc:
            ex.dire("  [à blanc] source absente (%s) : commandes affichées seulement" % pj.c["source"])
            return False
        raise SystemExit("source introuvable : %s" % pj.source)
    return True


# --- commandes ---------------------------------------------------------------------------

def cmd_verifier(pj, ex, args):
    ok = True
    for nom in ("ffmpeg", "ffprobe"):
        dispo = present(nom)
        ex.dire("  %-14s %s" % (nom, "ok" if dispo else "ABSENT"))
        ok &= dispo or ex.a_blanc
    t = pj.c["transcription"]
    for nom in sorted({t["mots"], t["moteur"]} | ({t["second_moteur"]} if t["second_moteur"] else set())):
        if nom == "faster-whisper":
            try:
                import faster_whisper  # noqa: F401
                etat = "ok"
            except ImportError:
                etat = "ABSENT (pip install faster-whisper)"
        else:
            b = os.environ.get("WHISPER_CPP_BIN") or t["whisper_cpp"].get("binaire") or "whisper-cli"
            mdl = os.environ.get("WHISPER_CPP_MODEL") or t["whisper_cpp"].get("modele")
            etat = "ok" if shutil.which(b) or os.path.isfile(b) else "ABSENT (WHISPER_CPP_BIN)"
            if not mdl or not os.path.isfile(os.path.expanduser(mdl)):
                etat += ", modèle ABSENT (WHISPER_CPP_MODEL)"
        ex.dire("  %-14s %s" % (nom, etat))
        ok &= etat == "ok" or ex.a_blanc
    try:
        import numpy  # noqa: F401
        ex.dire("  %-14s ok" % "numpy")
    except ImportError:
        ex.dire("  %-14s ABSENT (pip install numpy)" % "numpy")
        ok &= ex.a_blanc
    m = charger_montage(pj)
    ex.dire("  edits.json     %d retraits, %d pauses, %d diapos tenues, de %s à %s" % (
        len(m["retraits"]), len(m["pauses"]), len(m["diapos_tenues"]), horodatage(m["debut"]), horodatage(m["fin"])))
    img = pj.c["image"]
    if img.get("zone_controle"):
        z = boite(img["zone_controle"])
        for nom, d in [("bulle", img.get("bulle"))] + [("flou", f) for f in img.get("flous") or []]:
            if d:
                x, y, l, h = boite(d)
                if x < z[0] + z[2] and z[0] < x + l and y < z[1] + z[3] and z[1] < y + h:
                    ex.dire("  ATTENTION      zone_controle recoupe %s : le contrôle image par image signalera de faux écarts" % nom)
    if not img.get("bulle"):
        ex.dire("  ATTENTION      image.bulle absente : une diapo tenue figera aussi le visage")
    for nom, chemin, attendu in (("source", pj.source, (img["largeur"], img["hauteur"])), ("capture_hd", pj.capture_hd, None)):
        if not chemin:
            continue
        if not chemin.exists():
            ex.dire("  %-14s absente : %s%s" % (nom, chemin.name, " (normal à blanc)" if ex.a_blanc else ""))
            ok &= ex.a_blanc or nom == "capture_hd"
            continue
        s = sonder(chemin)
        ex.dire("  %-14s %dx%d, %.3f i/s, %s, son : %s" % (nom, s["largeur"], s["hauteur"], s["fps"], horodatage(s["duree"]), s["son"]))
        if attendu and (s["largeur"], s["hauteur"]) != attendu:
            ex.dire("  ERREUR         image.largeur/hauteur = %dx%d, la source fait %dx%d" % (attendu + (s["largeur"], s["hauteur"])))
            ok = False
        if nom == "source":
            if abs(s["fps"] - pj.fps) > 0.01 or abs(s["fps_moyen"] - s["fps"]) > 0.05:
                ex.dire("  ERREUR         la source n'est pas à %d i/s constants (r=%.3f, moyen=%.3f) : convertissez-la d'abord" % (pj.fps, s["fps"], s["fps_moyen"]))
                ok = False
            if not s["son"]:
                ex.dire("  ERREUR         la source n'a pas de son")
                ok = False
            if m["fin"] > s["duree"] + 0.05:
                ex.dire("  ERREUR         edits.json finit à %.2f s, après la fin de la source (%.2f s)" % (m["fin"], s["duree"]))
                ok = False
    if not ok:
        raise SystemExit("vérification : à corriger avant de continuer")
    ex.dire("  vérification ok")


def cmd_preparer(pj, ex, args):
    preparer_dossier(ex, pj.travail)
    source_requise(pj, ex)
    a48, a16 = pj.f("audio48.wav"), pj.f("audio16.wav")
    sr = pj.c["audio"]["frequence"]
    ex.ffmpeg("-v", "error", "-y", "-i", pj.source, "-map", "0:a:%d" % pj.c["piste_son"], "-ar", sr, "-ac", 2, "-c:a", "pcm_s16le", a48)
    ex.ffmpeg("-v", "error", "-y", "-i", a48, "-ac", 1, "-ar", 16000, a16)
    r = ex.ffmpeg("-i", a48, "-af", "ebur128", "-f", "null", "-", capture="texte")
    if ex.a_blanc:
        ex.dire("  [à blanc] enveloppe 5 ms → %s, statistiques des silences" % pj.f("enveloppe.npy"))
        return
    import numpy as np
    x, sr_lu = audio.lire_wav(a48)
    db = audio.enveloppe(x, sr_lu)
    np.save(str(pj.f("enveloppe.npy")), db)
    lufs = audio.lire_lufs_ebur128(r or "")
    b = pj.c["blancs"]
    sil = montage.silences(db.tolist(), 0.005, 0, len(db) * 0.005, b["seuil_db"], 0.5)
    ex.dire("  niveau de la source : %s LUFS (cible %s)" % (lufs, pj.c["audio"]["lufs"]))
    ex.dire("  niveaux (dB, centiles 5/25/50/75) : %s" % " ".join("%.0f" % v for v in np.percentile(db, [5, 25, 50, 75])))
    ex.dire("  %d silences ≥ 0,5 s sous %.0f dB, %.1f s au total ; %d de plus de 2 s" % (
        len(sil), b["seuil_db"], sum(e - s for s, e, _ in sil), sum(1 for s, e, _ in sil if e - s >= 2)))
    if lufs is not None and lufs < -30:
        ex.dire("  ATTENTION : source très basse. Si les blancs sortent mal, remontez blancs.seuil_db vers -50 et vérifiez au casque.")


def cmd_transcrire(pj, ex, args):
    a16 = pj.f("audio16.wav")
    if not a16.exists() and not ex.a_blanc:
        raise SystemExit("audio16.wav absent : lancez `preparer`")
    nom = args.moteur or pj.c["transcription"]["mots"]
    mots = moteur(pj, ex, nom).mots(a16)
    cible = pj.f("mots.json" if not args.moteur else "mots-%s.json" % nom)
    if ex.a_blanc:
        ex.dire("  [à blanc] écrirait %s et transcription.txt" % cible)
        return
    ecrire(ex, cible, mots)
    lignes, cur, t0 = [], [], None
    for s, e, w, _p in mots:
        t0 = s if t0 is None else t0
        cur.append(w)
        if w.endswith((".", "?", "!")) or e - t0 > 12:
            lignes.append("%9s  %s" % (horodatage(t0), " ".join(cur)))
            cur, t0 = [], None
    if cur:
        lignes.append("%9s  %s" % (horodatage(t0), " ".join(cur)))
    ecrire(ex, pj.f("transcription.txt"), "\n".join(lignes) + "\n")
    ex.dire("  %d mots → %s ; texte lisible : transcription.txt" % (len(mots), cible))


def cmd_diapos(pj, ex, args):
    d = pj.c["diapos"]
    z = pj.c["image"].get("zone_diapos")
    if not z:
        raise SystemExit("image.zone_diapos absente : indiquez la zone des diapos, sans la bulle")
    x, y, l, h = boite(z)
    source_requise(pj, ex)
    brut = ex.ffmpeg("-v", "error", "-i", pj.source, "-vf", "fps=%s,crop=%d:%d:%d:%d,scale=64:36,format=gray" % (d["images_s"], l, h, x, y),
                     "-f", "rawvideo", "-", capture="octets")
    if ex.a_blanc:
        ch = charger_diapos(pj)
    else:
        import numpy as np
        im = np.frombuffer(brut, np.uint8).reshape(-1, 36, 64).astype(np.float32)
        ecarts = [0.0] + [float(v) for v in np.abs(np.diff(im, axis=0)).mean(axis=(1, 2))]
        ch = montage.changements_diapos(ecarts, d["images_s"], d["seuil"], d["ecart_min_s"])
    raf = montage.rafales(ch, d["rafale_n"], d["rafale_ecart_s"])
    ecrire(ex, pj.f("diapos.json"), {"changements": ch, "rafales": raf})
    ex.dire("  %d changements de diapo" % (len(ch) - 1))
    for a, b, n in raf:
        ex.dire("  rafale %s → %s : %d changements. Aller-retour ou fausse manip ? Regardez : planche --de %.1f --a %.1f --pas 0.2"
                % (horodatage(a), horodatage(b), n, max(0, a - 1), b + 1))


def cmd_planche(pj, ex, args):
    if not args.fichier:
        source_requise(pj, ex)
    fichier = args.fichier or pj.source
    de, a, pas = args.de or 0.0, args.a, args.pas
    col, lig = 4, 5
    preparer_dossier(ex, pj.f("planches"))
    motif = pj.f("planches") / ("planche_%s_%%02d.jpg" % (str(de).replace(".", "-")))
    duree = ["-to", "%.3f" % a] if a else []
    ex.ffmpeg("-v", "error", "-y", "-ss", "%.3f" % de, *duree, "-i", fichier,
              "-vf", "fps=1/%s,scale=430:-1,tile=%dx%d:padding=4:color=0x202020" % (pas, col, lig),
              "-fps_mode", "vfr", str(motif))
    ex.dire("  planches → %s (une vignette toutes les %s s à partir de %s, de gauche à droite)" % (motif.parent, pas, horodatage(de)))


def cmd_reperer(pj, ex, args):
    mots = charger_mots(pj)
    if not mots:
        if ex.a_blanc:
            ex.dire("  [à blanc] mots.json absent : rien à repérer")
            return
        raise SystemExit("mots.json absent : lancez `transcrire`")
    cands = montage.candidats_reprises(mots, pj.c["reperage"])
    lignes = ["%s–%s  %-34s « %s »\n            …%s…" % (horodatage(c["debut"]), horodatage(c["fin"]), c["genre"], c["texte"], c["contexte"])
              for c in cands]
    for ligne in lignes:
        ex.dire("  " + ligne)
    ex.dire("  %d candidats. Ce sont des pistes : réécoutez chacune, et relisez aussi la relecture par morceaux de la source." % len(cands))
    if not ex.a_blanc:
        ecrire(ex, pj.f("candidats.txt"), "\n".join(lignes) + "\n")


def cmd_fenetre(pj, ex, args):
    mots = charger_mots(pj)
    db, pas = charger_enveloppe(pj, ex)
    f = pj.c["fenetre"]
    for arg in args.fenetres:
        a, b = map(float, arg.split(":"))
        ex.dire("== %s – %s" % (horodatage(a), horodatage(b)))
        ex.dire("   mots : " + " ".join("[%.2f]%s" % (w[0], w[2]) for w in mots if w[1] >= a and w[0] <= b))
        if db is not None:
            ex.dire("   silences < %.0f dB : %s" % (f["seuil_db"], " ".join(
                "%.2f-%.2f(%.0f)" % s for s in montage.silences(db, pas, a, b, f["seuil_db"], f["min_s"]))))
        if args.retranscrire:
            noms = [pj.c["transcription"]["mots"]]
            autres = [x for x in (pj.c["transcription"]["second_moteur"], pj.c["transcription"]["moteur"]) if x and x not in noms]
            if args.deux_modeles and autres:
                noms.append(autres[0])
            for nom in noms:
                w = moteur(pj, ex, nom).mots(pj.f("audio16.wav"), a, b)
                ex.dire("   seule (%s) : %s" % (nom, " ".join("[%.2f]%s" % (x[0], x[2]) for x in w)))


def cmd_plan(pj, ex, args):
    m = charger_montage(pj)
    db, pas = charger_enveloppe(pj, ex, m)
    tl = montage.planifier(m, db, pas, charger_diapos(pj), pj.c["blancs"], pj.fps)
    ex.dire("  " + montage.resume_plan(tl))
    for a, b, garde, note in m["pauses"]:
        ex.dire("  pause gardée %.2f s à %s : %s" % (garde, horodatage(a), note))
    for a, b, n in montage.retraits_absorbes(tl, m):
        ex.dire("  ATTENTION retrait « %s » (%s) fondu dans un blanc voisin : contrôlez-le à l'oreille" % (n, horodatage(a)))
    ecrire(ex, pj.f("timeline.json"), tl)


def _morceaux_entoures(ex, src, fenetres, dossier, silence):
    fichiers = []
    for nom, a, b in fenetres:
        f = os.path.join(dossier, nom + ".wav")
        if not ex.a_blanc:
            audio.extrait_entoure(src, f, a, b, silence)
        fichiers.append(f)
    return fichiers


def cmd_coupes(pj, ex, args):
    """Chaque retrait transcrit en trois morceaux séparés : avant, retiré, après."""
    m = charger_montage(pj)
    v = pj.c["verification"]
    ctx = v["contexte_s"]
    choix = [int(x) for x in args.seulement.split(",")] if args.seulement else range(len(m["retraits"]))
    fen, idx = [], []
    for k in choix:
        a, b, n = m["retraits"][k]
        idx.append(k)
        fen += [("%02d_avant" % k, a - ctx, a), ("%02d_retire" % k, a, b), ("%02d_apres" % k, b, b + ctx)]
    a16 = pj.f("audio16.wav")
    if not a16.exists() and not ex.a_blanc:
        raise SystemExit("audio16.wav absent : lancez `preparer`")
    noms = [pj.c["transcription"]["moteur"]]
    if args.deux_modeles and pj.c["transcription"]["second_moteur"]:
        noms.append(pj.c["transcription"]["second_moteur"])
    with tempfile.TemporaryDirectory() as tmp:
        fichiers = _morceaux_entoures(ex, a16, fen, tmp, v["silence_s"])
        textes = {nom: moteur(pj, ex, nom).textes(fichiers) for nom in noms}
    lignes = []
    for i, k in enumerate(idx):
        a, b, n = m["retraits"][k]
        lignes.append("%02d  %s–%s  [%s]" % (k, horodatage(a), horodatage(b), n))
        for nom in noms:
            t = [textes[nom][fichiers[3 * i + j]] for j in range(3)]
            lignes.append("    %-15s …%s  ||RETIRÉ : %s||  %s…" % (nom, t[0], t[1], t[2]))
    for ligne in lignes:
        ex.dire(ligne)
    ex.dire("  Lisez chaque ligne : l'avant doit finir sur un mot entier, le retiré ne contenir que la reprise, "
            "l'après commencer par un mot entier. Un début de mot tronqué dans l'après = le retrait mord.")
    if not ex.a_blanc:
        ecrire(ex, pj.f("coupes.txt"), "\n".join(lignes) + "\n")


def _voix(pj, ex, tl, limite=None):
    """Son coupé à l'échantillon près, micro-fondus aux raccords, puis loudness en deux passes.

    Un aperçu (--limite) écrit voix-apercu.wav : voix.wav reste celle du film entier, reprise par rendu169."""
    a48 = pj.f("audio48.wav")
    coupe = pj.f("coupe-apercu.wav" if limite else "coupe.wav")
    voix = pj.f("voix-apercu.wav" if limite else "voix.wav")
    if ex.a_blanc:
        ex.dire("  [à blanc] assemble %d morceaux de %s avec fondus de %d ms → coupe.wav" % (len(tl["morceaux"]), a48.name, pj.c["audio"]["fondu_ms"]))
    else:
        if not a48.exists():
            raise SystemExit("audio48.wav absent : lancez `preparer`")
        x, sr = audio.lire_wav(a48)
        y = audio.assembler(x, sr, tl["fps"], tl["morceaux"], tl.get("fondus", []), pj.c["audio"]["fondu_ms"])
        audio.ecrire_wav(coupe, y, sr)
    a = pj.c["audio"]
    r = ex.ffmpeg("-i", coupe, "-af", audio.filtre_loudnorm(a), "-f", "null", "-", capture="texte")
    mesure = audio.lire_mesure_loudnorm(r) if r else {"input_i": "X", "input_tp": "X", "input_lra": "X", "input_thresh": "X", "target_offset": "X"}
    ex.ffmpeg("-v", "error", "-y", "-i", coupe, "-af", audio.filtre_loudnorm(a, mesure), "-ar", a["frequence"], voix)
    if not ex.a_blanc:
        ex.dire("  voix : %s LUFS mesurés → cible %s LUFS" % (mesure["input_i"], a["lufs"]))
    return voix


def _encodage(pj, crf, images):
    """Durée de sortie fixée au nombre d'images du plan, son complété par du silence si besoin :
    avec `-shortest`, une voix plus courte d'un souffle fait perdre la dernière image.
    Images : setpts=N/(fps*TB) dans le graphe puis `-fps_mode cfr -r fps`. Avec `-fps_mode passthrough`, la dernière
    image du MP4 a une durée nulle et disparaît à la lecture ; sans `-r`, ffmpeg peut dupliquer ou jeter des images."""
    e = pj.c["encodage"]
    return ["-map", "[vout]", "-map", "[aout]", "-fps_mode", "cfr", "-r", str(pj.fps), "-c:v", "libx264", "-preset", e["preset"],
            "-crf", str(crf), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "%dk" % e["audio_kbps"],
            "-movflags", "+faststart", "-t", "%.6f" % (images / pj.fps)]


def _stats(pj):
    return ["-stats"] if pj.c["encodage"].get("progression", True) else []


def _noter_sortie(pj, ex, genre, chemin, limite, images):
    if ex.a_blanc:
        return
    d = lire_json(pj.f(DERNIERE), {})
    d[genre] = {"chemin": str(chemin), "limite": limite, "images": images}
    ecrire(ex, pj.f(DERNIERE), d)


def cmd_rendu(pj, ex, args):
    tl = limiter(charger_timeline(pj, ex), args.limite)
    preparer_dossier(ex, pj.f("diapos_tenues"), pj.sortie.parent)
    source_requise(pj, ex)
    voix = _voix(pj, ex, tl, args.limite)
    lim = ["-t", "%.3f" % (args.limite + 1)] if args.limite else []
    entrees = lim + ["-i", str(pj.source)]
    for k, (a, b, t, note) in enumerate(tl["diapos_tenues"]):
        png = pj.f("diapos_tenues") / ("p%d.png" % k)
        ex.ffmpeg("-v", "error", "-y", "-ss", "%.3f" % t, "-i", pj.source, "-frames:v", 1, png)
        entrees += ["-i", str(png)]
    img = pj.c["image"]
    flous = [boite(f) for f in img.get("flous") or []]
    bulle = boite(img["bulle"]) if img.get("bulle") else None
    graphe = video.graphe_principal(tl, len(tl["diapos_tenues"]), flous, img["rayon_flou"], bulle)
    graphe += ";[%d:a]apad[aout]" % (len(tl["diapos_tenues"]) + 1)
    ecrire(ex, pj.f("filtre.txt"), graphe)
    sortie = pj.sortie
    if args.limite:
        sortie = sortie.with_name("%s-apercu-%ds%s" % (sortie.stem, args.limite, sortie.suffix))
    sortie = version_libre(sortie)
    ex.ffmpeg("-v", "error", *_stats(pj), "-y", *entrees, "-i", voix, "-filter_complex_script", pj.f("filtre.txt"),
              *_encodage(pj, pj.c["encodage"]["crf"], tl["images"]), sortie, long=True)
    _noter_sortie(pj, ex, "principal", sortie, args.limite, tl["images"])
    ex.dire("  %s : %d images attendues (%s)" % (sortie, tl["images"], horodatage(tl["images"] / tl["fps"])))


def _voix16_de(pj, ex, fichier):
    cible = pj.f("relecture_voix16.wav")
    ex.ffmpeg("-v", "error", "-y", "-i", fichier, "-map", "0:a:0", "-ac", 1, "-ar", 16000, cible)
    return cible


def cmd_relecture(pj, ex, args):
    """Toute la piste en morceaux de 4 à 9 s coupés aux creux, chacun transcrit seul."""
    v = pj.c["verification"]
    if args.source:
        wav, nom = pj.f("audio16.wav"), "relecture-source.txt"
    else:
        s = derniere_sortie(pj, args.format, args.fichier)
        wav, nom = _voix16_de(pj, ex, s["chemin"]), "relecture.txt"
    if ex.a_blanc:
        ex.dire("  [à blanc] découpe %s en morceaux de %.0f à %.0f s, transcription sans contexte de chacun → %s"
                % (wav.name, v["morceau_min_s"], v["morceau_max_s"], nom))
        moteur(pj, ex).textes(["<morceaux>"])
        return
    x, sr = audio.lire_wav(wav)
    db = audio.enveloppe(x, sr).tolist()
    coupes = montage.decouper_morceaux(db, 0.005, len(x) / sr, v["morceau_min_s"], v["morceau_max_s"])
    with tempfile.TemporaryDirectory() as tmp:
        fen = [("%04d" % i, coupes[i], coupes[i + 1]) for i in range(len(coupes) - 1)]
        fichiers = _morceaux_entoures(ex, wav, fen, tmp, 0.5)
        textes = moteur(pj, ex).textes(fichiers)
    lignes = ["%9s  %s" % (horodatage(a), textes[f]) for (_, a, _b), f in zip(fen, fichiers)]
    ecrire(ex, pj.f(nom), "\n".join(lignes) + "\n")
    ex.dire("  %d morceaux → %s. Lisez TOUT : doublons, phrases reprises, mots tronqués." % (len(lignes), pj.f(nom)))


def cmd_raccords(pj, ex, args):
    tl = charger_timeline(pj, ex)
    m = charger_montage(pj)
    s = derniere_sortie(pj, "principal", args.fichier)
    tl = limiter(tl, s.get("limite"))
    rac = [r for r in montage.raccords(tl, m) if args.tous or r["retrait"]]
    v = pj.c["verification"]
    for r in rac:
        ex.dire("  %s  (source %s → %s, %.2f s retirées)  %s" % (horodatage(r["sortie_s"]), horodatage(r["source_avant_s"]),
                                                               horodatage(r["source_apres_s"]), r["retire_s"], r["note"]))
    if args.planche:
        sel = "+".join("eq(n,%d)+eq(n,%d)" % (int(round(r["sortie_s"] * tl["fps"])) - 1, int(round(r["sortie_s"] * tl["fps"]))) for r in rac)
        preparer_dossier(ex, pj.f("planches"))
        ex.ffmpeg("-v", "error", "-y", "-i", s["chemin"], "-vf", "select='%s',scale=430:-1,tile=4x6:padding=4:color=0x202020" % sel,
                  "-fps_mode", "vfr", pj.f("planches") / "raccords_%02d.jpg")
        ex.dire("  planches des raccords : image d'avant puis image d'après, deux par raccord")
    if not rac:
        return
    wav = _voix16_de(pj, ex, s["chemin"])
    noms = [pj.c["transcription"]["moteur"]]
    if args.deux_modeles and pj.c["transcription"]["second_moteur"]:
        noms.append(pj.c["transcription"]["second_moteur"])
    with tempfile.TemporaryDirectory() as tmp:
        fen = [("%03d" % i, r["sortie_s"] - v["raccord_s"], r["sortie_s"] + v["raccord_s"]) for i, r in enumerate(rac)]
        fichiers = _morceaux_entoures(ex, wav, fen, tmp, 0.5)
        textes = {nom: moteur(pj, ex, nom).textes(fichiers) for nom in noms}
    lignes = []
    for r, f in zip(rac, fichiers):
        lignes.append("[%s] %s" % (horodatage(r["sortie_s"]), r["note"]))
        for nom in noms:
            lignes.append("    %-15s %s" % (nom, textes[nom][f]))
    for ligne in lignes:
        ex.dire(ligne)
    if not ex.a_blanc:
        ecrire(ex, pj.f("raccords.txt"), "\n".join(lignes) + "\n")


def _verdict_images(ex, n_out, attendues, mauvais, seuil, fps):
    ex.dire("  images : %d dans la sortie, %d attendues" % (n_out, len(attendues)))
    if n_out != len(attendues):
        ex.dire("  ERREUR : le nombre d'images diffère (images perdues ou dupliquées : vérifiez -fps_mode cfr -r et la durée -t)")
    if mauvais:
        decal = {}
        for _k, _n, _d, o in mauvais:
            decal[o] = decal.get(o, 0) + 1
        ex.dire("  ERREUR : %d images s'écartent de plus de %.1f de la source ; décalages qui iraient mieux : %s" % (len(mauvais), seuil, decal))
        for k, n, d, o in mauvais[:15]:
            ex.dire("    sortie %d (%s) ↔ source %d : écart %.2f, meilleur décalage %+d" % (k, horodatage(k / fps), n, d, o))
    ok = n_out == len(attendues) and not mauvais
    ex.dire("  " + ("conforme : %d/%d images identiques à la source (hors diapos tenues)" % (len(attendues), len(attendues)) if ok else "NON conforme"))
    return ok


def _lufs(pj, ex, fichier):
    r = ex.ffmpeg("-i", fichier, "-af", "ebur128", "-f", "null", "-", capture="texte")
    if r:
        v = audio.lire_lufs_ebur128(r)
        cible = pj.c["audio"]["lufs"]
        ok = v is not None and abs(v - cible) <= pj.c["controle"]["ecart_lufs"]
        ex.dire("  loudness : %s LUFS (cible %s) %s" % (v, cible, "ok" if ok else "HORS CIBLE"))
        return ok
    return True


def cmd_controle(pj, ex, args):
    tl = charger_timeline(pj, ex)
    s = derniere_sortie(pj, "principal", args.fichier)
    tl = limiter(tl, s.get("limite"))
    att = montage.images_attendues(tl["morceaux"])
    c = pj.c["controle"]
    z = boite(pj.c["image"]["zone_controle"]) if pj.c["image"].get("zone_controle") else (0, 0, pj.c["image"]["largeur"], pj.c["image"]["hauteur"])
    if ex.a_blanc:
        ex.dire("  [à blanc] compare %d images de %s à la source (zone %s, hors %d diapos tenues), puis mesure la loudness"
                % (len(att), s["chemin"], z, len(tl["diapos_tenues"])))
        return
    source_requise(pj, ex)
    lim = ["-t", "%.3f" % (s["limite"] + 1)] if s.get("limite") else []
    S = video.lire_images(ex, pj.source, z, c["taille"], lim)
    O = video.lire_images(ex, s["chemin"], z, c["taille"])
    mauvais = video.comparer(S, O, att, lambda n: montage.dans_diapo_tenue(n, tl["fps"], tl["diapos_tenues"]), c["seuil"])
    ok = _verdict_images(ex, len(O), att, mauvais, c["seuil"], tl["fps"])
    ok = _lufs(pj, ex, s["chemin"]) and ok
    if not ok:
        raise SystemExit(1)


def _transfo(pj, ex):
    f = pj.c.get("format_169")
    if not f:
        raise SystemExit("format_169 absent de projet.json")
    taille = f.get("taille_hd")
    if not taille:
        if pj.capture_hd and pj.capture_hd.exists():
            s = sonder(pj.capture_hd)
            taille = [s["largeur"], s["hauteur"]]
        else:
            taille = [pj.c["image"]["largeur"] * f["echelle_hd"], pj.c["image"]["hauteur"] * f["echelle_hd"]]
    return video.transfo_169(pj.c["image"], f, taille), f


def cmd_calage(pj, ex, args):
    """Mesure decalage_hd (et retard_images autour d'un changement de diapo) entre la source et la capture HD."""
    f = pj.c.get("format_169") or {}
    z = pj.c["image"].get("zone_controle")
    if not z:
        raise SystemExit("image.zone_controle nécessaire (zone de l'écran sans bulle ni flou)")
    if ex.a_blanc or not (pj.capture_hd and pj.capture_hd.exists()):
        ex.dire("  [à blanc] compare une image de la source et de la capture HD à %s s pour trouver dx, dy (échelle %s), "
                "puis le retard en images autour d'un changement de diapo" % (args.t, f.get("echelle_hd", 2)))
        if not ex.a_blanc:
            raise SystemExit("capture_hd introuvable : %s" % pj.capture_hd)
        return
    source_requise(pj, ex)
    import numpy as np
    sh = sonder(pj.capture_hd)
    s = f.get("echelle_hd", 2)
    L, H = pj.c["image"]["largeur"], pj.c["image"]["hauteur"]
    src = video.image_grise(ex, pj.source, args.t, L, H)
    hd = video.image_grise(ex, pj.capture_hd, args.t, sh["largeur"], sh["hauteur"])
    dx, dy, d = video.caler(src, hd, boite(z), s)
    ex.dire("  decalage_hd : [%d, %d] (écart moyen %.2f sur 255 ; au-delà de 8, essayez un autre instant --t)" % (dx, dy, d))
    tous = charger_diapos(pj)
    # un changement de diapo isolé (aucun autre à moins de 0,6 s), pour que la fenêtre n'en contienne qu'un
    ch = [t for i, t in enumerate(tous) if i and t > 2 and t - tous[i - 1] > .6 and (i + 1 == len(tous) or tous[i + 1] - t > .6)]
    if not ch:
        ex.dire("  retard_images : lancez `diapos` d'abord pour le mesurer sur un changement de diapo isolé")
        return
    t0 = ch[0] - 0.5
    x, y, l, h = boite(z)
    zs = (s * x - dx, s * y - dy, s * l, s * h)
    S = video.lire_images(ex, pj.source, (x, y, l, h), (64, 36), ["-ss", "%.3f" % t0, "-t", "1"])
    D = video.lire_images(ex, pj.capture_hd, zs, (64, 36), ["-ss", "%.3f" % t0, "-t", "1"])
    js = int(np.argmax(np.abs(np.diff(S, axis=0)).mean(axis=(1, 2))))
    jd = int(np.argmax(np.abs(np.diff(D, axis=0)).mean(axis=(1, 2))))
    ex.dire("  retard_images : %d (changement de diapo vu à l'image %d dans la source, %d dans la capture HD, vers %s)"
            % (js - jd, js, jd, horodatage(ch[0])))


def cmd_rendu169(pj, ex, args):
    tl = limiter(charger_timeline(pj, ex), args.limite)
    tr, f = _transfo(pj, ex)
    voix = pj.f("voix.wav")
    if not ex.a_blanc and (not voix.exists() or voix.stat().st_mtime < pj.f("timeline.json").stat().st_mtime):
        raise SystemExit("voix.wav absent ou plus vieux que le plan : la version 16:9 reprend le son du `rendu` complet, relancez-le d'abord")
    if not (pj.capture_hd and pj.capture_hd.exists()) and not ex.a_blanc:
        raise SystemExit("capture_hd introuvable : %s" % pj.capture_hd)
    source_requise(pj, ex)
    preparer_dossier(ex, pj.f("diapos_tenues_169"), pj.sortie_169.parent)
    lim = ["-t", "%.3f" % (args.limite + 1)] if args.limite else []
    entrees = lim + ["-i", str(pj.source)] + lim + ["-i", str(pj.capture_hd)]
    for k, (a, b, t, note) in enumerate(tl["diapos_tenues"]):
        png = pj.f("diapos_tenues_169") / ("p%d.png" % k)
        ex.ffmpeg("-v", "error", "-y", "-ss", "%.4f" % max(0.0, t - f["retard_images"] / pj.fps), "-i", pj.capture_hd,
                  "-frames:v", 1, "-vf", tr["comp"], png)
        entrees += ["-i", str(png)]
    graphe = video.graphe_169(tl, tr, len(tl["diapos_tenues"]), pj.fps, f["retard_images"], f["rayon_flou"])
    graphe += ";[%d:a]apad[aout]" % (len(tl["diapos_tenues"]) + 2)
    ecrire(ex, pj.f("filtre169.txt"), graphe)
    sortie = pj.sortie_169
    if args.limite:
        sortie = sortie.with_name("%s-apercu-%ds%s" % (sortie.stem, args.limite, sortie.suffix))
    sortie = version_libre(sortie)
    ex.ffmpeg("-v", "error", *_stats(pj), "-y", *entrees, "-i", voix, "-filter_complex_script", pj.f("filtre169.txt"),
              *_encodage(pj, f["crf"], tl["images"]), sortie, long=True)
    _noter_sortie(pj, ex, "169", sortie, args.limite, tl["images"])
    ex.dire("  %s : %dx%d, %d images attendues, bulle %dx%d en %s" % (sortie, f["largeur"], f["hauteur"], tl["images"],
                                                                 tr["bulle_taille"][0], tr["bulle_taille"][1], tr["bulle_pos"]))


def cmd_controle169(pj, ex, args):
    tl = charger_timeline(pj, ex)
    s = derniere_sortie(pj, "169", args.fichier)
    tl = limiter(tl, s.get("limite"))
    tr, f = _transfo(pj, ex)
    c = pj.c["controle"]
    x, y, l, h = boite(pj.c["image"]["zone_controle"])
    x1 = min(x + l, tr["x0"] + tr["largeur_bande"])
    x = max(x, tr["x0"])
    if x1 - x < 50:
        raise SystemExit("zone_controle presque hors de la bande 16:9 : choisissez une zone dans x0..x0+%d" % tr["largeur_bande"])
    zs = (x, y, x1 - x, h)
    zo = video.zone_169(tr, zs)
    att = montage.images_attendues(tl["morceaux"])
    if ex.a_blanc:
        ex.dire("  [à blanc] compare %d images : source %s ↔ sortie 16:9 %s, seuil %.1f, puis loudness" % (len(att), zs, zo, c["seuil_169"]))
        return
    source_requise(pj, ex)
    lim = ["-t", "%.3f" % (s["limite"] + 1)] if s.get("limite") else []
    S = video.lire_images(ex, pj.source, zs, c["taille"], lim)
    O = video.lire_images(ex, s["chemin"], zo, c["taille"])
    mauvais = video.comparer(S, O, att, lambda n: montage.dans_diapo_tenue(n, tl["fps"], tl["diapos_tenues"]), c["seuil_169"])
    ok = _verdict_images(ex, len(O), att, mauvais, c["seuil_169"], tl["fps"])
    ok = _lufs(pj, ex, s["chemin"]) and ok
    if not ok:
        raise SystemExit(1)


ETAPES = ["verifier", "preparer", "transcrire", "diapos", "reperer", "plan", "coupes", "rendu", "relecture", "raccords", "controle"]
ETAPES_169 = ["calage", "rendu169", "controle169"]


def cmd_parcours(pj, ex, args):
    if not ex.a_blanc:
        raise SystemExit("parcours ne tourne qu'à blanc (--dry-run) : les retraits se décident entre `reperer` et `plan`")
    etapes = ETAPES + (ETAPES_169 if pj.c.get("format_169") else [])
    for nom in etapes:
        ex.dire("\n### %s" % nom)
        sous = PARSEUR.parse_args([str(pj.chemin), nom, "--dry-run"] + (["--deux-modeles"] if nom in ("coupes", "raccords") else []))
        COMMANDES[nom](pj, ex, sous)
    ex.dire("\nparcours à blanc terminé : %d étapes, aucun fichier écrit" % len(etapes))


COMMANDES = {
    "verifier": cmd_verifier, "preparer": cmd_preparer, "transcrire": cmd_transcrire, "diapos": cmd_diapos,
    "planche": cmd_planche, "reperer": cmd_reperer, "fenetre": cmd_fenetre, "plan": cmd_plan, "coupes": cmd_coupes,
    "rendu": cmd_rendu, "relecture": cmd_relecture, "raccords": cmd_raccords, "controle": cmd_controle,
    "calage": cmd_calage, "rendu169": cmd_rendu169, "controle169": cmd_controle169, "parcours": cmd_parcours,
}


def parseur():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("projet", help="chemin de projet.json")
    p.add_argument("commande", choices=sorted(COMMANDES))
    p.add_argument("fenetres", nargs="*", help="fenetre : intervalles a:b en secondes de la source")
    p.add_argument("--dry-run", "--a-blanc", dest="a_blanc", action="store_true", help="n'exécute rien, affiche les commandes")
    p.add_argument("--limite", type=int, default=None, help="rendu : seulement les N premières secondes (aperçu)")
    p.add_argument("--deux-modeles", action="store_true", help="coupes, raccords, fenetre : croiser avec transcription.second_moteur")
    p.add_argument("--seulement", help="coupes : numéros de retraits, ex. 3,7")
    p.add_argument("--retranscrire", action="store_true", help="fenetre : retranscrire la fenêtre seule")
    p.add_argument("--moteur", choices=["faster-whisper", "whisper.cpp"], help="transcrire : autre moteur que celui du projet")
    p.add_argument("--source", action="store_true", help="relecture : relire la source au lieu de la sortie")
    p.add_argument("--format", choices=["principal", "169"], default="principal", help="relecture : quelle sortie relire")
    p.add_argument("--fichier", help="sortie à vérifier (sinon la dernière rendue)")
    p.add_argument("--tous", action="store_true", help="raccords : aussi les blancs raccourcis")
    p.add_argument("--planche", action="store_true", help="raccords : planche des images avant/après chaque raccord")
    p.add_argument("--de", type=float, help="planche : début (s)")
    p.add_argument("--a", type=float, help="planche : fin (s)")
    p.add_argument("--pas", type=float, default=10.0, help="planche : une vignette toutes les N secondes")
    p.add_argument("--t", type=float, default=60.0, help="calage : instant de l'image comparée (s)")
    return p


PARSEUR = parseur()


def main(argv=None):
    args = PARSEUR.parse_args(argv)
    try:
        pj = Projet(args.projet)
        ex = Executeur(a_blanc=args.a_blanc, empecher_veille=pj.c["encodage"]["empecher_veille"])
        COMMANDES[args.commande](pj, ex, args)
    except (ErreurConfig, ErreurMontage) as e:
        print(str(e), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
