"""Les effets sonores du montage long hors des cartes : les transitions posées par la pose et le contrôle de densité.

Les cartes font leur propre son (palette du moteur de motion, `yi/rendu/motion_dom/palette.py`). Ici :

- **Transitions** : à chaque raccord `glisse` ou `zoom` d'un insert, d'un calque ou d'une carte (entrée, et sortie vers
  la caméra), la pose joue une prise du rôle `transition` de la palette, l'attaque calée sur la coupe. Un son à la
  fois : pas de son de transition si un son de carte ou un bruitage s'entend encore à l'instant de la coupe (ou
  commence moins de `palette.GARDE_S` après elle), ni à moins de `BURN_FENETRE_S` d'un burn, qui a son propre son
  long, ni pour un texte ou un carton (muets). Si un son commence pendant le passage, la queue du passage est coupée.
- **Raccords des cartes** (`refaire_au_raccord`) : pendant un raccord glissé ou zoomé d'une carte (entrée ou sortie)
  et pendant son burn de sortie, l'écran entier bouge ; une pose qui y tombe sonnerait à côté de l'image. La pose
  refait donc le son de la carte sans ces poses (`[montage] raccord_s` + `RACCORD_MARGE_S` au début ou à la fin du
  clip), depuis les poses mesurées du journal, vers un WAV propre au clip, sans relancer le rendu d'image. Le passage
  de ce raccord ne compte que les sons réellement joués. Le burn est prioritaire : une pose qui tombe de
  `[montage] son_silence_avant_burn_s` avant sa coupe à `son_silence_apres_burn_s` après se tait aussi (« pendant le
  burn »), et la queue d'un son de carte s'arrête au départ du son du burn.
- **Densité** (`yi monter valider`) : effets par minute, part du timbre le plus utilisé (alerte au-delà de
  `[montage] son_timbre_max_part`), chevauchements (deux effets d'origines différentes dont les durées audibles se
  recouvrent : erreur),
  sons hors palette (alerte), et le contrôle à l'image de chaque carte rendue (`controle_sons` du journal : un son
  désynchronisé de la pose de son élément est une erreur).
"""
import hashlib
import json
from collections import Counter
from pathlib import Path

from ..rendu.motion_dom import palette as P
from ..rendu.motion_dom import poses as PO

SORTES_TRANSITION = ("insert", "calque", "motion")
RACCORDS_SONORES = ("glisse", "zoom")
TIMBRE_MIN_EFFETS = 5          # en dessous, la part du timbre le plus utilisé ne veut rien dire
BURN_FENETRE_S = 0.8           # aucun son de transition à moins de tant d'un burn, qui porte son propre son long
RACCORD_MARGE_S = 0.05         # une pose tue au raccord : pendant `raccord_s` plus tant
SORTIES_BOUGEES = ("glisse", "zoom", "pousse", "burn")
RAISON_RACCORD = "pendant le raccord (l'écran bouge encore : le son de passage le remplace)"
RAISON_BURN = "pendant le burn"
CLES_EVENEMENT = ("t", "role", "sample", "poids", "gesture", "gainDb", "element", "image", "sans_element")


def _fin(e):
    """La fin audible d'un effet (`fin_s`), ou son instant plus la durée prêtée à un son non mesuré."""
    return float(e["fin_s"]) if e.get("fin_s") is not None else float(e["t"]) + P.DUREE_SAMPLE_S


def sons_carte(debut, journal):
    """Les sons joués par une carte, sur l'horloge du film : [{t, fin_s, timbre, hors_palette}] (vide si la carte n'a
    pas de WAV). `fin_s` : la fin audible du son (queue coupée comprise) ; un journal qui ne la donne pas prête
    `palette.DUREE_SAMPLE_S` à chaque son."""
    if not journal or not journal.get("audio"):
        return []
    avec_palette = journal.get("palette") is not None
    sortie = []
    for e in journal.get("events", []):
        if e.get("t") is None:
            continue
        fin = e.get("fin_s") if e.get("fin_s") is not None else float(e["t"]) + P.DUREE_SAMPLE_S
        sortie.append({"t": round(float(debut) + float(e["t"]), 4), "fin_s": round(float(debut) + float(fin), 4),
                       "timbre": e.get("fichier") or e.get("sample") or "?",
                       "hors_palette": not avec_palette or bool(e.get("hors_palette"))})
    return sortie


def coupes(clips, ips, n_raccord):
    """Les instants des raccords sonores : [(t, id du clip, « entrée glisse »…)], dans l'ordre du temps."""
    sortie = []
    for c in clips:
        if c["sorte"] not in SORTES_TRANSITION:
            continue
        mv = c.get("mouvement") or {}
        if mv.get("entree") in RACCORDS_SONORES:
            sortie.append((round(float(c["debut"]), 4), c["id"], f"entrée {mv['entree']}"))
        if mv.get("sortie") in RACCORDS_SONORES:
            # la sortie vers la caméra rejoue l'entrée à l'envers : elle part un raccord avant la fin du clip
            sortie.append((round(float(c["fin"]) - n_raccord / ips, 4), c["id"], f"sortie {mv['sortie']}"))
    return sorted(sortie)


def effets_poses(clips, burn_avance_s=0.0):
    """Les effets déjà posés hors transitions : sons des cartes, burns, bruitages de scenes.json.
    [{t, fin_s, timbre, origine, hors_palette[, burn]}] dans l'ordre du temps."""
    sortie = []
    for c in clips:
        for s in c.get("sons_carte") or []:
            sortie.append(dict(s, origine=c["id"]))
        if c["sorte"] != "bruitage" or c["id"].endswith("-sons") or c["id"].startswith("transition-"):
            continue
        if c["id"].startswith("burn-son-"):
            sortie.append({"t": round(float(c["debut"]) + burn_avance_s, 4), "fin_s": round(float(c["fin"]), 4),
                           "timbre": "burn", "origine": c["id"], "hors_palette": False, "burn": True})
        else:
            sortie.append({"t": round(float(c["debut"]), 4), "fin_s": round(float(c["fin"]), 4),
                           "timbre": Path(c["fichier"]).name, "origine": c["id"], "hors_palette": False})
    return sorted(sortie, key=lambda e: e["t"])


def transitions(clips, palette, ips, n_raccord, burn_avance_s=0.0, garde_s=P.GARDE_S):
    """Les sons de transition à poser : (posées, tues, note).

    posées : [{t, origine, raccord, fichier, chemin, attaque_s, debut_s, duree_s, fin_s, coupe?, gain_db, timbre}], la
    prise tournant d'une transition à la suivante ; tues : [{t, origine, raccord, raison}] ; note : None, ou pourquoi
    aucune n'est posée. Un passage se tait si un son déjà posé s'entend encore à l'instant de la coupe (de `garde_s`
    avant son instant à sa fin audible), ou à moins de `BURN_FENETRE_S` d'un burn ; sa queue est coupée à l'instant
    du premier son qui commence pendant qu'il s'entend."""
    if palette is None:
        return [], [], "palette.json absente de la banque : aucun son de transition"
    role = palette["roles"].get("transition")
    if role is None:
        return [], [], "rôle transition absent de palette.json : aucun son de transition"
    if role["muet"]:
        return [], [], "rôle transition muet dans palette.json"
    fixes = effets_poses(clips, burn_avance_s)
    posees, tues, rang = [], [], 0

    def entendu(e, t):
        return e["t"] - garde_s - 1e-9 <= t <= _fin(e) + 1e-9

    for t, origine, raccord in coupes(clips, ips, n_raccord):
        burn = next((e for e in fixes if e.get("burn") and abs(e["t"] - t) < BURN_FENETRE_S - 1e-9), None)
        gene = burn or next((e for e in fixes if not e.get("burn") and entendu(e, t)), None) \
            or next((e for e in posees if entendu(e, t)), None)
        if gene is not None:
            quoi = "un burn tout près" if gene is burn else "un son à la fois"
            tues.append({"t": t, "origine": origine, "raccord": raccord,
                         "raison": f"{quoi} : {gene['timbre']} ({gene['origine']}) à {gene['t']:.2f} s"})
            continue
        p = P.prise(palette, "transition", rang)
        rang += 1
        if not p["present"]:
            tues.append({"t": t, "origine": origine, "raccord": raccord, "raison": f"prise introuvable : {p['fichier']}"})
            continue
        duree = float(p.get("duree_s") or P.DUREE_SAMPLE_S)
        posees.append({"t": t, "origine": origine, "raccord": raccord, "fichier": p["fichier"], "chemin": str(p["chemin"]),
                       "attaque_s": p["attaque_s"], "debut_s": round(t - p["attaque_s"], 4), "duree_s": duree,
                       "fin_s": round(t + duree, 4), "gain_db": role["gain_db"], "timbre": p["fichier"],
                       "hors_palette": False})
    # la queue d'un passage se coupe à l'instant du premier son qui commence pendant qu'il s'entend encore
    for x in posees:
        suivant = min((e["t"] for e in fixes + posees if x["t"] + 1e-9 < e["t"] < x["fin_s"] - 1e-9), default=None)
        if suivant is not None:
            x["fin_s"], x["coupe"] = round(suivant, 4), True
    return posees, tues, None


def fenetres_raccord(clip, raccord_s, ips):
    """Les plages (début, fin), en secondes de la carte, où l'écran bouge sous un raccord du clip : le début pour une
    entrée glissée ou zoomée, la fin (allongement d'une pousse compris) pour une sortie glissée, zoomée, poussée ou
    en burn. Vide pour un clip sans raccord qui bouge."""
    mv = clip.get("mouvement") or {}
    r = float(raccord_s) + RACCORD_MARGE_S
    duree = float(clip["fin"]) - float(clip["debut"]) + float(clip.get("allonge") or 0) / float(ips)
    sortie = []
    if mv.get("entree") in RACCORDS_SONORES:
        sortie.append((float("-inf"), round(r, 4)))
    if mv.get("sortie") in SORTIES_BOUGEES:
        sortie.append((round(duree - r, 4), float("inf")))
    return sortie


def _evenements_carte(journal):
    """Les événements d'une carte avant résolution : ceux posés à la main (`sans_element`, gardés ou tus) et les poses
    mesurées (`poses` du journal, sinon relues dans `etats_sons`)."""
    main = [{k: e[k] for k in CLES_EVENEMENT if k in e}
            for e in (journal.get("events") or []) + (journal.get("sons_tus") or []) if e.get("sans_element")]
    liste = journal.get("poses")
    if liste is None and journal.get("etats_sons") and Path(journal["etats_sons"]).is_file():
        liste = PO.poses(json.loads(Path(journal["etats_sons"]).read_text(encoding="utf-8")))
    return sorted(main + PO.evenements(liste or []), key=lambda e: e["t"])


def fenetres_burn(clip, burns, avant_s, apres_s, avance_s=0.0):
    """Les plages et les coupures d'un clip autour des burns (instants de coupe `burns`, sur l'horloge du film), en
    secondes de la carte : ([(début, fin, raison)], [coupures]). Le burn est prioritaire : aucune pose de la carte
    de `avant_s` avant la coupe à `apres_s` après, et aucune queue de son au-delà du départ du son du burn (la coupe
    moins `avance_s`)."""
    d, duree = float(clip["debut"]), float(clip["fin"]) - float(clip["debut"])
    plages, coupures = [], []
    for b in burns:
        a, z = float(b) - avant_s - d, float(b) + apres_s - d
        if z < 0 or a > duree:
            continue
        plages.append((round(a, 4), round(z, 4), RAISON_BURN))
        coupures.append(round(float(b) - avance_s - d, 4))
    return plages, coupures


def son_sans_raccord(journal, fenetres, palette, wav, banque=None, passe_haut_hz=P.PASSE_HAUT_HZ, reglages=None,
                     deja_fait=False, coupures=()):
    """Le son d'une carte refait sans les poses qui tombent dans `fenetres` (`fenetres_raccord`, `fenetres_burn` :
    (début, fin) ou (début, fin, raison)) : les événements de la carte sont résolus à nouveau (`palette.resoudre`, un
    son à la fois), la queue d'un son qui s'entend encore à une des `coupures` (départ du son d'un burn) s'arrête là,
    et le tout est mixé vers `wav` (`palette.mixer`), sans relancer le rendu d'image. Renvoie {events, tus_raccord,
    sons_tus, audio} : `audio` vaut None quand plus rien ne sonne (le WAV est alors retiré). `deja_fait` : un `wav`
    existant est gardé tel quel (son nom dit déjà la carte, les plages et les règles)."""
    gardes, tus = [], []
    for e in _evenements_carte(journal):
        plage = next((x for x in fenetres if x[0] - 1e-9 <= e["t"] <= x[1] + 1e-9), None)
        if plage is not None:
            tus.append(dict(e, raison=plage[2] if len(plage) > 2 else RAISON_RACCORD))
        else:
            gardes.append(e)
    res = P.resoudre(gardes, palette, banque, None, graine=journal.get("id", ""))
    for j in res["joues"]:
        for k in sorted(coupures):
            if j["t"] < k < j["fin_s"] - 1e-9:
                j["fin_s"], j["coupe"] = round(k, 4), True      # le son du burn ne se partage pas
                break
    wav = Path(wav)
    if not res["joues"]:
        wav.unlink(missing_ok=True)
    elif not (deja_fait and wav.is_file()):
        P.mixer(res["joues"], journal["frames"] / journal["fps"], wav, passe_haut_hz, reglages)
    for j in res["joues"]:
        j.pop("chemin", None)
    return {"events": res["joues"], "tus_raccord": tus, "sons_tus": sorted(res["tus"] + tus, key=lambda x: x["t"]),
            "audio": str(wav) if res["joues"] else None}


def _borne(x):
    return None if x in (float("inf"), float("-inf")) else x


def refaire_au_raccord(clips, journaux, palette, dossier, raccord_s, ips, banque=None, passe_haut_hz=P.PASSE_HAUT_HZ,
                       reglages=None, burns=(), avant_burn_s=0.15, apres_burn_s=0.30, burn_avance_s=0.0):
    """Refait le son de chaque carte (`sorte` motion) dont un raccord fait bouger l'écran ou qu'un burn traverse : les
    poses tombées pendant le raccord ou pendant le burn (`fenetres_burn`, entrée comme sortie) se taisent
    (`son_sans_raccord`), aucune queue de son ne couvre le son d'un burn, le clip son `<id>-sons` joue le WAV propre
    au clip (rangé dans `dossier`, refait seulement quand la carte, les plages ou les règles changent) ou disparaît si
    plus rien ne sonne, et `sons_carte` ne garde que les sons joués. `journaux` : {id du clip: journal du rendu} ;
    `burns` : les instants de coupe des burns posés. Renvoie le nombre de poses tues ; chaque clip refait porte
    `sons_tus_raccord`."""
    if palette is None:
        return 0
    sons = {c["id"]: c for c in clips if c["sorte"] == "bruitage" and c["id"].endswith("-sons")}
    retires, total = set(), 0
    for c in clips:
        journal, clip_son = journaux.get(c["id"]), sons.get(f"{c['id']}-sons")
        if c["sorte"] != "motion" or clip_son is None or not journal or journal.get("palette") is None:
            continue                    # rien ne sonne, ou une carte sans palette (ancien comportement)
        plages, coupures = fenetres_burn(c, burns, avant_burn_s, apres_burn_s, burn_avance_s)
        fenetres = fenetres_raccord(c, raccord_s, ips) + plages
        if not fenetres:
            continue
        cle = hashlib.sha256(json.dumps([journal.get("empreinte"), journal.get("id"), P.VERSION_SONS,
                                         [[_borne(x[0]), _borne(x[1]), *x[2:]] for x in fenetres], coupures,
                                         passe_haut_hz]).encode()).hexdigest()[:12]
        wav = Path(dossier) / f"{journal.get('id') or c['id']}-{c['id']}-raccord-{cle}.wav"
        res = son_sans_raccord(journal, fenetres, palette, wav, banque, passe_haut_hz, reglages, deja_fait=True,
                               coupures=coupures)
        c["sons_tus_raccord"] = res["tus_raccord"]
        total += len(res["tus_raccord"])
        if res["audio"] is None:
            c["sons_carte"] = []
            retires.add(id(clip_son))
            continue
        c["sons_carte"] = sons_carte(c["debut"], dict(journal, events=res["events"], audio=res["audio"]))
        clip_son["fichier"] = res["audio"]
    clips[:] = [c for c in clips if id(c) not in retires]
    return total


def densite(effets, duree_s, part_max=0.35):
    """Le contrôle de densité des effets [{t, fin_s, timbre, origine, hors_palette}] d'un montage de `duree_s`.

    Renvoie {effets, par_minute, timbre, part, chevauchements: [(t1, origine1, t2, origine2)], hors_palette,
    alertes, erreurs}. Un chevauchement : deux effets d'origines différentes dont les durées audibles (de `t` à
    `fin_s`) se recouvrent. Deux effets d'une même origine (une carte rendue sans palette) ne comptent pas : la carte
    le dit déjà par « hors palette »."""
    effets = sorted(effets, key=lambda e: e["t"])
    n = len(effets)
    par_minute = round(n / (duree_s / 60), 1) if duree_s > 0 else 0.0
    timbre, k = Counter(e["timbre"] for e in effets).most_common(1)[0] if n else (None, 0)
    part = round(k / n, 3) if n else 0.0
    chevauchements = []
    for i, a in enumerate(effets):
        for b in effets[i + 1:]:
            if b["t"] >= _fin(a) - 1e-9:
                break
            if b["origine"] != a["origine"]:
                chevauchements.append((a["t"], a["origine"], b["t"], b["origine"]))
    hors = [e for e in effets if e.get("hors_palette")]
    alertes, erreurs = [], []
    if n >= TIMBRE_MIN_EFFETS and part > part_max:
        alertes.append(f"son : {timbre} fait {part:.0%} des effets (au-delà de {part_max:.0%}) : ajoute des prises à "
                       "son rôle dans palette.json")
    if hors:
        origines = sorted({e["origine"] for e in hors})
        alertes.append(f"son hors palette : {len(hors)} effet(s) dans {', '.join(origines[:6])}"
                       + (" …" if len(origines) > 6 else "") + " : les cartes déclarent `role` et `poids`")
    for t1, o1, t2, o2 in chevauchements:
        erreurs.append(f"chevauchement de sons : {o2} à {t2:.2f} s tombe pendant que {o1} (à {t1:.2f} s) s'entend "
                       "encore")
    return {"effets": n, "par_minute": par_minute, "timbre": timbre, "part": part, "chevauchements": chevauchements,
            "hors_palette": len(hors), "alertes": alertes, "erreurs": erreurs}


def controler(assemblage, res):
    """Le contrôle de densité de tout le montage, sans rien rendre : les journaux des cartes déjà rendues, les
    transitions que la pose poserait, les burns et les bruitages du plan."""
    a = assemblage
    m = a.m
    palette = P.depuis_reglages(a.r)
    clips = a.clips(res, rendre=False)
    posees, _, _ = transitions(clips, palette, a.ips, a.n_raccord, m["burn_avance_s"])
    effets = effets_poses(clips, m["burn_avance_s"]) + [dict(t, origine=f"transition {t['origine']}") for t in posees]
    resultat = densite(effets, a.duree, float(m["son_timbre_max_part"]))
    # le contrôle à l'image de chaque carte rendue : sons contre poses mesurées
    for c in clips:
        controle = c.get("controle_sons") or {}
        resultat["erreurs"] += [f"{c['id']} : {x}" for x in controle.get("erreurs") or []]
        resultat["alertes"] += [f"{c['id']} : {x}" for x in controle.get("alertes") or []]
    non_rendues = sorted({c["id"] for c in clips if c["sorte"] == "motion" and not Path(str(c.get("fichier"))).is_file()})
    if non_rendues:
        resultat["alertes"].append(f"son : {len(non_rendues)} carte(s) pas encore rendue(s), densité partielle")
    resultat["palette"] = str(palette["fichier"]) if palette else None
    return resultat


__all__ = ["sons_carte", "coupes", "effets_poses", "transitions", "fenetres_raccord", "fenetres_burn",
           "son_sans_raccord",
           "refaire_au_raccord", "densite", "controler", "SORTES_TRANSITION"]
