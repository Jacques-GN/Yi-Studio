"""Dérush M5 : la méthode qui a fait ses preuves sur la machine à Shorts (6 et 7 novembre 2026), dans le kit.

1. Les rushes sont posés bout à bout sur une timeline « brut » de Palmier Pro, qui les transcrit. Sa transcription garde
   les « euh », les mots doublés et les faux départs que whisper fusionne ou efface : l'assistant juge les retraits
   sur ce texte (`retraits.json`, comme en M4), le créateur les valide sur sa carte.
2. Le kit lit aussi le rush avec whisper (gratuit, sur l'ordinateur) : Palmier saute parfois une phrase redite, et
   ce qu'une seule des deux lectures a entendu n'est jamais coupé sans retrait.
3. La finition (`passage._finir_m5`, `forme_onde`) est faite par le kit : les retraits coupés au creux d'énergie le
   plus proche, puis tout ce qu'aucune lecture n'a pris pour un mot (fragments, souffles, bruits), puis zéro silence
   sur la forme d'onde, respirations comprises. `remove_words` et `remove_silence` de Palmier ne servent pas : ils
   retirent aussi le blanc qui suit un retrait, avec la phrase que Palmier n'a pas transcrite.
4. La porte relit la voix livrée avec Palmier.

Le kit ne copie aucun code de Palmier (GPL-3.0) : il appelle seulement ses outils MCP. La transcription de Palmier
consomme des crédits de son compte quand il en a (environ un crédit pour deux minutes de son) ; sinon Palmier
transcrit sur l'ordinateur, gratuitement.
"""
import json
import unicodedata
from pathlib import Path

from ..projet import ecrire_json
from ..montage.palmier_mcp import Client, ErreurPalmier, PalmierIndisponible

MANIFESTE = "travail/palmier.json"
FIN_MOT_MAX_S = 1.2        # Palmier ne donne que le début d'un mot : il court jusqu'au suivant, au plus 1,2 s


class DerushPalmier:
    """Le projet Palmier d'un passage de dérush : sa timeline brute, sa transcription et ses finitions."""

    def __init__(self, passage, client=None):
        self.passage = passage
        self.c = client or Client()
        fiche = passage.dossier / MANIFESTE
        self.m = json.loads(fiche.read_text(encoding="utf-8")) if fiche.is_file() else {}
        if self.m.get("projet"):
            self.c.projet = self.m["projet"]

    @staticmethod
    def disponible(client=None):
        """Palmier Pro répond et son compte est lisible (l'app est ouverte)."""
        try:
            (client or Client()).ouvrir()
            return True
        except PalmierIndisponible:
            return False

    def _ecrire(self):
        ecrire_json(self.passage.dossier / MANIFESTE, self.m)

    # ------------------------------------------------------------------ timeline brute

    def preparer(self, rushes, ips):
        """Crée le projet du passage et sa timeline brute : les rushes bout à bout, dans l'ordre."""
        c = self.c.ouvrir()
        titre = self.passage.projet.projet().get("titre") or self.passage.projet.racine.name
        nom = unicodedata.normalize("NFC", f"{titre} · dérush v{self.passage.version()}")
        projets = (c.appeler("manage_project", action="list") or {}).get("projects", [])
        deja = [p for p in projets if unicodedata.normalize("NFC", p.get("name", "")) == nom]
        if deja:                 # un passage repris (analyse relancée) garde son projet
            pid = deja[0]["id"]
            c.appeler("manage_project", action="open", id=pid)
        else:
            rep = c.appeler("manage_project", action="create", name=nom, fps=ips, aspectRatio="16:9", quality="1080p")
            pid = rep.get("id") or rep.get("projectId") or (rep.get("project") or {}).get("id")
        c.projet = pid
        tl = c.appeler("create_timeline", name="brut")
        tl = tl["timelineId"] if isinstance(tl, dict) else tl
        medias, debut = {}, 0
        for k, rush in enumerate(rushes):
            ref = c.appeler("import_media", source={"path": str(self.passage.projet.chemin(rush["chemin"]))})
            ref = ref["mediaRef"] if isinstance(ref, dict) else ref
            medias[ref] = k
            c.appeler("add_clips", timelineId=tl, entries=[{"mediaRef": ref, "startFrame": debut}])
            debut = int(c.appeler("get_timeline", timelineId=tl).get("totalFrames") or 0)
        self.m = {"projet": pid, "brut": tl, "ips": ips, "medias": medias, "finitions": []}
        self._ecrire()

    def _clips(self, tl):
        """Les clips vidéo de la piste 0, avec leur rush et leurs bornes dans le rush (secondes)."""
        t = self.c.appeler("get_timeline", timelineId=tl)
        ips = float(t.get("fps") or self.m["ips"])
        pistes = [p for p in t.get("tracks", []) if p.get("type") == "video"] or t.get("tracks", [])
        clips = []
        for clip in sorted(pistes[0].get("clips", []) if pistes else [], key=lambda x: x["frames"][0]):
            a, b = clip["frames"]
            ts = clip.get("trimStartFrame", 0)
            clips.append({"rush": self.m["medias"][clip["mediaRef"]], "a": a, "b": b,
                          "debut": ts / ips, "fin": (ts + b - a) / ips})
        return clips, ips

    # ------------------------------------------------------------------ transcription

    def _pages(self, tl, **args):
        pages, start = [], None
        while True:
            a = dict(args, timelineId=tl)
            if start is not None:
                a["startFrame"] = start
            r = self.c.appeler("get_transcript", **a)
            pages.append(r)
            start = r.get("nextStartFrame") if isinstance(r, dict) else None
            if not start:
                return pages

    def transcrire(self):
        """Les mots de la timeline brute, rush par rush, au format canonique (temps du rush).

        Chaque mot garde son indice Palmier (`palmier`) : c'est lui que reçoit `remove_words`."""
        pages = self._pages(self.m["brut"])
        self.m["source"] = next((p.get("transcriptionSource") for p in pages if isinstance(p, dict)), None)
        self._ecrire()
        clips, ips = self._clips(self.m["brut"])
        par_rush = {}
        for page in pages:
            for clip in page.get("clips", []):
                mots = clip.get("words", [])
                for n, (indice, texte, image) in enumerate(mots):
                    porteur = next((x for x in clips if x["a"] <= image < x["b"]), None)
                    if porteur is None:
                        continue
                    debut = porteur["debut"] + (image - porteur["a"]) / ips
                    suivant = mots[n + 1][2] if n + 1 < len(mots) else porteur["b"]
                    fin = porteur["debut"] + (min(suivant, porteur["b"]) - porteur["a"]) / ips
                    par_rush.setdefault(porteur["rush"], []).append(
                        {"text": texte, "type": "word", "start": round(debut, 3),
                         "end": round(min(fin, debut + FIN_MOT_MAX_S), 3), "palmier": int(indice)})
        for liste in par_rush.values():   # pages qui se recouvrent : un indice une seule fois
            vus, propres = set(), []
            for w in sorted(liste, key=lambda w: w["palmier"]):
                if w["palmier"] not in vus:
                    vus.add(w["palmier"])
                    propres.append(w)
            liste[:] = propres
        return par_rush

    # ------------------------------------------------------------------ contrôle

    def lire(self, voix):
        """La transcription Palmier d'un son livré (voix.wav), sur sa propre horloge, au format canonique."""
        c = self.c.ouvrir()
        tl = c.appeler("create_timeline", name=f"contrôle {Path(voix).parent.name}")
        tl = tl["timelineId"] if isinstance(tl, dict) else tl
        ref = c.appeler("import_media", source={"path": str(Path(voix).resolve())})
        ref = ref["mediaRef"] if isinstance(ref, dict) else ref
        c.appeler("add_clips", timelineId=tl, entries=[{"mediaRef": ref, "startFrame": 0}])
        ips = float(c.appeler("get_timeline", timelineId=tl).get("fps") or self.m["ips"])
        mots = []
        for page in self._pages(tl):
            for clip in page.get("clips", []):
                rangs = clip.get("words", [])
                fin_clip = (clip.get("frames") or [0, None])[1]
                for n, (_, texte, image) in enumerate(rangs):
                    suivant = rangs[n + 1][2] if n + 1 < len(rangs) else (fin_clip or image + int(0.5 * ips))
                    debut = image / ips
                    mots.append({"text": texte, "type": "word", "start": round(debut, 3),
                                 "end": round(min(suivant / ips, debut + FIN_MOT_MAX_S), 3)})
        mots.sort(key=lambda w: w["start"])
        return {"words": mots, "text": " ".join(w["text"] for w in mots), "language_code": "fr", "service": "palmier"}


def _plages(indices):  # gardé pour une retouche manuelle dans Palmier (remove_words)
    """Indices Palmier → éléments de `remove_words` : un indice seul ou une plage [début, fin] inclusive."""
    plages = []
    for i in sorted(set(indices)):
        if plages and plages[-1][1] == i - 1:
            plages[-1][1] = i
        else:
            plages.append([i, i])
    return [a if a == b else [a, b] for a, b in plages]


__all__ = ["DerushPalmier", "MANIFESTE"]
