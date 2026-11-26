"""Recaler un montage sur un nouveau dérush, sans le refaire.

Quand le dérush change après le montage (retraits ajoutés, finition refaite), le plan du réalisateur reste bon : seules
ses horloges bougent. Chaque instant du plan (scènes, passages, éléments, sons) est résolu sur l'ancien dérush, ramené
au temps du rush par son `plan.json`, puis reporté sur le nouveau dérush. Un instant accroché à un mot reste accroché au
même mot (même occurrence prononcée dans le rush), renuméroté sur la nouvelle voix ; un mot retiré par le nouveau dérush
devient un nombre de secondes au bord du retrait, et l'élément est signalé. Un élément dont tout le temps a été retiré
sort du plan, signalé lui aussi.

Le recalage ouvre la version suivante du montage (comme `yi monter suivante`) : scenes.json recalé, realisation.json
recopié, recalage.json qui dit ce qui a bougé.
"""
import json
import shutil

from ..controles import dossier_passage
from ..projet import ecrire_json
from . import scenes as S
from .derush import Derush

TOLERANCE_MOT_S = 0.5       # un mot retrouvé sur la nouvelle voix à moins de 0,5 s de son instant recalé (deux transcriptions)
SILENCE_RESSERRE_S = 0.4    # un instant à moins de 0,4 s de rush d'un son gardé tombait dans un silence resserré


class Ligne:
    """La sortie d'un dérush ↔ le temps de ses rushes, d'après les segments de son plan.json."""

    def __init__(self, plan):
        self.segs = sorted(plan["segments"], key=lambda s: s["sortie_debut"])
        if not self.segs:
            raise S.ScenesInvalides("plan.json du dérush sans segment : impossible de recaler")

    def vers_rush(self, t):
        seg = self.segs[0]
        for s in self.segs:
            if s["sortie_debut"] <= t + 1e-6:
                seg = s
            else:
                break
        return seg["source"], min(seg["fin"], seg["debut"] + max(0.0, t - seg["sortie_debut"]))

    def vers_sortie(self, source, s):
        """L'instant de la sortie où l'on entend `s` du rush `source`, ou None s'il a été retiré."""
        for seg in self.segs:
            if seg["source"] == source and seg["debut"] - 1e-3 <= s <= seg["fin"] + 1e-3:
                return seg["sortie_debut"] + (min(max(s, seg["debut"]), seg["fin"]) - seg["debut"])
        return None

    def bord(self, source, s, sens):
        """L'instant gardé le plus proche d'un instant retiré : le début du son qui suit (sens > 0) ou la fin de celui
        qui précède (sens < 0), dans l'ordre de la sortie. Rend (instant, écart en secondes de rush)."""
        meme = [seg for seg in self.segs if seg["source"] == source]
        apres = [seg for seg in meme if seg["debut"] >= s]
        avant = [seg for seg in meme if seg["fin"] <= s]
        suivant = min(apres, key=lambda x: x["debut"]) if apres else None
        precedent = max(avant, key=lambda x: x["fin"]) if avant else None
        ecart = min([suivant["debut"] - s] if suivant else [] + ([s - precedent["fin"]] if precedent else []) or [0.0])
        if precedent is not None:
            ecart = min(ecart, s - precedent["fin"]) if suivant is not None else s - precedent["fin"]
        if sens > 0 and suivant is not None:
            return suivant["sortie_debut"], ecart
        if precedent is not None:
            return precedent["sortie_debut"] + precedent["fin"] - precedent["debut"], ecart
        if suivant is not None:
            return suivant["sortie_debut"], ecart
        return (self.segs[0]["sortie_debut"] if sens > 0 else self.duree()), ecart

    def duree(self):
        return max(seg["sortie_debut"] + seg["fin"] - seg["debut"] for seg in self.segs)


class Recaleur:
    def __init__(self, ancien, nouveau):
        self.h0, self.h1 = S.Horloge(ancien.mots()), S.Horloge(nouveau.mots())
        self.l0, self.l1 = Ligne(ancien.plan()), Ligne(nouveau.plan())
        self.signale = []

    def instant(self, valeur, apres0, apres1, sens, quoi):
        """(valeur recalée, secondes sur la nouvelle voix). `apres0`/`apres1` : la référence de l'ancre (début de la
        scène ou du passage) sur l'ancienne et la nouvelle voix ; `sens` : +1 pour un début, -1 pour une fin."""
        t0 = self.h0.temps(valeur, apres0)
        source, s = self.l0.vers_rush(t0)
        t1 = self.l1.vers_sortie(source, s)
        if t1 is None:
            t1, ecart = self.l1.bord(source, s, sens)
            if ecart > SILENCE_RESSERRE_S:     # pas un silence resserré : une partie retirée par le nouveau dérush
                self.signale.append({"quoi": quoi, "avant_s": round(t0, 3), "apres_s": round(t1, 3),
                                     "raison": "instant retiré par le nouveau dérush, posé au bord du retrait",
                                     **({"mot": valeur["mot"]} if isinstance(valeur, dict) else {})})
            if not isinstance(valeur, dict):
                return round(t1, 4), t1
        elif not isinstance(valeur, dict):
            return round(t1, 4), t1
        # le même mot, prononcé au même instant du rush, sur la nouvelle voix ; à défaut (les deux transcriptions ne
        # l'écrivent pas pareil), le mot de la nouvelle voix qui est à cet instant
        decalage, fin = float(valeur.get("decalage", 0.0)), bool(valeur.get("fin"))
        repere = t1 - decalage
        bout = (lambda d, f: f) if fin else (lambda d, f: d)
        voisins = [(m, d, f) for (m, d, f) in self.h1.mots if d >= apres1 - 0.3]
        cible = S.normaliser_mot(valeur["mot"])
        memes = [x for x in voisins if x[0] == cible and abs(bout(x[1], x[2]) - repere) <= TOLERANCE_MOT_S]
        autres = [x for x in voisins if abs(bout(x[1], x[2]) - repere) <= TOLERANCE_MOT_S and x[0]]
        choisi = min(memes or autres, key=lambda x: abs(bout(x[1], x[2]) - repere), default=None)
        if choisi is None:
            self.signale.append({"quoi": quoi, "mot": valeur["mot"], "avant_s": round(t0, 3), "apres_s": round(t1, 3),
                                 "raison": "aucun mot à cet instant de la nouvelle voix, ancre remplacée par un nombre"})
            return round(t1, 4), t1
        proche = [x for x in voisins if x[0] == choisi[0]].index(choisi)
        valeur = dict(valeur, mot=choisi[0]) if choisi[0] != cible else valeur
        ancre = dict(valeur, n=proche)
        if not ancre["n"]:
            ancre.pop("n")
        return ancre, self.h1.temps(ancre, apres1)


def recaler(projet, nouveau_relatif):
    """Ouvre la version suivante du montage, recalée sur le dérush `nouveau_relatif`. Rend un résumé."""
    precedent = dossier_passage(projet, "monter")
    doc = S.lire(projet.chemin(f"{precedent}/scenes.json"))
    ancien, nouveau = Derush(projet, doc["derush"]), Derush(projet, nouveau_relatif)
    if ancien.relatif == nouveau.relatif:
        raise S.ScenesInvalides(f"le montage est déjà calé sur {nouveau.relatif}")
    R = Recaleur(ancien, nouveau)
    duree1 = nouveau.duree()
    # scènes et passages : les bornes se suivent sans trou, la dernière finit avec la voix
    debuts0, debuts1, prec0, prec1 = {}, {}, 0.0, 0.0
    scenes = []
    for s in doc["scenes"]:
        t0d = R.h0.temps(s["debut"], prec0)
        t0f = R.h0.temps(s["fin"], t0d)
        s["debut"], t1d = R.instant(s["debut"], prec0, prec1, +1, f"scène {s['id']} : début")
        s["fin"], t1f = R.instant(s["fin"], t0d, t1d, -1, f"scène {s['id']} : fin")
        for p in s.get("passages", []):
            p0 = R.h0.temps(p["debut"], t0d)
            p["debut"], p1 = R.instant(p["debut"], t0d, t1d, +1, f"passage {p['id']} : début")
            p["fin"], _ = R.instant(p["fin"], p0, p1, -1, f"passage {p['id']} : fin")
            debuts0[p["id"]], debuts1[p["id"]] = p0, p1
        s["plages_a_couvrir"] = [[R.instant(a, t0d, t1d, +1, f"scène {s['id']} : plage")[0],
                                  R.instant(b, t0d, t1d, -1, f"scène {s['id']} : plage")[0]]
                                 for a, b in s.get("plages_a_couvrir", [])]
        if not s["plages_a_couvrir"]:
            s.pop("plages_a_couvrir")
        debuts0[s["id"]], debuts1[s["id"]] = t0d, t1d
        prec0, prec1 = t0f, t1f
        scenes.append(s)
    for avant, apres in zip(scenes, scenes[1:]):      # sans trou ni chevauchement
        apres["debut"] = avant["fin"]
    scenes[0]["debut"] = 0.0
    scenes[-1]["fin"] = round(duree1, 4)
    doc["scenes"] = [s for s in scenes if R.h1.temps(s["fin"], R.h1.temps(s["debut"])) > R.h1.temps(s["debut"]) + 0.05]
    sorties = [s["id"] for s in scenes if s not in doc["scenes"]]
    # éléments : accrochés à leur scène ou à leur passage
    elements = []
    for e in doc.get("elements", []):
        ref = e.get("passage") if e.get("passage") in debuts0 else e.get("scene")
        a0, a1 = debuts0.get(ref, 0.0), debuts1.get(ref, 0.0)
        d0 = R.h0.temps(e["debut"], a0)
        e["debut"], d1 = R.instant(e["debut"], a0, a1, +1, f"élément {e['id']} : début")
        if "fin" in e:
            e["fin"], f1 = R.instant(e["fin"], d0, d1, -1, f"élément {e['id']} : fin")
            if f1 <= d1 + 0.05:
                sorties.append(e["id"])
                continue
        elements.append(e)
    doc["elements"] = elements
    for son in doc.get("son", []):
        d0 = R.h0.temps(son["debut"], 0.0)
        son["debut"], d1 = R.instant(son["debut"], 0.0, 0.0, +1, f"son {son['id']} : début")
        if "fin" in son:
            son["fin"], _ = R.instant(son["fin"], d0, d1, -1, f"son {son['id']} : fin")
    doc["derush"] = nouveau.relatif
    S.valider_structure(doc)
    S.resoudre(doc, R.h1)          # chaque ancre se résout sur la nouvelle voix, sinon ScenesInvalides
    _, relatif = projet.nouvelle_version("monter")
    ecrire_json(projet.chemin(f"{relatif}/scenes.json"), doc)
    for nom in ("realisation.json",):
        if projet.chemin(f"{precedent}/{nom}").is_file():
            shutil.copy2(projet.chemin(f"{precedent}/{nom}"), projet.chemin(f"{relatif}/{nom}"))
    resume = {"passage": relatif, "depuis": precedent, "derush": {"avant": ancien.relatif, "apres": nouveau.relatif},
              "duree_s": {"avant": round(ancien.duree(), 2), "apres": round(duree1, 2)},
              "retires": sorties, "signales": R.signale}
    ecrire_json(projet.chemin(f"{relatif}/recalage.json"), resume)
    projet.journal("etape", etape="monter", statut="en_cours", depuis=precedent, recale_sur=nouveau.relatif)
    return dict(resume, signales=len(R.signale))


__all__ = ["Ligne", "Recaleur", "recaler"]
