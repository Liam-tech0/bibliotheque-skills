"""Image : graphes ffmpeg (diapos tenues, flous fixes, sélection des images gardées), recadrage 16:9 depuis la
capture haute définition, contrôle image par image et calage de la capture HD sur la source."""
from .config import boite
from .montage import expression_select


def chaine_flous(entree, boites, rayon, prefixe):
    """Floute chaque boîte (x, y, l, h) sur toute la durée. Renvoie (morceaux du graphe, étiquette de sortie)."""
    fc, last = [], entree
    for k, (x, y, l, h) in enumerate(boites):
        r = max(1, min(rayon, l // 2 - 1 if l > 3 else 1, h // 2 - 1 if h > 3 else 1))
        rc = max(1, r // 2)
        a, b, c, d = "%sa%d" % (prefixe, k), "%sb%d" % (prefixe, k), "%sc%d" % (prefixe, k), "%sv%d" % (prefixe, k)
        fc.append("%ssplit[%s][%s];[%s]crop=%d:%d:%d:%d,boxblur=luma_radius=%d:luma_power=2:chroma_radius=%d:chroma_power=2[%s];"
                  "[%s][%s]overlay=%d:%d[%s]" % (last, a, b, b, l, h, x, y, r, rc, c, a, c, x, y, d))
        last = "[%s]" % d
    return fc, last


def graphe_principal(tl, n_images_tenues, flous, rayon, bulle=None):
    """Entrée 0 : la source. Entrées 1..k : une image fixe par diapo tenue (une seule image, pas de `-loop 1` :
    overlay répète la dernière image, alors que `-loop 1` redécode le PNG à chaque image du film et ralentit tout).

    Pendant une diapo tenue, l'image fixe couvre l'écran et la bulle caméra de la source est reposée par-dessus :
    la voix et le visage restent vivants, seul l'accident d'écran disparaît.
    Les diapos tenues et les flous se posent sur le temps de la source, puis `select` garde les images du plan
    et `setpts` les remet bout à bout. À l'encodage : `-fps_mode cfr -r <fps>` (voir _encodage dans vslcut.py)."""
    fps = tl["fps"]
    tenues = tl["diapos_tenues"][:n_images_tenues]
    fc, last = [], "[0:v]"
    if tenues and bulle:
        fc.append("[0:v]split[s0][s1]")
        last = "[s0]"
    for k, (a, b, _t, _n) in enumerate(tenues):
        fc.append("%s[%d:v]overlay=0:0:eof_action=repeat:enable='between(t,%.3f,%.3f)'[t%d]" % (last, k + 1, a, b, k + 1))
        last = "[t%d]" % (k + 1)
    if tenues and bulle:
        bx, by, bl, bh = bulle
        quand = "+".join("between(t,%.3f,%.3f)" % (a, b) for a, b, _t, _n in tenues)
        fc.append("[s1]crop=%d:%d:%d:%d[bv]" % (bl, bh, bx, by))
        fc.append("%s[bv]overlay=%d:%d:enable='%s'[tb]" % (last, bx, by, quand))
        last = "[tb]"
    morceaux, last = chaine_flous(last, flous, rayon, "f")
    fc += morceaux
    fc.append("%sselect='%s',setpts=N/(%d*TB)[vout]" % (last, expression_select(tl["morceaux"]), fps))
    return ";".join(fc)


# --- 16:9 -----------------------------------------------------------------------------

def transfo_169(img, f, taille_hd):
    """Géométrie du recadrage 16:9.

    La source (largeur L, hauteur H) contient l'écran réduit + la bulle. La capture HD contient le même écran en
    `echelle_hd` fois plus grand : X_hd = s·x − dx, Y_hd = s·y − dy. On garde une bande de la source de
    H × 16/9 pixels à partir de x0, on reprend l'écran dans la capture HD (net), puis la bulle de la source.
    """
    L, H = img["largeur"], img["hauteur"]
    W, Ho = f["largeur"], f["hauteur"]
    cw = int(round(H * W / Ho))
    k = W / cw
    s = f["echelle_hd"]
    dx, dy = f["decalage_hd"]
    x0 = f["x0"]
    Wh, Hh = taille_hd
    xs, ys = s * x0 - dx, -dy
    xe, ye = s * (x0 + cw) - dx, s * H - dy
    pl, pt = max(0, -xs), max(0, -ys)
    pr, pb = max(0, xe - Wh), max(0, ye - Hh)
    comp = "pad=%d:%d:%d:%d,crop=%d:%d:%d:%d,scale=%d:%d:flags=lanczos" % (
        Wh + pl + pr, Hh + pt + pb, pl, pt, s * cw, s * H, xs + pl, ys + pt, W, Ho)
    bx, by, bl, bh = boite(img["bulle"], "image.bulle")
    be = f["bulle_echelle"] or k
    bw, bhh = int(round(bl * be)), int(round(bh * be))
    if f["bulle_position"]:
        px, py = f["bulle_position"]
    else:
        px, py = int(round((bx - x0) * k)), int(round(by * k))
    px, py = max(0, min(W - bw, px)), max(0, min(Ho - bhh, py))
    flous = []
    m = f["marge_flou"]
    for d in img.get("flous") or []:
        x, y, l, h = boite(d, "flou")
        X0, Y0 = int((x - x0) * k) - m, int(y * k) - m
        X1, Y1 = int((x + l - x0) * k) + m, int((y + h) * k) + m
        X0, Y0, X1, Y1 = max(0, X0), max(0, Y0), min(W, X1), min(Ho, Y1)
        if X1 - X0 > 2 and Y1 - Y0 > 2:
            flous.append((X0, Y0, X1 - X0, Y1 - Y0))
    for d in f.get("flous") or []:
        flous.append(boite(d, "format_169.flous"))
    return {"largeur_bande": cw, "hauteur_source": H, "sortie": (W, Ho), "k": k, "comp": comp, "bulle_src": (bx, by, bl, bh), "bulle_taille": (bw, bhh),
            "bulle_pos": (px, py), "flous": flous, "x0": x0}


def graphe_169(tl, tr, n_images_tenues, fps, retard, rayon):
    """Entrée 0 : source ; 1 : capture HD ; 2..k+1 : diapos tenues déjà recadrées en 16:9."""
    W, Ho = tr["sortie"]
    if retard >= 0:
        decal = "setpts=PTS+%d/(%d*TB)" % (retard, fps)
    else:
        decal = "trim=start=%.6f,setpts=PTS-STARTPTS" % (-retard / fps)
    fc = ["[0:v]split[m0][m1]",
          "[m0]crop=%d:%d:%d:0,scale=%d:%d:flags=lanczos[fond]" % (tr["largeur_bande"], tr["hauteur_source"], tr["x0"], W, Ho),
          "[1:v]%s,%s[ecran]" % (decal, tr["comp"]),
          "[fond][ecran]overlay=0:0:eof_action=pass[c0]"]
    last = "[c0]"
    for k, (a, b, _t, _n) in enumerate(tl["diapos_tenues"][:n_images_tenues]):
        fc.append("%s[%d:v]overlay=0:0:eof_action=repeat:enable='between(t,%.3f,%.3f)'[t%d]" % (last, k + 2, a, b, k + 1))
        last = "[t%d]" % (k + 1)
    bx, by, bl, bh = tr["bulle_src"]
    bw, bhh = tr["bulle_taille"]
    fc.append("[m1]crop=%d:%d:%d:%d,scale=%d:%d:flags=lanczos[bulle]" % (bl, bh, bx, by, bw, bhh))
    fc.append("%s[bulle]overlay=%d:%d[cb]" % (last, tr["bulle_pos"][0], tr["bulle_pos"][1]))
    morceaux, last = chaine_flous("[cb]", tr["flous"], rayon, "g")
    fc += morceaux
    fc.append("%sselect='%s',setpts=N/(%d*TB)[vout]" % (last, expression_select(tl["morceaux"]), fps))
    return ";".join(fc)


def zone_169(tr, zone):
    """Zone de contrôle de la source → même zone dans la sortie 16:9."""
    x, y, l, h = zone
    k = tr["k"]
    return int(round((x - tr["x0"]) * k)), int(round(y * k)), int(round(l * k)), int(round(h * k))


# --- contrôle image par image ------------------------------------------------------------

def lire_images(ex, fichier, zone, taille, extra=()):
    """Toutes les images d'un fichier, zone recadrée, réduite à `taille`, en gris : tableau (n, h, l)."""
    import numpy as np
    x, y, l, h = zone
    tl, th = taille
    brut = ex.ffmpeg("-v", "error", *extra, "-i", str(fichier),
                     "-vf", "crop=%d:%d:%d:%d,scale=%d:%d,format=gray" % (l, h, x, y, tl, th),
                     "-f", "rawvideo", "-", capture="octets")
    return np.frombuffer(brut, np.uint8).reshape(-1, th, tl).astype(np.float32)


def comparer(S, O, attendues, exclue, seuil, chercher=3):
    """Pour chaque image k de la sortie, compare à l'image attendues[k] de la source. Renvoie les écarts.

    exclue(n) : vrai pour les images volontairement changées (diapos tenues).
    Pour chaque écart, donne le décalage d'images qui irait mieux (un décalage constant = problème de retard).
    """
    import numpy as np
    mauvais = []
    for k in range(min(len(O), len(attendues))):
        n = attendues[k]
        if n >= len(S) or exclue(n):
            continue
        d = float(np.abs(O[k] - S[n]).mean())
        if d > seuil:
            cands = [(float(np.abs(O[k] - S[m]).mean()), m - n) for m in range(max(0, n - chercher), min(len(S), n + chercher + 1))]
            mauvais.append((k, n, round(d, 2), min(cands)[1]))
    return mauvais


def image_grise(ex, fichier, t, l, h):
    import numpy as np
    brut = ex.ffmpeg("-v", "error", "-ss", "%.3f" % t, "-i", str(fichier), "-frames:v", "1",
                     "-f", "rawvideo", "-pix_fmt", "gray", "-", capture="octets")
    return np.frombuffer(brut, np.uint8)[: l * h].reshape(h, l).astype(np.float32)


def _reduire(a, q):
    h, l = a.shape
    return a[: h - h % q, : l - l % q].reshape(h // q, q, l // q, q).mean(axis=(1, 3))


def _meilleur(ref, img, y, x, cu, cv, portee):
    """Décalage (u, v) autour de (cu, cv) qui minimise |img[y−v, x−u] − ref|."""
    import numpy as np
    h, l = ref.shape
    best = None
    for v in range(cv - portee, cv + portee + 1):
        for u in range(cu - portee, cu + portee + 1):
            ys, xs = y - v, x - u
            if ys < 0 or xs < 0 or ys + h > img.shape[0] or xs + l > img.shape[1]:
                continue
            d = float(np.abs(img[ys:ys + h, xs:xs + l] - ref).mean())
            if best is None or d < best[0]:
                best = (d, u, v)
    if best is None:
        raise SystemExit("calage : zone hors de la capture HD, réduisez la zone ou la portée")
    return best


def caler(src, hd, zone, s, portee=120, q=4):
    """Cherche dx, dy tels que hd[s·y − dy, s·x − dx] ≈ src[y, x] sur la zone (sans la bulle).

    Trois passes : grossière (images réduites de q), au pixel de la source, puis au pixel de la capture HD.
    Renvoie (dx, dy, écart moyen sur 255).
    """
    import numpy as np
    x, y, l, h = zone
    petite = _reduire(hd, s)                       # capture HD ramenée à l'échelle de la source
    ref = src[y:y + h, x:x + l]
    _, u, v = _meilleur(_reduire(ref, q), _reduire(petite, q), y // q, x // q, 0, 0, max(1, portee // q))
    _, u, v = _meilleur(ref, petite, y, x, u * q, v * q, q)
    grande = np.repeat(np.repeat(ref, s, axis=0), s, axis=1)
    d, dx, dy = _meilleur(grande, hd, s * y, s * x, s * u, s * v, s)
    return dx, dy, round(d, 2)
