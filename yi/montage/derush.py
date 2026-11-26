"""La voix dérushée, telle que la livre l'étape derush : ce que le montage prend en entrée.

Contrat du passage `etapes/derush/v<N>/` (fourni par /yi:derush) :

- `voix.wav` : la voix livrée seule, mono 48 kHz ;
- `derush.mp4` : image et voix, rendu seulement à la demande (`Derush.assurer_video`), jamais par le dérush ;
- `mots.json` : les mots au format canonique de `yi.transcription`, sur l'horloge de la sortie (`"horloge": "sortie"`) ;
- `plan.json` : `{"fondu_s", "duree_sortie_s", "segments": [{"source", "debut", "fin", "sortie_debut"}]}` ; `source` est
  relatif au dossier vidéo, `debut` et `fin` sont en temps du rush, et chaque segment après le premier recouvre le
  précédent de `fondu_s` (fondu enchaîné) ;
- `decisions.json` et `porte.json`.

Le montage ne lit que ces fichiers : il ne refait jamais le dérush.
"""
import json
from pathlib import Path

from ..contrat import ContratInvalide
from ..media import sonder
from ..transcription import mots as mots_prononces


class DerushIntrouvable(ContratInvalide):
    pass


class Derush:
    def __init__(self, projet, relatif):
        self.projet, self.relatif = projet, relatif.rstrip("/")
        self.dossier = projet.chemin(self.relatif)
        if not self.dossier.is_dir():
            raise DerushIntrouvable(f"passage du dérush introuvable : {self.relatif}")
        for nom in ("voix.wav", "mots.json"):
            if not (self.dossier / nom).is_file():
                raise DerushIntrouvable(f"{self.relatif}/{nom} manque : le dérush n'est pas livré")
        self._mots = None
        self._plan = None

    @classmethod
    def dernier(cls, projet):
        """Le dernier passage livré du dérush (version courante de l'étape derush)."""
        etat = projet.etat()["etapes"].get("derush")
        if not etat or not etat["version"]:
            raise DerushIntrouvable("aucun passage de dérush : lance d'abord /yi:derush")
        return cls(projet, f"etapes/derush/v{etat['version']}")

    @property
    def voix(self):
        return self.dossier / "voix.wav"

    @property
    def video(self):
        """`derush.mp4`, l'image et la voix du dérush, s'il existe ou s'il peut se rendre depuis les rushes (None pour
        une voix seule). Le dérush ne le rend plus : Palmier pose la caméra sur les rushes bruts, et seul le repli
        ffmpeg ou l'export XML le font rendre, par `assurer_video`."""
        f = self.dossier / "derush.mp4"
        if f.is_file():
            return f
        plan = self.plan()
        if plan.get("ips") and plan.get("segments") and all(self.projet.chemin(s["source"]).is_file()
                                                             for s in plan["segments"]):
            return f
        return None

    def rendre_plage(self, sortie, debut_s=0.0, fin_s=None, reglages=None):
        """Une plage de la sortie du dérush, image et voix, coupée dans les rushes bruts (une prise de Short)."""
        from ..derush.rendu import rendre_plage
        plan = self.plan()
        if not plan.get("ips") or not plan.get("segments"):
            raise DerushIntrouvable(f"{self.relatif}/plan.json n'a pas d'image : le dérush est une voix seule")
        tranche = ((reglages or {}).get("derush") or {}).get("tranche_s", 45.0)
        return rendre_plage(plan["segments"], self.projet.chemin, float(plan["ips"]), plan.get("fondu_s", 0.0),
                            self.voix, sortie, debut_s, fin_s, tranche, reglages)

    def assurer_video(self, reglages=None):
        """Rend `derush.mp4` en entier s'il manque (repli ffmpeg, export XML). Rend son chemin, ou None sans image."""
        f = self.video
        if f is not None and not f.is_file():
            self.rendre_plage(f, reglages=reglages)
        return f

    def relatif_de(self, nom):
        return f"{self.relatif}/{nom}"

    def canonique(self):
        if self._mots is None:
            self._mots = json.loads((self.dossier / "mots.json").read_text(encoding="utf-8"))
            horloge = self._mots.get("horloge", "sortie")
            if horloge != "sortie":
                raise ContratInvalide(f"{self.relatif}/mots.json est sur l'horloge « {horloge} », « sortie » attendue")
        return self._mots

    def mots(self):
        """Les mots prononcés, triés : [{text, start, end, ...}] sur l'horloge de la sortie."""
        return mots_prononces(self.canonique())

    def plan(self):
        if self._plan is None:
            f = self.dossier / "plan.json"
            self._plan = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {"fondu_s": 0.0, "segments": []}
        return self._plan

    def duree(self, reglages=None):
        plan = self.plan()
        if plan.get("duree_sortie_s"):
            return float(plan["duree_sortie_s"])
        return sonder(self.voix, reglages)["duree_s"]

    def jointures(self):
        """Les instants de sortie où deux segments du dérush se rejoignent (les coupes cachées dans le plan caméra)."""
        segments = self.plan().get("segments", [])
        return [round(float(s["sortie_debut"]), 4) for s in segments[1:]]

    def segments(self):
        """Les segments gardés, avec leur fin sur l'horloge de la sortie : [{source, debut, fin, sortie_debut, sortie_fin}]."""
        segments = sorted(self.plan().get("segments", []), key=lambda s: s["sortie_debut"])
        sortie = []
        for k, s in enumerate(segments):
            fin_sortie = segments[k + 1]["sortie_debut"] if k + 1 < len(segments) else s["sortie_debut"] + (s["fin"] - s["debut"])
            sortie.append({**s, "sortie_fin": fin_sortie})
        return sortie
