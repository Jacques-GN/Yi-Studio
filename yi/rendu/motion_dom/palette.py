"""La palette des sons : quelques prises choisies une fois à l'oreille par le créateur, rangées par rôle et toujours
réutilisées. L'agent qui écrit une carte ne nomme jamais un fichier : il déclare, pour chaque mouvement, son rôle et
son poids, et le moteur choisit la prise.

`palette.json` vit à la racine de la banque de sons (`[banques] sons`). Sans lui, le moteur lit la palette livrée avec
le kit (`palette/palette.json` à côté de ce fichier, provenance des prises dans `palette/LICENCES.md`) :

    {"version": 1,
     "roles": {"clic": {"gain_db": -14, "prises": [{"fichier": "palette/clic-1.wav", "attaque_s": 0.004,
                                                    "licence": "CC0 Kenney"}]},
               "mot":  {"muet": true}, …}}

Les chemins des prises partent du dossier de `palette.json`. `attaque_s` est l'instant où le son attaque dans son
fichier : le son démarre à `t - attaque_s`, pour que l'attaque tombe pile sur l'image du mouvement. Sans valeur, le
moteur la mesure (`mesurer_attaque`) : pour un rôle qui sonne à la pose (carte, impact, tampon…), sur le coup, le
premier échantillon à 6 dB de la crête (le glissé qui précède le claquement d'une carte ne compte pas) ; pour un rôle
qui sonne au départ du geste (glisse, trace…), sur le premier souffle, à 30 dB sous la crête. Un rôle `"muet": true` ne sonne jamais (le créateur a choisi « sans son »).

`duree_s` est la durée audible de la prise : de son attaque au dernier échantillon à 20 dB ou moins sous la crête
(0,03 s au moins). Sans valeur, le moteur la mesure aussi (`duree_audible`). La durée d'un rôle est celle de sa plus
longue prise.

Règles du son d'une carte (`resoudre`) :
- un son à la fois : entre deux rôles différents, un son est tu s'il tombe pendant qu'un son déjà gardé s'entend
  encore (de `GARDE_S` avant son instant à la fin de sa durée audible). Les principaux passent d'abord, dans l'ordre
  du temps, puis les secondaires ; dans un même rôle (une rafale), une pose au plus toutes les 0,12 s ;
- quand un son gardé commence pendant que le précédent s'entend encore, la queue du précédent est coupée à son
  instant, avec un fondu de 20 ms (`fin_s`, `coupe`) ;
- les prises d'un rôle tournent dans un ordre fixe (jamais deux fois de suite le même fichier) ;
- le gain est celui du rôle, et un passe-haut (`[montage] son_passe_haut_hz`) nettoie le bas de chaque effet.

Un ancien événement `{t, sample, gainDb}` sonne encore (fichier de la banque, gain de la carte), signalé « hors
palette ». Sans `palette.json`, le moteur garde l'ancien comportement et le dit dans le journal.
"""
import hashlib
import json
import math
import tempfile
import wave
from pathlib import Path

from ...media import executer

NOM = "palette.json"
# La palette livrée avec le kit, lue quand la banque de sons n'a pas de palette.json (celle de la banque passe devant).
LIVREE = Path(__file__).resolve().with_name("palette") / NOM
VERSION = 1
VERSION_SONS = 6            # version des règles du son : la changer refait les cartes déjà rendues
ROLES = {
    "carte": "une carte ou un panneau se pose",
    "glisse": "un élément glisse",
    "transition": "passage d'un plan à l'autre au montage (posé par la pose, pas par les cartes)",
    "clic": "un clic, un bouton pressé",
    "trace": "un trait, une flèche, un cercle se trace",
    "compteur": "un chiffre défile",
    "impact": "un chiffre ou un résultat se pose",
    "coche": "une coche, une validation",
    "mot": "un titre ou une ligne entre",
    "tampon": "un tampon",
    "frappe": "du texte tapé",
    "entree": "la touche Entrée",
    "notif": "une notification",
}
POIDS = ("principal", "secondaire")
GARDE_S = 0.05              # un son qui tombe juste avant un son gardé (moins de 0,05 s) se tait aussi
DUREE_SAMPLE_S = 0.15       # durée prêtée à un ancien `sample` hors palette (ou à une prise non mesurée)
SEUIL_DUREE_DB = -20.0      # fin audible d'une prise : dernier échantillon à 20 dB ou moins sous la crête
DUREE_MIN_S = 0.03
FONDU_COUPE_S = 0.02        # fondu de la queue coupée d'un son
RAFALE_SUITE_S = 0.8        # deux poses d'un même rôle plus proches que ça forment une rafale (gain qui décroît)
RAFALE_ECART_S = 0.12       # dans une rafale d'un même rôle, une pose plus proche de la précédente est tue
ROLES_TENUS = ("compteur", "frappe")   # sons de fond : un geste qui tombe pendant eux les coupe
RAFALE_PAS_DB = 1.0         # chaque pose d'une rafale sonne 1 dB plus bas que la précédente…
RAFALE_PLANCHER_DB = 6.0    # … jusqu'à 6 dB sous le gain du rôle
PASSE_HAUT_HZ = 100.0
SEUIL_ATTAQUE_DB = -30.0     # départ d'un geste : le premier souffle du son
SEUIL_COUP_DB = -6.0         # pose : le coup, pas le glissé qui le précède
FREQUENCE = 48000
CRETE_MAX = 0.89            # comme l'ancien mixeur : marge sous 0 dBFS
CLIC_PIC_S = 0.007          # pic du son de mot « word_click » de l'ancien moteur


class PaletteInvalide(ValueError):
    pass


# Lecture --------------------------------------------------------------------------------------------------------

def trouver(banque):
    """Le `palette.json` de la banque (dans le dossier donné ou son parent : une banque rangée a ses fichiers dans
    `sons/`) ; sans lui, la palette livrée avec le kit (`LIVREE`) ; None si aucune des deux n'existe."""
    if banque is not None:
        banque = Path(banque)
        for f in (banque / NOM, banque.parent / NOM):
            if f.is_file():
                return f
    return LIVREE if LIVREE.is_file() else None


def livree(f):
    """Vrai si `f` est la palette livrée avec le kit, et non celle de la banque du créateur."""
    return f is not None and Path(f).resolve() == LIVREE.resolve()


_CACHE_ATTAQUES = {}
_CACHE_DUREES = {}


def charger(fichier, reglages=None, mesurer=True):
    """La palette lue et contrôlée : {fichier, racine, version, roles: {role: {gain_db, muet, prises: [{fichier
    (relatif), chemin (absolu), attaque_s, duree_s, mesuree, licence, present}]}}}. Lève PaletteInvalide sur un format faux.

    Une prise absente reste dans la palette (`present` faux) : la carte qui la demande la signale dans
    `sons_manquants`, ce qui bloque la pose au lieu de sortir un montage muet."""
    fichier = Path(fichier)
    try:
        doc = json.loads(fichier.read_text(encoding="utf-8"))
    except json.JSONDecodeError as erreur:
        raise PaletteInvalide(f"{fichier} : JSON illisible ({erreur})") from erreur
    if not isinstance(doc, dict) or doc.get("version") != VERSION:
        raise PaletteInvalide(f"{fichier} : `version` doit valoir {VERSION}")
    roles = doc.get("roles")
    if not isinstance(roles, dict):
        raise PaletteInvalide(f"{fichier} : `roles` doit être un objet {{rôle: {{gain_db, prises}}}}")
    racine = fichier.parent
    sortie = {}
    for role, r in roles.items():
        if role not in ROLES:
            raise PaletteInvalide(f"{fichier} : rôle « {role} » inconnu (rôles : {', '.join(ROLES)})")
        if not isinstance(r, dict):
            raise PaletteInvalide(f"{fichier} : rôle {role} : un objet {{gain_db, prises}} ou {{muet: true}}")
        if r.get("muet"):
            sortie[role] = {"muet": True, "gain_db": 0.0, "prises": []}
            continue
        gain = r.get("gain_db")
        if not isinstance(gain, (int, float)) or isinstance(gain, bool) or not -60 <= gain <= 12:
            raise PaletteInvalide(f"{fichier} : rôle {role} : `gain_db` en dB, entre -60 et 12")
        prises = r.get("prises")
        if not isinstance(prises, list) or not prises:
            raise PaletteInvalide(f"{fichier} : rôle {role} : au moins une prise (ou \"muet\": true)")
        liste = []
        for k, p in enumerate(prises):
            if isinstance(p, str):
                p = {"fichier": p}
            if not isinstance(p, dict) or not isinstance(p.get("fichier"), str) or not p["fichier"].strip():
                raise PaletteInvalide(f"{fichier} : rôle {role}, prise {k + 1} : `fichier` manque")
            chemin = (racine / p["fichier"]).resolve()
            attaque = p.get("attaque_s")
            if attaque is not None and (not isinstance(attaque, (int, float)) or not 0 <= attaque < 2):
                raise PaletteInvalide(f"{fichier} : rôle {role}, prise {k + 1} : `attaque_s` en secondes, entre 0 et 2")
            duree = p.get("duree_s")
            if duree is not None and (not isinstance(duree, (int, float)) or isinstance(duree, bool) or not 0 < duree < 30):
                raise PaletteInvalide(f"{fichier} : rôle {role}, prise {k + 1} : `duree_s` en secondes, entre 0 et 30")
            present = chemin.is_file()
            mesuree = False
            if present and mesurer and (attaque is None or duree is None):
                st = chemin.stat()
                if attaque is None:
                    seuil = seuil_attaque(role)
                    cle = (str(chemin), st.st_size, int(st.st_mtime), seuil)
                    if cle not in _CACHE_ATTAQUES:
                        _CACHE_ATTAQUES[cle] = mesurer_attaque(chemin, seuil, reglages=reglages)
                    attaque, mesuree = _CACHE_ATTAQUES[cle], True
                if duree is None:
                    cle = (str(chemin), st.st_size, int(st.st_mtime), round(float(attaque), 4))
                    if cle not in _CACHE_DUREES:
                        _CACHE_DUREES[cle] = mesurer_duree(chemin, float(attaque), reglages=reglages)
                    duree = _CACHE_DUREES[cle]
            liste.append({"fichier": p["fichier"], "chemin": chemin, "attaque_s": float(attaque or 0.0),
                          "duree_s": float(duree if duree is not None else DUREE_SAMPLE_S),
                          "mesuree": mesuree, "licence": p.get("licence"), "present": present})
        sortie[role] = {"muet": False, "gain_db": float(gain), "prises": liste}
    return {"fichier": fichier, "racine": racine, "version": VERSION, "roles": sortie}


def signature(fichier):
    """L'empreinte de la palette et de ses prises (contenu de palette.json, taille et date de chaque fichier cité) :
    changer une prise refait les cartes qui la jouent."""
    fichier = Path(fichier)
    h = hashlib.sha256(fichier.read_bytes())
    try:
        doc = json.loads(fichier.read_text(encoding="utf-8"))
        roles = doc.get("roles", {}) if isinstance(doc, dict) else {}
    except json.JSONDecodeError:
        roles = {}
    for r in roles.values():
        for p in (r.get("prises") or []) if isinstance(r, dict) else []:
            nom = p.get("fichier") if isinstance(p, dict) else p
            f = fichier.parent / str(nom)
            h.update(str(nom).encode())
            if f.is_file():
                st = f.stat()
                h.update(f"{st.st_size}:{int(st.st_mtime)}".encode())
    return h.hexdigest()[:16]


def banque_des_reglages(reglages):
    """Le dossier de la banque de sons des réglages, tel que le moteur le lit (le sous-dossier `sons/` d'une
    bibliothèque rangée), ou None."""
    from ...reglages import chemin
    sons = chemin(reglages["banques"]["sons"])
    if sons is not None and (Path(sons) / "sons").is_dir() and not any(Path(sons).glob("*.wav")):
        sons = Path(sons) / "sons"
    return sons


def depuis_reglages(reglages):
    """La palette de la banque des réglages, chargée, ou None si la banque n'en a pas."""
    f = trouver(banque_des_reglages(reglages))
    return charger(f, reglages) if f is not None else None


# Attaque ----------------------------------------------------------------------------------------------------------

def attaque(echantillons, frequence=FREQUENCE, seuil_db=SEUIL_ATTAQUE_DB):
    """L'instant (s) où le son attaque : le premier échantillon qui dépasse la crête moins `seuil_db` (−30 dB par
    défaut). `echantillons` : suite de valeurs (mono) ou de couples (stéréo). 0 pour un fichier muet."""
    import numpy as np
    x = np.abs(np.asarray(echantillons, dtype=np.float64))
    if x.ndim > 1:
        x = x.max(axis=1)
    if x.size == 0:
        return 0.0
    crete = float(x.max())
    if crete <= 0:
        return 0.0
    seuil = crete * 10 ** (seuil_db / 20)
    return round(int(np.argmax(x >= seuil)) / frequence, 4)


def duree_audible(echantillons, attaque_s=0.0, frequence=FREQUENCE, seuil_db=SEUIL_DUREE_DB, minimum=DUREE_MIN_S):
    """La durée audible (s) d'un son : de son attaque (`attaque_s`) au dernier échantillon qui atteint la crête moins
    `seuil_db` (−20 dB par défaut), `minimum` au moins (et pour un fichier muet)."""
    import numpy as np
    x = np.abs(np.asarray(echantillons, dtype=np.float64))
    if x.ndim > 1:
        x = x.max(axis=1)
    if x.size == 0 or float(x.max()) <= 0:
        return minimum
    seuil = float(x.max()) * 10 ** (seuil_db / 20)
    dernier = int(x.size - 1 - np.argmax(x[::-1] >= seuil))
    return round(max(minimum, (dernier + 1) / frequence - float(attaque_s)), 4)


def lire(fichier, passe_haut_hz=None, reglages=None):
    """Le son d'un fichier en stéréo 48 kHz, flottants (n, 2), décodé par ffmpeg (tout format, toute fréquence), avec
    un passe-haut si demandé."""
    import numpy as np
    with tempfile.TemporaryDirectory(prefix="yi-son-") as d:
        brut = Path(d) / "son.f32"
        filtre = ["-af", f"highpass=f={passe_haut_hz:g}"] if passe_haut_hz else []
        executer(["ffmpeg", "-y", "-v", "error", "-i", str(fichier), *filtre, "-ac", "2", "-ar", str(FREQUENCE),
                  "-f", "f32le", str(brut)], reglages)
        donnees = np.fromfile(brut, dtype="<f4")
    return donnees.reshape(-1, 2).astype(np.float64)


def seuil_attaque(role):
    """Le seuil de mesure de l'attaque d'une prise selon l'instant où son rôle sonne (`poses.instant_du_role`)."""
    from .poses import instant_du_role
    return SEUIL_ATTAQUE_DB if instant_du_role(role) == "depart" else SEUIL_COUP_DB


def mesurer_attaque(fichier, seuil_db=SEUIL_ATTAQUE_DB, reglages=None):
    """`attaque_s` d'un fichier : premier dépassement de la crête moins `seuil_db`."""
    return attaque(lire(fichier, reglages=reglages), FREQUENCE, seuil_db)


def mesurer_duree(fichier, attaque_s=0.0, reglages=None):
    """`duree_s` d'un fichier : de son attaque à sa fin audible (`duree_audible`)."""
    return duree_audible(lire(fichier, reglages=reglages), attaque_s, FREQUENCE)


# Règles ------------------------------------------------------------------------------------------------------------

def _decalage(graine, n):
    if n <= 1 or not graine:
        return 0
    return int(hashlib.sha256(str(graine).encode()).hexdigest()[:8], 16) % n


def prise(palette, role, rang, graine=""):
    """La prise jouée pour la `rang`-ième occurrence d'un rôle : les prises tournent dans l'ordre, à partir d'un
    départ fixé par `graine` (l'identifiant de la carte), jamais deux fois de suite la même quand il y en a deux."""
    prises = palette["roles"][role]["prises"]
    return prises[(_decalage(f"{graine}|{role}", len(prises)) + rang) % len(prises)]


def _nom(e):
    return e.get("role") or e.get("sample") or "?"


def _poids(e):
    if e.get("poids") in POIDS:
        return e["poids"]
    return "principal" if e.get("sample") and not e.get("role") else "secondaire"


def duree_role(palette, role):
    """La durée audible d'un rôle : celle de sa plus longue prise (`DUREE_SAMPLE_S` sans prise)."""
    r = (palette or {}).get("roles", {}).get(role) if role else None
    durees = [p.get("duree_s") or DUREE_SAMPLE_S for p in (r or {}).get("prises") or []]
    return max(durees) if durees else DUREE_SAMPLE_S


def fenetre(evenements, durees=None, garde_s=GARDE_S, ecart_rafale_s=RAFALE_ECART_S):
    """Un son à la fois : (gardés, tus). Les principaux passent d'abord, dans l'ordre du temps, puis les secondaires.
    Entre deux rôles différents, un événement est tu si son instant tombe pendant qu'un son déjà gardé s'entend
    encore, de `g.t − garde_s` à `g.t + durée(g)` ; dans un même rôle (une rafale : cascade de cartes, liste de
    coches), un son au plus tous les `ecart_rafale_s`. Un son tenu (`ROLES_TENUS` : compteur, frappe) est un fond : un
    geste d'un autre rôle qui tombe pendant lui sonne et coupe sa queue (l'aiguille s'arrête à la fin de son défilement). `durees` : {rôle: durée audible} (`duree_role`) ; ce qui n'y
    est pas (un ancien `sample`) dure `DUREE_SAMPLE_S`. Chaque tu porte sa `raison`."""
    durees = durees or {}
    ordre = sorted(range(len(evenements)), key=lambda i: (evenements[i]["t"], i))
    gardes, tus = [], []

    def duree(e):
        return float(durees.get(e.get("role"), DUREE_SAMPLE_S)) if e.get("role") else DUREE_SAMPLE_S

    def gene(g, e):
        if _nom(g) == _nom(e):
            return abs(g["t"] - e["t"]) < ecart_rafale_s - 1e-9
        if g.get("role") in ROLES_TENUS and e.get("role") not in ROLES_TENUS and e["t"] > g["t"] + garde_s:
            return False                # un geste qui tombe pendant un son tenu le coupe (`couper_queues`)
        return g["t"] - garde_s - 1e-9 <= e["t"] <= g["t"] + duree(g) + 1e-9

    for niveau in POIDS:
        for i in ordre:
            e = evenements[i]
            if _poids(e) != niveau:
                continue
            g = next((evenements[k] for k in gardes if gene(evenements[k], e)), None)
            if g is None:
                gardes.append(i)
            elif _nom(g) == _nom(e):
                tus.append(dict(e, poids=_poids(e), raison=f"rafale : {_nom(g)} à {g['t']:.2f} s, moins de "
                                                           f"{ecart_rafale_s:g} s"))
            else:
                tus.append(dict(e, poids=_poids(e), raison=f"un son à la fois : {_nom(g)} {_poids(g)} s'entend "
                                                           f"encore à {e['t']:.2f} s"))
    return [dict(evenements[i], poids=_poids(evenements[i])) for i in sorted(gardes, key=lambda i: (evenements[i]["t"], i))], tus


def couper_queues(joues):
    """Pose `fin_s` sur chaque son joué (son instant plus sa durée audible) et, quand le son gardé suivant (tous rôles
    confondus) commence pendant qu'il s'entend encore, coupe sa queue à l'instant du suivant (`coupe` vrai)."""
    ordre = sorted(joues, key=lambda j: j["t"])
    for k, j in enumerate(ordre):
        fin = round(j["t"] + float(j.get("duree_s") or DUREE_SAMPLE_S), 4)
        suivant = next((x for x in ordre[k + 1:] if x["t"] > j["t"] + 1e-9), None)
        if suivant is not None and suivant["t"] < fin - 1e-9:
            j["fin_s"], j["coupe"] = round(suivant["t"], 4), True
        else:
            j["fin_s"] = fin
            j.pop("coupe", None)
    return joues


def _catalogue_pics(banque):
    if banque is None:
        return {}
    for f in (Path(banque) / "catalogue.json", Path(banque).parent / "catalogue.json"):
        if f.is_file():
            try:
                return {a["id"]: a.get("peak_time_seconds") or 0.0 for a in json.loads(f.read_text(encoding="utf-8"))["assets"]}
            except (json.JSONDecodeError, KeyError, TypeError):
                return {}
    return {}


def resoudre(evenements, palette, banque=None, clic=None, graine=""):
    """Traduit les événements d'une carte en sons à jouer. Renvoie {joues, tus, manquants, alertes}.

    `joues` : [{t, role|sample, poids, gesture, fichier, chemin, attaque_s, debut_s, duree_s, fin_s, coupe?, gain_db,
    hors_palette}] dans
    l'ordre du temps ; `tus` : les événements retirés et pourquoi ; `manquants` : fichiers ou rôles introuvables ;
    `alertes` : sons hors palette, rôles inconnus."""
    alertes, tus, manquants, candidats = [], [], [], []
    hors = 0
    for e in evenements:
        e = dict(e)
        if e.get("role") is not None:
            if e["role"] not in ROLES:
                tus.append(dict(e, raison="rôle inconnu"))
                alertes.append(f"rôle « {e['role']} » inconnu à {e['t']:.2f} s (rôles : {', '.join(ROLES)})")
                continue
            r = palette["roles"].get(e["role"])
            if r is None:
                manquants.append(f"rôle {e['role']} absent de palette.json")
                tus.append(dict(e, raison="rôle absent de la palette"))
                continue
            if r["muet"]:
                tus.append(dict(e, raison="rôle muet dans la palette"))
                continue
        elif e.get("sample"):
            hors += 1
        else:
            tus.append(dict(e, raison="ni rôle ni sample"))
            continue
        candidats.append(e)
    if hors:
        alertes.append(f"{hors} son(s) hors palette (`sample` nommé par la carte) : déclare `role` et `poids`")
    durees = {role: duree_role(palette, role) for role in {e.get("role") for e in candidats} if role}
    gardes, retires = fenetre(candidats, durees)
    tus += retires
    pics, rangs, joues = _catalogue_pics(banque), {}, []
    for e in gardes:
        if e.get("role") is not None:
            r = palette["roles"][e["role"]]
            rang = rangs.get(e["role"], 0)
            rangs[e["role"]] = rang + 1
            p = prise(palette, e["role"], rang, graine)
            if not p["present"]:
                manquants.append(f"{p['fichier']} ({e['role']})")
                continue
            joues.append(dict(e, fichier=p["fichier"], chemin=str(p["chemin"]), attaque_s=p["attaque_s"],
                              duree_s=float(p.get("duree_s") or DUREE_SAMPLE_S), gain_db=r["gain_db"],
                              hors_palette=False))
            # rafale : poses du même rôle à moins de 0,8 s l'une de l'autre, gain qui décroît doucement
            prec = next((x for x in reversed(joues[:-1]) if x.get("role") == e["role"]), None)
            k = prec["rafale"] + 1 if prec is not None and e["t"] - prec["t"] < RAFALE_SUITE_S - 1e-9 else 0
            joues[-1]["rafale"] = k
            joues[-1]["gain_db"] = r["gain_db"] - min(k * RAFALE_PAS_DB, RAFALE_PLANCHER_DB)
        else:
            s = e["sample"]
            f = Path(clic) if s == "word_click" and clic else (Path(banque) / f"{s}.wav" if banque else None)
            if f is None or not f.is_file():
                manquants.append(s)
                continue
            pic = CLIC_PIC_S if s == "word_click" else float(pics.get(s, 0.0))
            joues.append(dict(e, fichier=f.name, chemin=str(f), attaque_s=pic, duree_s=DUREE_SAMPLE_S,
                              gain_db=float(e.get("gainDb") or 0.0), hors_palette=True))
    for j in joues:
        j["debut_s"] = round(j["t"] - j["attaque_s"], 4)
    couper_queues(joues)
    return {"joues": joues, "tus": sorted(tus, key=lambda x: x["t"]), "manquants": sorted(set(manquants)),
            "alertes": alertes}


# Mixage -------------------------------------------------------------------------------------------------------------

def mixer(joues, duree_s, sortie, passe_haut_hz=PASSE_HAUT_HZ, reglages=None):
    """Mixe les sons joués dans un WAV stéréo 24 bits de `duree_s` : chaque son démarre à `debut_s`, à son gain,
    passé au passe-haut ; un son `coupe` s'arrête à `fin_s`, après un fondu de 20 ms. Crête ramenée sous −1 dBFS.
    Renvoie la crête en dBFS (None si silence)."""
    import numpy as np
    n = int(round(duree_s * FREQUENCE))
    mix = np.zeros((n, 2), dtype=np.float64)
    cache = {}
    for j in joues:
        if j["chemin"] not in cache:
            cache[j["chemin"]] = lire(j["chemin"], passe_haut_hz, reglages)
        son = cache[j["chemin"]] * 10 ** (j["gain_db"] / 20)
        debut = int(round(j["debut_s"] * FREQUENCE))
        if j.get("coupe") and j.get("fin_s") is not None:
            son = couper(son, int(round(j["fin_s"] * FREQUENCE)) - debut)
        a, b = max(0, debut), min(n, debut + len(son))
        if b > a:
            mix[a:b] += son[a - debut:b - debut]
    crete = float(np.abs(mix).max()) if n else 0.0
    if crete > CRETE_MAX:
        mix *= CRETE_MAX / crete
        crete = CRETE_MAX
    ecrire_wav24(sortie, mix)
    return round(20 * math.log10(crete), 2) if crete > 0 else None


def couper(son, longueur, fondu=int(FONDU_COUPE_S * FREQUENCE)):
    """Le son arrêté après `longueur` échantillons, ses `fondu` derniers échantillons en fondu vers le silence."""
    import numpy as np
    longueur = max(0, min(len(son), int(longueur)))
    son = np.array(son[:longueur], dtype=np.float64)
    k = min(fondu, longueur)
    if k:
        rampe = np.linspace(1.0, 0.0, k)
        son[longueur - k:] *= rampe[:, None] if son.ndim > 1 else rampe
    return son


def ecrire_wav24(sortie, mix):
    import numpy as np
    sortie = Path(sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    entiers = np.clip(np.round(mix * 8388607), -8388608, 8388607).astype("<i4")
    octets = entiers.reshape(-1, 1).view(np.uint8).reshape(-1, 4)[:, :3].tobytes()
    temporaire = sortie.with_name(f".{sortie.name}.part")
    with wave.open(str(temporaire), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(3)
        w.setframerate(FREQUENCE)
        w.writeframes(octets)
    temporaire.replace(sortie)


def appliquer(rendu, evenements, palette, wav, banque=None, clic=None, passe_haut_hz=PASSE_HAUT_HZ, reglages=None,
              mesures=None):
    """Complète le journal d'un rendu en mode palette : ajoute aux événements posés à la main (`E.son(t, …)`) ceux
    des poses mesurées des éléments marqués (`mesures`, relevé du moteur), les résout, mixe le WAV (s'il reste un son),
    contrôle les sons contre les poses et écrit dans `rendu` events, sons_tus, sons_manquants, alertes_son, poses,
    controle_sons, audio, audio_crete_dbfs, palette."""
    from . import poses as PO
    liste = PO.poses(mesures) if mesures and mesures.get("elements") else []
    evenements = [dict(e, sans_element=True) for e in evenements] + PO.evenements(liste)
    res = resoudre(evenements, palette, banque, clic, graine=rendu.get("id", ""))
    controle = PO.controler(res["joues"], res["tus"], liste, rendu["fps"]) if liste or any(
        e.get("role") for e in evenements) else {"ecarts": [], "erreurs": [], "alertes": []}
    duree = rendu["frames"] / rendu["fps"]
    crete, audio = None, None
    if res["joues"]:
        crete = mixer(res["joues"], duree, wav, passe_haut_hz, reglages)
        audio = str(wav)
    else:
        Path(wav).unlink(missing_ok=True)
    for j in res["joues"]:
        j.pop("chemin", None)
    rendu.update(events=res["joues"], sons_tus=res["tus"], sons_manquants=res["manquants"],
                 alertes_son=res["alertes"] + controle["alertes"], poses=liste, controle_sons=controle, audio=audio, audio_crete_dbfs=crete, sans_banque_de_sons=False,
                 palette={"fichier": str(palette["fichier"]), "garde_s": GARDE_S, "passe_haut_hz": passe_haut_hz})
    rendu.pop("sons_bruts", None)
    return rendu


def squelette():
    """Un palette.json vide à remplir : chaque rôle avec son gain par défaut et aucune prise (à choisir à l'oreille)."""
    gains = {"carte": -16, "glisse": -18, "transition": -18, "clic": -14, "trace": -18, "compteur": -20, "impact": -12,
             "coche": -14, "mot": -18, "tampon": -12, "frappe": -18, "entree": -14, "notif": -14}
    return {"version": VERSION, "roles": {r: {"gain_db": gains[r], "prises": []} for r in ROLES}}


__all__ = ["NOM", "VERSION", "ROLES", "POIDS", "GARDE_S", "DUREE_SAMPLE_S", "PASSE_HAUT_HZ", "PaletteInvalide", "trouver",
           "LIVREE", "livree", "charger", "signature", "banque_des_reglages", "depuis_reglages", "attaque", "duree_audible", "lire",
           "mesurer_attaque", "mesurer_duree", "seuil_attaque", "prise", "duree_role", "fenetre", "couper_queues",
           "resoudre", "mixer", "couper", "ecrire_wav24", "appliquer", "squelette"]
