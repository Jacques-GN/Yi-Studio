"""Les petites commandes d'inspection que l'assistant écrivait à la main dans chaque dossier vidéo.

`mots` (mots dits entre deux instants), `autour` (scènes, passages, éléments et clips qui touchent un instant), `planche`
(images d'un rendu à des instants ou à intervalle régulier, avec leur horodatage), `energie` (niveau de la voix par
tranche de 10 ms autour d'un instant, pour poser une coupe dans un vrai silence).
"""
import array
import json
import math
import tempfile
from pathlib import Path

from ..media import executer, sonder
from ..rendu.motion_dom import assembler_planche
from ..transcription import horodatage

TRANCHE_S = 0.01


def mots_entre(mots, debut=0.0, fin=None):
    return [m for m in mots if m["start"] >= debut - 1e-6 and (fin is None or m["start"] < fin)]


def lignes_mots(mots):
    return [f"[{horodatage(m['start'])}] {str(m['text']).strip()}" for m in mots]


def autour(res, clips, instants, marge=0.0):
    """Pour chaque instant : la scène, les passages, les éléments et les clips posés qui le contiennent."""
    sortie = []
    for t in instants:
        a, b = t - marge, t + marge
        ligne = {"instant": t, "scene": None, "passages": [], "elements": [], "clips": []}
        for s in res["scenes"]:
            if s["debut"] <= t < s["fin"]:
                ligne["scene"] = {k: s.get(k) for k in ("id", "debut", "fin", "fonction", "intention", "camera")}
            for p in s.get("passages", []):
                if p["debut"] - marge <= t < p["fin"] + marge:
                    ligne["passages"].append({k: p.get(k) for k in ("id", "debut", "fin", "decision", "intention",
                                                                    "choisie", "references")})
        for e in res.get("elements", []):
            if e["debut"] <= b and (e.get("fin") or e["debut"]) >= a:
                ligne["elements"].append({k: e.get(k) for k in ("id", "type", "debut", "fin", "passage", "proposition",
                                                                "recette")})
        for c in clips:
            if c["debut"] <= b and c["fin"] >= a:
                ligne["clips"].append({k: c.get(k) for k in ("piste", "sorte", "id", "debut", "fin")})
        sortie.append(ligne)
    return sortie


def planche(rendu, sortie, instants=None, de=None, a=None, pas=1.0, colonnes=5, reglages=None):
    """Images d'un rendu à des instants donnés, ou de `de` à `a` tous les `pas` secondes, en une planche horodatée."""
    duree = sonder(rendu, reglages)["duree_s"]
    if instants is None:
        debut, fin = de or 0.0, min(a if a is not None else duree, duree)
        n = max(1, int((fin - debut) / pas) + 1)
        instants = [round(debut + k * pas, 3) for k in range(n)]
    instants = [min(max(0.0, t), max(0.0, duree - 0.05)) for t in instants]
    with tempfile.TemporaryDirectory() as tmp:
        images = []
        for k, t in enumerate(instants):
            image = Path(tmp) / f"{k:04d}.png"
            executer(["ffmpeg", "-y", "-ss", f"{t:.3f}", "-i", str(rendu), "-frames:v", "1", "-vf", "scale=480:-2",
                      str(image)], reglages)
            etiquette = Path(tmp) / f"{k:04d}-t.png"
            try:
                executer(["ffmpeg", "-y", "-i", str(image), "-vf",
                          f"drawtext=text='{horodatage(t).replace(':', chr(92) + ':')}':x=6:y=6:fontsize=18:"
                          "fontcolor=yellow:box=1:boxcolor=black@0.6", str(etiquette)], reglages)
                images.append(etiquette)
            except Exception:  # ffmpeg sans drawtext : la planche reste lisible dans l'ordre des instants
                images.append(image)
        fichier = assembler_planche(images, sortie, colonnes, reglages=reglages)
    return {"planche": str(fichier), "instants": instants}


def energie(fichier, instants, fenetre=1.0, reglages=None):
    """Niveau RMS de la voix (dBFS) par tranche de 10 ms, de `instant - fenetre` à `instant + fenetre`."""
    sortie = []
    for t in instants:
        debut = max(0.0, t - fenetre)
        with tempfile.TemporaryDirectory() as tmp:
            brut = Path(tmp) / "voix.raw"
            executer(["ffmpeg", "-y", "-ss", f"{debut:.3f}", "-t", f"{2 * fenetre:.3f}", "-i", str(fichier), "-map", "0:a:0",
                      "-ac", "1", "-ar", "16000", "-f", "s16le", str(brut)], reglages)
            echantillons = array.array("h")
            echantillons.frombytes(brut.read_bytes())
        n = int(16000 * TRANCHE_S)
        tranches = []
        for k in range(0, len(echantillons) - n + 1, n):
            bloc = echantillons[k:k + n]
            rms = math.sqrt(sum(x * x for x in bloc) / n) / 32768
            tranches.append({"t": round(debut + k / 16000, 3), "db": round(20 * math.log10(rms), 1) if rms > 0 else -120.0})
        silence = min(tranches, key=lambda x: x["db"]) if tranches else None
        sortie.append({"instant": t, "plus_calme": silence, "tranches": tranches})
    return sortie


def json_lisible(donnees):
    return json.dumps(donnees, ensure_ascii=False, indent=1)
