"""Export de la timeline en XML Final Cut Pro 7 (xmeml v5), que lisent les outils de montage courants.

L'outil de montage de ton choix importe ce fichier directement (ou après conversion pour Final Cut Pro récent). La
timeline est celle qu'écrit l'assembleur (`timeline.json`) : bornes en images entières, convention [debut, fin) :

    {"nom": "…", "fps": {"num": 30, "den": 1}, "largeur": 1920, "hauteur": 1080, "duree_images": 1800,
     "clips": [{"piste": "V1", "fichier": "etapes/derush/v1/derush.mp4", "debut": 0, "fin": 1800, "entree": 0, "nom": "Caméra"}]}

Toute piste Vn ou An est acceptée ; `entree` est la première image utilisée dans la source. Un chemin relatif est résolu
depuis le dossier vidéo. Chaque source est sondée (durée, image, canaux) ; un fichier absent est estimé, avec un
avertissement. Sous WSL, l'outil de montage tourne sous Windows : les chemins des sources sont écrits pour lui
(/mnt/c/… devient C:/…).

Limites, écrites exprès et à vérifier après import : coupes sèches seulement (ni effets, ni opacité, ni mouvement, ni
transitions, ni niveaux audio : le cadrage alterné et le mode Écran des burns sont à reposer) ; toutes les sources sont
déclarées à la cadence de la séquence, et une source à une autre cadence est signalée ; une image fixe reçoit une durée
source longue ; un son stéréo occupe une seule piste.
"""
import re
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape

from ..media import ErreurMedia, sonder
from ..systeme import WINDOWS, chemin_windows

IMAGES = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".psd", ".webp", ".bmp"}
SONS = {".wav", ".aif", ".aiff", ".mp3", ".m4a", ".aac", ".flac"}
DUREE_IMAGE_FIXE = 18000


class TimelineInvalide(ValueError):
    pass


def fps_de(valeur):
    if isinstance(valeur, (int, float)):
        return float(valeur), round(valeur), False
    num, den = int(valeur["num"]), int(valeur.get("den", 1))
    return num / den, round(num / den), den == 1001


class Generateur:
    def __init__(self, doc, racine, sonde=True, reglages=None):
        self.doc, self.racine, self.sonde, self.reglages = doc, Path(racine), sonde, reglages
        self.fps, self.timebase, self.ntsc = fps_de(doc.get("fps", 30))
        self.largeur, self.hauteur = int(doc.get("largeur", 1920)), int(doc.get("hauteur", 1080))
        self.fichiers, self.infos, self.avertissements = {}, {}, []
        self.n_clip = 0
        self.uncs = 0   # sources rangées dans Ubuntu, que Windows lit par le réseau

    def rate(self):
        return f"<rate><timebase>{self.timebase}</timebase><ntsc>{'TRUE' if self.ntsc else 'FALSE'}</ntsc></rate>"

    def info(self, chemin, besoin_images):
        if chemin in self.infos:
            return self.infos[chemin]
        ext = chemin.suffix.lower()
        info = {"image": ext in IMAGES, "video": ext not in SONS, "audio": ext not in IMAGES,
                "largeur": self.largeur, "hauteur": self.hauteur, "canaux": 2, "taux": 48000, "duree": besoin_images}
        sonde = None
        if self.sonde and chemin.exists():
            try:
                sonde = sonder(chemin, self.reglages)
            except ErreurMedia:
                self.avertissements.append(f"source illisible, durée estimée : {chemin}")
        elif not chemin.exists():
            self.avertissements.append(f"source absente, durée estimée : {chemin}")
        if sonde is not None:
            v, a = sonde["video"], sonde["audio"]
            info["video"], info["audio"] = v is not None or info["image"], a is not None
            if v:
                info["largeur"], info["hauteur"] = int(v["largeur"] or self.largeur), int(v["hauteur"] or self.hauteur)
                if not info["image"] and v["ips"] and abs(v["ips"] - self.fps) > 0.01:
                    self.avertissements.append(f"cadence source {v['ips']:.3f} ≠ séquence {self.fps:.3f} : {chemin.name}")
            if a:
                info["canaux"], info["taux"] = int(a["canaux"] or 2), int(a["frequence_hz"] or 48000)
            if sonde["duree_s"] and not info["image"]:
                info["duree"] = max(round(sonde["duree_s"] * self.fps), 1)
        if info["image"]:
            info["duree"] = DUREE_IMAGE_FIXE
        self.infos[chemin] = info
        return info

    def fichier(self, chemin, besoin_images):
        cle = str(chemin)
        if cle in self.fichiers:
            return f'<file id="{self.fichiers[cle]}"/>'
        fid = f"file-{len(self.fichiers) + 1}"
        self.fichiers[cle] = fid
        i = self.info(chemin, besoin_images)
        media = ""
        if i["video"]:
            media += (f"<video><samplecharacteristics><width>{i['largeur']}</width>"
                      f"<height>{i['hauteur']}</height></samplecharacteristics></video>")
        if i["audio"]:
            media += (f"<audio><samplecharacteristics><depth>24</depth><samplerate>{i['taux']}</samplerate>"
                      f"</samplecharacteristics><channelcount>{i['canaux']}</channelcount></audio>")
        return (f'<file id="{fid}"><name>{escape(chemin.name)}</name>'
                f"<pathurl>{escape(self.url(chemin))}</pathurl>{self.rate()}"
                f"<duration>{i['duree']}</duration><media>{media}</media></file>")

    def url(self, chemin):
        """L'adresse du fichier pour l'outil de montage : file://localhost/C:/… sous Windows (et sous WSL, où l'outil tourne
        sous Windows), file://localhost/<chemin> ailleurs."""
        windows = Path(chemin).as_posix() if WINDOWS else chemin_windows(chemin)
        if windows is None:
            return f"file://localhost{quote(str(chemin))}"
        if windows.startswith("//"):
            self.uncs += 1
            return "file:" + quote(windows, safe="/")
        return "file://localhost/" + quote(windows, safe="/:")

    def clip(self, c, audio):
        self.n_clip += 1
        chemin = Path(c["fichier"])
        chemin = chemin if chemin.is_absolute() else (self.racine / chemin).resolve()
        debut, fin, entree = int(c["debut"]), int(c["fin"]), int(c.get("entree", 0))
        if chemin.suffix.lower() in IMAGES:
            entree = 0
        info = self.info(chemin, entree + fin - debut)
        if not info["image"] and entree + fin - debut > info["duree"]:
            self.avertissements.append(f"clip {c.get('nom', chemin.name)} dépasse la durée de sa source "
                                       f"({entree + fin - debut} > {info['duree']} images)")
        piste_source = ("<sourcetrack><mediatype>audio</mediatype><trackindex>1</trackindex></sourcetrack>"
                        if audio else "")
        return (f'<clipitem id="clipitem-{self.n_clip}"><name>{escape(str(c.get("nom") or chemin.name))}</name>'
                f"<enabled>TRUE</enabled><duration>{info['duree']}</duration>{self.rate()}"
                f"<start>{debut}</start><end>{fin}</end><in>{entree}</in><out>{entree + fin - debut}</out>"
                f"{self.fichier(chemin, entree + fin - debut)}{piste_source}</clipitem>")

    def generer(self):
        clips = self.doc.get("clips") or []
        pistes = {}
        for i, c in enumerate(clips):
            piste = str(c.get("piste", ""))
            if not re.fullmatch(r"[VA][1-9][0-9]?", piste):
                raise TimelineInvalide(f"clip {i} : piste « {piste} » invalide (V1, V2, A1…)")
            for champ in ("debut", "fin", "fichier"):
                if champ not in c:
                    raise TimelineInvalide(f"clip {i} : champ « {champ} » absent")
            if int(c["fin"]) <= int(c["debut"]):
                raise TimelineInvalide(f"clip {i} : fin ≤ début")
            pistes.setdefault(piste, []).append(c)
        for piste, liste in pistes.items():
            liste.sort(key=lambda c: int(c["debut"]))
            for c1, c2 in zip(liste, liste[1:]):
                if int(c2["debut"]) < int(c1["fin"]):
                    raise TimelineInvalide(f"piste {piste} : chevauchement à l'image {c2['debut']}")
        duree = int(self.doc.get("duree_images") or max((int(c["fin"]) for c in clips), default=0))

        def pistes_de(type_):
            nums = sorted(int(p[1:]) for p in pistes if p[0] == type_)
            out = []
            for n in range(1, (nums[-1] if nums else 0) + 1):
                contenu = "".join(self.clip(c, type_ == "A") for c in pistes.get(f"{type_}{n}", []))
                out.append(f"<track>{contenu}</track>")
            return "".join(out)

        v, a = pistes_de("V"), pistes_de("A")
        fmt = (f"<format><samplecharacteristics>{self.rate()}<width>{self.largeur}</width>"
               f"<height>{self.hauteur}</height><pixelaspectratio>square</pixelaspectratio>"
               f"</samplecharacteristics></format>")
        nom = escape(str(self.doc.get("nom", "Séquence")))
        return ('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n<xmeml version="5">'
                f'<sequence id="sequence-1"><name>{nom}</name><duration>{duree}</duration>{self.rate()}'
                f"<media><video>{fmt}{v}</video><audio><numOutputChannels>2</numOutputChannels>{a}</audio></media>"
                "</sequence></xmeml>\n")


def exporter(timeline, racine, sortie, sonde=True, reglages=None):
    """Écrit le XML de la timeline. Renvoie {fichier, clips, fichiers, avertissements}."""
    g = Generateur(timeline, racine, sonde, reglages)
    xml = g.generer()
    if g.uncs:
        g.avertissements.append(f"{g.uncs} source(s) rangée(s) dans Ubuntu : ton outil de montage sous Windows les lit "
                                "par \\\\wsl.localhost, plus lentement ; range ton dossier de travail sous /mnt/c "
                                "(ton disque Windows) pour qu'il les lise directement")
    sortie = Path(sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    temporaire = sortie.with_name(f".{sortie.name}.part")
    temporaire.write_text(xml, encoding="utf-8")
    temporaire.replace(sortie)
    return {"fichier": str(sortie), "clips": g.n_clip, "fichiers": len(g.fichiers), "avertissements": g.avertissements}
