#!/usr/bin/env python3
"""Logique de référence du parcours, du paiement au feu vert, rejouable sans doublon.

Chaque événement (webhook de paiement, passage « Gagné », questionnaire, transcription, revue,
décision...) produit des effets identifiés par une clé d'idempotence. Rejouer un événement, ou en
recevoir deux équivalents en même temps, ne crée jamais un deuxième canal, une deuxième facture ou
une deuxième invitation. Rien n'est envoyé : les messages client sont « préparés », les tâches et
notifications « simulées ». Branchez vos adaptateurs CRM, messagerie et calendrier sur ces effets.

    python3 -I scripts/flow.py --events assets/example-events.json --trace /tmp/trace.json
    python3 -I scripts/check_trace.py /tmp/trace.json --rapport
"""
import argparse
import os
import sys
import threading

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402



class Flow:
    def __init__(self, config, state=None):
        self.config = config
        self.state = state or {"evenements_vus": [], "cles": [], "clients": {}, "effets": [], "refus": []}
        self._lock = threading.Lock()
        self.responsable = config["roles"].get("responsable_projet", "responsable")
        self.canaux = config["canaux_internes"]

    # -- état -----------------------------------------------------------------------------
    def client(self, cid):
        return self.state["clients"].setdefault(cid, {
            "etape": None, "niche": None, "paiement": None, "facture": None, "canal": None,
            "questionnaire": None, "dossier_revision": 0, "revues": {}, "acceptees": {},
            "invitation": False, "contradictions_ouvertes": 0, "appels": [],
        })

    def _statut_client(self):
        return "simule" if self.config.get("envois_clients_actifs") else "prepare"

    def _effect(self, key, kind, client, statut, **details):
        if key in self.state["cles"]:
            return None
        self.state["cles"].append(key)
        effect = {"cle": key, "type": kind, "client": client, "statut": statut}
        effect.update(details)
        self.state["effets"].append(effect)
        return effect

    def _message(self, key, kind, cid, **details):
        c = self.client(cid)
        return self._effect(key, kind, cid, self._statut_client(), canal=c["canal"], expediteur=self.responsable, **details)

    def _notify(self, key, canal, cid, texte):
        return self._effect(key, "notification", cid, "simule", canal=self.canaux[canal], texte=texte)

    def _refuse(self, event, motif):
        self.state["refus"].append({"evenement": event.get("id"), "type": event["type"],
                                    "client": event.get("client"), "motif": motif})

    # -- entrée unique ----------------------------------------------------------------------
    def handle(self, event):
        """Traite un événement. Retourne les nouveaux effets (liste vide pour un rejeu)."""
        with self._lock:
            eid = event.get("id")
            if eid:
                if eid in self.state["evenements_vus"]:
                    return []
                self.state["evenements_vus"].append(eid)
            before = len(self.state["effets"])
            handler = getattr(self, "_on_" + event["type"], None)
            if handler is None:
                self._refuse(event, "type d'événement inconnu")
            else:
                handler(event)
            return self.state["effets"][before:]

    # -- paiement et facture -----------------------------------------------------------------
    def _on_paiement_confirme(self, e):
        cid = e["client"]
        c = self.client(cid)
        ref = e["reference"]
        self._effect("%s:paiement:%s" % (cid, ref), "paiement_enregistre", cid, "observe",
                     reference=ref, facture=e.get("facture"))
        if c["paiement"] is None:
            c["paiement"] = {"reference": ref}
        if e.get("facture"):
            c["facture"] = e["facture"]
        elif not c["facture"]:
            self._notify("%s:alerte:facture" % cid, "alertes", cid,
                         "Paiement reçu sans référence de facture : rattacher la facture existante, ne pas en créer.")
        self._try_open(cid)

    def _on_facture_rattachee(self, e):
        cid = e["client"]
        c = self.client(cid)
        c["facture"] = e["facture"]
        if c["canal"]:
            self._effect("%s:mail_bienvenue" % cid, "mail_bienvenue", cid, self._statut_client(), facture=e["facture"])

    def _on_facture_demandee(self, e):
        cid = e["client"]
        c = self.client(cid)
        if c["paiement"] or c["facture"]:
            self._refuse(e, "paiement ou facture déjà enregistré : une nouvelle facture ferait doublon")
            return
        c["facture"] = "a-creer"
        self._effect("%s:facture" % cid, "facture", cid, "prepare", par=e.get("par", ""))

    # -- passage « Gagné », canal, accueil ----------------------------------------------------
    def _on_etape_crm(self, e):
        cid = e["client"]
        c = self.client(cid)
        c["niche"] = e.get("niche") or c["niche"]
        if e["vers"] != "gagne":
            c["etape"] = e["vers"]
            return
        c["etape"] = "gagne"
        self._effect("%s:fiche" % cid, "fiche_client", cid, "simule", par=e.get("par", ""))
        self._try_open(cid)

    def _try_open(self, cid):
        c = self.client(cid)
        if c["etape"] != "gagne":
            return
        if not c["paiement"]:
            self._notify("%s:alerte:paiement" % cid, "alertes", cid, "Opportunité gagnée sans paiement confirmé : canal en attente.")
            return
        if not c["canal"]:
            c["canal"] = "canal-" + C.slugify(cid)
        self._effect("%s:canal" % cid, "canal_prive", cid, "prepare", canal=c["canal"],
                     nom=self.config.get("canal_client_prefixe", "client-") + C.slugify(cid),
                     membres=[self.responsable], invitation_client="manuelle")
        if not c["niche"] or c["niche"] not in self.config["niches"]:
            self._notify("%s:alerte:niche" % cid, "alertes", cid, "Niche absente ou non configurée : aucun questionnaire envoyé.")
            return
        self._message("%s:accueil" % cid, "accueil", cid, niche=c["niche"], lien="{lien_personnel_questionnaire}")
        if c["facture"]:
            self._effect("%s:mail_bienvenue" % cid, "mail_bienvenue", cid, self._statut_client(), facture=c["facture"])
        elif self.config.get("facturation", {}).get("retenir_mail_si_reference_facture_absente", True):
            self._effect("%s:mail_bienvenue:retenu" % cid, "mail_bienvenue", cid, "retenu",
                         motif="référence de facture absente")
        self._notify("%s:notif:gagne" % cid, "projets", cid, "Nouveau client : canal prêt, invitation à faire à la main.")

    def _on_membre_rejoint(self, e):
        cid = e["client"]
        # L'arrivée dans le canal ne crée ni compte ni accès : on la note, c'est tout.
        self._effect("%s:arrivee:%s" % (cid, e["membre"]), "arrivee_canal", cid, "observe",
                     membre=e["membre"], compte_cree=False)

    # -- questionnaire, appels, dossier --------------------------------------------------------
    def _on_questionnaire_enregistre(self, e):
        self.client(e["client"])["questionnaire"] = {"soumis": False, "progression": e.get("progression", "")}

    def _on_questionnaire_soumis(self, e):
        cid = e["client"]
        c = self.client(cid)
        rev = e.get("revision", 1)
        c["questionnaire"] = {"soumis": True, "revision": rev}
        self._effect("%s:tache:preparer_dossier:r%s" % (cid, rev), "tache_agent", cid, "simule",
                     tache="preparer_dossier", canal=self.canaux["agent"], appels=list(c["appels"]))

    def _on_transcription_ajoutee(self, e):
        cid = e.get("client")
        if not cid:
            # Un nom seul ne suffit jamais : un humain rattache l'appel à la bonne fiche.
            self._effect("appel:%s:a_rattacher" % e["appel"], "notification", None, "simule",
                         canal=self.canaux["alertes"], texte="Appel à rattacher (nom mentionné : %s)." % e.get("nom", "?"))
            return
        c = self.client(cid)
        if e["appel"] not in c["appels"]:
            c["appels"].append(e["appel"])
        if c["dossier_revision"]:
            self._effect("%s:tache:integrer:%s" % (cid, e["appel"]), "tache_agent", cid, "simule",
                         tache="integrer_transcription", canal=self.canaux["agent"],
                         revision=c["dossier_revision"] + 1, appel=e["appel"])

    def _on_dossier_produit(self, e):
        cid = e["client"]
        c = self.client(cid)
        partial = bool(e.get("passage_partiel_assume"))
        if not (c["questionnaire"] or {}).get("soumis") and not partial:
            self._refuse(e, "questionnaire non soumis : aucune publication de dossier")
            return
        rev = e["revision"]
        c["dossier_revision"] = max(c["dossier_revision"], rev)
        c["contradictions_ouvertes"] = int(e.get("contradictions_ouvertes", 0))
        for dest in ("crm", "git"):
            self._publish(cid, dest, rev, (e.get("publications") or {}).get(dest), partial)

    def _on_publication_reprise(self, e):
        self._publish(e["client"], e["destination"], e["revision"], e["reference"], False)

    def _publish(self, cid, dest, rev, ref, partial):
        if ref:
            self._effect("%s:publication:%s:r%s" % (cid, dest, rev), "publication_" + dest, cid, "simule",
                         revision=rev, reference=ref, passage_partiel_assume=partial)
        else:
            self._notify("%s:alerte:publication:%s:r%s" % (cid, dest, rev), "alertes", cid,
                         "Publication %s de la révision %s à reprendre (l'autre destination reste intacte)." % (dest, rev))
        keys = self.state["cles"]
        if all("%s:publication:%s:r%s" % (cid, d, rev) in keys for d in ("crm", "git")):
            self._notify("%s:notif:dossier:r%s" % (cid, rev), "projets", cid, "Dossier révision %s publié (CRM et Git)." % rev)

    # -- revues et décisions -----------------------------------------------------------------
    def _on_revue_envoyee(self, e):
        cid, stage, version = e["client"], e["etape"], int(e["version"])
        c = self.client(cid)
        if stage not in self.config.get("revues", {}):
            self._refuse(e, "étape de revue inconnue")
            return
        if stage == "finale" and "proposition" not in c["acceptees"]:
            self._refuse(e, "la revue finale exige une proposition validée")
            return
        if stage == "proposition" and not c["dossier_revision"]:
            self._refuse(e, "aucun dossier publié à présenter")
            return
        if version <= c["revues"].get(stage, 0):
            self._refuse(e, "version déjà envoyée ou périmée")
            return
        c["revues"][stage] = version
        c["acceptees"].pop(stage, None)
        self._message("%s:revue:%s:v%d" % (cid, stage, version), "revue", cid, etape=stage, version=version,
                      document=e.get("document", ""), texte=e.get("message", ""), video=e.get("video") or None,
                      boutons=["Je valide", "Demander des modifications"])
        self._notify("%s:notif:revue:%s:v%d" % (cid, stage, version), "projets", cid,
                     "Revue %s v%d envoyée au client." % (stage, version))

    def _on_decision(self, e):
        cid, stage, version, choice = e["client"], e["etape"], int(e["version"]), e["choix"]
        c = self.client(cid)
        if c["revues"].get(stage) != version:
            self._refuse(e, "décision sur une version périmée : la page affiche la nouvelle version")
            return
        key = "%s:decision:%s:v%d" % (cid, stage, version)
        if key in self.state["cles"]:
            return  # double clic ou rejeu : l'état déjà enregistré fait foi
        if choice == "corriger":
            if not (e.get("commentaire") or "").strip():
                self._refuse(e, "une demande de modifications exige un commentaire")
                return
            self._effect(key, "decision", cid, "observe", etape=stage, version=version, choix=choice,
                         commentaire=e["commentaire"])
            self._effect("%s:tache:corriger:%s:v%d" % (cid, stage, version), "tache_agent", cid, "simule",
                         tache="corriger_" + stage, canal=self.canaux["agent"], version=version)
            return
        if choice != "valider":
            self._refuse(e, "choix inconnu")
            return
        c["acceptees"][stage] = version
        self._effect(key, "decision", cid, "observe", etape=stage, version=version, choix=choice,
                     commentaire=e.get("commentaire", ""))
        self._notify("%s:notif:decision:%s:v%d" % (cid, stage, version), "projets", cid,
                     "%s v%d validée par le client." % (stage.capitalize(), version))
        if stage == "proposition":
            self._effect("%s:tache:brouillon:v%d" % (cid, version), "tache_agent", cid, "simule",
                         tache="preparer_brouillon", canal=self.canaux["agent"], version=version)
        elif stage == "finale" and not c["invitation"]:
            c["invitation"] = True
            lancement = self.config.get("lancement", {})
            self._message("%s:invitation_lancement" % cid, "invitation_lancement", cid, version=version,
                          duree_minutes=lancement.get("duree_minutes", 30),
                          lien="{%s}" % lancement.get("variable_lien", "CALENDAR_LAUNCH_URL"))

    # -- préparation, contradictions, feu vert ---------------------------------------------------
    def _on_brouillon_pret(self, e):
        cid, version = e["client"], int(e["version_proposition"])
        c = self.client(cid)
        if c["acceptees"].get("proposition") != version:
            self._refuse(e, "préparation sans proposition validée pour cette version")
            return
        objets = e.get("objets", [])
        actifs = [o for o in objets if str(o.get("statut", "")).upper() != "PAUSED"]
        if actifs:
            self._refuse(e, "objet non en pause pendant la préparation (parent compris) : %s" % ", ".join(
                o.get("nom", o.get("type", "?")) for o in actifs))
            return
        self._effect("%s:brouillon:v%d" % (cid, version), "brouillon", cid, "prepare", version_proposition=version,
                     objets=objets, formulaire=e.get("formulaire", "specification"),
                     interventions_manuelles=e.get("interventions_manuelles", []))

    def _on_contradiction_resolue(self, e):
        cid = e["client"]
        c = self.client(cid)
        if self._effect("%s:contradiction:%s" % (cid, e["question"]), "contradiction_resolue", cid, "observe",
                        question=e["question"], source=e.get("source", "")):
            c["contradictions_ouvertes"] = max(0, c["contradictions_ouvertes"] - 1)

    def _on_feu_vert(self, e):
        cid = e["client"]
        c = self.client(cid)
        if e.get("role") not in self.config["roles"].get("feu_vert", []):
            self._refuse(e, "rôle non habilité à donner le feu vert")
            return
        if not c["invitation"] or "finale" not in c["acceptees"]:
            self._refuse(e, "feu vert avant validation finale et rendez-vous de lancement")
            return
        if c["contradictions_ouvertes"]:
            self._refuse(e, "%d réponse(s) contradictoire(s) du client à confirmer avant diffusion" % c["contradictions_ouvertes"])
            return
        self._effect("%s:feu_vert" % cid, "feu_vert", cid, "observe", par=e.get("par", ""), role=e["role"],
                     contradictions_ouvertes=0, activation="geste humain dans l'outil publicitaire")

    # -- export ---------------------------------------------------------------------------
    def trace(self):
        return {
            "workspace": C.slugify(self.config.get("agence", {}).get("nom", "agence")),
            "roles_feu_vert": list(self.config["roles"].get("feu_vert", [])),
            "clients": {cid: {"canal": c["canal"], "expediteur": self.responsable}
                        for cid, c in self.state["clients"].items() if c["canal"]},
            "effets": list(self.state["effets"]),
        }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", default=None)
    parser.add_argument("--events", required=True, help="liste d'événements JSON")
    parser.add_argument("--state", help="état persistant (JSON) : relancer avec le même fichier ne double rien")
    parser.add_argument("--trace", help="écrire la trace des effets ici")
    args = parser.parse_args(argv)
    config = C.load_config(args.config)
    state = C.load_json(args.state) if args.state and os.path.exists(args.state) else None
    flow = Flow(config, state)
    created, old_refusals = 0, len(flow.state["refus"])
    for event in C.load_json(args.events):
        created += len(flow.handle(event))
    if args.state:
        C.write_json(args.state, flow.state)
    if args.trace:
        C.write_json(args.trace, flow.trace())
    new_refusals = flow.state["refus"][old_refusals:]
    print("%d nouvel(s) effet(s) · %d refus" % (created, len(new_refusals)))
    for r in new_refusals:
        print("  refusé  %-22s %-16s %s" % (r["type"], r["client"] or "-", r["motif"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
