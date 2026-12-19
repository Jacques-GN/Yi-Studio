"""L'assembleur générique : `scenes.json` → timeline, aperçu, rendu final.

Il remplace les `assembler_vN.py` écrits à la main pour chaque vidéo. Il lit le passage du dérush (voix, mots, plan,
caméra), résout les temps du plan, rend les modules de motion et les textes par le moteur commun, place tout sur des
pistes, compose l'image et le son avec ffmpeg, normalise la sonie à la cible des réglages, et écrit dans le passage :

    timeline.json   les clips posés, en images entières (format lu par l'export XML)
    apercu.mp4      l'aperçu de revue (hauteur des réglages) ; final.mp4 avec --final
    rapport.json    ce qui a été posé, les alertes, le moteur de chaque texte
    variantes/<passage>-<lettre>.mp4   avec --variantes : chaque proposition d'un passage, à comparer à la revue

Pistes : V1 caméra, V2 plans d'angle (multicaméra), V3 inserts opaques (insert, carton, motion opaque), V4 calques
(calque, texte, motion transparente, vignette), V5 burns ; A1 voix, A2 musique, A3 bruitages et sons des motions.
Deux clips qui se chevauchent sur une même piste passent sur une piste libre au-dessus.
"""
import hashlib
import json
import platform
import re
import shutil
from pathlib import Path

from ..contrat import ContratInvalide
from ..media import executer, mesurer_sonie, normaliser, option_filtre, sonder, verrou_lourd
from ..projet import ecrire_json
from ..reglages import charger, chemin
from ..systeme import police_des_textes
from . import raccords
from . import realisation as RE
from . import recettes as R
from . import scenes as S
from .derush import Derush
from .sons import sons_carte

IMAGES = {".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff", ".bmp"}
VIGNETTE_LARGEUR = 0.28        # part de la largeur du cadre
VIGNETTE_MARGE = 0.03
VIGNETTE_BORDURE_PX = 6        # à 1080p, identique pour toutes les vignettes
DUREE_MIN_SON_S = 1 / 60
DUO_PART = 0.66                # disposition duo : part de la largeur pour celui qui parle
DUO_ECART = 0.01               # disposition duo : filet entre les deux caméras, en part de la largeur


class ErreurAssemblage(ContratInvalide):
    pass


def _r(reglages):
    return reglages if reglages is not None else charger()


def encodeur(final, reglages):
    """Les options d'encodage vidéo : matériel si la machine en a un (charge faible), libx264 sinon."""
    m = reglages["montage"]
    choix = m["encodeur"]
    if choix == "auto":
        choix = "h264_videotoolbox" if platform.system() == "Darwin" and _encodeur_present("h264_videotoolbox", reglages) \
            else "libx264"
    if choix == "h264_videotoolbox":
        return ["-c:v", "h264_videotoolbox", "-allow_sw", "1", "-b:v", m["debit_final"] if final else m["debit_apercu"],
                "-pix_fmt", "yuv420p"]
    return ["-c:v", "libx264", "-preset", "medium" if final else "veryfast", "-crf", str(m["crf_final"] if final else 23),
            "-pix_fmt", "yuv420p"]


_ENCODEURS = {}


def _encodeur_present(nom, reglages):
    if nom not in _ENCODEURS:
        _ENCODEURS[nom] = re.search(rf"\s{nom}\s", executer(["ffmpeg", "-encoders"], reglages).stdout) is not None
    return _ENCODEURS[nom]


def fps_fraction(fps):
    for num, den in ((24000, 1001), (30000, 1001), (60000, 1001)):
        if abs(fps - num / den) < 0.01:
            return {"num": num, "den": den}
    return {"num": int(round(fps)), "den": 1}


class Assemblage:
    """Un assemblage du passage courant de l'étape `monter` (ou d'un passage donné)."""

    def __init__(self, projet, passage=None, reglages=None):
        from ..controles import dossier_passage
        self.projet, self.r = projet, _r(reglages)
        self.m = self.r["montage"]
        self.passage = passage or dossier_passage(projet, "monter")
        self.dossier = projet.chemin(self.passage)
        f = self.dossier / "scenes.json"
        if not f.is_file():
            raise S.ScenesInvalides(f"{self.passage}/scenes.json manque : écris d'abord le plan (`yi monter plan`)")
        self.doc = S.lire(f)
        self.derush = Derush(projet, self.doc["derush"])
        self.horloge = S.Horloge(self.derush.mots())
        self.duree = self.derush.duree(self.r)
        self.format = R.format_(self.doc["format"])
        camera = self.derush.video
        infos = sonder(camera, self.r)["video"] if camera and camera.is_file() else None
        self.ips = self.doc.get("ips") or self.m["ips"] or (infos["ips"] if infos else self.derush.plan().get("ips") or 30)
        self.largeur = self.doc.get("largeur") or self.m["largeur"]
        self.hauteur = self.doc.get("hauteur") or self.m["hauteur"]
        self.racine_motion = projet.chemin(self.doc.get("motion", "etapes/monter/motion"))
        self.cache = projet.chemin("etapes/monter/cache")
        self.alertes = []
        self.realisation = RE.lire(self.dossier)    # facultatif : burns de partie et zooms d'appui du réalisateur
        self.n_raccord = raccords.images_raccord(self.ips, self.m["raccord_s"])
        self._duree_ouverture = None
        self.rendre_camera = True               # la pose Palmier le coupe : elle lit la caméra sur les rushes bruts

    @property
    def duree_ouverture(self):
        """Durée de l'ouverture jouée avant la voix (0 sans ouverture), lue sur son fichier."""
        if self._duree_ouverture is None:
            o = self.doc.get("ouverture")
            f = self.projet.chemin(o["fichier"]) if o else None
            rapport = self.dossier / "rapport.json"
            mesure = json.loads(rapport.read_text(encoding="utf-8")).get("ouverture_s") if o and rapport.is_file() else None
            # la durée mesurée au collage (rapport.json) fait foi ; sinon celle du fichier source
            self._duree_ouverture = mesure if mesure is not None else (
                sonder(f, self.r)["duree_s"] if f is not None and f.is_file() else 0.0)
        return self._duree_ouverture

    # Vérification ---------------------------------------------------------------------------------------------

    def modules(self):
        d = self.racine_motion / "modules"
        return {f.stem for f in d.glob("*.js")} if d.is_dir() else set()

    def verifier(self):
        """(document résolu, erreurs, alertes) sans rien rendre."""
        avec_refs = bool(self.m["references"])
        res, erreurs, alertes = S.verifier(self.doc, self.horloge, self.duree, self.projet, self.r, self.modules(), avec_refs)
        if res is not None:
            for s in res["scenes"]:
                if s["intention"].strip().lower() in ("à écrire", "a ecrire"):
                    erreurs.append(f"scène {s['id']} : intention à écrire")
        return res, erreurs, alertes

    # Construction des clips -----------------------------------------------------------------------------------

    def _abs(self, f):
        p = Path(f)
        return p if p.is_absolute() else self.projet.chemin(f)

    def _rel(self, p):
        p = Path(p)
        try:
            return p.resolve().relative_to(self.projet.racine).as_posix()
        except ValueError:
            return str(p)

    def _param(self, e, cle, defaut=None):
        if cle in e:
            return e[cle]
        if e.get("recette"):
            return R.recette(e["recette"])["parametres"].get(cle, defaut)
        return defaut

    def _motion(self):
        from ..rendu import motion_dom as M
        return M

    def _mots_texte(self, e):
        """Les mots à afficher avec leurs instants : le texte écrit, calé mot à mot sur la voix.

        Un élément `mots: "exacts"` (sous-titres découpés à la main) ne prend que les mots commencés dans son intervalle :
        sans cette règle, la marge de 0,3 s avant l'élément rejouerait les derniers mots de l'élément précédent."""
        if e.get("mots") == "exacts":
            dits = [m for m in self.derush.mots() if e["debut"] <= m["start"] < e["fin"]]
        else:
            dits = [m for m in self.derush.mots() if e["debut"] - 0.3 <= m["start"] < e["fin"] + 0.1]
        accents = {S.normaliser_mot(a) for a in e.get("accent", [])}
        if not e.get("texte"):
            return [{"texte": str(m["text"]).strip(), "t": m["start"], "fin": m.get("end") or m["start"],
                     "accent": S.normaliser_mot(m["text"]) in accents} for m in dits]
        sortie, k, dernier = [], 0, e["debut"]
        for mot in e["texte"].split():
            cle = S.normaliser_mot(mot)
            trouve = next((j for j in range(k, len(dits)) if S.normaliser_mot(dits[j]["text"]) == cle), None)
            if trouve is not None:
                m = dits[trouve]
                sortie.append({"texte": mot, "t": m["start"], "fin": m.get("end") or m["start"], "accent": cle in accents})
                k, dernier = trouve + 1, m.get("end") or m["start"]
            else:
                sortie.append({"texte": mot, "t": dernier, "fin": dernier + 0.2, "accent": cle in accents})
                dernier += 0.15
        return sortie

    def _texte(self, e, rendre):
        """Un texte ou un carton : module du moteur de motion (gabarit phrase), ou texte de secours par ffmpeg."""
        fond = "noir" if e["type"] == "carton" else "transparent"
        mots = self._mots_texte(e)
        if not mots:
            raise ErreurAssemblage(f"élément {e['id']} : aucun mot dit pendant le texte")
        M = self._motion()
        if rendre and M.disponible(self.r):
            from ..rendu.motion_dom import gabarits
            M.preparer(self.racine_motion, self.derush.canonique())
            module = f"txt-{e['id']}"
            # textes muets dans le montage long : aucun son de mot
            code = gabarits.phrase(module, e["debut"], e["fin"] - e["debut"], mots, fond, int(round(self.ips)),
                                   self.largeur, self.hauteur, titre=e.get("texte") or "", clic=False,
                                   sous_titre=bool(e.get("sous_titre")), entree=e.get("entree"),
                                   par_groupe=e.get("mots_par_groupe"), son_entree=bool(e.get("son_entree")))
            M.ecrire_module(self.racine_motion, module, code)
            journal = M.rendre(self.racine_motion, module, reglages=self.r)
            clip = self._clip_motion(e, journal, piste="V3" if fond == "noir" else "V4", sorte=e["type"])
            clip["moteur"] = "motion_dom"
            return clip
        clip = {"piste": "V3" if fond == "noir" else "V4", "sorte": e["type"], "id": e["id"], "debut": e["debut"],
                "fin": e["fin"], "fichier": None, "entree": 0.0, "texte": " ".join(m["texte"] for m in mots),
                "moteur": "ffmpeg", "nom": e["id"]}
        if rendre:
            self.alertes.append(f"{e['id']} : moteur de motion indisponible, texte de secours sans animation mot à mot")
        return clip

    def _clip_motion(self, e, journal, piste=None, sorte="motion"):
        if abs(journal.get("t0", e["debut"]) - e["debut"]) > 1.5 / self.ips:
            self.alertes.append(f"{e['id']} : le module commence à {journal.get('t0'):.2f} s, l'élément à {e['debut']:.2f} s")
        fin = e.get("fin") or e["debut"] + journal["duree_s"]
        alpha = bool(journal.get("alpha"))
        clip = {"piste": piste or ("V4" if alpha else "V3"), "sorte": sorte, "id": e["id"], "debut": e["debut"],
                "fin": min(fin, e["debut"] + journal["duree_s"]), "fichier": journal["fichier"], "entree": 0.0,
                "alpha": alpha, "nom": e["id"]}
        sons = []
        if journal.get("audio") and Path(journal["audio"]).is_file():
            sons.append({"piste": "A3", "sorte": "bruitage", "id": f"{e['id']}-sons", "debut": e["debut"],
                         "fin": clip["fin"], "fichier": journal["audio"], "entree": 0.0, "gain_db": 0.0,
                         "nom": f"{e['id']} (sons)"})
        clip["_sons"] = sons
        # les sons joués par la carte, sur l'horloge du film : transitions de la pose et contrôle de densité
        clip["sons_carte"] = sons_carte(e["debut"], journal) if sons else []
        clip["controle_sons"] = journal.get("controle_sons")
        return clip

    def _angle(self, nom, rendre):
        """Le rush d'un angle, coupé comme la voix (mêmes segments que le dérush) : il suit l'horloge de la sortie.

        Même découpe que l'image du dérush (derush.rendu) : rush recalé sur la grille d'images de la sortie, images
        choisies au numéro près, positions cumulées arrondies une seule fois. Couper chaque segment au temps puis le
        recaler à part faisait dériver l'angle de plusieurs secondes sur un rush à cadence irrégulière."""
        from ..derush import rendu as rendu_derush
        angle = self.doc["camera"]["angles"][nom]
        source = self._abs(angle["fichier"])
        plan = self.derush.plan()
        segments = sorted(plan.get("segments", []), key=lambda s: s["sortie_debut"])
        if not segments:
            raise ErreurAssemblage("plan.json du dérush sans segments : impossible de couper les angles")
        decalage = float(angle.get("decalage", 0.0))
        signature = hashlib.sha256(json.dumps(["images-v2", str(source), decalage, segments, plan.get("fondu_s", 0.0),
                                               self.ips]).encode()).hexdigest()[:12]
        sortie = self.cache / f"angle-{nom}-{signature}.mp4"
        if sortie.is_file() or not rendre:
            return sortie
        garder = [(s["debut"], s["fin"]) for s in segments]
        rush = {"chemin": str(source), "absolu": str(source), "decalage_s": -decalage, "ips": self.ips}
        d = self.r["derush"]
        reglage = {"fondu_s": plan.get("fondu_s", 0.0), "tranche_s": d["tranche_s"], "video_crf": d["video_crf"]}
        travail = self.cache / f"angle-{nom}-{signature}.travail"
        self.cache.mkdir(parents=True, exist_ok=True)
        try:
            with verrou_lourd(self.r):
                video, bilan = rendu_derush.rendre_video(garder, [rush], travail, reglage, self.r)
            if bilan["ecarts_images"]:
                self.alertes.append(f"angle {nom} : {len(bilan['ecarts_images'])} tranche(s) sans le nombre d'images attendu")
            video.replace(sortie)
        finally:
            shutil.rmtree(travail, ignore_errors=True)
        return sortie

    def _voix(self, parle, rendre):
        """La voix du dérush, équilibrée si scenes.json le demande (`voix`). Deux personnes enregistrées sur une même piste
        n'arrivent pas au même niveau : `nivellement` resserre la dynamique sur quelques secondes (dynaudnorm), puis
        `gains_db` ajoute un gain à chaque angle pendant ses plans (angle_defaut hors des plans). Rendu en cache."""
        vx = self.doc.get("voix")
        if not vx:
            return self.derush.voix
        gains = {n: float(g) for n, g in vx.get("gains_db", {}).items() if g}
        defaut = self.doc.get("camera", {}).get("angle_defaut")
        plages = sorted((round(d, 3), round(f, 3), a) for d, f, a in parle if f > d)
        signature = hashlib.sha256(json.dumps(["voix-v1", str(self.derush.voix), bool(vx.get("nivellement")), gains,
                                               defaut, plages]).encode()).hexdigest()[:12]
        sortie = self.cache / f"voix-{signature}.wav"
        if sortie.is_file() or not rendre:
            return sortie
        filtres = []
        if vx.get("nivellement"):
            filtres.append("dynaudnorm=f=250:g=13:p=0.8:m=12:r=0.3:s=12")
        if gains:
            # facteur linéaire de chaque plan ; hors des plans, celui de l'angle par défaut
            base = 10 ** (gains.get(defaut, 0.0) / 20)
            termes = [f"between(t,{d},{f})*{10 ** (gains.get(a, 0.0) / 20) - base:.5f}"
                      for d, f, a in plages if gains.get(a, 0.0) != gains.get(defaut, 0.0)]
            filtres.append(f"volume=volume='{base:.5f}" + "".join(f"+{t}" for t in termes) + "':eval=frame")
        if not filtres:
            return self.derush.voix
        self.cache.mkdir(parents=True, exist_ok=True)
        script = self.cache / f"voix-{signature}.filtre.txt"
        script.write_text(",".join(filtres), encoding="utf-8")
        travail = sortie.with_suffix(".travail.wav")
        try:
            executer(["ffmpeg", "-y", "-i", str(self.derush.voix), "-/af" if option_filtre() == "-/filter_complex"
                      else "-filter_script:a", str(script), "-c:a", "pcm_s24le", str(travail)], self.r)
            travail.replace(sortie)
        finally:
            travail.unlink(missing_ok=True)
        return sortie

    def _duo(self, parle, rendre):
        """Les deux angles côte à côte sur toute la voix : angle_defaut à gauche, l'autre à droite ; celui qui parle prend
        DUO_PART de la largeur, l'autre une colonne étroite, avec leurs noms en bas. `parle` : [(debut, fin, angle)] des
        plans, hors desquels parle angle_defaut. Rendu une fois à la taille de la timeline, en cache."""
        camera = self.doc["camera"]
        gauche = camera["angle_defaut"]
        droite = next(n for n in camera["angles"] if n != gauche)
        W, H, ips = self.largeur, self.hauteur, self.ips
        ecart = max(2, int(round(DUO_ECART * W / 2)) * 2)
        large = int(round((W - ecart) * DUO_PART / 2)) * 2
        etroit = W - ecart - large
        plages = sorted((round(d, 4), round(f, 4)) for d, f, a in parle if a == droite and f > d)
        police = police_des_textes(self.m["police"])
        noms = {n: str(camera["angles"][n].get("nom") or n).upper() for n in (gauche, droite)}
        signature = hashlib.sha256(json.dumps(["duo-v1", str(self._angle(gauche, False)), str(self._angle(droite, False)),
                                               plages, W, H, ips, DUO_PART, noms, str(police)]).encode()).hexdigest()[:12]
        sortie = self.cache / f"duo-{signature}.mp4"
        if sortie.is_file() or not rendre:
            return sortie
        fichiers = [self._angle(gauche, True), self._angle(droite, True)]
        police_opt = f"fontfile='{_echapper(police.as_posix())}':" if police and police.is_file() else ""
        taille, marge = max(12, int(22 * H / 720)), int(24 * H / 720)

        def cadre(i, w, etiquette):
            return (f"[{i}]scale=w='max({w},{H}*iw/ih)':h='max({H},{w}*ih/iw)',crop={w}:{H}:x='(iw-{w})/2':y='(ih-{H})/2',"
                    f"setsar=1[{etiquette}]")

        def nom(texte, x):
            return (f"drawtext={police_opt}text='{_echapper(texte)}':x={x}:y=h-{marge}-text_h:fontsize={taille}:"
                    "fontcolor=white:shadowcolor=black@0.6:shadowy=2")

        enable = "+".join(f"between(t,{d:.4f},{f - 0.5 / ips:.4f})" for d, f in plages) or "0"
        graphe = [f"[0:v]fps={ips},split=2[g0][g1]", f"[1:v]fps={ips},split=2[d0][d1]",
                  cadre("g0", large, "gL"), cadre("g1", etroit, "gN"), cadre("d0", etroit, "dN"), cadre("d1", large, "dL"),
                  f"color=c=0x141413:s={W}x{H}:r={ips},split=2[f0][f1]",
                  # la gauche parle
                  f"[f0][gL]overlay=0:0:shortest=1[a0];[a0][dN]overlay={large + ecart}:0:shortest=1,"
                  f"{nom(noms[gauche], marge)},{nom(noms[droite], large + ecart + marge)}[parleG]",
                  # la droite parle
                  f"[f1][gN]overlay=0:0:shortest=1[b0];[b0][dL]overlay={etroit + ecart}:0:shortest=1,"
                  f"{nom(noms[gauche], marge)},{nom(noms[droite], etroit + ecart + marge)}[parleD]",
                  f"[parleG][parleD]overlay=0:0:enable='{enable}',format=yuv420p[v]"]
        self.cache.mkdir(parents=True, exist_ok=True)
        script = self.cache / f"duo-{signature}.filtre.txt"
        script.write_text(";\n".join(graphe), encoding="utf-8")
        temporaire = sortie.with_suffix(".part.mp4")
        try:
            with verrou_lourd(self.r):
                executer(["ffmpeg", "-y", "-i", str(fichiers[0]), "-i", str(fichiers[1]), option_filtre(), str(script),
                          "-map", "[v]", "-an", *encodeur(True, self.r), "-r", str(ips),
                          "-frames:v", str(int(round(self.duree * ips))), str(temporaire)], self.r)
            temporaire.replace(sortie)
        finally:
            temporaire.unlink(missing_ok=True)
        return sortie

    def clips(self, res, rendre=True, remplacer=None):
        """Les clips posés (en secondes), à partir du document résolu. `remplacer` : {passage: lettre} pour une variante."""
        remplacer = remplacer or {}
        if remplacer:
            res = json.loads(json.dumps(res))
            for s in res["scenes"]:
                for p in s.get("passages", []):
                    if p["id"] in remplacer:
                        p["choisie"] = remplacer[p["id"]]
        elements = S.elements_du_film(res)
        clips = []
        journaux = {}                       # les journaux des cartes : leur son est refait au raccord (sons.py)
        voix = self._voix([(e["debut"], e["fin"], e["angle"]) for e in elements if e["type"] == "plan"], rendre)
        camera = self.derush.video
        defaut = self.doc.get("camera", {}).get("angle_defaut")
        duo = self.doc.get("camera", {}).get("disposition") == "duo"
        if duo:
            # les deux angles toujours à l'image : les plans disent qui parle, les vignettes n'ont plus lieu d'être
            parle = [(e["debut"], e["fin"], e["angle"]) for e in elements if e["type"] == "plan"]
            clips.append({"piste": "V1", "sorte": "camera", "id": "camera", "debut": 0.0, "fin": self.duree,
                          "fichier": str(self._duo(parle, rendre)), "entree": 0.0, "nom": "Caméras · duo"})
            elements = [e for e in elements if e["type"] not in ("plan", "vignette")]
        elif defaut:
            clips.append({"piste": "V1", "sorte": "camera", "id": "camera", "debut": 0.0, "fin": self.duree,
                          "fichier": str(self._angle(defaut, rendre)), "entree": 0.0, "nom": f"Caméra · {defaut}"})
        elif camera is not None:
            if rendre and self.rendre_camera:
                self.derush.assurer_video(self.r)       # le dérush ne rend plus derush.mp4 : le repli ffmpeg le fait
            clips.append({"piste": "V1", "sorte": "camera", "id": "camera", "debut": 0.0, "fin": self.duree,
                          "fichier": str(camera), "entree": 0.0, "nom": "Caméra dérushée"})
        clips.append({"piste": "A1", "sorte": "voix", "id": "voix", "debut": 0.0, "fin": self.duree,
                      "fichier": str(voix), "entree": 0.0, "gain_db": 0.0, "nom": "Voix"})
        for e in elements:
            t = e["type"]
            if t in ("insert", "calque"):
                f = self._abs(e["fichier"])
                image = f.suffix.lower() in IMAGES
                clips.append({"piste": "V3" if t == "insert" else "V4", "sorte": t, "id": e["id"], "debut": e["debut"],
                              "fin": e["fin"], "fichier": str(f), "image": image,
                              "entree": float(self._param(e, "entree", 0.0)), "vitesse": float(self._param(e, "vitesse", 1.0)),
                              "zoom": self._param(e, "zoom", [1.0, 1.0]), "marge": float(self._param(e, "marge", 0.0)),
                              "alpha": t == "calque", "nom": e["id"], "surligne": e.get("surligne")})
            elif t == "motion":
                M = self._motion()
                if rendre:
                    journal = M.rendre(self.racine_motion, e["module"], reglages=self.r)
                    if journal.get("sons_manquants"):
                        # une carte rendue sans ses sons ne se pose jamais : le montage sortirait muet sans alerte
                        raise ErreurAssemblage(
                            f"{e['id']} : la carte {e['module']} est rendue sans ses sons "
                            f"({', '.join(journal['sons_manquants'][:4])}…) : vérifie [banques] sons dans yi reglages")
                    desynchro = (journal.get("controle_sons") or {}).get("erreurs")
                    if desynchro:
                        # un son qui ne tombe pas sur la pose de son élément ne se pose jamais
                        raise ErreurAssemblage(f"{e['id']} : la carte {e['module']} a des sons hors de ses poses : "
                                               + " ; ".join(desynchro[:3]))
                else:
                    journal = M.journal(self.racine_motion, e["module"]) or {
                        "t0": e["debut"], "duree_s": (e.get("fin") or e["debut"] + 1) - e["debut"], "alpha": False,
                        "fichier": str(self.racine_motion / "renders" / f"{e['module']}.mp4")}
                clip = self._clip_motion(e, journal)
                clip["duree_source"] = float(journal.get("duree_s") or 0.0) or None
                journaux[clip["id"]] = journal
                clips.append(clip)
                clips.extend(clip.pop("_sons"))
            elif t in ("texte", "carton"):
                clip = self._texte(e, rendre)
                clip.pop("_sons", None)             # muets : même un WAV silencieux du moteur ne se pose pas
                clip.pop("sons_carte", None)
                clips.append(clip)
            elif t == "plan":
                clips.append({"piste": "V2", "sorte": "plan", "id": e["id"], "debut": e["debut"], "fin": e["fin"],
                              "fichier": str(self._angle(e["angle"], rendre)), "entree": e["debut"], "nom": e["id"]})
            elif t == "vignette":
                clips.append({"piste": "V4", "sorte": "vignette", "id": e["id"], "debut": e["debut"], "fin": e["fin"],
                              "fichier": str(self._angle(e["angle"], rendre)), "entree": e["debut"], "nom": e["id"]})
        for son in res.get("son", []):
            f = self._abs(son["fichier"])
            fin = son.get("fin")
            if fin is None:
                fin = son["debut"] + max(DUREE_MIN_SON_S, sonder(f, self.r)["duree_s"] - float(son.get("entree", 0.0)))
            musique = son["type"] == "musique"
            clips.append({"piste": "A2" if musique else "A3", "sorte": son["type"], "id": son["id"], "debut": son["debut"],
                          "fin": min(fin, self.duree), "fichier": str(f), "entree": float(son.get("entree", 0.0)),
                          "gain_db": float(son.get("gain_db", self.m["musique_gain_db"] if musique else 0.0)),
                          "fondu_entree": float(son.get("fondu_entree", 0.0)),
                          "fondu_sortie": float(son.get("fondu_sortie", 0.0)), "nom": son["id"]})
        self._geometrie(clips)
        brut = {e["id"]: e for e in elements}
        for c in clips:
            if c["sorte"] in raccords.VISUELS and c["id"] in brut:
                c["raccord"] = brut[c["id"]].get("raccord")
        plan, instants = raccords.planifier(clips, self.ips)
        for c in clips:
            if c["id"] in plan:
                c["mouvement"] = plan[c["id"]]
                c["allonge"] = self.n_raccord if plan[c["id"]]["sortie"] == "pousse" else 0
        clips.extend(self._burns(instants))
        self.poses_tues_au_raccord = self._sons_au_raccord(clips, journaux)
        return repartir(clips)

    def _sons_au_raccord(self, clips, journaux):
        """Le son des cartes refait sans les poses qui tombent pendant un raccord qui fait bouger l'écran (entrée
        glissée ou zoomée, sortie glissée, zoomée, poussée ou en burn) ni autour d'un burn posé avec son son, qui est
        prioritaire (`[montage] son_silence_avant_burn_s` et `son_silence_apres_burn_s`) : `sons.refaire_au_raccord`.
        Renvoie le nombre de poses tues."""
        from ..rendu.motion_dom import palette as P
        from .sons import refaire_au_raccord
        if not any(j.get("palette") and j.get("audio") for j in journaux.values()):
            return 0
        avance = float(self.m["burn_avance_s"])
        burns = [round(float(c["debut"]) + avance, 4) for c in clips
                 if c["sorte"] == "bruitage" and c["id"].startswith("burn-son-")]
        return refaire_au_raccord(clips, journaux, P.depuis_reglages(self.r), self.racine_motion / "audio" / "raccords",
                                  self.m["raccord_s"], self.ips, P.banque_des_reglages(self.r),
                                  float(self.m["son_passe_haut_hz"]), self.r, burns=burns,
                                  avant_burn_s=float(self.m["son_silence_avant_burn_s"]),
                                  apres_burn_s=float(self.m["son_silence_apres_burn_s"]), burn_avance_s=avance)

    def dimensions(self, fichier):
        """(largeur, hauteur) de l'image d'un média, ou None ; sondé une fois par fichier."""
        cle = str(Path(fichier).resolve())
        if not hasattr(self, "_dimensions"):
            self._dimensions = {}
        if cle not in self._dimensions:
            v = sonder(fichier, self.r)["video"] if Path(fichier).is_file() else None
            self._dimensions[cle] = (v["largeur"], v["hauteur"]) if v and v.get("largeur") and v.get("hauteur") else None
        return self._dimensions[cle]

    def rect_insert(self, fichier, marge=0.0):
        """(rect, fond) d'un insert : rect = (x, y, largeur, hauteur) normalisés du cadre, coin haut-gauche.

        Avec une marge, ou un format autre que celui du cadre (écart de plus de 2 %), le média est posé entier (contenu)
        dans 1 − 2·marge du cadre, centré, sur le fond plein : fond = True. Sinon il remplit le cadre (recadré)."""
        dims = self.dimensions(fichier)
        if not dims:
            return (0.0, 0.0, 1.0, 1.0), False
        source, cible = dims[0] / dims[1], self.largeur / self.hauteur
        if marge > 0 or abs(source / cible - 1) > 0.02:
            s = 1 - 2 * float(marge)
            w, h = s * min(1.0, source / cible), s * min(1.0, cible / source)
            return (round((1 - w) / 2, 5), round((1 - h) / 2, 5), round(w, 5), round(h, 5)), True
        w, h = (1.0, cible / source) if source < cible else (source / cible, 1.0)
        return (round((1 - w) / 2, 5), round((1 - h) / 2, 5), round(w, 5), round(h, 5)), False

    def _geometrie(self, clips):
        """Le rectangle de chaque clip visuel (`rect`) et le fond plein des inserts contenus (`fond`). Un calque de
        même taille d'image et de mêmes bornes qu'un insert contenu (son entourage, dessiné sur la capture) en prend
        la géométrie, pour tomber au même endroit."""
        def img(s):
            return int(round(s * self.ips))
        contenus = []
        for c in clips:
            if c["sorte"] in raccords.VISUELS:
                c["rect"] = (0.0, 0.0, 1.0, 1.0)
            if c["sorte"] == "insert" and c.get("fichier"):
                c["rect"], c["fond"] = self.rect_insert(c["fichier"], c.get("marge", 0.0))
                if c["fond"]:
                    contenus.append(c)
            elif c["sorte"] == "calque" and c.get("fichier") and c.get("marge"):
                c["rect"] = self.rect_insert(c["fichier"], c["marge"])[0]     # calque transparent : pas de fond
        for c in clips:
            if c["sorte"] != "calque" or not c.get("fichier") or c.get("marge"):
                continue
            for i in contenus:
                if (abs(img(i["debut"]) - img(c["debut"])) <= 1 and abs(img(i["fin"]) - img(c["fin"])) <= 1
                        and self.dimensions(i["fichier"]) == self.dimensions(c["fichier"])):
                    c["rect"], c["geometrie_de"] = i["rect"], i["id"]
                    break

    def burns_du_plan(self, instants_raccords=()):
        """Les instants des burns : bornes de partie de realisation.json et raccords `burn`, rien d'autre."""
        instants = sorted({round(float(b), 3) for b in (self.realisation or {}).get("burns", [])}
                          | {round(float(b), 3) for b in instants_raccords})
        sortie = []
        for b in instants:
            if not sortie or b - sortie[-1] >= self.m["burn_duree_s"]:
                sortie.append(b)
        return sortie

    def _burns(self, instants_raccords=()):
        """Les burns du plan (`burns_du_plan`) en mode Écran, avec le son doux du clip de burn du créateur."""
        bornes = self.burns_du_plan(instants_raccords)
        if not bornes:
            return []
        burn = chemin(self.m["burn"])
        if burn is None or not self.format["burns"]:
            self.alertes.append(f"{len(bornes)} burn(s) demandés sans clip de burn ([montage] burn) : non posés")
            return []
        if not burn.is_file():
            self.alertes.append(f"clip de burn introuvable : {burn}")
            return []
        # Un seul ffprobe pour le clip de burn, quel que soit le nombre de transitions.
        avec_audio = sonder(burn, self.r)["audio"] is not None
        sortie, fin_prec = [], -1.0
        for b in bornes:
            if b <= 0 or b >= self.duree - 0.05:
                continue
            debut = max(0.0, b - self.m["burn_avance_s"])
            if debut < fin_prec:
                continue
            fin = min(self.duree, debut + self.m["burn_duree_s"])
            sortie.append({"piste": "V5", "sorte": "burn", "id": f"burn-{b:.2f}", "debut": debut, "fin": fin,
                           "fichier": str(burn), "entree": self.m["burn_debut_s"], "nom": "burn (mode Écran)"})
            if avec_audio:
                sortie.append({"piste": "A3", "sorte": "bruitage", "id": f"burn-son-{b:.2f}", "debut": debut, "fin": fin,
                               "fichier": str(burn), "entree": self.m["burn_debut_s"], "gain_db": self.m["burn_gain_db"],
                               "nom": "son du burn"})
            fin_prec = fin
        return sortie

    # Timeline -------------------------------------------------------------------------------------------------

    def timeline(self, clips, nom):
        f = self.ips
        images = []
        for c in clips:
            if c.get("fichier") is None:
                continue
            debut, fin = int(round(c["debut"] * f)), int(round(c["fin"] * f))
            if fin <= debut:
                continue
            images.append({"piste": c["piste"], "fichier": self._rel(c["fichier"]), "debut": debut, "fin": fin,
                           "entree": int(round(c.get("entree", 0.0) * f)), "nom": c.get("nom") or c["id"],
                           "sorte": c["sorte"]})
        return {"nom": nom, "fps": fps_fraction(self.ips), "largeur": self.largeur, "hauteur": self.hauteur,
                "duree_images": int(round(self.duree * f)), "clips": images}

    # Composition ----------------------------------------------------------------------------------------------

    def composer(self, clips, sortie, final=False, fenetre=None, punch=True):
        """Compose l'image et le son des clips dans `sortie`, puis normalise la sonie. `fenetre` = (début, fin) en s."""
        a, b = fenetre or (0.0, self.duree)
        duree = b - a
        H = self.hauteur if final else min(self.m["hauteur_apercu"], self.hauteur)
        W = int(round(self.largeur * H / self.hauteur / 2)) * 2
        ips = self.ips
        entrees, graphe, k = [], [], 0
        base = next((c for c in clips if c["sorte"] == "camera"), None)
        if base is not None:
            entrees += ["-ss", f"{a:.4f}", "-t", f"{duree + 0.5:.4f}", "-i", base["fichier"]]
            duo = self.doc.get("camera", {}).get("disposition") == "duo"
            zoom = self._punch(a, b) if punch and not duo else "1"
            graphe.append(f"[{k}:v]fps={ips},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,"
                          + (f"zoompan=z='{zoom}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={ips},"
                             if zoom != "1" else "")
                          + f"setpts=PTS-STARTPTS,format=yuv420p[c{k}]")
        else:
            graphe.append(f"color=c=black:s={W}x{H}:r={ips}:d={duree:.4f},format=yuv420p[c{k}]")
            entrees += ["-f", "lavfi", "-t", "0.04", "-i", "anullsrc=r=48000:cl=mono"]
        courant = f"c{k}"
        k += 1
        textes = []
        burns = []
        for c in sorted((c for c in clips if c["piste"].startswith("V") and c["sorte"] != "camera"),
                        key=lambda c: (c.get("couche", int(c["piste"][1:])), int(c["piste"][1:]), c["debut"])):
            d, f = max(c["debut"], a), min(c["fin"] + c.get("allonge", 0) / ips, b)
            if f - d < 0.5 / ips:
                continue
            if c["sorte"] == "burn":
                burns.append((c, d, f))
                continue
            if c.get("fichier") is None:
                textes.append((c, d, f))
                continue
            t0, t1 = d - a, f - a
            vitesse = c.get("vitesse", 1.0)
            entree = c.get("entree", 0.0) + (d - c["debut"]) * vitesse
            if c.get("image"):
                entrees += ["-loop", "1", "-framerate", str(ips), "-t", f"{t1 - t0 + 0.2:.4f}", "-i", c["fichier"]]
            else:
                entrees += ["-ss", f"{entree:.4f}", "-t", f"{(t1 - t0) * vitesse + 0.3:.4f}", "-i", c["fichier"]]
            graphe.append(f"[{k}:v]{self._filtre_clip(c, W, H, t1 - t0, vitesse, d - c['debut'], c['fin'] - c['debut'])},"
                          f"setpts=PTS-STARTPTS+{t0:.4f}/TB[e{k}]")
            if c["sorte"] == "vignette":
                larg = int(W * VIGNETTE_LARGEUR / 2) * 2
                x, y = f"{W - larg - int(W * VIGNETTE_MARGE)}", f"{int(W * VIGNETTE_MARGE)}"
            else:
                # glisse et pousse des raccords (le zoom d'entrée, lui, n'est posé que dans Palmier)
                x, y = raccords.expression_glisse(c.get("mouvement"), c["debut"] - a,
                                                  c["fin"] + c.get("allonge", 0) / ips - a, ips, self.n_raccord, W), "0"
            graphe.append(f"[{courant}][e{k}]overlay=x='{x}':y={y}:eof_action=repeat:"
                          f"enable='between(t,{t0:.4f},{t1 - 0.5 / ips:.4f})'[c{k}]")
            courant = f"c{k}"
            k += 1
        for i, (c, d, f) in enumerate(textes):     # pas d'entrée ffmpeg : k reste l'indice de la prochaine entrée
            police = police_des_textes(self.m["police"])
            fichier_texte = self.cache / "textes" / f"{c['id']}.txt"
            fichier_texte.parent.mkdir(parents=True, exist_ok=True)
            fichier_texte.write_text(c["texte"], encoding="utf-8")
            from ..rendu.motion_dom import gabarits
            taille = gabarits.taille_texte(W, H, carton=(c["sorte"] == "carton"))
            y = "(h-text_h)/2" if c["sorte"] == "carton" else f"h*0.833"
            fond = (f"drawbox=x=0:y=0:w=iw:h=ih:color=black:t=fill:enable='between(t,{d - a:.4f},{f - a:.4f})',"
                    if c["sorte"] == "carton" else "")
            police_opt = f"fontfile='{_echapper(police.as_posix())}':" if police and police.is_file() else ""
            graphe.append(f"[{courant}]{fond}drawtext={police_opt}textfile='{_echapper(Path(fichier_texte).as_posix())}':"
                          f"fontsize={taille}:fontcolor=white:shadowcolor=black@0.5:shadowy=2:x=(w-text_w)/2:y={y}:"
                          f"enable='between(t,{d - a:.4f},{f - a:.4f})'[ct{i}]")
            courant = f"ct{i}"
        if burns:
            for c, d, f in burns:
                entrees += ["-ss", f"{c['entree']:.4f}", "-t", f"{f - d + 0.1:.4f}", "-i", c["fichier"]]
            graphe.append(f"color=c=black:s={W}x{H}:r={ips}:d={duree:.4f},format=gbrp[bn0]")
            premier = k
            for i, (c, d, f) in enumerate(burns):
                graphe.append(f"[{premier + i}:v]fps={ips},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                              f"setsar=1,format=gbrp,setpts=PTS-STARTPTS+{d - a:.4f}/TB[bb{i}]")
                graphe.append(f"[bn{i}][bb{i}]overlay=eof_action=pass[bn{i + 1}]")
            k += len(burns)
            graphe.append(f"[{courant}]format=gbrp[cg];[cg][bn{len(burns)}]blend=all_mode=screen,format=yuv420p[cburn]")
            courant = "cburn"
            k += 1
        graphe.append(f"[{courant}]format=yuv420p[v]")
        # son
        sons = [c for c in clips if c["piste"].startswith("A")]
        etiquettes = []
        for c in sorted(sons, key=lambda c: (int(c["piste"][1:]), c["debut"])):
            d, f = max(c["debut"], a), min(c["fin"], b)
            if f - d < DUREE_MIN_SON_S:
                continue
            entree = c.get("entree", 0.0) + (d - c["debut"])
            entrees += ["-ss", f"{entree:.4f}", "-t", f"{f - d:.4f}", "-i", c["fichier"]]
            filtre = f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={c.get('gain_db', 0.0)}dB"
            if c.get("fondu_entree") and d == c["debut"]:
                filtre += f",afade=t=in:d={c['fondu_entree']}"
            if c.get("fondu_sortie") and f == c["fin"]:
                filtre += f",afade=t=out:st={max(0.0, f - d - c['fondu_sortie']):.3f}:d={c['fondu_sortie']}"
            filtre += f",adelay={int(round((d - a) * 1000))}:all=1[s{k}]"
            graphe.append(filtre)
            etiquettes.append(f"[s{k}]")
            k += 1
        if not etiquettes:
            graphe.append(f"anullsrc=r=48000:cl=stereo,atrim=duration={duree:.4f}[a]")
        else:
            graphe.append("".join(etiquettes) + f"amix=inputs={len(etiquettes)}:normalize=0:duration=longest,"
                          f"apad=whole_dur={duree:.4f},atrim=duration={duree:.4f}[a]")
        sortie = Path(sortie)
        sortie.parent.mkdir(parents=True, exist_ok=True)
        script = sortie.with_suffix(".filtre.txt")
        script.write_text(";\n".join(graphe), encoding="utf-8")
        brut = sortie.with_suffix(".brut.mp4")
        commande = ["ffmpeg", "-y", *entrees, option_filtre(), str(script), "-map", "[v]", "-map", "[a]",
                    *encodeur(final, self.r), "-r", str(ips), "-c:a", "aac", "-b:a", "320k",
                    "-t", f"{duree:.4f}", str(brut)]
        norme = sortie.with_suffix(".norme.mp4")
        ouverture = self.doc.get("ouverture") if fenetre is None else None
        temporaires = [brut, norme]
        # un aperçu d'épisode pèse plusieurs Go : chaque fichier intermédiaire part dès qu'il a servi, et tous en cas
        # d'échec, pour ne jamais garder plus de deux copies sur le disque
        try:
            with verrou_lourd(self.r):
                executer(commande, self.r)
                normaliser(brut, norme, self.r)
                brut.unlink(missing_ok=True)
                total = duree
                if ouverture:
                    colle, total = self._coller_ouverture(ouverture, norme, sortie, W, H, final, duree, temporaires)
                    norme.unlink(missing_ok=True)
                    norme = colle
                # la normalisation réencode le son, qui peut dépasser l'image de quelques paquets : on recoupe à la durée
                executer(["ffmpeg", "-y", "-i", str(norme), "-c", "copy", "-t", f"{total:.4f}", "-movflags", "+faststart",
                          str(sortie)], self.r)
        finally:
            for f in temporaires:
                f.unlink(missing_ok=True)
        return mesurer_sonie(sortie, self.r)

    def _coller_ouverture(self, ouverture, corps, sortie, W, H, final, duree, temporaires):
        """Colle l'ouverture devant le corps déjà normalisé. L'ouverture est encodée comme le corps (taille, cadence,
        encodeur, son stéréo 48 kHz) puis normalisée à part, à la même cible : la jonction se fait sans réencoder le corps
        et chaque partie garde sa sonie. Renvoie (fichier collé, durée totale)."""
        ips = self.ips
        brute = sortie.with_suffix(".ouverture.brut.mp4")
        normee = sortie.with_suffix(".ouverture.mp4")
        liste = sortie.with_suffix(".concat.txt")
        colle = sortie.with_suffix(".colle.mp4")
        temporaires += [brute, normee, liste, colle]
        source = self.projet.chemin(ouverture["fichier"])
        # image et son coupés au même nombre d'images : le collage décale le corps de la durée du fichier, qui doit
        # être celle de l'image (un son AAC plus long laisserait l'image figée à la jonction)
        n = max(1, int(round(sonder(source, self.r)["duree_s"] * ips)))
        fin = n / ips
        executer(["ffmpeg", "-y", "-i", str(source),
                  "-vf", f"fps={ips},scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,"
                         "setsar=1,format=yuv420p,tpad=stop_mode=clone:stop=-1",
                  "-af", f"aresample=48000,apad,atrim=end={fin:.6f}", "-ac", "2", "-frames:v", str(n),
                  *encodeur(final, self.r), "-r", str(ips), "-c:a", "aac", "-b:a", "320k", "-t", f"{fin:.6f}",
                  str(brute)], self.r)
        normaliser(brute, normee, self.r)
        brute.unlink(missing_ok=True)
        # loudnorm allonge le son d'environ 0,1 s : on recoupe à la durée de l'image avant de coller
        coupee = sortie.with_suffix(".ouverture.coupee.mp4")
        temporaires.append(coupee)
        executer(["ffmpeg", "-y", "-i", str(normee), "-c", "copy", "-t", f"{fin:.6f}", str(coupee)], self.r)
        normee = coupee
        d_ouv = sonder(normee, self.r)["duree_s"]
        self._duree_ouverture = d_ouv
        liste.write_text(f"file '{normee.name}'\nfile '{corps.name}'\n", encoding="utf-8")
        executer(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(liste), "-c", "copy", str(colle)], self.r)
        return colle, d_ouv + duree

    def _filtre_clip(self, c, W, H, duree, vitesse, decalage, duree_totale):
        """Le filtre d'un clip posé : plein cadre (insert, plan), contenu avec marge (image), calque, vignette."""
        ips = self.ips
        if c["sorte"] == "vignette":
            larg = int(W * VIGNETTE_LARGEUR / 2) * 2
            haut = int(larg * H / W / 2) * 2
            bord = max(2, int(VIGNETTE_BORDURE_PX * H / 1080))
            return (f"fps={ips},scale={larg - 2 * bord}:{haut - 2 * bord}:force_original_aspect_ratio=increase,"
                    f"crop={larg - 2 * bord}:{haut - 2 * bord},pad={larg}:{haut}:{bord}:{bord}:color=white,setsar=1,format=yuva420p")
        rect = c.get("rect") or (0.0, 0.0, 1.0, 1.0)
        if c.get("alpha"):
            if tuple(rect) != (0.0, 0.0, 1.0, 1.0):     # calque posé à la géométrie de sa capture
                rw, rh = max(2, int(round(rect[2] * W / 2)) * 2), max(2, int(round(rect[3] * H / 2)) * 2)
                return (f"fps={ips},format=rgba,scale={rw}:{rh},pad={W}:{H}:{int(round(rect[0] * W))}:"
                        f"{int(round(rect[1] * H))}:color=0x00000000,setsar=1,format=yuva420p")
            return f"fps={ips},scale={W}:{H},setsar=1,format=yuva420p"
        vit = f"setpts=(PTS-STARTPTS)/{vitesse}," if vitesse != 1.0 else ""
        z0, z1 = (c.get("zoom") or [1.0, 1.0])
        if c.get("image") or c.get("fond"):
            # contenu entier dans son rectangle, sur le fond plein : jamais étiré, jamais la caméra derrière
            iw = min(W, max(2, int(round(rect[2] * W / 2)) * 2))
            ih = min(H, max(2, int(round(rect[3] * H / 2)) * 2))
            fond = "0x" + str(self.m["fond_plein"]).lstrip("#")
            base = (f"{vit}fps={ips},scale={iw}:{ih}:force_original_aspect_ratio=decrease,"
                    f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color={fond},setsar=1")
        else:
            base = (f"{vit}fps={ips},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1")
        if (z0, z1) != (1.0, 1.0):
            n = max(1.0, duree_totale * ips)
            k0 = decalage * ips
            base += (f",zoompan=z='{z0}+({z1}-{z0})*(in+{k0:.1f})/{n:.1f}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
                     f"d=1:s={W}x{H}:fps={ips}")
        return base + ",format=yuv420p"

    def _punch(self, a, b):
        """Le zoom de la caméra : cadrage alterné aux jointures du dérush (recette punch-in-motive), multiplié par les
        zooms d'appui de realisation.json (1 → échelle sur leur plage, retour au cadrage après)."""
        actif = self.doc.get("camera", {}).get("punch_in", self.format["punch_in"])
        termes = []
        if actif:
            jointures = [j for j in self.derush.jointures() if 0 < j < self.duree]
            bornes = [0.0] + jointures + [self.duree]
            for i in range(1, len(bornes) - 1, 2):
                d, f = max(bornes[i], a) - a, min(bornes[i + 1], b) - a
                if f > d:
                    termes.append(f"between(in,{int(round(d * self.ips))},{int(round(f * self.ips)) - 1})")
        punch = f"(1+{self.m['punch_zoom'] - 1:.4f}*({'+'.join(termes)}))" if termes else ""
        appuis = []
        for zs, ze, e in RE.zooms(self.realisation):
            d, f = max(zs, a) - a, min(ze, b) - a
            if f <= d:
                continue
            k0, k1 = int(round((zs - a) * self.ips)), int(round((ze - a) * self.ips))
            appuis.append(f"{e - 1:.4f}*clip((in-{k0})/{max(1, k1 - k0)},0,1)*between(in,{int(round(d * self.ips))},"
                          f"{int(round(f * self.ips)) - 1})")
        appui = f"(1+{'+'.join(appuis)})" if appuis else ""
        if not punch and not appui:
            return "1"
        return "*".join(x for x in (punch, appui) if x)

    # Le tout -------------------------------------------------------------------------------------------------

    def assembler(self, final=False, rendre=True, variantes=False):
        """Vérifie le plan, pose les clips, écrit la timeline, compose l'aperçu (ou le final). Renvoie le rapport."""
        res, erreurs, alertes = self.verifier()
        if erreurs:
            raise S.ScenesInvalides("scenes.json refusé :\n  " + "\n  ".join(erreurs))
        self.alertes = list(alertes)
        clips = self.clips(res, rendre)
        nom = Path(self.passage).name
        ecrire_json(self.dossier / "timeline.json", self.timeline(clips, f"{self.projet.projet()['titre']} · {nom}"))
        rapport = {"passage": self.passage, "format": self.doc["format"], "ips": self.ips, "largeur": self.largeur,
                   "hauteur": self.hauteur, "duree_voix_s": round(self.duree, 3),
                   "clips": len(clips), "inserts": sum(c["piste"] == "V3" for c in clips),
                   "calques": sum(c["piste"] == "V4" for c in clips), "burns": sum(c["sorte"] == "burn" for c in clips),
                   "textes": {c["id"]: c.get("moteur") for c in clips if c["sorte"] in ("texte", "carton")},
                   "rendu": None, "variantes": []}
        if rendre:
            fichier = self.dossier / ("final.mp4" if final else "apercu.mp4")
            mesure = self.composer(clips, fichier, final)
            rapport["rendu"] = {"fichier": self._rel(fichier), "sonie": mesure}
            if self.doc.get("ouverture"):
                # les timecodes d'une revue de cet aperçu sont décalés d'autant par rapport à l'horloge de la voix
                rapport["ouverture_s"] = round(self.duree_ouverture, 3)
            if variantes:
                rapport["variantes"] = self._variantes(res)
        rapport["alertes"] = self.alertes
        ecrire_json(self.dossier / "rapport.json", rapport)
        return rapport

    def _variantes(self, res):
        sortie = []
        for p in S.passages(res).values():
            if len(p.get("propositions", {})) < 2:
                continue
            a, b = max(0.0, p["debut"] - 0.75), min(self.duree, p["fin"] + 0.75)
            for lettre in sorted(p["propositions"]):
                clips = self.clips(res, True, {p["id"]: lettre})
                fichier = self.dossier / "variantes" / f"{p['id']}-{lettre}.mp4"
                self.composer(clips, fichier, False, (a, b))
                sortie.append(self._rel(fichier))
        return sortie


def _echapper(texte):
    return texte.replace("\\", "\\\\").replace("'", "\\'").replace(":", "\\:")


def repartir(clips):
    """Un clip par piste à la fois : un clip qui en chevauche un autre passe sur la première piste libre au-dessus de
    toutes les pistes de base de son type (V6, V7… ou A4, A5…), pour que l'export XML reste lisible."""
    base_max = {}
    for c in clips:
        base_max[c["piste"][0]] = max(base_max.get(c["piste"][0], 0), int(c["piste"][1:]))
    fin_piste, sortie = {}, []
    for c in sorted(clips, key=lambda c: (c["piste"][0], int(c["piste"][1:]), c["debut"])):
        c = dict(c, couche=int(c["piste"][1:]))
        piste = c["piste"]
        if fin_piste.get(piste, -1.0) > c["debut"] + 1e-6:
            n = base_max[piste[0]] + 1
            while fin_piste.get(f"{piste[0]}{n}", -1.0) > c["debut"] + 1e-6:
                n += 1
            c = dict(c, piste=f"{piste[0]}{n}")
        fin_piste[c["piste"]] = max(fin_piste.get(c["piste"], -1.0), c["fin"])
        sortie.append(c)
    return sortie


def copier_scenes(precedent, suivant):
    """Copie le plan d'un passage vers le suivant (nouvelle version), sans les sorties."""
    Path(suivant).mkdir(parents=True, exist_ok=True)
    shutil.copy(Path(precedent) / "scenes.json", Path(suivant) / "scenes.json")


__all__ = ["Assemblage", "ErreurAssemblage", "repartir", "fps_fraction", "copier_scenes"]
