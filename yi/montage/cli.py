"""Commandes `yi monter …` : tout ce que /yi:monter appelle, pour qu'aucun script ne s'écrive dans le dossier vidéo."""
import argparse
import json
from pathlib import Path

from ..projet import Projet, ecrire_json


def _json(donnees):
    print(json.dumps(donnees, ensure_ascii=False, indent=1))


def _instants(texte):
    try:
        return [float(x) for x in str(texte).replace(";", ",").split(",") if x.strip()]
    except ValueError as erreur:
        raise argparse.ArgumentTypeError("instants en secondes séparés par des virgules, par exemple 12.5,40") from erreur


def _passage_courant(projet, ouvrir=False):
    from ..controles import dossier_passage
    try:
        return dossier_passage(projet, "monter")
    except FileNotFoundError:
        if not ouvrir:
            raise
        return projet.nouvelle_version("monter")[1]


def _plan(args):
    from . import scenes as S
    from .derush import Derush
    from .recettes import format_
    projet = Projet(args.dossier)
    format_(args.format)
    statut = (projet.etat().get("etapes", {}).get("derush") or {}).get("statut")
    if statut != "fait":
        # un montage posé sur un dérush ni contrôlé ni validé en garde tous les défauts (fragments, souffles, redites)
        raise ValueError(f"le dérush n'est pas fini (étape « {statut or 'absente'} ») : passe sa porte et fais-le valider "
                         "par /yi:derush avant de monter")
    derush = Derush(projet, args.derush) if args.derush else Derush.dernier(projet)
    relatif = _passage_courant(projet, ouvrir=True)
    cible = projet.chemin(f"{relatif}/scenes.json")
    if cible.exists() and not args.forcer:
        raise FileExistsError(f"{relatif}/scenes.json existe déjà (--forcer pour le remplacer)")
    doc = S.squelette(derush.mots(), derush.duree(), args.format, derush.relatif)
    ecrire_json(cible, doc)
    print(f"{relatif}/scenes.json · {len(doc['scenes'])} scènes à compléter (fonction, intention, passages)")


def _valider(args):
    from .assembleur import Assemblage
    from .scenes import ScenesInvalides
    a = Assemblage(Projet(args.dossier))
    res, erreurs, alertes = a.verifier()
    for alerte in alertes:
        print(f"alerte : {alerte}")
    if erreurs:
        raise ScenesInvalides("scenes.json refusé :\n  " + "\n  ".join(erreurs))
    n_passages = sum(len(s.get("passages", [])) for s in res["scenes"])
    if a.realisation is not None:
        # le plan du réalisateur : l'équilibre se contrôle règle par règle, défauts au timecode
        from .equilibre import bilan, controler, tc
        defauts = controler(a, res, a.realisation)
        print(f"realisation.json · {bilan(a.realisation, res)}")
        if defauts:
            raise ScenesInvalides(f"équilibre refusé · {len(defauts)} défaut(s) :\n  "
                                  + "\n  ".join(f"{tc(t)}  [{r}] {x}" for t, r, x in defauts))
        print("équilibre tenu")
    # densité des effets sonores : cartes déjà rendues, transitions que la pose poserait, burns, bruitages
    from .sons import controler as controler_sons
    son = controler_sons(a, res)
    print(f"son · {son['effets']} effets ({son['par_minute']}/min)"
          + (f" · timbre le plus utilisé {son['timbre']} ({son['part']:.0%})" if son["timbre"] else "")
          + (f" · palette {son['palette']}" if son["palette"] else " · sans palette.json"))
    for alerte in son["alertes"]:
        print(f"alerte : {alerte}")
    if son["erreurs"]:
        raise ScenesInvalides(f"son refusé · {len(son['erreurs'])} défaut(s) :\n  " + "\n  ".join(son["erreurs"]))
    print(f"{a.passage}/scenes.json valide · {len(res['scenes'])} scènes, {n_passages} passages, "
          f"{len(res.get('elements', []))} éléments, {len(res.get('son', []))} sons")


def _assembler(args):
    from .assembleur import Assemblage
    projet = Projet(args.dossier)
    a = Assemblage(projet)
    projet.etape("monter", "en_cours", f"Assemblage de {a.passage}")
    rapport = a.assembler(final=args.final, rendre=not args.sans_rendu, variantes=args.variantes)
    for alerte in rapport["alertes"]:
        print(f"alerte : {alerte}")
    rendu = rapport["rendu"]
    print(f"{a.passage} · {rapport['clips']} clips · {rapport['inserts']} inserts · {rapport['calques']} calques"
          + (f" · {rendu['fichier']} ({rendu['sonie']['lufs']:.1f} LUFS)" if rendu else " · sans rendu")
          + (f" · {len(rapport['variantes'])} variantes" if rapport["variantes"] else ""))


def _palmier(args):
    from .palmier import Pose
    pose = Pose(Projet(args.dossier))
    if args.exporter or args.apercu:
        rendu = pose.exporter() if args.exporter else pose.apercu()
        sonie = rendu["sonie"]
        niveau = f"{sonie['lufs']} LUFS" if "lufs" in sonie else f"son à {sonie.get('cible_lufs')} LUFS en une passe"
        print(f"{rendu['fichier']} · {niveau} · export {rendu['export_s']} s")
        return
    rapport = pose.poser(rendre=not args.sans_rendu, montrer=args.montrer)
    p = rapport["palmier"]
    print(f"{rapport['passage']} · {rapport['clips']} clips posés dans Palmier · projet {p['projet']} · timeline "
          f"{p['timeline']} · {p['appels']} appels en {p['secondes']} s")
    for alerte in rapport["alertes"]:
        print(f"  alerte : {alerte}")


def _controler(args):
    from ..cli import PorteFermee
    from ..controles import resume
    from .controles import porte
    resultat = porte(Projet(args.dossier), final=args.final)
    print(resume(resultat))
    for alerte in resultat.get("alertes", []):
        print(f"  alerte : {alerte}")
    if not resultat["ok"]:
        raise PorteFermee()


def _exporter(args):
    from ..controles import dossier_passage
    from .xml_fcp7 import exporter
    projet = Projet(args.dossier)
    relatif = dossier_passage(projet, "monter")
    timeline = projet.chemin(f"{relatif}/timeline.json")
    if not timeline.is_file():
        raise FileNotFoundError(f"{relatif}/timeline.json manque : lance d'abord `yi monter assembler`")
    sortie = projet.chemin(args.sortie or f"{relatif}/export/sequence.xml")
    scenes = projet.chemin(f"{relatif}/scenes.json")
    if scenes.is_file():
        # la caméra de la timeline est derush.mp4, que le dérush ne rend plus : l'outil de montage en a besoin
        from .derush import Derush
        Derush(projet, json.loads(scenes.read_text(encoding="utf-8"))["derush"]).assurer_video()
    resultat = exporter(json.loads(timeline.read_text(encoding="utf-8")), projet.racine, sortie)
    for avertissement in resultat["avertissements"]:
        print(f"avertissement : {avertissement}")
    print(f"{resultat['fichier']} · {resultat['clips']} clips · {resultat['fichiers']} fichiers")


def _revue(args):
    from .revue import poser
    projet = Projet(args.dossier)
    for carte in poser(projet):
        print(carte)


def _suivante(args):
    from .revue import suivante
    _json(suivante(Projet(args.dossier)))


def _recaler(args):
    from .derush import Derush
    from .recaler import recaler
    projet = Projet(args.dossier)
    etat = projet.etat()["etapes"].get("derush") or {}
    if etat.get("statut") != "fait":
        raise ValueError("le dérush n'est pas fini (porte passée, écouté, validé) : finis /yi:derush avant de recaler")
    _json(recaler(projet, args.derush or Derush.dernier(projet).relatif))


def _regles(args):
    from .apprendre import proposer
    regles = json.loads(Path(args.fichier).read_text(encoding="utf-8"))
    print(proposer(Projet(args.dossier), regles))


def _apprendre(args):
    from .apprendre import apprendre, dossier_montage
    _json(apprendre(Projet(args.dossier), args.carte, dossier_montage(args.projet)))


def _mots(args):
    from .derush import Derush
    from .outils import lignes_mots, mots_entre
    projet = Projet(args.dossier)
    derush = Derush(projet, args.derush) if args.derush else Derush.dernier(projet)
    choisis = mots_entre(derush.mots(), args.de, args.a)
    if args.json:
        _json([{"texte": m["text"], "debut": m["start"], "fin": m.get("end")} for m in choisis])
    else:
        print("\n".join(lignes_mots(choisis)))


def _autour(args):
    from .assembleur import Assemblage
    from .outils import autour
    a = Assemblage(Projet(args.dossier))
    res, erreurs, _ = a.verifier()
    if res is None:
        raise ValueError("; ".join(erreurs))
    _json(autour(res, a.clips(res, rendre=False), args.instants, args.marge))


def _planche(args):
    from ..controles import dossier_passage
    from .outils import planche
    projet = Projet(args.dossier)
    relatif = dossier_passage(projet, "monter")
    rendu = projet.chemin(args.fichier or f"{relatif}/apercu.mp4")
    sortie = projet.chemin(args.sortie or f"{relatif}/planche.jpg")
    _json(planche(rendu, sortie, args.instants, args.de, args.a, args.pas, args.colonnes))


def _energie(args):
    from .outils import energie
    resultat = energie(args.fichier, args.instants, args.fenetre)
    if args.json:
        _json(resultat)
        return
    for r in resultat:
        calme = r["plus_calme"]
        print(f"{r['instant']:.2f} s : point le plus calme à {calme['t']:.2f} s ({calme['db']} dBFS)")


def _recettes(args):
    from .recettes import RACINE_SKILL, index_markdown, recettes
    if args.index:
        f = RACINE_SKILL / "recettes" / "INDEX.md"
        f.write_text(index_markdown() + "\n", encoding="utf-8")
        print(f)
        return
    choisies = [r for r in recettes().values()
                if (not args.format or not r["formats"] or args.format in r["formats"])
                and (not args.famille or r["famille"] == args.famille)]
    if args.json:
        _json(choisies)
        return
    for r in sorted(choisies, key=lambda x: (x["famille"], x["statut"] != "socle", x["id"])):
        print(f"{r['famille']:<12} {r['statut']:<12} {r['element']:<9} {r['id']} · {r['titre']}")


def _formats(args):
    from .recettes import formats
    tous = formats()
    if args.json:
        _json(tous)
        return
    for f in tous.values():
        print(f"{f['id']:<22} {f['titre']}")


def _references(args):
    from . import references
    resultats = references.chercher(args.intention, args.n, args.racine, args.chaine)
    if args.json:
        _json(resultats)
        return
    for m in resultats:
        print(f"{m['id']} · {m.get('chaine', '')} · {m.get('description', '')[:110]}")


def _verdict(args):
    from . import references
    references.verdict(args.id, args.valeur, args.commentaire, args.racine)
    print(f"{args.id} : {args.valeur}")


def ajouter(sous):
    """Ajoute `yi monter …` à l'analyseur principal."""
    m = sous.add_parser("monter", help="le montage long : plan, assemblage, porte, revue, export")
    ms = m.add_subparsers(dest="monter", required=True)

    s = ms.add_parser("plan", help="écrit un premier scenes.json depuis les mots du dérush")
    s.add_argument("dossier"); s.add_argument("--format", required=True); s.add_argument("--derush")
    s.add_argument("--forcer", action="store_true")
    s.set_defaults(action=_plan)

    s = ms.add_parser("valider", help="vérifie scenes.json sans rien rendre")
    s.add_argument("dossier")
    s.set_defaults(action=_valider)

    s = ms.add_parser("assembler", help="timeline, aperçu (ou final) et variantes depuis scenes.json")
    s.add_argument("dossier"); s.add_argument("--final", action="store_true")
    s.add_argument("--variantes", action="store_true", help="rend aussi chaque proposition des passages à comparer")
    s.add_argument("--sans-rendu", action="store_true", help="écrit seulement la timeline")
    s.set_defaults(action=_assembler)

    s = ms.add_parser("palmier", help="pose le plan dans Palmier Pro (sans rendu) ; --exporter sort final.mp4 normalisé")
    s.add_argument("dossier")
    s.add_argument("--exporter", action="store_true", help="exporte la dernière timeline posée (sur demande du créateur)")
    s.add_argument("--apercu", action="store_true",
                   help="exporte la dernière pose en 720p, image telle quelle, son normalisé : apercu.mp4 du passage")
    s.add_argument("--montrer", action="store_true", help="ouvre le projet dans une fenêtre de Palmier")
    s.add_argument("--sans-rendu", action="store_true", help="ne rend pas les modules de motion manquants")
    s.set_defaults(action=_palmier)

    s = ms.add_parser("controler", help="passe la porte mesurée du passage courant")
    s.add_argument("dossier"); s.add_argument("--final", action="store_true")
    s.set_defaults(action=_controler)

    s = ms.add_parser("exporter", help="XML FCP7 pour l'outil de montage de ton choix")
    s.add_argument("dossier"); s.add_argument("--sortie", help="relatif au dossier vidéo")
    s.set_defaults(action=_exporter)

    s = ms.add_parser("revue", help="pose la carte de revue et les choix A/B/C (porte ouverte exigée)")
    s.add_argument("dossier")
    s.set_defaults(action=_revue)

    s = ms.add_parser("suivante", help="ouvre la version suivante avec le plan et les choix répondus")
    s.add_argument("dossier")
    s.set_defaults(action=_suivante)

    s = ms.add_parser("recaler", help="ouvre la version suivante du montage, recalée sur un nouveau dérush (même plan)")
    s.add_argument("dossier"); s.add_argument("--derush", help="passage du dérush (par défaut, le dernier)")
    s.set_defaults(action=_recaler)

    s = ms.add_parser("regles", help="pose la carte des règles tirées des retours « Le style » (rien n'est écrit)")
    s.add_argument("dossier"); s.add_argument("fichier", help="JSON : [{retour, regle, section, fichier}]")
    s.set_defaults(action=_regles)

    s = ms.add_parser("apprendre", help="après la réponse : écrit les règles acceptées et le journal du créateur")
    s.add_argument("dossier"); s.add_argument("carte")
    s.add_argument("--projet", help="projet du créateur (défaut : le premier parent qui a .claude/youtube/)")
    s.set_defaults(action=_apprendre)

    s = ms.add_parser("mots", help="les mots dits entre deux instants")
    s.add_argument("dossier"); s.add_argument("--de", type=float, default=0.0); s.add_argument("--a", type=float)
    s.add_argument("--derush"); s.add_argument("--json", action="store_true")
    s.set_defaults(action=_mots)

    s = ms.add_parser("autour", help="scènes, passages, éléments et clips à des instants")
    s.add_argument("dossier"); s.add_argument("instants", type=_instants); s.add_argument("--marge", type=float, default=0.0)
    s.set_defaults(action=_autour)

    s = ms.add_parser("planche", help="planche d'images horodatées d'un rendu")
    s.add_argument("dossier"); s.add_argument("--fichier", help="rendu, relatif au dossier vidéo (défaut : l'aperçu)")
    s.add_argument("--instants", type=_instants); s.add_argument("--de", type=float); s.add_argument("--a", type=float)
    s.add_argument("--pas", type=float, default=2.0); s.add_argument("--colonnes", type=int, default=5)
    s.add_argument("--sortie", help="relatif au dossier vidéo")
    s.set_defaults(action=_planche)

    s = ms.add_parser("energie", help="niveau de la voix par 10 ms autour d'instants (coupe dans un silence)")
    s.add_argument("fichier"); s.add_argument("instants", type=_instants)
    s.add_argument("--fenetre", type=float, default=1.0); s.add_argument("--json", action="store_true")
    s.set_defaults(action=_energie)

    s = ms.add_parser("recettes", help="les recettes de montage (données du skill)")
    s.add_argument("--format"); s.add_argument("--famille"); s.add_argument("--json", action="store_true")
    s.add_argument("--index", action="store_true", help="réécrit skills/monter/recettes/INDEX.md")
    s.set_defaults(action=_recettes)

    s = ms.add_parser("formats", help="les formats de vidéo")
    s.add_argument("--json", action="store_true")
    s.set_defaults(action=_formats)

    s = ms.add_parser("references", help="trois moments de référence pour une intention (bibliothèque du créateur)")
    s.add_argument("intention"); s.add_argument("--n", type=int, default=5); s.add_argument("--chaine")
    s.add_argument("--racine", help="bibliothèque (défaut : [montage] references de yi.toml)")
    s.add_argument("--json", action="store_true")
    s.set_defaults(action=_references)

    s = ms.add_parser("verdict", help="note un moment de référence (ok ou ko) après la revue")
    s.add_argument("id"); s.add_argument("valeur", choices=["ok", "ko"]); s.add_argument("commentaire", nargs="?", default="")
    s.add_argument("--racine")
    s.set_defaults(action=_verdict)

    return m


__all__ = ["ajouter", "Path"]
