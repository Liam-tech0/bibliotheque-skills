#!/usr/bin/env python3
"""Prépare le dossier d'un client signé à partir de son questionnaire et des transcriptions d'appels.

Écrit 00-collecte/ (collecte.json, etat-des-reponses.md, a-confirmer.md), crée les dossiers
des étapes et l'INDEX.md. En reprise, ouvre une nouvelle révision sans toucher aux livrables.

    python3 -I scripts/init_client.py --config config/onboarding.json \\
        --reponses reponses.json --transcriptions transcriptions.json --projet ~/clients/paysages-martin

Aucun réseau. --dry-run affiche ce qui serait écrit.
"""
import argparse
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

OUI = {"oui", "yes", "true", "vrai", "1"}
NON = {"non", "no", "false", "faux", "0"}


def normalize_value(question, raw):
    value = (raw if isinstance(raw, str) else ("" if raw is None else str(raw))).strip()
    if question.get("type") == "oui_non" and value:
        head = C.normalize(value).split(" ")[0].strip(",.;:")
        if head in OUI:
            return "oui"
        if head in NON:
            return "non"
    return value


def is_hidden(question, answers, masques):
    if question["id"] in masques:
        return True
    cond = question.get("condition")
    if cond:
        other = C.normalize(str(answers.get(cond["si"], "")))
        return other.split(" ")[0] != C.normalize(cond["egal"])
    return False


def same_value(question, a, b):
    return C.normalize(normalize_value(question, a)) == C.normalize(normalize_value(question, b))


def build_collecte(config, reponses, transcriptions, revision, clock=None):
    questions = C.questionnaire(config, reponses["niche"])
    answers = reponses.get("reponses", {})
    masques = set(reponses.get("masques", []))
    fichiers = reponses.get("fichiers", {})
    client_id = reponses["client_id"]

    sources = [{"id": "questionnaire", "type": "questionnaire", "statut": "rattachee",
                "version": reponses.get("questionnaire_version", "")}]
    declarations = {}
    for t in transcriptions:
        if t.get("client_id") == client_id:
            sources.append({"id": t["id"], "type": t.get("type", ""), "date": t.get("date", ""), "statut": "rattachee"})
            for d in t.get("declarations", []):
                declarations.setdefault(d["question"], []).append(dict(d, source=t["id"]))
        else:
            # Un nom seul ne suffit jamais pour rattacher un appel.
            sources.append({"id": t["id"], "type": t.get("type", ""), "date": t.get("date", ""),
                            "statut": "a_rattacher", "nom_mentionne": t.get("nom_mentionne", "")})

    rows, contradictions = [], []
    for q in questions:
        raw = answers.get(q["id"], "")
        row = {"id": q["id"], "section": q["section"], "libelle": q["libelle"],
               "obligatoire": bool(q.get("obligatoire")), "valeur_originale": raw,
               "valeur_normalisee": normalize_value(q, raw), "source": "questionnaire"}
        if is_hidden(q, answers, masques):
            row["statut"] = "masque"
        elif q.get("type") == "fichier":
            info = fichiers.get(q["id"])
            if not info:
                row["statut"] = "a_completer" if q.get("obligatoire") else "vide_facultatif"
            else:
                row["valeur_originale"] = info.get("nom", "")
                row["statut"] = "repondu" if info.get("disponible") else "fichier_indisponible"
        elif row["valeur_normalisee"]:
            row["statut"] = "repondu"
        else:
            row["statut"] = "a_completer" if q.get("obligatoire") else "vide_facultatif"

        for d in declarations.get(q["id"], []):
            if row["statut"] in ("a_completer", "vide_facultatif"):
                row.update(valeur_normalisee=normalize_value(q, d["valeur"]), source=d["source"], statut="repondu")
            elif row["statut"] == "repondu" and not same_value(q, row["valeur_originale"], d["valeur"]):
                row["statut"] = "contradiction"
                contradictions.append({
                    "question": q["id"], "libelle": q["libelle"],
                    "valeurs": [{"source": "questionnaire", "valeur": row["valeur_originale"]},
                                {"source": d["source"], "valeur": d["valeur"], "citation": d.get("citation", "")}],
                    "responsable": config["roles"].get("responsable_projet", ""),
                    "statut": "a_confirmer",
                })
        rows.append(row)

    known = {q["id"] for q in questions}
    extras = dict(reponses.get("supplementaires", {}))
    extras.update({k: v for k, v in answers.items() if k not in known})
    return {
        "client_id": client_id,
        "nom_public": answers.get("nom_public", ""),
        "niche": reponses["niche"],
        "revision": revision,
        "lecture": {
            "lu_le": reponses.get("lu_le") or C.today(clock),
            "questionnaire_version": reponses.get("questionnaire_version", ""),
            "soumis": bool(reponses.get("soumis")),
            # Le pourcentage affiché ne dit pas combien de champs sont remplis : on garde les deux mesures.
            "progression_affichee": reponses.get("progression_affichee", ""),
            "champs_repondus": sum(1 for r in rows if r["statut"] in ("repondu", "contradiction")),
            "champs_attendus": sum(1 for r in rows if r["statut"] != "masque"),
        },
        "sources": sources,
        "questions": rows,
        "supplementaires": extras,
        "contradictions": contradictions,
    }


def etat_markdown(collecte):
    counts = {}
    for r in collecte["questions"]:
        counts[r["statut"]] = counts.get(r["statut"], 0) + 1
    lect = collecte["lecture"]
    lines = [
        "# État des réponses · %s · révision %d" % (collecte["nom_public"] or collecte["client_id"], collecte["revision"]),
        "",
        "Lu le %s · questionnaire %s · soumis : %s · progression affichée : %s · champs répondus : %d sur %d attendus."
        % (lect["lu_le"], lect["questionnaire_version"] or "?", "oui" if lect["soumis"] else "non",
           lect["progression_affichee"] or "?", lect["champs_repondus"], lect["champs_attendus"]),
        "",
        "| Statut | Nombre |",
        "| --- | --- |",
    ]
    lines += ["| %s | %d |" % (s, counts[s]) for s in C.STATUTS_REPONSE if s in counts]
    lines += ["", "| Question | Section | Statut | Valeur | Source |", "| --- | --- | --- | --- | --- |"]
    for r in collecte["questions"]:
        value = str(r["valeur_normalisee"] or r["valeur_originale"] or "").replace("|", "/")
        lines.append("| %s | %s | %s | %s | %s |" % (r["libelle"], r["section"], r["statut"], value, r["source"]))
    if collecte["supplementaires"]:
        lines += ["", "## Champs supplémentaires", ""]
        lines += ["- `%s` : %s" % (k, v) for k, v in collecte["supplementaires"].items()]
    return "\n".join(lines)


def a_confirmer_markdown(collecte):
    lines = ["# À confirmer avant diffusion · révision %d" % collecte["revision"], ""]
    todo = [r for r in collecte["questions"] if r["statut"] in ("a_completer", "fichier_indisponible")]
    if collecte["contradictions"]:
        lines += ["## Réponses contradictoires", "",
                  "Aucune annonce, aucun message de l'agent ne s'appuie sur ces points avant une réponse écrite du client.", ""]
        for c in collecte["contradictions"]:
            lines.append("- **%s** (responsable : %s)" % (c["libelle"], c["responsable"] or "?"))
            for v in c["valeurs"]:
                lines.append("  - %s : « %s »" % (v["source"], v["valeur"]))
        lines.append("")
    if todo:
        lines += ["## Réponses manquantes", ""]
        lines += ["- %s (%s) : %s" % (r["libelle"], r["section"], r["statut"]) for r in todo]
        lines.append("")
    pending = [s for s in collecte["sources"] if s["statut"] == "a_rattacher"]
    if pending:
        lines += ["## Appels à rattacher", "", "Un nom seul ne suffit pas : rattacher à la main à la bonne fiche CRM, ou écarter.", ""]
        lines += ["- %s (%s, %s), nom mentionné : %s" % (s["id"], s["type"], s.get("date", ""), s.get("nom_mentionne") or "?")
                  for s in pending]
        lines.append("")
    if len(lines) == 2:
        lines.append("Rien à confirmer.")
    return "\n".join(lines)


def render_index(collecte, config):
    text = C.read_text(os.path.join(C.TEMPLATE_DIR, "INDEX.md"))
    values = {
        "client": collecte["client_id"],
        "nom_public": collecte["nom_public"] or collecte["client_id"],
        "niche": config["niches"][collecte["niche"]]["libelle"],
        "revision": str(collecte["revision"]),
        "date": collecte["lecture"]["lu_le"],
        "contradictions": str(len(collecte["contradictions"])),
        "manquants": str(sum(1 for r in collecte["questions"] if r["statut"] in ("a_completer", "fichier_indisponible"))),
    }
    for key, value in values.items():
        text = text.replace("{{%s}}" % key, value)
    return text


def run(config, reponses, transcriptions, projet, partial=False, dry_run=False, clock=None, out=print):
    if not reponses.get("soumis") and not partial:
        raise SystemExit(
            "Questionnaire non soumis : la production automatique attend la soumission complète. "
            "Ajoutez --partial pour un passage manuel assumé (les manques seront inscrits)."
        )
    collecte_path = os.path.join(projet, "00-collecte", "collecte.json")
    revision = 1
    if os.path.exists(collecte_path):
        previous = C.load_json(collecte_path)
        revision = int(previous.get("revision", 1)) + 1
    collecte = build_collecte(config, reponses, transcriptions, revision, clock)
    if not reponses.get("soumis"):
        collecte["lecture"]["passage_partiel_assume"] = True

    planned = [collecte_path, os.path.join(projet, "00-collecte", "etat-des-reponses.md"),
               os.path.join(projet, "00-collecte", "a-confirmer.md")]
    index_path = os.path.join(projet, "INDEX.md")
    if revision == 1:
        planned.append(index_path)
    if dry_run:
        out("[dry-run] révision %d, rien n'est écrit." % revision)
        for d in config["dossiers"]:
            out("[dry-run] dossier  " + os.path.join(projet, d))
        for p in planned:
            out("[dry-run] fichier  " + p)
        out("[dry-run] contradictions : %d · à compléter : %d · appels à rattacher : %d" % (
            len(collecte["contradictions"]),
            sum(1 for r in collecte["questions"] if r["statut"] == "a_completer"),
            sum(1 for s in collecte["sources"] if s["statut"] == "a_rattacher")))
        return collecte

    for d in config["dossiers"]:
        os.makedirs(os.path.join(projet, d), exist_ok=True)
    if revision > 1:
        # Reprise : on garde la révision précédente, on ne touche à aucun livrable.
        archive = os.path.join(projet, "00-collecte", "revisions", "collecte-r%d.json" % (revision - 1))
        os.makedirs(os.path.dirname(archive), exist_ok=True)
        shutil.copyfile(collecte_path, archive)
    C.write_json(collecte_path, collecte)
    C.write_text(planned[1], etat_markdown(collecte))
    C.write_text(planned[2], a_confirmer_markdown(collecte))
    if revision == 1 and not os.path.exists(index_path):
        C.write_text(index_path, render_index(collecte, config))
    out("Révision %d écrite dans %s" % (revision, projet))
    out("Contradictions : %d · à compléter : %d · appels à rattacher : %d" % (
        len(collecte["contradictions"]),
        sum(1 for r in collecte["questions"] if r["statut"] == "a_completer"),
        sum(1 for s in collecte["sources"] if s["statut"] == "a_rattacher")))
    return collecte


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", default=None, help="config JSON (défaut : exemple fictif)")
    parser.add_argument("--reponses", required=True, help="réponses du questionnaire (JSON)")
    parser.add_argument("--transcriptions", default=None, help="métadonnées et déclarations des appels (JSON)")
    parser.add_argument("--projet", required=True, help="dossier du client, hors de tout dépôt public")
    parser.add_argument("--partial", action="store_true", help="accepter un questionnaire non soumis")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    try:
        config = C.load_config(args.config)
        reponses = C.load_json(args.reponses)
        transcriptions = C.load_json(args.transcriptions) if args.transcriptions else []
        run(config, reponses, transcriptions, os.path.expanduser(args.projet), args.partial, args.dry_run)
    except ValueError as error:
        parser.exit(2, "Refusé : %s\n" % error)


if __name__ == "__main__":
    main()
