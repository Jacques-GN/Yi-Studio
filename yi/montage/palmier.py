"""Pose du montage long dans Palmier Pro : le même plan que `yi monter assembler`, sans rendu ffmpeg.

`scenes.json` reste le seul plan, `realisation.json` (facultatif) y ajoute les gestes du réalisateur. Les clips sont
résolus par l'assembleur (`Assemblage.clips`) : caméra, inserts, cartes et textes rendus par le moteur de motion, burns,
voix, musiques et bruitages. Chaque piste devient un appel `add_clips` (une piste Palmier par piste du kit, empilées
dans l'ordre des couches), puis les réglages sont posés par lots. Une pose donne d'un coup :

- la caméra depuis les rushes bruts, plein cadre, relancée une jointure sur deux, ses trous d'une à
  `[montage] camera_bouche_images` images comblés par le plan d'avant, et les zooms d'appui de realisation.json ;
- les raccords de chaque élément visuel (`raccords.py` : glisse, pousse, zoom, burn ; sortie vers la caméra à l'envers,
  ou sous un burn après une entrée en continuité) ;
- les captures avec marge et les médias d'un autre format posés entiers sur un fond plein (`[montage] fond_plein`),
  et le surlignage des textes cités (`surligne`, lus par OCR) ;
- les burns de partie de realisation.json et des raccords `burn`, en mode Écran avec leur son doux ;
- les gains et fondus du son, et aux raccords `glisse` et `zoom` une prise du rôle `transition` de la palette des
  sons, l'attaque calée sur la coupe, sauf si un son de carte s'entend encore à cet instant (`sons.py`) ; le son
  d'une carte est refait sans les poses qui tombent pendant ses raccords, où l'écran entier bouge.

Rien n'est rendu : la timeline se construit en quelques minutes et se relit dans Palmier. Les exports ne partent que
sur demande : `apercu` (720p, image telle quelle, son normalisé, `apercu.mp4`) et `exporter` (`final.mp4`).

Sorties dans le passage : `timeline.json`, `rapport.json` et `palmier.json` (projet, timeline, clip Palmier de chaque
élément du plan, médias importés), que lisent les retouches et l'export.
"""
import hashlib
import json
import time
from pathlib import Path

from ..media import executer, mesurer_sonie, normaliser, sonder
from ..projet import ecrire_json
from . import raccords as RC
from . import realisation as RE
from ..rendu.motion_dom import palette as P
from . import scenes as S
from . import sons as SONS
from . import surligne as SL
from .assembleur import Assemblage
from .palmier_mcp import URL_DEFAUT, Client, ErreurPalmier

MANIFESTE = "palmier.json"
SORTE_DOSSIER = {"camera": "camera", "plan": "camera", "vignette": "camera", "insert": "inserts", "calque": "inserts",
                 "motion": "motion", "texte": "motion", "carton": "motion", "burn": "burns", "voix": "voix",
                 "musique": "musiques", "bruitage": "bruitages", "fond": "fonds", "surligne": "fonds"}
FIN_EXPORT = ("completed", "complete", "done", "finished", "succeeded", "success")
ECHEC_EXPORT = ("failed", "error", "cancelled", "canceled")
SURLIGNE_DELAI_S = 0.3        # le surlignage part tant après le début de sa capture…
SURLIGNE_DUREE_S = 0.4        # … et se trace de gauche à droite en tant
PLEIN = (0.0, 0.0, 1.0, 1.0)


def _url(reglages):
    return (reglages.get("montage", {}) or {}).get("palmier_url") or URL_DEFAUT


def sous_pistes(entrees):
    """Répartit des (début, fin, …) en images sur le moins de pistes possible, sans chevauchement (première libre)."""
    pistes = []
    for e in sorted(entrees, key=lambda x: x[0]):
        for p in pistes:
            if p[-1][1] <= e[0]:
                p.append(e)
                break
        else:
            pistes.append([e])
    return pistes


class Pose:
    def __init__(self, projet, passage=None, reglages=None, client=None):
        self.a = Assemblage(projet, passage, reglages)
        self.a.rendre_camera = False
        self.r, self.projet = self.a.r, projet
        self.m = self.r["montage"]
        self.c = client or Client(_url(self.r))
        self.ips = self.a.ips
        self.f = lambda s: int(round(float(s) * self.ips))
        self.n = self.a.n_raccord
        self.manifeste = self._lire()
        self.alertes = []
        self._sondes = {}

    # Manifeste ------------------------------------------------------------------------------------------------

    def _lire(self):
        f = self.a.dossier / MANIFESTE
        return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}

    def _ecrire(self):
        ecrire_json(self.a.dossier / MANIFESTE, self.manifeste)

    # Projet et médias -----------------------------------------------------------------------------------------

    def _ouvrir_projet(self):
        """Le projet du passage (créé au premier passage) et une timeline neuve pour cette pose."""
        pid = self.manifeste.get("projet")
        connus = {p["id"] for p in (self.c.appeler("manage_project", action="list") or {}).get("projects", [])}
        nom = f"{self.projet.projet()['titre']} · {Path(self.a.passage).name}"
        if pid in connus:
            self.c.appeler("manage_project", action="open", id=pid)
            self.c.projet = pid
            n = len(self.manifeste.get("timelines", [])) + 1
            tl = self.c.appeler("create_timeline", name=f"{Path(self.a.passage).name} · pose {n}")
            tid = tl["timelineId"] if isinstance(tl, dict) else tl
        else:
            rep = self.c.appeler("manage_project", action="create", name=nom, fps=self.ips,
                                 aspectRatio=f"{self.a.largeur}:{self.a.hauteur}" if self.a.largeur * 9 != self.a.hauteur * 16 else "16:9",
                                 quality="1080p" if self.a.hauteur <= 1080 else "4K")
            pid = rep.get("id") or rep.get("projectId") or (rep.get("project") or {}).get("id")
            self.c.projet = pid
            timelines = self.c.appeler("get_media").get("timelines", [])
            tid = timelines[0]["timelineId"] if timelines else self.c.appeler("create_timeline", name="pose 1")["timelineId"]
            self.manifeste = {"projet": pid, "medias": {}, "timelines": []}
        self.manifeste["projet"], self.tl = pid, tid
        self.manifeste.setdefault("timelines", []).append(tid)
        self.manifeste["timeline"] = tid

    def _signature(self, f):
        s = Path(f).stat()
        return f"{s.st_size}-{int(s.st_mtime)}"

    def _media(self, fichier, sorte):
        """mediaRef d'un fichier, importé une fois par projet (par chemin complet : deux fichiers de même nom, une
        carte et son son, ne se confondent jamais)."""
        cle = str(Path(fichier).resolve())
        connu = self.manifeste["medias"].get(cle)
        if connu and connu["signature"] == self._signature(cle):
            return connu["ref"]
        rep = self.c.appeler("import_media", source={"path": cle}, folder=SORTE_DOSSIER.get(sorte, "medias"))
        ref = rep["mediaRef"] if isinstance(rep, dict) else rep
        self.manifeste["medias"][cle] = {"ref": ref, "signature": self._signature(cle)}
        return ref

    def _son_seul(self, fichier):
        """Le son d'un fichier vidéo (un burn sonore), extrait une fois : Palmier ne pose pas une vidéo sur une piste son."""
        f = Path(fichier)
        if sonder(f, self.r)["video"] is None:
            return f
        sortie = self.a.cache / "sons" / f"{f.stem}-{hashlib.sha256(str(f.resolve()).encode()).hexdigest()[:8]}.wav"
        if not sortie.is_file():
            sortie.parent.mkdir(parents=True, exist_ok=True)
            executer(["ffmpeg", "-y", "-i", str(f), "-vn", "-ac", "2", "-ar", "48000", str(sortie)], self.r)
        return sortie

    def _aplat(self, couleur, opacite=1.0):
        """Une petite image d'une seule couleur (fond plein, surlignage), étirée par la pose à la taille voulue."""
        teinte = str(couleur).lstrip("#").upper()
        sortie = self.a.cache / "pose" / f"aplat-{teinte}-{int(round(opacite * 100))}.png"
        if not sortie.is_file():
            sortie.parent.mkdir(parents=True, exist_ok=True)
            executer(["ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c=0x{teinte}@{opacite:.2f}:s=16x16,format=rgba",
                      "-frames:v", "1", str(sortie)], self.r)
        return sortie

    def _duree_source(self, fichier):
        cle = str(Path(fichier).resolve())
        if cle not in self._sondes:
            self._sondes[cle] = sonder(fichier, self.r)
        return self._sondes[cle]["duree_s"]

    # Appels groupés -------------------------------------------------------------------------------------------

    def _ajouter(self, entrees):
        if not entrees:
            return []
        rep = self.c.appeler("add_clips", timelineId=self.tl, entries=entrees)
        clips = rep["clips"] if isinstance(rep, dict) else rep
        if len(clips) >= len(entrees):
            return clips
        # Palmier ne renvoie que les 30 premiers clips d'un appel : les autres se relisent sur leur piste, appariés
        # à leur entrée par leur image de début (une piste n'a qu'un clip qui commence à une image donnée)
        if not clips:
            raise ErreurPalmier("add_clips n'a renvoyé aucun clip : impossible de régler la piste posée")
        repere = clips[0]["id"]
        debut = min(e["startFrame"] for e in entrees)
        fin = max(e.get("endFrame") or e["startFrame"] + 1 for e in entrees) + 1
        fin = max(fin, max(e["startFrame"] + int(round((e["source"][1] - e["source"][0]) * self.ips)) + 1
                           for e in entrees if e.get("source")) if any(e.get("source") for e in entrees) else fin)
        par_debut, piste = {}, None
        for a in range(debut, fin, 6000):
            page = self.c.appeler("get_timeline", timelineId=self.tl, startFrame=a, endFrame=min(fin, a + 6000)) or {}
            for p in page.get("tracks", []):
                cle = p.get("trackId") or p.get("label")
                if piste is None and any(x["id"] == repere for x in p.get("clips", [])):
                    piste = cle
                if cle == piste or piste is None:
                    for x in p.get("clips", []):
                        par_debut.setdefault(cle, {})[x["frames"][0]] = x
        trouves = par_debut.get(piste, {})
        sortie = [trouves.get(e["startFrame"]) for e in entrees]
        manquants = sum(x is None for x in sortie)
        if manquants:
            raise ErreurPalmier(f"add_clips : {manquants} clip(s) posé(s) introuvables sur leur piste à la relecture")
        return sortie

    def _proprietes(self, ids, **props):
        if ids:
            self.c.appeler("set_clip_properties", timelineId=self.tl, clipIds=ids, **props)

    def _transform(self, w, h):
        return {"width": round(w, 5), "height": round(h, 5), "centerX": 0.5, "centerY": 0.5}

    def _geometrie(self, poses):
        """Pose la géométrie de clips [(id, rect, clés ou None)] : clés animées une par une, transforms fixes par lots."""
        fixes = {}
        for cid, rect, cles in poses:
            if cles:
                for prop, lignes in cles.items():
                    self.c.appeler("set_keyframes", timelineId=self.tl, clipId=cid, property=prop, keyframes=lignes)
            elif tuple(rect) != PLEIN:
                x, y, w, h = rect
                fixes.setdefault((round(w, 5), round(h, 5), round(x + w / 2, 5), round(y + h / 2, 5)), []).append(cid)
        for (w, h, cx, cy), ids in fixes.items():
            self._proprietes(ids, transform={"width": w, "height": h, "centerX": cx, "centerY": cy})

    # Caméra ---------------------------------------------------------------------------------------------------

    def _couverture(self, fichier):
        """Largeur et hauteur normalisées qui remplissent le cadre (le surplus déborde, comme un recadrage)."""
        cle = str(Path(fichier).resolve())
        if cle not in self._sondes:
            self._sondes[cle] = sonder(fichier, self.r)
        v = self._sondes[cle]["video"]
        if not v or not v.get("largeur") or not v.get("hauteur"):
            return 1.0, 1.0
        source, cible = v["largeur"] / v["hauteur"], self.a.largeur / self.a.hauteur
        return (1.0, cible / source) if source < cible else (source / cible, 1.0)

    def _morceaux_camera(self, c):
        """[(fichier, entrée_s, début, fin)] de la caméra. La caméra dérushée est reposée depuis les rushes bruts,
        segment par segment (plan.json) : Palmier lit les rushes tels quels, sans derush.mp4, que le dérush ne rend
        plus (le chemin de la caméra peut donc désigner un fichier absent)."""
        segments = self.a.derush.segments()
        fichier = Path(c["fichier"])
        if c["id"] == "camera" and self.a.derush.video is not None and fichier.resolve() == self.a.derush.video.resolve() \
                and segments and all(self.projet.chemin(s["source"]).is_file() for s in segments):
            sortie = []
            for s in segments:
                d, f = max(s["sortie_debut"], c["debut"]), min(s["sortie_fin"], c["fin"])
                if f > d:
                    sortie.append((self.projet.chemin(s["source"]), s["debut"] + d - s["sortie_debut"], d, f))
            return sortie
        bornes = [c["debut"], c["fin"]]
        if c["sorte"] == "camera":
            bornes = sorted({c["debut"], c["fin"], *[j for j in self.a.derush.jointures() if c["debut"] < j < c["fin"]]})
        return [(fichier, c["entree"] + bornes[k] - c["debut"], bornes[k], bornes[k + 1]) for k in range(len(bornes) - 1)]

    def _camera(self, c):
        """La caméra en morceaux aux jointures du dérush : un morceau sur deux est relancé (punch-in), comme l'aperçu.
        Un trou d'une à `camera_bouche_images` images entre deux morceaux est comblé par le morceau d'avant ; les zooms
        d'appui de realisation.json montent l'échelle du plan sur leur plage."""
        relance = self.m["punch_zoom"]
        camera = self.a.doc.get("camera", {})
        actif = camera.get("punch_in", self.a.format["punch_in"]) and camera.get("disposition") != "duo"
        morceaux = []
        for k, (fichier, entree, debut, fin) in enumerate(self._morceaux_camera(c)):
            d, f = self.f(debut), self.f(fin)
            if f > d:
                morceaux.append([fichier, entree, d, f, relance if actif and k % 2 else 1.0])
        morceaux.sort(key=lambda x: x[2])
        bouches = 0
        for x, y in zip(morceaux, morceaux[1:]):
            if 0 < y[2] - x[3] <= self.m["camera_bouche_images"]:
                x[3], bouches = y[2], bouches + 1
        entrees = [{"mediaRef": self._media(fichier, c["sorte"]), "startFrame": d, "includeAudio": False,
                    "source": [round(entree, 4), round(entree + (f - d) / self.ips, 4)]}
                   for fichier, entree, d, f, _ in morceaux]
        poses = self._ajouter(entrees)
        zooms = [(self.f(a), self.f(b), e) for a, b, e in RE.zooms(self.a.realisation)]
        geometrie, appuis = [], 0
        for p, (fichier, _, d, f, z) in zip(poses, morceaux):
            w, h = self._couverture(fichier)
            w, h = w * z, h * z
            rect = ((1 - w) / 2, (1 - h) / 2, w, h)
            cles = RC.cles_appui(f - d, d, rect, zooms) if zooms else None
            appuis += cles is not None
            geometrie.append((p["id"], rect, cles))
        self._geometrie(geometrie)
        self.bilan["trous_bouches"] += bouches
        self.bilan["plans_camera_zoomes"] += appuis
        return poses

    # Visuels --------------------------------------------------------------------------------------------------

    def _preparer(self, c):
        """Le clip prêt à poser (texte sans rendu repris du rendu déjà fait), ou None ; et son mouvement."""
        if c.get("fichier") is None:
            # texte sans rendu demandé (--sans-rendu) : on reprend le rendu déjà fait du module txt-<id>
            deja = sorted((self.a.racine_motion / "renders").glob(f"txt-{c['id']}.*"))
            if not deja:
                self.alertes.append(f"{c['id']} : texte sans rendu de motion, non posé dans Palmier")
                return None
            c = dict(c, fichier=str(deja[0]), alpha=c["sorte"] == "texte")
        c = dict(c)
        d, f = self.f(c["debut"]), self.f(c["fin"])
        allonge = int(c.get("allonge", 0))
        c["_d"], c["_f"], c["_f_media"] = d, f + allonge, f + allonge
        if allonge and not c.get("image"):
            # une vidéo poussée s'allonge sur sa propre matière ; une carte rendue juste à sa durée n'en a pas : elle
            # sort poussée sur sa dernière image figée (une image fixe posée à sa suite, le temps du raccord)
            longueur = c.get("duree_source") or self._duree_source(c["fichier"])
            if c.get("entree", 0.0) + (f + allonge - d) / self.ips > longueur + 0.5 / self.ips:
                c["_f_media"], c["_gel"] = f, self._derniere_image(c, f - d)
                self.bilan["pousses_figees"] += 1
        return c

    def _derniere_image(self, c, images):
        """La dernière image montrée d'un clip vidéo, en PNG (transparence gardée), extraite une fois."""
        t = float(c.get("entree", 0.0)) + (images - 1) / self.ips
        cle = hashlib.sha256(f"{Path(c['fichier']).resolve()}|{t:.4f}|{self._signature(c['fichier'])}".encode()).hexdigest()
        sortie = self.a.cache / "pose" / f"gel-{cle[:16]}.png"
        if not sortie.is_file():
            sortie.parent.mkdir(parents=True, exist_ok=True)
            # la dernière image décodée d'une demi-seconde qui finit sur elle (un saut pile à la fin n'en rend aucune)
            depart = max(0.0, t - 0.5)
            executer(["ffmpeg", "-y", "-ss", f"{depart:.4f}", "-i", str(c["fichier"]), "-t", f"{t - depart + 0.5 / self.ips:.4f}",
                      "-an", "-pix_fmt", "rgba", "-update", "1", str(sortie)], self.r)
            if not sortie.is_file():
                raise ErreurPalmier(f"{c['id']} : dernière image introuvable dans {Path(c['fichier']).name}")
        return sortie

    def _mouvement(self, c, corps=False):
        """Le mouvement de l'élément sur toute sa durée posée ; `corps` : celui du seul clip vidéo d'un élément
        prolongé par sa dernière image figée (la sortie poussée se joue sur l'image figée)."""
        mv = c.get("mouvement")
        if c["sorte"] not in RC.VISUELS or not mv:
            return None
        rect = c.get("rect") or PLEIN
        fin = c["_f_media"] if corps else c["_f"]
        return RC.Mouvement(duree=fin - c["_d"], n=self.n,
                            entree=mv["entree"] if mv["entree"] in ("glisse", "zoom") else None,
                            sortie=None if corps and c.get("_gel") else mv.get("sortie"),
                            zoom=tuple(c.get("zoom") or (1.0, 1.0)) if c["sorte"] == "insert" else (1.0, 1.0),
                            duree_zoom=self.f(c["fin"]) - c["_d"], course=RC.course(rect))

    def _entree(self, c):
        ref = self._media(c["fichier"], c["sorte"])
        if c.get("image"):
            return {"mediaRef": ref, "startFrame": c["_d"], "endFrame": c["_f"]}
        vitesse = float(c.get("vitesse", 1.0))
        if vitesse != 1.0:
            self.alertes.append(f"{c['id']} : vitesse {vitesse} non reportée dans Palmier")
        return {"mediaRef": ref, "startFrame": c["_d"], "includeAudio": False,
                "source": [c["entree"], c["entree"] + (c["_f_media"] - c["_d"]) / self.ips]}

    def _surlignages(self, c):
        """Les rectangles du cadre à surligner sur une capture, dans l'ordre du tracé ; alerte pour un texte absent."""
        textes = c.get("surligne")
        if not textes:
            return []
        textes = textes if isinstance(textes, list) else [textes]
        if not c.get("image"):
            self.alertes.append(f"{c['id']} : surligne sur une vidéo, non posé (captures seulement)")
            return []
        try:
            ocr = SL.lire(c["fichier"], self.a.cache / "ocr", self.r)
        except SL.OcrIndisponible as erreur:
            self.alertes.append(f"{c['id']} : surlignage impossible, {erreur}")
            return []
        rects = []
        for t in textes:
            boites = SL.trouver(ocr, t)
            if not boites:
                self.alertes.append(f"{c['id']} : « {t} » introuvable dans {Path(c['fichier']).name} : rien n'est surligné")
            rects += [SL.rect_du_cadre(b, c["rect"], self.a.largeur, self.a.hauteur) for b in boites]
        return rects

    def _piste_video(self, clips):
        """Une piste du kit : en sous-pistes Palmier sans chevauchement (un clip poussé s'allonge sous le suivant),
        chacune avec, juste sous elle, la piste de ses fonds pleins et, juste au-dessus, celle de ses surlignages."""
        prets = [x for x in (self._preparer(c) for c in clips) if x is not None]
        sortie = []
        for groupe in sous_pistes([(c["_d"], c["_f"], i) for i, c in enumerate(prets)]):
            roles = [prets[i] for _, _, i in groupe]
            fonds = [c for c in roles if c.get("fond")]
            if fonds:
                ref = self._media(self._aplat(self.m["fond_plein"]), "fond")
                poses = self._ajouter([{"mediaRef": ref, "startFrame": c["_d"], "endFrame": c["_f"]} for c in fonds])
                self._geometrie([(p["id"], PLEIN, RC.cles(self._mouvement(c), PLEIN) if self._mouvement(c) else None)
                                 for p, c in zip(poses, fonds)])
            poses = self._ajouter([self._entree(c) for c in roles])
            self._proprietes([p["id"] for p, c in zip(poses, roles) if c["sorte"] == "burn"], blendMode="screen")
            geometrie = []
            for p, c in zip(poses, roles):
                if c["sorte"] == "burn":
                    continue
                if c["sorte"] in ("vignette", "plan"):
                    w, h = self._couverture(c["fichier"])
                    geometrie.append((p["id"], ((1 - w) / 2, (1 - h) / 2, w, h), None))
                    continue
                rect, mv = c.get("rect") or PLEIN, self._mouvement(c, corps=True)
                geometrie.append((p["id"], rect, RC.cles(mv, rect) if mv else None))
            self._geometrie(geometrie)
            # dernières images figées des clips poussés sans matière, juste au-dessus d'eux
            figes = [c for c in roles if c.get("_gel")]
            if figes:
                poses_g = self._ajouter([{"mediaRef": self._media(c["_gel"], c["sorte"]), "startFrame": c["_f_media"],
                                          "endFrame": c["_f"]} for c in figes])
                self._geometrie([(p["id"], c.get("rect") or PLEIN,
                                  RC.cles(self._mouvement(c), c.get("rect") or PLEIN, c["_f_media"] - c["_d"]))
                                 for p, c in zip(poses_g, figes)])
            # surlignages : une boîte après l'autre, chacune tracée en SURLIGNE_DUREE_S
            entrees, suivis = [], []
            for c in roles:
                delai, pas = self.f(SURLIGNE_DELAI_S), max(1, self.f(SURLIGNE_DUREE_S))
                for k, rect in enumerate(self._surlignages(c)):
                    decalage = delai + k * pas
                    if c["_d"] + decalage >= c["_f"] - 1:
                        break
                    entrees.append({"mediaRef": self._media(self._aplat(self.m["surligne_couleur"],
                                                                        self.m["surligne_opacite"]), "surligne"),
                                    "startFrame": c["_d"] + decalage, "endFrame": c["_f"]})
                    suivis.append((c, rect, decalage, pas))
            if entrees:
                poses_s = self._ajouter(entrees)
                self._geometrie([(p["id"], rect, RC.cles(self._mouvement(c) or RC.Mouvement(c["_f"] - c["_d"], self.n),
                                                         rect, decalage, pas))
                                 for p, (c, rect, decalage, pas) in zip(poses_s, suivis)])
                self.bilan["surlignages"] += len(entrees)
            sortie += list(zip(roles, poses))
        return sortie

    def _boucher_trous(self):
        """Relit la timeline posée et comble chaque trou d'une à `camera_bouche_images` images d'une piste vidéo en
        allongeant le clip d'avant : Palmier arrondit la durée de source d'un clip vers le bas, ce qui laisse une
        image de caméra (ou de noir) entre deux plans qui devaient se toucher."""
        t = self.c.appeler("get_timeline", timelineId=self.tl) or {}
        maxi = self.m["camera_bouche_images"]

        def cle(p):
            return p.get("trackId") or p.get("label")
        trous = {cle(p): [g for g in p.get("gaps", []) if 0 < g[1] - g[0] <= maxi] for p in t.get("tracks", [])
                 if p.get("type") in (None, "video")}
        trous = {k: v for k, v in trous.items() if v}
        if not trous:
            return
        fins, debut = {}, 0
        total = int((t.get("settings") or {}).get("totalFrames") or 0)
        while True:          # lecture par fenêtres : une piste caméra a des centaines de clips
            fenetre = {"startFrame": debut, "endFrame": debut + 6000} if total else {}
            page = self.c.appeler("get_timeline", timelineId=self.tl, **fenetre) or {}
            for p in page.get("tracks", []):
                if cle(p) in trous:
                    for clip in p.get("clips", []):
                        fins[(cle(p), clip["frames"][1])] = clip
            debut += 6000
            if not total or debut >= total:
                break
        for piste, liste in trous.items():
            for g0, g1 in liste:
                clip = fins.get((piste, g0))
                if clip is None:
                    continue
                try:
                    self._proprietes([clip["id"]], durationFrames=clip["frames"][1] - clip["frames"][0] + (g1 - g0))
                    self.bilan["trous_bouches"] += 1
                except ErreurPalmier:
                    pass         # pas de matière après la fin du clip : le trou reste, la porte le verra

    # Son ------------------------------------------------------------------------------------------------------

    def _piste_son(self, clips):
        """Un appel par piste son ; une musique plus courte que sa plage est enchaînée avec elle-même."""
        entrees, roles = [], []
        for c in clips:
            f = self._son_seul(c["fichier"])
            ref = self._media(f, c["sorte"])
            d, fin = self.f(c["debut"]), self.f(c["fin"])
            longueur = sonder(f, self.r)["duree_s"] - float(c.get("entree", 0.0))
            pas = max(1, int(longueur * self.ips) - 1)
            k, morceaux = d, []
            while k < fin:
                bout = min(fin, k + pas)
                entree = float(c.get("entree", 0.0)) if not morceaux else 0.0
                morceaux.append({"mediaRef": ref, "startFrame": k, "source": [entree, entree + (bout - k) / self.ips]})
                k = bout
                if c["sorte"] != "musique":
                    break
            for i, m in enumerate(morceaux):
                entrees.append(m)
                roles.append((c, i == 0, i == len(morceaux) - 1))
        poses = self._ajouter(entrees)
        # gains par valeur, fondus par clip (au premier et au dernier morceau d'une musique)
        par_gain = {}
        for p, (c, premier, dernier) in zip(poses, roles):
            par_gain.setdefault(float(c.get("gain_db", 0.0)), []).append(p["id"])
            fondus = {}
            if premier and c.get("fondu_entree"):
                fondus["fadeInFrames"] = self.f(c["fondu_entree"])
            if dernier and c.get("fondu_sortie"):
                fondus["fadeOutFrames"] = self.f(c["fondu_sortie"])
            if fondus:
                self._proprietes([p["id"]], **fondus)
        for gain, ids in par_gain.items():
            if gain:
                self._proprietes(ids, volumeDb=max(-60.0, min(15.0, gain)))
        return [(c, p) for p, (c, _, _) in zip(poses, roles)]

    def _passe_haut(self, fichier):
        """La prise passée au passe-haut des effets (`[montage] son_passe_haut_hz`), en WAV 48 kHz, faite une fois."""
        f = Path(fichier)
        hz = float(self.m["son_passe_haut_hz"])
        cle = hashlib.sha256(f"{f.resolve()}|{self._signature(f)}|{hz:g}".encode()).hexdigest()[:12]
        sortie = self.a.cache / "sons" / f"{f.stem}-ph{hz:g}-{cle}.wav"
        if not sortie.is_file():
            sortie.parent.mkdir(parents=True, exist_ok=True)
            temporaire = sortie.with_name(f".{sortie.name}.part.wav")
            executer(["ffmpeg", "-y", "-i", str(f), "-af", f"highpass=f={hz:g}", "-ac", "2", "-ar", "48000",
                      "-c:a", "pcm_s24le", str(temporaire)], self.r)
            temporaire.replace(sortie)
        return sortie

    def _transitions(self, clips):
        """Les sons de transition des raccords `glisse` et `zoom` (`sons.transitions`), en clips son, chacun sur la
        première piste libre au-dessus des pistes son du plan."""
        palette = P.depuis_reglages(self.r)
        posees, tues, note = SONS.transitions(clips, palette, self.ips, self.n, self.m["burn_avance_s"])
        self.bilan["transitions"] = {"posees": len(posees), "tues": tues, **({"note": note} if note else {})}
        for t in tues:
            if t["raison"].startswith("prise introuvable"):
                self.alertes.append(f"transition à {t['t']:.2f} s non posée : {t['raison']}")
        if not posees:
            return []
        base = max([int(c["piste"][1:]) for c in clips if c["piste"][0] == "A"] or [3]) + 1
        sortie = []
        for t in posees:
            f = self._passe_haut(t["chemin"])
            debut, entree = t["debut_s"], 0.0
            if debut < 0:
                debut, entree = 0.0, -debut
            fin = min(self.a.duree, debut + self._duree_source(f) - entree)
            if t.get("coupe"):
                fin = min(fin, t["fin_s"])        # un son commence pendant le passage : sa queue s'arrête là
            if fin <= debut:
                continue
            sortie.append({"sorte": "bruitage", "id": f"transition-{t['t']:.2f}", "debut": debut, "fin": fin,
                           "fichier": str(f), "entree": round(entree, 4), "gain_db": t["gain_db"],
                           "fondu_sortie": P.FONDU_COUPE_S if t.get("coupe") else 0.0,
                           "nom": f"transition ({t['raccord']}, {t['origine']})"})
        for k, piste in enumerate(sous_pistes([(c["debut"], c["fin"], i) for i, c in enumerate(sortie)])):
            for _, _, i in piste:
                sortie[i]["piste"] = f"A{base + k}"
        return sortie

    # Pose -----------------------------------------------------------------------------------------------------

    def poser(self, rendre=True, montrer=False):
        t0 = time.time()
        res, erreurs, alertes = self.a.verifier()
        if erreurs:
            raise S.ScenesInvalides("scenes.json refusé :\n  " + "\n  ".join(erreurs))
        # la pose dans Palmier ne cherche pas de références par passage : ces alertes-là ne disent rien ici
        self.a.alertes = [x for x in alertes if "référence(s)" not in x]
        self.bilan = {"pousses_figees": 0, "surlignages": 0, "trous_bouches": 0, "plans_camera_zoomes": 0}
        clips = self.a.clips(res, rendre)
        clips += self._transitions(clips)
        nom = Path(self.a.passage).name
        ecrire_json(self.a.dossier / "timeline.json", self.a.timeline(clips, f"{self.projet.projet()['titre']} · {nom}"))
        if self.a.doc.get("ouverture"):
            self.alertes.append("ouverture non posée dans Palmier : monte-la avec `yi monter assembler`")
        sans_raccord = sorted({c["id"] for c in clips if (c.get("mouvement") or {}).get("defaut")})
        if sans_raccord:
            self.alertes.append(f"{len(sans_raccord)} élément(s) sans raccord, posés en glisse : "
                                + ", ".join(sans_raccord[:12]) + (" …" if len(sans_raccord) > 12 else ""))
        self.c.ouvrir()
        self._ouvrir_projet()
        poses = {}
        pistes = {}
        for c in clips:
            pistes.setdefault(c["piste"], []).append(c)
        # pistes vidéo de bas en haut (chaque appel crée sa piste au-dessus des précédentes), puis son de A1 vers le bas
        video = sorted((p for p in pistes if p[0] == "V"), key=lambda p: (min(c.get("couche", int(p[1:])) for c in pistes[p]), int(p[1:])))
        for p in video:
            groupe = sorted(pistes[p], key=lambda c: c["debut"])
            if all(c["sorte"] == "camera" for c in groupe):
                for c in groupe:
                    poses[c["id"]] = [x["id"] for x in self._camera(c)]
            else:
                for c, x in self._piste_video(groupe):
                    poses[c["id"]] = [x["id"]]
        for p in sorted((p for p in pistes if p[0] == "A"), key=lambda p: int(p[1:])):
            for c, x in self._piste_son(sorted(pistes[p], key=lambda c: c["debut"])):
                poses.setdefault(c["id"], []).append(x["id"])
        self._boucher_trous()
        self.manifeste["clips"] = poses
        self.manifeste["pose"] = {"quand": time.strftime("%Y-%m-%dT%H:%M:%S"), "secondes": round(time.time() - t0, 1),
                                  "appels": self.c.appels}
        self._ecrire()
        if montrer:
            self.c.appeler("manage_project", action="show", id=self.manifeste["projet"])
        gestes = {"burns": sum(c["sorte"] == "burn" for c in clips), "surlignages": self.bilan["surlignages"],
                  "zooms_appui": len(RE.zooms(self.a.realisation)), "plans_camera_zoomes": self.bilan["plans_camera_zoomes"],
                  "trous_bouches": self.bilan["trous_bouches"],
                  "raccords": {k: sum((c.get("mouvement") or {}).get("entree") == k for c in clips) for k in S.RACCORDS},
                  "pousses": sum((c.get("mouvement") or {}).get("sortie") == "pousse" for c in clips),
                  "pousses_sur_image_figee": self.bilan["pousses_figees"], "transitions": self.bilan["transitions"],
                  "poses_tues_au_raccord": getattr(self.a, "poses_tues_au_raccord", 0)}
        rapport = {"passage": self.a.passage, "format": self.a.doc["format"], "ips": self.ips, "largeur": self.a.largeur,
                   "hauteur": self.a.hauteur, "duree_voix_s": round(self.a.duree, 3), "clips": len(clips),
                   "moteur": "palmier", "palmier": {"projet": self.manifeste["projet"], "timeline": self.tl,
                                                    **self.manifeste["pose"], "gestes": gestes},
                   "rendu": None, "alertes": self.a.alertes + self.alertes}
        # le rapport d'un assemblage ffmpeg (son aperçu, sa sonie) reste : la pose n'ajoute que sa clé `palmier`
        f = self.a.dossier / "rapport.json"
        existant = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}
        ecrire_json(f, {**rapport, **existant, "palmier": rapport["palmier"], "alertes": rapport["alertes"]})
        return rapport

    # Exports --------------------------------------------------------------------------------------------------

    def _export_brut(self, resolution, brut, attente_s):
        """Lance l'export Palmier de la dernière timeline posée vers `brut` et attend sa fin. Renvoie sa durée (s)."""
        if not self.manifeste.get("timeline"):
            raise ErreurPalmier("aucune timeline posée : lance d'abord `yi monter palmier`")
        self.c.projet = self.manifeste["projet"]
        self.c.appeler("manage_project", action="open", id=self.c.projet)
        t0 = time.time()
        rep = self.c.appeler("export_project", timelineId=self.manifeste["timeline"], mode="video", codec="H.264",
                             resolution=resolution, outputPath=str(brut))
        job = rep.get("jobId")
        while True:
            time.sleep(attente_s)
            liste = self.c.appeler("manage_exports", action="list") or {}
            travaux = liste.get("exports") or liste.get("jobs") or []
            j = next((x for x in travaux if x.get("jobId") == job), None)
            statut = str((j or {}).get("status", "")).lower()
            if statut in ECHEC_EXPORT:
                raise ErreurPalmier(f"export Palmier en échec : {json.dumps(j, ensure_ascii=False)[:500]}")
            if statut in FIN_EXPORT and Path(brut).is_file():
                return time.time() - t0

    def _sortir(self, brut, sortie, cle, export_s, t0, rapide=False):
        """Normalise le son de `brut` dans `sortie` (image copiée telle quelle) et l'inscrit au rapport sous `cle`.

        `rapide` (aperçu de revue) : une seule passe de loudnorm, sans mesure ni reprise, pour que l'aperçu arrive en
        une minute au lieu de dix ; l'export final garde la normalisation en deux passes mesurée."""
        if rapide:
            cible, crete = self.r["son"]["sonie_lufs"], self.r["son"]["crete_vraie_dbtp"]
            executer(["ffmpeg", "-y", "-i", str(brut), "-c:v", "copy", "-af",
                      f"loudnorm=I={cible}:TP={crete - 0.5:.1f}:LRA=20", "-ar", str(self.r["son"]["frequence_hz"]),
                      "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(sortie)], self.r)
            Path(brut).unlink(missing_ok=True)
            mesure = {"methode": "une passe", "cible_lufs": cible}
        else:
            normaliser(brut, sortie, self.r)
            Path(brut).unlink(missing_ok=True)
            mesure = mesurer_sonie(sortie, self.r)
        f = self.a.dossier / "rapport.json"
        rapport = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}
        rapport[cle] = {"fichier": self.a._rel(sortie), "sonie": mesure, "export_s": round(export_s, 1),
                        "total_s": round(time.time() - t0, 1), "timeline": self.manifeste.get("timeline")}
        ecrire_json(f, rapport)
        return rapport[cle]

    def apercu(self, attente_s=10):
        """L'aperçu de revue : la dernière pose exportée en 720p par Palmier, l'image gardée telle quelle (aucune
        recompression, aucune réduction), le son seul normalisé à la cible des réglages : `apercu.mp4` du passage."""
        t0 = time.time()
        brut = self.a.dossier / "apercu.palmier.mp4"
        export_s = self._export_brut("720p", brut, attente_s)
        return self._sortir(brut, self.a.dossier / "apercu.mp4", "rendu", export_s, t0, rapide=True)

    def exporter(self, attente_s=10):
        """Exporte la dernière timeline posée en final.mp4 (taille du plan), normalisé par le kit. Sur demande seulement."""
        t0 = time.time()
        brut = self.a.dossier / "final.palmier.mp4"
        resolution = {720: "720p", 1080: "1080p", 1440: "2K", 2160: "4K"}.get(self.a.hauteur, "Match Timeline")
        export_s = self._export_brut(resolution, brut, attente_s)
        return self._sortir(brut, self.a.dossier / "final.mp4", "rendu", export_s, t0)


def poser(projet, passage=None, reglages=None, client=None, rendre=True, montrer=False):
    return Pose(projet, passage, reglages, client).poser(rendre=rendre, montrer=montrer)


def exporter(projet, passage=None, reglages=None, client=None):
    return Pose(projet, passage, reglages, client).exporter()


def apercu(projet, passage=None, reglages=None, client=None):
    return Pose(projet, passage, reglages, client).apercu()


__all__ = ["Pose", "poser", "exporter", "apercu", "sous_pistes", "MANIFESTE"]
