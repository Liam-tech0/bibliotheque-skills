#!/usr/bin/env python3
"""Vérifie une trace d'effets du parcours d'onboarding. Aucun appel réseau.

La trace vient de flow.py (recette locale) ou d'un export de vos vrais systèmes (CRM, messagerie,
calendrier). Elle est refusée au premier effet qui viole une règle : doublon, mauvais destinataire,
facture recréée, compte créé à l'arrivée dans le canal, préparation sans accord, objet actif avant
le feu vert, invitation en double, feu vert sans habilitation ou avec des contradictions ouvertes.

    python3 -I scripts/check_trace.py assets/example-trace.json --rapport
"""
import argparse
import json
import sys
from pathlib import Path

CLIENT_MESSAGES = {"accueil", "revue", "invitation_lancement"}
KNOWN = CLIENT_MESSAGES | {
    "paiement_enregistre", "facture", "fiche_client", "canal_prive", "mail_bienvenue", "arrivee_canal",
    "compte_cree", "notification", "tache_agent", "publication_crm", "publication_git", "decision",
    "brouillon", "contradiction_resolue", "feu_vert", "diffusion",
}
STATUTS = ("prepare", "simule", "retenu", "execute", "observe")


def verify(trace):
    clients = trace["clients"]
    channels = [c["canal"] for c in clients.values()]
    if len(channels) != len(set(channels)):
        raise ValueError("Deux clients partagent un canal : un canal privé distinct par client.")
    roles = set(trace.get("roles_feu_vert", []))
    keys, receipts = set(), set()
    paid, invoices, tasks, published = set(), {}, set(), set()
    sent, accepted, decided, invited, go = {}, {}, set(), set(), set()

    for e in trace["effets"]:
        cid, kind, statut = e.get("client"), e["type"], e.get("statut")
        where = "%s (%s)" % (e.get("cle"), cid)
        if kind not in KNOWN:
            raise ValueError("Type inconnu : %s" % kind)
        if statut not in STATUTS:
            raise ValueError("Statut inconnu « %s » : %s" % (statut, where))
        if e["cle"] in keys:
            raise ValueError("Effet répété : %s" % where)
        keys.add(e["cle"])
        if statut == "execute":
            if not e.get("recu"):
                raise ValueError("Effet dit exécuté sans reçu du fournisseur : %s" % where)
            if e["recu"] in receipts:
                raise ValueError("Reçu utilisé deux fois : %s" % where)
            receipts.add(e["recu"])
        if kind in CLIENT_MESSAGES:
            owner = clients.get(cid)
            if not owner or (e.get("canal"), e.get("expediteur")) != (owner["canal"], owner["expediteur"]):
                raise ValueError("Destination ou expéditeur incorrect : %s" % where)

        if kind == "paiement_enregistre":
            paid.add(cid)
        elif kind == "facture":
            if cid in paid:
                raise ValueError("Facture créée alors qu'un paiement est enregistré (doublon) : %s" % where)
            invoices[cid] = invoices.get(cid, 0) + 1
            if invoices[cid] > 1:
                raise ValueError("Deuxième facture pour le même client : %s" % where)
        elif kind == "compte_cree" and e.get("cause") == "arrivee_canal":
            raise ValueError("Compte créé à l'arrivée dans le canal : %s" % where)
        elif kind == "arrivee_canal" and e.get("compte_cree"):
            raise ValueError("L'arrivée dans le canal a créé un compte : %s" % where)
        elif kind == "tache_agent" and e.get("tache") == "preparer_dossier":
            tasks.add(cid)
        elif kind in ("publication_crm", "publication_git"):
            if cid not in tasks and not e.get("passage_partiel_assume"):
                raise ValueError("Dossier publié sans questionnaire soumis : %s" % where)
            if not e.get("reference"):
                raise ValueError("Publication sans référence (document CRM ou révision Git) : %s" % where)
            published.add((cid, kind))
        elif kind == "revue":
            stage, version = e["etape"], int(e["version"])
            if stage == "proposition" and (cid, "publication_crm") not in published:
                raise ValueError("Revue envoyée avant publication du dossier : %s" % where)
            if stage == "finale" and (cid, "proposition") not in accepted:
                raise ValueError("Revue finale sans proposition validée : %s" % where)
            if version <= sent.get((cid, stage), 0):
                raise ValueError("Version déjà envoyée ou périmée : %s" % where)
            sent[cid, stage] = version
            accepted.pop((cid, stage), None)
        elif kind == "decision":
            slot = (cid, e["etape"])
            version = int(e["version"])
            if sent.get(slot) != version or (slot, version) in decided:
                raise ValueError("Décision périmée ou déjà enregistrée : %s" % where)
            decided.add((slot, version))
            if e["choix"] == "valider":
                accepted[slot] = version
            elif e["choix"] == "corriger" and (e.get("commentaire") or "").strip():
                accepted.pop(slot, None)
            else:
                raise ValueError("Une demande de modifications exige un commentaire : %s" % where)
        elif kind == "brouillon":
            if accepted.get((cid, "proposition")) != int(e["version_proposition"]):
                raise ValueError("Préparation sans accord sur cette version : %s" % where)
            if any(str(o.get("statut", "")).upper() != "PAUSED" for o in e.get("objets", [])):
                raise ValueError("Objet préparé hors pause : %s" % where)
        elif kind == "invitation_lancement":
            if (cid, "finale") not in accepted or accepted[(cid, "finale")] != int(e["version"]):
                raise ValueError("Invitation avant validation finale : %s" % where)
            if cid in invited:
                raise ValueError("Deuxième invitation au lancement : %s" % where)
            invited.add(cid)
        elif kind == "feu_vert":
            if cid not in invited:
                raise ValueError("Feu vert sans rendez-vous de lancement : %s" % where)
            if e.get("role") not in roles:
                raise ValueError("Feu vert donné par un rôle non habilité : %s" % where)
            if e.get("contradictions_ouvertes", 1):
                raise ValueError("Feu vert avec des réponses contradictoires non confirmées : %s" % where)
            go.add(cid)
        elif kind == "diffusion" and cid not in go:
            raise ValueError("Diffusion avant le feu vert humain : %s" % where)
    return {"effets": len(trace["effets"]), "invitations": len(invited), "feux_verts": len(go)}


def rapport(trace):
    """Sépare ce qui est préparé, simulé, retenu, exécuté et observé. C'est la base du verdict d'audit."""
    table = {}
    for e in trace["effets"]:
        table.setdefault(e["type"], {}).setdefault(e["statut"], 0)
        table[e["type"]][e["statut"]] += 1
    lines = ["| Effet | " + " | ".join(STATUTS) + " |", "| --- |" + " --- |" * len(STATUTS)]
    for kind in sorted(table):
        lines.append("| %s | %s |" % (kind, " | ".join(str(table[kind].get(s, "")) for s in STATUTS)))
    executed = sum(table[k].get("execute", 0) for k in table)
    lines.append("")
    lines.append("Exécuté avec reçu : %d. Tout le reste est préparé, simulé, retenu ou seulement observé : "
                 "ne l'annoncez pas comme fait." % executed)
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("trace", type=Path)
    parser.add_argument("--rapport", action="store_true", help="tableau préparé / exécuté par type d'effet")
    args = parser.parse_args(argv)
    try:
        trace = json.loads(args.trace.read_text(encoding="utf-8"))
        result = verify(trace)
    except (OSError, KeyError, TypeError, ValueError) as error:
        print("Trace refusée : %s" % error)
        return 1
    print("%(effets)d effets vérifiés · %(invitations)d invitation(s) de lancement · %(feux_verts)d feu(x) vert(s)" % result)
    if args.rapport:
        print()
        print(rapport(trace))
    return 0


if __name__ == "__main__":
    sys.exit(main())
