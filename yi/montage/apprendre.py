"""La boucle d'apprentissage du montage : un retour « Le style » devient une règle, seulement après l'accord du créateur.

1. `suivante` range les retours « Le style » de la revue dans `retours.json` (clé `style`).
2. L'assistant reformule chacun en règle générale et appelle `proposer` : la carte `monter-regles-<k>` montre les règles,
   chacune sous la phrase exacte du créateur. Rien n'est encore écrit.
3. `apprendre` lit la réponse. « Ajouter » écrit les règles dans `style.md` ou `recettes.md`, à la fin de leur section ;
   « Ne rien retenir » n'écrit aucune règle ; dans les deux cas, les phrases exactes entrent dans `journal.md`.
   « Corriger » n'écrit rien : l'assistant reformule avec le texte du créateur et repose une carte.

Ces fichiers vivent dans le projet du créateur, `.claude/youtube/montage/`, jamais dans le kit ni dans le dossier vidéo.
"""
import json
import os
from datetime import date
from pathlib import Path

from ..cartes import lire_reponse, poser as poser_carte
from ..contrat import ContratInvalide
from ..controles import dossier_passage
from ..projet import ecrire_json

FICHIERS = {"style": "style.md", "recettes": "recettes.md"}
SECTION_PAR_DEFAUT = "Appris en revue"
MOIS = ("janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre",
        "décembre")
ENTETES = {
    "style.md": "# Style de montage en vigueur\n\nRègles actuelles seulement, la décision la plus récente l'emporte. "
                "Historique et citations : `journal.md`.\n",
    "recettes.md": "# Recettes du créateur\n\nStatut et exemples des recettes, la décision la plus récente l'emporte. "
                   "Historique et citations : `journal.md`.\n",
    "journal.md": "# Journal des retours de montage\n\nRetours datés, du plus récent au plus ancien, un lot par entrée. "
                  "Les règles en vigueur sont dans `style.md`.\n\n---\n",
}


class CorrectionDemandee(ContratInvalide):
    pass


def dossier_montage(projet_createur=None, depart=None):
    """`.claude/youtube/montage/` du projet du créateur : celui donné, sinon le premier parent qui a `.claude/youtube/`."""
    if projet_createur:
        return Path(projet_createur).expanduser().resolve() / ".claude" / "youtube" / "montage"
    if os.environ.get("YI_PROJET_CREATEUR"):
        return dossier_montage(os.environ["YI_PROJET_CREATEUR"])
    ici = Path(depart or Path.cwd()).resolve()
    for d in (ici, *ici.parents):
        if (d / ".claude" / "youtube").is_dir():
            return d / ".claude" / "youtube" / "montage"
    raise ContratInvalide("projet du créateur introuvable : lance la commande depuis son projet, ou passe --projet")


def _timecode(t_s):
    t = int(t_s or 0)
    return f"{t // 60:02d}:{t % 60:02d}"


def _retours_style(projet):
    relatif = dossier_passage(projet, "monter")
    fichier = projet.chemin(f"{relatif}/retours.json")
    if not fichier.is_file():
        raise ContratInvalide(f"{relatif}/retours.json absent : lance d'abord `yi monter suivante`")
    return relatif, json.loads(fichier.read_text(encoding="utf-8"))


def _prochain_id(projet):
    pris = {c["id"] for c in projet.etat()["cartes"]}
    k = 1
    while f"monter-regles-{k}" in pris:
        k += 1
    return f"monter-regles-{k}"


def proposer(projet, regles):
    """Pose la carte des règles. `regles` : [{retour, regle, section?, fichier?}], `retour` = id d'un retour « Le style »."""
    relatif, donnees = _retours_style(projet)
    connus = {r["id"]: r for r in donnees.get("style", [])}
    if not connus:
        raise ContratInvalide("aucun retour « Le style » dans cette revue : il n'y a rien à apprendre")
    if not isinstance(regles, list) or not regles:
        raise ContratInvalide("règles : une liste non vide de {retour, regle, section, fichier}")
    propres = []
    for r in regles:
        if not isinstance(r, dict) or r.get("retour") not in connus:
            raise ContratInvalide(f"règle : `retour` doit être l'id d'un retour « Le style » parmi {sorted(connus)}")
        if not isinstance(r.get("regle"), str) or not r["regle"].strip():
            raise ContratInvalide("règle : `regle` doit être un texte non vide")
        fichier = r.get("fichier", "style")
        if fichier not in FICHIERS:
            raise ContratInvalide(f"règle : `fichier` parmi {sorted(FICHIERS)}")
        section = (r.get("section") or SECTION_PAR_DEFAUT).strip().lstrip("#").strip()
        propres.append({"retour": r["retour"], "regle": " ".join(r["regle"].split()), "section": section,
                        "fichier": fichier})
    carte_id = _prochain_id(projet)
    lignes = ["# Règles à ajouter à ton style", "",
              "Chaque règle est écrite sous ta phrase d'origine. Rien n'est ajouté avant ton accord.", ""]
    for i, r in enumerate(propres, 1):
        source = connus[r["retour"]]
        lignes += [f"{i}. **{r['regle']}**",
                   f"   Dans `{FICHIERS[r['fichier']]}`, section « {r['section']} ».",
                   f"   Ta phrase ({_timecode(source.get('t_s'))}) : « {source.get('note') or source.get('citation') or ''} »",
                   ""]
    oublies = sorted(set(connus) - {r["retour"] for r in propres})
    if oublies:
        lignes += ["Retours notés au journal sans règle : "
                   + " ; ".join(f"« {connus[i].get('note', '')} »" for i in oublies), ""]
    ecrire_json(projet.chemin(f"{relatif}/{carte_id}.json"), {"depuis": donnees.get("depuis"), "regles": propres})
    projet.chemin(f"{relatif}/{carte_id}.md").write_text("\n".join(lignes), encoding="utf-8")
    n = len(propres)
    carte = poser_carte(projet, carte_id, "monter", f"J'ajoute {'cette règle' if n == 1 else f'ces {n} règles'} à ton style ?",
                        [("ajouter", "Ajouter"), ("corriger", "Corriger"), ("ignorer", "Ne rien retenir")], True,
                        [f"{relatif}/{carte_id}.md"], recommande="ajouter")
    return carte["id"]


def _inserer(texte, section, ligne):
    """Ajoute `ligne` à la fin de la section `## section` (créée à la fin du fichier si elle n'existe pas)."""
    lignes = texte.rstrip("\n").split("\n")
    titre = f"## {section}"
    try:
        debut = next(i for i, l in enumerate(lignes) if l.strip() == titre)
    except StopIteration:
        return "\n".join(lignes) + f"\n\n{titre}\n\n{ligne}\n"
    fin = next((i for i in range(debut + 1, len(lignes)) if lignes[i].startswith("## ")), len(lignes))
    while fin > debut + 1 and not lignes[fin - 1].strip():
        fin -= 1
    lignes.insert(fin, ligne)
    if fin == debut + 1:
        lignes.insert(fin, "")
    return "\n".join(lignes) + "\n"


def _lire(dossier, nom):
    f = dossier / nom
    return f.read_text(encoding="utf-8") if f.is_file() else ENTETES[nom]


def _date_fr(jour):
    return f"{jour.day} {MOIS[jour.month - 1]} {jour.year}"


def apprendre(projet, carte_id, montage, jour=None):
    """Applique la réponse à la carte des règles. Renvoie ce qui a été écrit ; « corriger » lève CorrectionDemandee."""
    relatif, donnees = _retours_style(projet)
    fichier = projet.chemin(f"{relatif}/{carte_id}.json")
    if not fichier.is_file():
        raise ContratInvalide(f"{carte_id} : aucune proposition de règles dans {relatif}")
    proposition = json.loads(fichier.read_text(encoding="utf-8"))
    if proposition.get("appris"):
        return {"carte": carte_id, "deja": True, "ajoutees": proposition["appris"]["ajoutees"]}
    reponse = lire_reponse(projet, carte_id)
    if reponse is None:
        raise ContratInvalide(f"{carte_id} n'a pas encore de réponse")
    if reponse["valeur"] == "corriger":
        raise CorrectionDemandee(f"le créateur demande une correction : « {reponse.get('texte', '')} ». Reformule et "
                                 "repose les règles avec `yi monter regles`")
    jour = jour or date.today()
    montage = Path(montage)
    montage.mkdir(parents=True, exist_ok=True)
    regles = proposition["regles"] if reponse["valeur"] == "ajouter" else []
    textes = {}
    for r in regles:
        nom = FICHIERS[r["fichier"]]
        textes[nom] = _inserer(textes.get(nom) or _lire(montage, nom), r["section"], f"- {r['regle']}")
    for nom, texte in textes.items():
        (montage / nom).write_text(texte, encoding="utf-8")

    retours = donnees.get("style", [])
    titre = projet.projet().get("titre", projet.racine.name)
    phrases = " ; ".join(f"« {r.get('note') or r.get('citation') or ''} » ({_timecode(r.get('t_s'))})" for r in retours)
    entree = [f"## {_date_fr(jour)} : {titre}, revue du montage {donnees.get('depuis', '').rsplit('/', 1)[-1]}", "",
              f"- **Vidéo** : {titre} (`{projet.racine}`).",
              f"- **Retours « Le style »** : {phrases or 'aucun'}.",
              "- **Règles ajoutées** : " + (" ; ".join(f"{r['regle']} ({FICHIERS[r['fichier']]}, {r['section']})"
                                                       for r in regles) or "aucune, le créateur n'a rien retenu") + ".",
              ""]
    journal = _lire(montage, "journal.md")
    if "\n---\n" in journal:
        tete, reste = journal.split("\n---\n", 1)
        journal = f"{tete}\n---\n\n" + "\n".join(entree) + "\n" + reste.lstrip("\n")
    else:
        journal = journal.rstrip("\n") + "\n\n" + "\n".join(entree)
    (montage / "journal.md").write_text(journal.rstrip("\n") + "\n", encoding="utf-8")

    bilan = {"ajoutees": len(regles), "fichiers": sorted(textes), "journal": str(montage / "journal.md")}
    proposition["appris"] = bilan
    ecrire_json(fichier, proposition)
    projet.journal("etape", etape="monter", statut="en_cours", appris=carte_id, regles=len(regles))
    return {"carte": carte_id, **bilan}
