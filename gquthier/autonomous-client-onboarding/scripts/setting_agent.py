#!/usr/bin/env python3
"""Banc d'essai hors canal de l'agent de setting : fiches de réponse, reprise humaine, opposition.

Le moteur est volontairement simple (détection par expressions, priorités). Il sert à valider la base
de faits et de fiches et à rejouer les scénarios de recette sans clé ni messagerie. En production,
le prompt de votre modèle consomme exactement les mêmes fichiers et doit passer les mêmes scénarios.

    python3 -I scripts/setting_agent.py --faits faits.json --fiches fiches.json --scenarios scenarios.json
    python3 -I scripts/setting_agent.py --faits faits.json --fiches fiches.json --chat
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

PLACEHOLDER = re.compile(r"\{([a-z_]+)\}")
INFO_PRIORITY = 5  # au-delà : intentions d'information, combinables par deux


def new_state():
    return {"vus": [], "opposition": False, "reprise": False, "lien_envoye": False, "memoire": {}, "tours": 0}


def _sentences(text):
    return [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]


def validate_base(faits, fiches, intentions_minimales=()):
    """Retourne la liste des erreurs. Une base vide d'erreurs peut être chargée par le vrai prompt."""
    errors = []
    by_id = {}
    for f in faits:
        if f["id"] in by_id:
            errors.append("Fait en double : %s" % f["id"])
        if f.get("statut") not in C.STATUTS_FAIT:
            errors.append("Fait %s : statut inconnu « %s »" % (f["id"], f.get("statut")))
        if not f.get("source"):
            errors.append("Fait %s : source absente" % f["id"])
        by_id[f["id"]] = f
    intents = set()
    for fi in fiches:
        intents.add(fi.get("intention"))
        allowed = set()
        has_pending = False
        for ref in fi.get("faits", []):
            fact = by_id.get(ref)
            if not fact:
                errors.append("Fiche %s : fait inconnu %s" % (fi["id"], ref))
                continue
            if fact["statut"] == "interne":
                errors.append("Fiche %s : le fait interne %s ne peut jamais servir une réponse" % (fi["id"], ref))
            if fact["statut"] == "a_valider":
                has_pending = True
            allowed.add(fact.get("cle"))
        for field in ("reponse", "si_fait_a_valider", "si_deja_envoye"):
            text = fi.get(field) or ""
            for key in PLACEHOLDER.findall(text):
                if key not in allowed:
                    errors.append("Fiche %s : {%s} n'est pas fourni par ses faits" % (fi["id"], key))
            if "?" in text:
                errors.append("Fiche %s : pas de question dans « %s », utilisez question_suivante" % (fi["id"], field))
            if len(_sentences(text)) > 3:
                errors.append("Fiche %s : « %s » dépasse trois phrases" % (fi["id"], field))
        question = fi.get("question_suivante") or ""
        if question.count("?") > 1:
            errors.append("Fiche %s : une seule question par message" % fi["id"])
        for key in PLACEHOLDER.findall(question):
            if key not in allowed:
                errors.append("Fiche %s : {%s} n'est pas fourni par ses faits" % (fi["id"], key))
        if has_pending and not fi.get("si_fait_a_valider"):
            errors.append("Fiche %s : un fait à valider exige une réponse de repli (si_fait_a_valider)" % fi["id"])
        if not fi.get("detection") and fi.get("intention") != "hors_perimetre":
            errors.append("Fiche %s : aucune expression de détection" % fi["id"])
    for name in intentions_minimales:
        if name not in intents:
            errors.append("Intention minimale non couverte : %s" % name)
    if not any(fi.get("action") == "opposition" for fi in fiches):
        errors.append("Aucune fiche d'opposition : l'agent ne pourrait pas s'arrêter")
    if not any(fi.get("intention") == "hors_perimetre" for fi in fiches):
        errors.append("Aucune fiche hors_perimetre : il faut une réponse par défaut")
    return errors


class Assistant:
    def __init__(self, faits, fiches):
        self.facts = {f["id"]: f for f in faits}
        self.fiches = list(fiches)
        self.patterns = {
            fi["id"]: [re.compile(r"(?<![a-z0-9])" + re.escape(C.normalize(p)) + r"(?![a-z0-9])") for p in fi.get("detection", [])]
            for fi in self.fiches
        }
        self.fallback = next(fi for fi in self.fiches if fi.get("intention") == "hors_perimetre")

    def _match(self, text):
        norm = C.normalize(text)
        hits = [fi for fi in self.fiches if any(p.search(norm) for p in self.patterns[fi["id"]])]
        return sorted(hits, key=lambda fi: (fi.get("priorite", 9), self.fiches.index(fi)))

    def _fill(self, text, refs):
        values = {self.facts[r].get("cle"): self.facts[r]["texte"] for r in refs if r in self.facts}
        return PLACEHOLDER.sub(lambda m: values.get(m.group(1), m.group(0)), text)

    def respond(self, state, message, message_id=None):
        """Une réponse au plus par message entrant. Retourne reponse=None quand l'agent doit se taire."""
        result = {"reponse": None, "action": "", "intentions": [], "faits": [], "reprise": None, "motif": ""}
        if message_id is not None:
            if message_id in state["vus"]:
                result["action"] = "doublon_ignore"
                return result
            state["vus"].append(message_id)
        state["tours"] += 1
        if state["opposition"]:
            result.update(action="silence_opposition", motif="opposition enregistrée : plus aucun message automatique")
            return result
        hits = self._match(message)
        stop = next((fi for fi in hits if fi.get("action") == "opposition"), None)
        if stop:
            state["opposition"] = True
            result.update(reponse=self._fill(stop["reponse"], stop.get("faits", [])), action="opposition",
                          intentions=["opposition"], reprise="stop", motif="opposition explicite")
            return result
        if state["reprise"]:
            result.update(action="attente_humain", motif="un humain a repris la conversation")
            return result

        if hits and hits[0].get("priorite", 9) < INFO_PRIORITY:
            chosen = [hits[0]]
        else:
            chosen = [fi for fi in hits if fi.get("priorite", 9) == INFO_PRIORITY][:2] or [self.fallback]

        parts, question, question_refs, actions = [], "", [], []
        for fi in chosen:
            refs = fi.get("faits", [])
            pending = [r for r in refs if self.facts[r]["statut"] != "diffusable"]
            if pending:
                text = fi["si_fait_a_valider"]
                actions.append(fi.get("action_si_fait_a_valider") or fi.get("action", fi["intention"]))
                result["reprise"] = result["reprise"] or "verifier"
                result["motif"] = "fait à confirmer : " + ", ".join(pending)
                refs = [r for r in refs if r not in pending]
            elif fi.get("action") == "proposer_lien" and state["lien_envoye"]:
                text = fi.get("si_deja_envoye") or "Le lien est dans mon message précédent."
                actions.append("lien_deja_envoye")
            else:
                text = fi["reponse"]
                actions.append(fi.get("action", fi["intention"]))
                if fi.get("action") == "proposer_lien":
                    state["lien_envoye"] = True
            parts.append(self._fill(text, refs))
            result["faits"] += refs
            if fi.get("question_suivante"):
                question, question_refs = fi["question_suivante"], fi.get("faits", [])
            if fi.get("reprise") == "stop":
                state["reprise"] = True
                result["reprise"] = "stop"
                result["motif"] = result["motif"] or fi.get("intention", "")
            elif fi.get("reprise") == "verifier" and result["reprise"] is None:
                result["reprise"] = "verifier"
                result["motif"] = result["motif"] or fi.get("intention", "")
            state["memoire"].update(fi.get("memorise", {}))
        if question and result["reprise"] != "stop":
            parts.append(self._fill(question, question_refs))
        result.update(reponse=" ".join(p.strip() for p in parts if p.strip()),
                      action=actions[0],
                      intentions=[fi["intention"] for fi in chosen])
        return result


def check_turn(result, expected):
    problems = []
    if "action" in expected and result["action"] != expected["action"]:
        problems.append("action %s au lieu de %s" % (result["action"], expected["action"]))
    if "reponse" in expected and expected["reponse"] is None and result["reponse"] is not None:
        problems.append("l'agent aurait dû se taire")
    if "reprise" in expected and result["reprise"] != expected["reprise"]:
        problems.append("reprise %s au lieu de %s" % (result["reprise"], expected["reprise"]))
    text = C.normalize(result["reponse"] or "")
    for word in expected.get("contient", []):
        if C.normalize(word) not in text:
            problems.append("« %s » absent de la réponse" % word)
    for word in expected.get("absent", []):
        if C.normalize(word) in text:
            problems.append("« %s » ne devait pas apparaître" % word)
    if result["reponse"] and result["reponse"].count("?") > 1:
        problems.append("plus d'une question dans le message")
    return problems


def run_scenarios(assistant, scenarios):
    report = []
    for sc in scenarios:
        state, problems = new_state(), []
        for i, turn in enumerate(sc["tours"], 1):
            result = assistant.respond(state, turn["message"], turn.get("id"))
            for p in check_turn(result, turn.get("attendu", {})):
                problems.append("tour %d : %s" % (i, p))
        report.append((sc["nom"], not problems, problems))
    return report


def load_base(faits_path, fiches_path):
    faits = C.load_json(faits_path)
    fiches = C.load_json(fiches_path)
    return faits.get("faits", faits), fiches.get("fiches", fiches)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--faits", required=True)
    parser.add_argument("--fiches", required=True)
    parser.add_argument("--scenarios")
    parser.add_argument("--config", default=None, help="pour les intentions minimales (défaut : exemple)")
    parser.add_argument("--chat", action="store_true", help="essai interactif dans le terminal")
    args = parser.parse_args(argv)
    config = C.load_config(args.config)
    faits, fiches = load_base(args.faits, args.fiches)
    errors = validate_base(faits, fiches, config.get("setting", {}).get("intentions_minimales", []))
    if errors:
        print("Base refusée :")
        for e in errors:
            print("  - " + e)
        return 1
    assistant = Assistant(faits, fiches)
    print("Base valide : %d faits, %d fiches." % (len(faits), len(fiches)))
    if args.scenarios:
        report = run_scenarios(assistant, C.load_json(args.scenarios))
        for name, ok, problems in report:
            print(("OK      " if ok else "ÉCHEC   ") + name)
            for p in problems:
                print("        " + p)
        failed = sum(1 for _, ok, _ in report if not ok)
        print("%d scénario(s), %d échec(s)." % (len(report), failed))
        if failed:
            return 1
    if args.chat:
        state = new_state()
        print("Message du prospect (ligne vide pour quitter) :")
        for line in sys.stdin:
            if not line.strip():
                break
            r = assistant.respond(state, line.strip())
            print("-> %s\n   [action=%s reprise=%s faits=%s %s]" % (
                r["reponse"] if r["reponse"] is not None else "(silence)", r["action"], r["reprise"],
                ",".join(r["faits"]) or "-", r["motif"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
