#!/usr/bin/env python3
"""Contrôle le dossier d'un client avant chaque porte : revue client, préparation, diffusion.

    python3 -I scripts/check_dossier.py --projet ~/clients/paysages-martin --etape revue
    python3 -I scripts/check_dossier.py --projet ~/clients/paysages-martin --etape preparation
    python3 -I scripts/check_dossier.py --projet ~/clients/paysages-martin --etape diffusion

Niveaux : OK, INFO, A_FAIRE (manque un livrable), BLOQUANT (rien ne part tant que ce n'est pas réglé).
Code de sortie 1 s'il reste un A_FAIRE ou un BLOQUANT. Aucun réseau.
"""
import argparse
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import setting_agent as S  # noqa: E402

ETAPES = ("revue", "preparation", "diffusion")


def _path(projet, *parts):
    return os.path.join(projet, *parts)


def _nonempty(path):
    return os.path.isfile(path) and os.path.getsize(path) > 0


def open_contradictions(projet):
    path = _path(projet, "00-collecte", "collecte.json")
    if not os.path.exists(path):
        return []
    collecte = C.load_json(path)
    res_path = _path(projet, "00-collecte", "resolutions.json")
    resolved = C.load_json(res_path) if os.path.exists(res_path) else {}
    return [c["question"] for c in collecte.get("contradictions", [])
            if not (resolved.get(c["question"]) or {}).get("source")]


def check(config, projet, etape):
    out = []

    def add(level, message):
        out.append((level, message))

    # 1. Livrables attendus à chaque étape de production
    for folder, files in config["livrables"].items():
        missing = [f for f in files if not _nonempty(_path(projet, folder, f))]
        if missing:
            add("A_FAIRE", "%s : manque %s" % (folder, ", ".join(missing)))
        else:
            add("OK", "%s : livrables présents" % folder)

    # 2. Registre de veille : en-têtes stables, même vide
    reg = _path(projet, "02-veille-pub", "registre.csv")
    if os.path.exists(reg):
        with open(reg, encoding="utf-8", newline="") as fh:
            rows = list(csv.reader(fh))
        header = rows[0] if rows else []
        absent = [c for c in config.get("colonnes_registre_pub", []) if c not in header]
        if absent:
            add("A_FAIRE", "registre de veille : colonnes absentes %s" % ", ".join(absent))
        elif len(rows) <= 1:
            add("INFO", "registre de veille vide : l'analyse doit dire pourquoi, enseigne par enseigne")

    # 3. Décision VSL écrite, et script seulement si VSL
    dec = _path(projet, "04-vsl", "decision.md")
    if os.path.exists(dec):
        text = C.normalize(C.read_text(dec))
        m = re.search(r"decision\s*:\s*(oui|non)", text)
        if not m or "raison" not in text:
            add("A_FAIRE", "04-vsl/decision.md : écrire « Décision : oui » ou « Décision : non » et la raison")
        elif m.group(1) == "oui":
            for f in ("strategy.md", "script-v1.md"):
                if not _nonempty(_path(projet, "04-vsl", f)):
                    add("A_FAIRE", "VSL retenue : manque 04-vsl/%s" % f)

    # 4. Documents client : aucun terme interne, aucun secret ; tout le dossier : aucun secret
    internal = [C.normalize(t) for t in config.get("termes_internes", [])]
    for rel in config.get("documents_client", []):
        path = _path(projet, rel)
        if os.path.exists(path):
            text = C.normalize(C.read_text(path))
            hits = [t for t in internal if t and t in text]
            if hits:
                add("BLOQUANT", "%s : termes internes dans un document client (%s)" % (rel, ", ".join(hits)))
    for root, _dirs, files in os.walk(projet):
        for name in files:
            if name.endswith((".md", ".json", ".csv", ".txt", ".html")):
                path = os.path.join(root, name)
                found = C.find_secrets(C.read_text(path))
                if found:
                    add("BLOQUANT", "%s : secret ou lien à jeton (%s)" % (os.path.relpath(path, projet), found[0]))

    # 5. Index rempli
    index = _path(projet, "INDEX.md")
    if not os.path.exists(index):
        add("A_FAIRE", "INDEX.md absent")
    elif "[À REMPLIR]" in C.read_text(index) or "{{" in C.read_text(index):
        add("A_FAIRE", "INDEX.md : sections encore à remplir")

    # 6. Agent de setting : base valide et scénarios rejoués
    faits, fiches, scen = (_path(projet, "06-setting", f) for f in ("faits.json", "fiches.json", "scenarios.json"))
    if all(os.path.exists(p) for p in (faits, fiches)):
        f_list, fi_list = S.load_base(faits, fiches)
        errors = S.validate_base(f_list, fi_list, config.get("setting", {}).get("intentions_minimales", []))
        for e in errors:
            add("BLOQUANT", "agent de setting : " + e)
        if not errors and os.path.exists(scen):
            report = S.run_scenarios(S.Assistant(f_list, fi_list), C.load_json(scen))
            failed = [name for name, ok, _ in report if not ok]
            if failed:
                add("BLOQUANT", "agent de setting : scénarios en échec (%s)" % ", ".join(failed))
            else:
                add("OK", "agent de setting : %d scénario(s) rejoué(s)" % len(report))

    # 7. Campagne préparée : tout en pause, parent compris
    camp_path = _path(projet, "05-annonces", "campagne.json")
    campagne = C.load_json(camp_path) if os.path.exists(camp_path) else None
    if campagne:
        actifs = [o.get("nom", o.get("type", "?")) for o in campagne.get("objets", [])
                  if str(o.get("statut", "")).upper() != "PAUSED"]
        if actifs:
            add("BLOQUANT", "objets publicitaires hors pause avant le feu vert : %s" % ", ".join(actifs))
        for step in campagne.get("interventions_manuelles", []):
            add("INFO", "intervention manuelle restante : %s" % step)

    # 8. Contradictions du client
    open_c = open_contradictions(projet)
    if open_c:
        level = "BLOQUANT" if etape == "diffusion" else "INFO"
        add(level, "réponses contradictoires à confirmer par écrit : %s" % ", ".join(open_c))

    # 9. Portes de revue
    revues_path = _path(projet, "07-transmission", "revues.json")
    revues = C.load_json(revues_path) if os.path.exists(revues_path) else {}
    if etape in ("preparation", "diffusion"):
        prop = revues.get("proposition") or {}
        if prop.get("decision") != "valider":
            add("BLOQUANT", "proposition non validée par le client : aucune préparation")
        elif campagne and campagne.get("version_proposition") != prop.get("version"):
            add("BLOQUANT", "la campagne préparée ne correspond pas à la version validée (v%s)" % prop.get("version"))
    if etape == "diffusion":
        if (revues.get("finale") or {}).get("decision") != "valider":
            add("BLOQUANT", "revue finale non validée")
        if not revues.get("invitation_lancement"):
            add("BLOQUANT", "rendez-vous de lancement non envoyé")
        go = revues.get("feu_vert") or {}
        if not go.get("par") or go.get("role") not in config["roles"].get("feu_vert", []):
            add("BLOQUANT", "feu vert humain absent ou donné par un rôle non habilité")
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", default=None)
    parser.add_argument("--projet", required=True)
    parser.add_argument("--etape", choices=ETAPES, default="revue")
    args = parser.parse_args(argv)
    config = C.load_config(args.config)
    results = check(config, os.path.expanduser(args.projet), args.etape)
    for level, message in results:
        print("%-9s %s" % (level, message))
    blocking = [r for r in results if r[0] in ("A_FAIRE", "BLOQUANT")]
    print("\nÉtape « %s » : %s" % (args.etape, "prête" if not blocking else "%d point(s) à régler" % len(blocking)))
    return 1 if blocking else 0


if __name__ == "__main__":
    sys.exit(main())
