"""La recherche dans la bibliothèque de références du créateur : trois moments réels qui ont fait leurs preuves, par passage.

La bibliothèque est construite chez le créateur (vidéos des chaînes qu'il a choisies, découpées en moments décrits) et
n'est jamais versionnée dans le kit. Son emplacement est réglé dans `yi.toml` (`[montage] references`). Ce module lit
`index.sqlite` en lecture seule et note les verdicts du créateur dans `verdicts.jsonl` (source de vérité) et dans l'index.

Score : plein texte (FTS5 sur famille, techniques, description, intention, textes), familles visées par les mots de la
demande, note premium, réutilisabilité et verdicts (un « ok » remonte, un « ko » descend). Les résultats sont
diversifiés : un moment par vidéo, des chaînes différentes d'abord.
"""
import json
import re
import sqlite3
import unicodedata
from datetime import date
from pathlib import Path

from ..reglages import charger, chemin

LEXIQUE = {
    "grille": ["grille-cartes"], "cartes": ["grille-cartes", "document-article"], "mosaique": ["grille-cartes"],
    "mur": ["grille-cartes", "preuve-sociale"], "noir": ["phrase-sur-noir"], "punchline": ["phrase-sur-noir", "texte-sur-camera"],
    "camera": ["texte-sur-camera"], "visage": ["texte-sur-camera"], "centre": ["texte-sur-camera", "phrase-sur-noir"],
    "chiffre": ["chiffre-choc", "graphique-donnee"], "nombre": ["chiffre-choc"], "montant": ["chiffre-choc"],
    "stat": ["chiffre-choc", "graphique-donnee"], "compteur": ["chiffre-choc"], "graphique": ["graphique-donnee"],
    "courbe": ["graphique-donnee"], "donnee": ["graphique-donnee"], "liste": ["liste-enumeration"],
    "elements": ["liste-enumeration", "grille-cartes"], "enumeration": ["liste-enumeration"],
    "etapes": ["schema-processus"], "etape": ["schema-processus"], "processus": ["schema-processus"],
    "boucle": ["schema-processus"], "cycle": ["schema-processus"], "methode": ["schema-processus"],
    "schema": ["schema-processus"], "avant": ["avant-apres"], "apres": ["avant-apres"], "comparaison": ["avant-apres"],
    "versus": ["avant-apres"], "tweet": ["document-article", "preuve-sociale"], "post": ["document-article", "preuve-sociale"],
    "article": ["document-article"], "email": ["document-article"], "capture": ["capture-plongee"],
    "page": ["capture-plongee"], "site": ["capture-plongee", "interface-demo"], "interface": ["interface-demo", "capture-plongee"],
    "avis": ["preuve-sociale"], "temoignage": ["preuve-sociale"], "resultats": ["preuve-sociale"], "clients": ["preuve-sociale"],
    "chronologie": ["chronologie-frise"], "frise": ["chronologie-frise"], "carte": ["carte-geographique"],
    "classement": ["tableau-classement"], "chapitre": ["ouverture-chapitre"], "titre": ["titre-plein-ecran", "ouverture-chapitre"],
    "citation": ["citation"], "demo": ["interface-demo"], "logiciel": ["interface-demo"], "transition": ["transition"],
    "split": ["split-screen"], "metaphore": ["metaphore-visuelle"], "revelation": ["chiffre-choc"],
}
VIDES = set("""a au aux avec ce ces dans de des du en et la le les leur leurs mais ou par pour sur un une
the of and to in on for with an qui que quoi comme plus est sont faire montrer presenter""".split())
POIDS = {"texte": 1.6, "famille": 1.0, "premium": 0.2, "reutilisabilite": 0.12, "ok": 0.6, "ko": -1.2}


class BibliothequeAbsente(FileNotFoundError):
    pass


def racine(donnee=None, reglages=None):
    valeur = donnee or (reglages if reglages is not None else charger())["montage"]["references"]
    dossier = chemin(valeur)
    if dossier is None:
        raise BibliothequeAbsente("aucune bibliothèque de références : règle [montage] references dans yi.toml")
    if not (dossier / "index.sqlite").is_file():
        raise BibliothequeAbsente(f"index absent : {dossier / 'index.sqlite'}")
    return dossier


def _sans_accents(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")


def mots(requete):
    return [w for w in re.findall(r"[a-z0-9]+", _sans_accents(requete)) if w not in VIDES and len(w) >= 2]


def chercher(requete, n=3, racine_=None, chaine=None, par_video=1, reglages=None):
    base = racine(racine_, reglages) / "index.sqlite"
    c = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    ws = mots(requete)
    visees = {}
    for w in ws:
        for f in LEXIQUE.get(w, LEXIQUE.get(w.rstrip("s"), [])):
            visees[f] = visees.get(f, 0) + 1
    filtres, params = ["1 = 1"], []
    if chaine:
        filtres.append("chaine = ?")
        params.append(chaine)
    candidats = {mid: json.loads(j) for mid, j in c.execute(f"SELECT id, json FROM moments WHERE {' AND '.join(filtres)}",
                                                             params)}
    texte = {}
    if ws:
        requete_fts = " OR ".join(f'"{w}"*' for w in ws)
        try:
            for mid, s in c.execute("SELECT id, bm25(moments_fts) FROM moments_fts WHERE moments_fts MATCH ?", [requete_fts]):
                texte[mid] = -s
        except sqlite3.OperationalError:
            pass
    c.close()
    t_max = max(texte.values(), default=0) or 1.0
    resultats = []
    for mid, r in candidats.items():
        st = texte.get(mid, 0.0) / t_max
        sf = visees.get(r.get("famille"), 0) / max(visees.values()) if visees else 0.0
        if ws and not (st or sf):
            continue
        verdicts = r.get("verdicts") or []
        ok = sum(1 for v in verdicts if v.get("verdict") == "ok")
        ko = sum(1 for v in verdicts if v.get("verdict") == "ko")
        r["score"] = round(POIDS["texte"] * st + POIDS["famille"] * sf + POIDS["premium"] * r.get("premium", 0)
                           + POIDS["reutilisabilite"] * r.get("reutilisabilite", 0) + POIDS["ok"] * ok + POIDS["ko"] * ko, 3)
        resultats.append(r)
    resultats.sort(key=lambda r: -r["score"])
    choisis, par_v, chaines = [], {}, set()
    for passe in (0, 1):
        for r in resultats:
            if len(choisis) >= n:
                break
            cle = (r.get("chaine"), r.get("video"))
            if r in choisis or par_v.get(cle, 0) >= par_video or (passe == 0 and r.get("chaine") in chaines):
                continue
            choisis.append(r)
            chaines.add(r.get("chaine"))
            par_v[cle] = par_v.get(cle, 0) + 1
    dossier = base.parent
    for r in choisis:
        for k in ("clip", "planche"):
            if r.get(k):
                r[k] = str(dossier / r[k])
    return sorted(choisis, key=lambda r: -r["score"])


def verdict(mid, valeur, commentaire="", racine_=None, montage="", reglages=None):
    if valeur not in ("ok", "ko"):
        raise ValueError("verdict : ok ou ko")
    dossier = racine(racine_, reglages)
    c = sqlite3.connect(dossier / "index.sqlite")
    try:
        try:
            alias = c.execute("SELECT nouveau FROM alias WHERE ancien = ?", (mid,)).fetchone()
        except sqlite3.OperationalError:
            alias = None
        cible = alias[0] if alias else mid
        ligne = c.execute("SELECT json FROM moments WHERE id = ?", (cible,)).fetchone()
        if not ligne:
            raise ValueError(f"moment inconnu : {mid}")
        v = {"id": mid, "verdict": valeur, "commentaire": commentaire, "montage": montage, "date": date.today().isoformat()}
        with open(dossier / "verdicts.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(v, ensure_ascii=False) + "\n")
        r = json.loads(ligne[0])
        r["verdicts"] = (r.get("verdicts") or []) + [{k: v[k] for k in ("verdict", "commentaire", "montage", "date")}]
        c.execute("UPDATE moments SET json = ?, verdicts = ? WHERE id = ?",
                  (json.dumps(r, ensure_ascii=False), json.dumps(r["verdicts"], ensure_ascii=False), cible))
        c.commit()
    finally:
        c.close()
    return v


__all__ = ["chercher", "verdict", "racine", "mots", "BibliothequeAbsente", "Path"]
