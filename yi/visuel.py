"""L'identité visuelle des cartes animées de la chaîne : trois choix, et tout le reste reste celui du kit.

Le créateur choisit une fois, dans la régie, ce qui distingue sa chaîne :

1. `accent` : une couleur (`#RRGGBB`), `ACCENT_DEFAUT` sinon ;
2. `fond` : `creme` (défaut), `blanc` ou `sombre` ; il donne le papier, l'encre, les cartes, le gris et le filet ;
3. `polices` : un duo titre et texte, `editorial` (défaut), `moderne`, `technique` ou `doux`, tous sous licence OFL
   (les fichiers vivent dans `yi/rendu/polices/`, leurs licences dans `licences/`).

Mises en page, mouvements, sons, rythme, cartes blanches à ombre douce et burn ne changent pas. Le choix est rangé à
côté de la banque de visages, dans `<travail>/.claude/youtube/identite/visuel.json` (ou `$YI_VISUEL`). Sans fichier,
le style est exactement celui d'avant ce choix (`resoudre(DEFAUT)`).

Le moteur de motion fournit le résultat à chaque carte (`E.identite` et les variables `--id-*`, voir
`yi/rendu/motion_dom/LISEZMOI.md`), et l'identité entre dans l'empreinte de l'image d'un rendu. Le choix passe par une
carte « visuel » de la régie : `proposer` la pose (trois cartes réelles qui suivent le choix en direct), `valider` lit
la réponse et écrit `visuel.json`.
"""
import hashlib
import json
import os
import re
from pathlib import Path

from .contrat import ContratInvalide
from .projet import ecrire_json, maintenant

NOM = "visuel.json"
CARTE = "visuel"
VALIDER = "valider"
POLICES_DOSSIER = Path(__file__).resolve().parent / "rendu" / "polices"
HEX = re.compile(r"^#?([0-9A-Fa-f]{6}|[0-9A-Fa-f]{3})$")

ACCENT_DEFAUT = "#FF6A1A"
DEFAUT = {"accent": ACCENT_DEFAUT, "fond": "creme", "polices": "editorial"}
# Pastilles proposées dans la régie ; tout autre code se saisit à la main.
ACCENTS = ["#FF6A1A", "#E63946", "#F2B705", "#2BA84A", "#1F9E89", "#2F6FED", "#7A4DE8", "#D6336C", "#1A1A1A"]

# Les trois fonds. `creme` reprend exactement les valeurs du style d'origine.
FONDS = {
    "creme": {"libelle": "Crème", "papier": "#F3ECE2", "encre": "#1A1A1A", "blanc": "#FFFDF8", "gris": "#6E655B",
              "filet": "rgba(26,26,26,.14)", "grain": "rgba(26,26,26,.05)", "ombre": "rgba(26,26,26,.10)",
              "ombre_nette": "rgba(26,26,26,.9)"},
    "blanc": {"libelle": "Blanc", "papier": "#F8F7F4", "encre": "#1A1A1A", "blanc": "#FFFFFF", "gris": "#6E655B",
              "filet": "rgba(26,26,26,.14)", "grain": "rgba(26,26,26,.035)", "ombre": "rgba(26,26,26,.10)",
              "ombre_nette": "rgba(26,26,26,.9)"},
    "sombre": {"libelle": "Sombre", "papier": "#151412", "encre": "#F3ECE2", "blanc": "#211F1C", "gris": "#A39A8E",
               "filet": "rgba(243,236,226,.18)", "grain": "rgba(243,236,226,.04)", "ombre": "rgba(0,0,0,.45)",
               "ombre_nette": "rgba(0,0,0,.85)"},
}

# Les quatre duos. `titre.fichiers` : style CSS → fichier ; un style absent est penché par le navigateur.
POLICES = {
    "editorial": {"libelle": "Éditorial", "titre": {"nom": "Instrument Serif", "secours": "Georgia, serif",
                                                   "graisse": 400, "graisses": "400", "interlettre": "-.01em",
                                                   "fichiers": {"normal": "InstrumentSerif-Regular.ttf",
                                                                "italic": "InstrumentSerif-Italic.ttf"}},
                  "texte": {"nom": "Inter", "secours": "system-ui, sans-serif", "graisses": "100 900",
                            "fichiers": {"normal": "Inter.ttf"}}},
    "moderne": {"libelle": "Moderne", "titre": {"nom": "Bricolage Grotesque", "secours": "system-ui, sans-serif",
                                               "graisse": 800, "graisses": "200 800", "interlettre": "-.03em",
                                               "fichiers": {"normal": "BricolageGrotesque.ttf"}},
                "texte": {"nom": "Inter", "secours": "system-ui, sans-serif", "graisses": "100 900",
                          "fichiers": {"normal": "Inter.ttf"}}},
    "technique": {"libelle": "Technique", "titre": {"nom": "JetBrains Mono", "secours": "ui-monospace, monospace",
                                                   "graisse": 700, "graisses": "100 800", "interlettre": "-.04em",
                                                   "fichiers": {"normal": "JetBrainsMono.ttf"}},
                  "texte": {"nom": "Inter", "secours": "system-ui, sans-serif", "graisses": "100 900",
                            "fichiers": {"normal": "Inter.ttf"}}},
    "doux": {"libelle": "Doux", "titre": {"nom": "Nunito", "secours": "system-ui, sans-serif", "graisse": 800,
                                         "graisses": "200 1000", "interlettre": "-.01em",
                                         "fichiers": {"normal": "Nunito.ttf", "italic": "Nunito-Italic.ttf"}},
             "texte": {"nom": "Nunito", "secours": "system-ui, sans-serif", "graisses": "200 1000",
                       "fichiers": {"normal": "Nunito.ttf", "italic": "Nunito-Italic.ttf"}}},
}
FAMILLE_TITRE = "yi-titre"      # les familles que déclare le moteur, quelle que soit la police choisie
FAMILLE_TEXTE = "yi-texte"


class VisuelInvalide(ContratInvalide):
    pass


# Le choix --------------------------------------------------------------------------------------------------------

def accent(valeur):
    """Un code couleur normalisé `#RRGGBB` (majuscules) ; `#abc` devient `#AABBCC`. Lève VisuelInvalide sinon."""
    m = HEX.match(valeur.strip()) if isinstance(valeur, str) else None
    if m is None:
        raise VisuelInvalide(f"accent « {valeur} » invalide : un code couleur #RRGGBB (ex. {ACCENT_DEFAUT})")
    code = m.group(1)
    if len(code) == 3:
        code = "".join(c * 2 for c in code)
    return "#" + code.upper()


def valider(choix):
    """Le choix contrôlé et complété par les valeurs par défaut : {accent, fond, polices}."""
    if not isinstance(choix, dict):
        raise VisuelInvalide("identité visuelle : un objet {accent, fond, polices} attendu")
    inconnus = set(choix) - set(DEFAUT) - {"valide_le", "carte"}
    if inconnus:
        raise VisuelInvalide(f"identité visuelle : champs inconnus {sorted(inconnus)}")
    sortie = dict(DEFAUT)
    if choix.get("accent") is not None:
        sortie["accent"] = accent(choix["accent"])
    if choix.get("fond") is not None:
        if choix["fond"] not in FONDS:
            raise VisuelInvalide(f"fond « {choix['fond']} » inconnu : {', '.join(FONDS)}")
        sortie["fond"] = choix["fond"]
    if choix.get("polices") is not None:
        if choix["polices"] not in POLICES:
            raise VisuelInvalide(f"polices « {choix['polices']} » inconnues : {', '.join(POLICES)}")
        sortie["polices"] = choix["polices"]
    return sortie


def chemin(reglages=None):
    """`$YI_VISUEL`, sinon `<travail>/.claude/youtube/identite/visuel.json`, à côté de la banque de visages."""
    if os.environ.get("YI_VISUEL"):
        return Path(os.environ["YI_VISUEL"]).expanduser()
    if reglages is None:
        from .reglages import charger
        reglages = charger()
    return Path(reglages["travail"]["dossier"]).expanduser() / ".claude" / "youtube" / "identite" / NOM


def lire(reglages=None):
    """Le choix du créateur, ou `DEFAUT` s'il n'a rien choisi. Un fichier faux lève VisuelInvalide."""
    f = chemin(reglages)
    if not f.is_file():
        return dict(DEFAUT)
    try:
        doc = json.loads(f.read_text(encoding="utf-8"))
    except json.JSONDecodeError as erreur:
        raise VisuelInvalide(f"{f} : JSON illisible ({erreur})") from erreur
    return valider(doc)


# Ce que reçoivent les cartes -------------------------------------------------------------------------------------

def _clair(code):
    r, g, b = (int(code[i:i + 2], 16) / 255 for i in (1, 3, 5))
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in (r, g, b)]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2] > 0.4


def _famille(nom, secours):
    return f"'{nom}', {secours}"


def resoudre(choix=None):
    """Les valeurs que lisent les cartes : {choix, fond, couleurs: {papier, encre, accent, blanc, gris, filet, grain,
    ombre, ombre_nette, sur_accent}, polices: {duo, titre: {famille, nom, graisse, interlettre, italique}, texte:
    {famille, nom}}}. `choix` None : le style par défaut."""
    choix = valider(choix or {})
    fond = FONDS[choix["fond"]]
    couleurs = {k: v for k, v in fond.items() if k != "libelle"}
    couleurs["accent"] = choix["accent"]
    couleurs["sur_accent"] = "#1A1A1A" if _clair(choix["accent"]) else "#FFFFFF"
    duo = POLICES[choix["polices"]]
    titre, texte = duo["titre"], duo["texte"]
    return {"choix": choix, "fond": choix["fond"], "couleurs": couleurs,
            "polices": {"duo": choix["polices"],
                        "titre": {"famille": _famille(FAMILLE_TITRE, titre["secours"]), "nom": titre["nom"],
                                  "graisse": titre["graisse"], "interlettre": titre["interlettre"],
                                  "italique": "italic" in titre["fichiers"]},
                        "texte": {"famille": _famille(FAMILLE_TEXTE, texte["secours"]), "nom": texte["nom"]}}}


def faces(duo, famille_titre=FAMILLE_TITRE, famille_texte=FAMILLE_TEXTE):
    """Les @font-face d'un duo : [{famille, fichier, style, graisses}]."""
    sortie = []
    for famille, police in ((famille_titre, POLICES[duo]["titre"]), (famille_texte, POLICES[duo]["texte"])):
        for style, fichier in police["fichiers"].items():
            sortie.append({"famille": famille, "fichier": fichier, "style": style, "graisses": police["graisses"]})
    return sortie


def css(resolu, url_polices="/moteur/polices/"):
    """La feuille que le moteur sert aux cartes : les @font-face du duo et les variables `--id-*` sur :root."""
    lignes = [f"@font-face{{font-family:'{f['famille']}';src:url('{url_polices}{f['fichier']}');"
              f"font-style:{f['style']};font-weight:{f['graisses']}}}" for f in faces(resolu["polices"]["duo"])]
    c, p = resolu["couleurs"], resolu["polices"]
    variables = {f"--id-{k.replace('_', '-')}": v for k, v in c.items()}
    variables.update({"--id-police-titre": p["titre"]["famille"], "--id-police-texte": p["texte"]["famille"],
                      "--id-titre-graisse": str(p["titre"]["graisse"]), "--id-titre-interlettre": p["titre"]["interlettre"]})
    lignes.append(":root{" + ";".join(f"{k}:{v}" for k, v in variables.items()) + "}")
    return "\n".join(lignes) + "\n"


def fichiers_polices():
    """Tous les fichiers de police des quatre duos (ceux que la régie et le moteur servent)."""
    return sorted({f for duo in POLICES.values() for p in (duo["titre"], duo["texte"]) for f in p["fichiers"].values()})


def pour_le_moteur(reglages=None):
    """(JSON de l'identité, feuille CSS, dossier des polices) que le moteur de motion sert aux cartes."""
    resolu = resoudre(lire(reglages))
    return json.dumps(resolu, ensure_ascii=False, sort_keys=True), css(resolu), str(POLICES_DOSSIER)


def signature(reglages=None):
    """L'empreinte de l'identité telle que la voient les cartes (elle change leur image)."""
    texte, feuille, _ = pour_le_moteur(reglages)
    return hashlib.sha256((texte + feuille).encode()).hexdigest()[:16]


# La carte de la régie --------------------------------------------------------------------------------------------

def section(choix):
    """La section `visuel` de la carte : le choix de départ et tout ce qu'il faut à la régie pour dessiner les trois
    cartes en direct (couleurs de chaque fond, polices de chaque duo, pastilles d'accent)."""
    return {
        "choix": valider(choix),
        "accents": list(ACCENTS),
        "fonds": [{"id": k, **v} for k, v in FONDS.items()],
        "polices": [{"id": k, "libelle": d["libelle"],
                     "titre": {k2: d["titre"][k2] for k2 in ("nom", "secours", "graisse", "interlettre")},
                     "texte": {k2: d["texte"][k2] for k2 in ("nom", "secours")},
                     "faces": faces(k, f"yi-titre-{k}", f"yi-texte-{k}")} for k, d in POLICES.items()],
    }


def proposer(projet, reglages=None):
    """Pose la carte « visuel » dans le dossier de la vidéo, partie du choix actuel. Renvoie l'id de la carte."""
    from .cartes import poser
    deja = [c["id"] for c in projet.etat()["cartes"] if c["id"].startswith(f"{CARTE}-v")]
    numero = 1 + max((int(i.rsplit("-v", 1)[1]) for i in deja if i.rsplit("-v", 1)[1].isdigit()), default=0)
    carte_id = f"{CARTE}-v{numero}"
    poser(projet, carte_id, "identite", "Quel style pour les cartes animées de ta chaîne ?",
          [(VALIDER, "Je garde ce style")], type_="visuel", visuel=section(lire(reglages)))
    return carte_id


def derniere_carte(projet):
    cartes = [c for c in projet.etat()["cartes"] if c.get("type") == CARTE]
    if not cartes:
        raise ContratInvalide("identité visuelle : aucune carte « visuel » dans ce dossier, lance `yi identite visuel <dossier>`")
    return cartes[-1]["id"]


def valider_carte(projet, carte_id=None, reglages=None, forcer=None):
    """Lit la réponse de la carte et écrit `visuel.json`. Renvoie le choix écrit.

    La réponse donnée dans la régie porte le choix (`visuel`) ; une réponse donnée dans le chat, sans lui, garde le
    choix de départ de la carte. `forcer` ({accent, fond, polices}, valeurs None ignorées) remplace ce qui a été dit
    dans le chat (« garde ce style, mais en bleu »)."""
    from .cartes import lire_reponse, trouver
    carte_id = carte_id or derniere_carte(projet)
    carte = trouver(projet.etat(), carte_id)
    if carte.get("type") != CARTE:
        raise ContratInvalide(f"identité visuelle : « {carte_id} » n'est pas une carte « visuel »")
    reponse = lire_reponse(projet, carte_id)
    if reponse is None:
        raise ContratInvalide(f"identité visuelle : la carte « {carte_id} » n'a pas encore de réponse")
    choix = dict(reponse.get("visuel") or carte["visuel"]["choix"])
    choix.update({k: v for k, v in (forcer or {}).items() if v is not None})
    choix = valider(choix)
    fiche = {**choix, "valide_le": maintenant(), "carte": f"{projet.racine.name}/{carte_id}"}
    ecrire_json(chemin(reglages), fiche)
    projet.etape("identite", "fait", f"identité visuelle : accent {choix['accent']}, fond {choix['fond']}, "
                                     f"polices {choix['polices']}")
    return fiche


__all__ = ["ACCENT_DEFAUT", "ACCENTS", "DEFAUT", "FONDS", "POLICES", "VisuelInvalide", "accent", "valider", "chemin",
           "lire", "resoudre", "faces", "css", "fichiers_polices", "pour_le_moteur", "signature", "section", "proposer",
           "valider_carte", "derniere_carte"]
