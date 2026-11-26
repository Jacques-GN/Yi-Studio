"""Le surlignage d'un texte cité dans une capture (champ `surligne` d'un insert image de `scenes.json`).

Le kit lit le texte de l'image avec Apple Vision (`ocr_vision.swift`, compilé une fois dans le dossier des outils du
kit, `[montage] runtime_rendu`/bin), retrouve le texte cité mot à mot (casse, accents et ponctuation ignorés, coupé sur
des mots entiers, jamais au milieu d'un mot) et rend une boîte par ligne. Un texte introuvable ne donne aucune boîte :
la pose l'annonce et ne surligne rien au hasard. La lecture d'une image est gardée en cache (empreinte du fichier).
"""
import hashlib
import json
import platform
import re
import shutil
import subprocess
from pathlib import Path

from ..reglages import charger
from .scenes import normaliser_mot

SOURCE = Path(__file__).with_name("ocr_vision.swift")


class OcrIndisponible(RuntimeError):
    """Pas d'Apple Vision ici (macOS et swiftc requis)."""


def _cle(texte):
    return re.sub(r"[^a-z0-9]", "", normaliser_mot(texte))


def binaire(reglages=None):
    r = reglages if reglages is not None else charger()
    if platform.system() != "Darwin" or shutil.which("swiftc") is None:
        raise OcrIndisponible("le surlignage lit les captures avec Apple Vision : macOS et swiftc (outils Xcode) requis")
    empreinte = hashlib.sha256(SOURCE.read_bytes()).hexdigest()[:10]
    sortie = Path(r["montage"]["runtime_rendu"]).expanduser() / "bin" / f"ocr_vision-{empreinte}"
    if not sortie.is_file():
        sortie.parent.mkdir(parents=True, exist_ok=True)
        travail = sortie.with_name(sortie.name + ".part")
        rep = subprocess.run(["swiftc", "-O", str(SOURCE), "-o", str(travail)], capture_output=True, text=True)
        if rep.returncode != 0:
            raise OcrIndisponible(f"compilation de ocr_vision.swift impossible : {rep.stderr.strip()[-300:]}")
        travail.replace(sortie)
    return sortie


def lire(image, cache, reglages=None):
    """Le texte de l'image (voir ocr_vision.swift), lu une fois puis gardé dans `cache`."""
    image = Path(image)
    empreinte = hashlib.sha256(image.read_bytes()).hexdigest()[:16]
    f = Path(cache) / f"{empreinte}.json"
    if f.is_file():
        return json.loads(f.read_text(encoding="utf-8"))
    rep = subprocess.run([str(binaire(reglages)), str(image)], capture_output=True, text=True)
    if rep.returncode != 0:
        raise OcrIndisponible(f"lecture de {image.name} impossible : {rep.stderr.strip()[-300:]}")
    donnees = json.loads(rep.stdout)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(donnees, ensure_ascii=False), encoding="utf-8")
    return donnees


def trouver(ocr, texte):
    """Les boîtes [x0, y0, x1, y1] (repère image normalisé, une par ligne) du texte cité, ou [] s'il est absent."""
    jetons = []                       # (clé, ligne, boîte) dans l'ordre de lecture
    lignes = sorted(enumerate(ocr.get("lignes", [])), key=lambda x: (round(x[1]["boite"][1], 2), x[1]["boite"][0]))
    for n, (_, ligne) in enumerate(lignes):
        for mot in ligne.get("mots", []):
            k = _cle(mot["texte"])
            if k:
                jetons.append((k, n, mot["boite"]))
    cible = "".join(_cle(x) for x in str(texte).split())
    if len(cible) < 2 or not jetons:
        return []
    chaine, debuts, proprietaire = "", set(), []
    for i, (k, _, _) in enumerate(jetons):
        debuts.add(len(chaine))
        chaine += k
        proprietaire += [i] * len(k)
    fins = {d for d in debuts if d} | {len(chaine)}
    i = chaine.find(cible)
    while i >= 0 and not (i in debuts and i + len(cible) in fins):
        i = chaine.find(cible, i + 1)
    if i < 0:
        return []
    choisis = sorted(set(proprietaire[i:i + len(cible)]))
    par_ligne = {}
    for j in choisis:
        _, n, b = jetons[j]
        x0, y0, x1, y1 = par_ligne.get(n, b)
        par_ligne[n] = [min(x0, b[0]), min(y0, b[1]), max(x1, b[2]), max(y1, b[3])]
    return [par_ligne[n] for n in sorted(par_ligne)]


def rect_du_cadre(boite, rect_image, largeur, hauteur, marge=0.18):
    """La boîte d'un texte (repère image) en rectangle du cadre (x, y, l, h), élargie de `marge` × la hauteur du texte."""
    x, y, w, h = rect_image
    x0, y0, x1, y1 = boite
    gauche, haut = x + x0 * w, y + y0 * h
    l, hh = (x1 - x0) * w, (y1 - y0) * h
    pad_px = marge * hh * hauteur                 # même marge en pixels sur les deux axes
    px, py = pad_px / largeur, pad_px / hauteur
    return (round(gauche - px, 5), round(haut - py, 5), round(l + 2 * px, 5), round(hh + 2 * py, 5))


__all__ = ["OcrIndisponible", "binaire", "lire", "trouver", "rect_du_cadre"]
