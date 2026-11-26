"""Commandes `yi motion …` : le moteur de motion DOM, pour le montage, la pub et les Shorts sans visage."""
import argparse
import json
from pathlib import Path


def _json(donnees):
    print(json.dumps(donnees, ensure_ascii=False, indent=1, default=str))


def _instants(texte):
    try:
        return [float(x) for x in texte.split(",") if x.strip()]
    except ValueError as erreur:
        raise argparse.ArgumentTypeError("instants en secondes séparés par des virgules") from erreur


def _format(texte):
    try:
        largeur, hauteur = (int(x) for x in texte.lower().split("x"))
        return largeur, hauteur
    except ValueError as erreur:
        raise argparse.ArgumentTypeError("format attendu : 1920x1080") from erreur


def _verifier(args):
    from . import verifier
    _json(verifier())


def _preparer(args):
    from . import preparer
    _json(preparer(args.racine, args.mots, jusqua=args.jusqua))


def _rendre(args):
    from . import rendre
    largeur, hauteur = args.format or (None, None)
    rendu = rendre(args.racine, args.module, args.sortie, images=args.images, ips=args.ips, largeur=largeur,
                   hauteur=hauteur, debut_s=args.t0, webm=args.webm, forcer=args.forcer,
                   sons=Path(args.sons) if args.sons else None, clic=args.clic)
    print(f"{rendu['video']} · {rendu['images']} images à {rendu['fps']} i/s"
          + (f" · sons {rendu['audio']}" if rendu.get("audio") else "") + (" · déjà rendu" if rendu.get("cache") else ""))
    for alerte in rendu.get("alertes_son", []):
        print(f"alerte son : {alerte}")
    erreurs = (rendu.get("controle_sons") or {}).get("erreurs") or []
    for erreur in erreurs:
        print(f"erreur son : {erreur}")
    if erreurs:
        from ...cli import PorteFermee
        raise PorteFermee()


def _palette(args):
    from ...reglages import charger
    from . import palette as P
    if args.squelette:
        _json(P.squelette())
        return
    banque = Path(args.banque) if args.banque else P.banque_des_reglages(charger())
    f = P.trouver(banque)
    if f is None:
        print(f"aucun {P.NOM} dans {banque} : les cartes gardent l'ancien comportement (sample nommé par la carte). "
              f"`yi motion palette --squelette` donne un fichier à remplir.")
        return
    palette = P.charger(f)
    print(f"{f} · version {palette['version']}"
          + (f" · palette livrée avec le kit (aucun {P.NOM} dans {banque})" if P.livree(f) else ""))
    absents = []
    for role in P.ROLES:
        r = palette["roles"].get(role)
        if r is None:
            print(f"  {role:<11} absent : une carte qui le demande ne se pose pas")
        elif r["muet"]:
            print(f"  {role:<11} muet")
        else:
            prises = ", ".join(f"{p['fichier']} (attaque {p['attaque_s'] * 1000:.0f} ms{' mesurée' if p['mesuree'] else ''})"
                               for p in r["prises"])
            print(f"  {role:<11} {r['gain_db']:+.0f} dB · {prises}")
            absents += [p["fichier"] for p in r["prises"] if not p["present"]]
    if absents:
        from ...cli import PorteFermee
        print(f"prises introuvables : {', '.join(absents)}")
        raise PorteFermee()


def _planche(args):
    from . import planche
    _json(planche(args.racine, args.module, args.instants, args.colonnes))


def _determinisme(args):
    from . import determinisme
    resultat = determinisme(args.racine, args.module, args.instants)
    _json(resultat)
    if not resultat["ok"]:
        from ...cli import PorteFermee
        raise PorteFermee()


def _comparer(args):
    from . import comparer
    passages = json.loads(Path(args.passages).read_text(encoding="utf-8"))
    passages = passages.get("passages", passages) if isinstance(passages, dict) else passages
    for f in comparer(passages, args.refs, args.rendus, args.sortie, args.moment):
        print(f)


def ajouter(sous):
    m = sous.add_parser("motion", help="le moteur de motion DOM : préparer, rendre, contrôler un module")
    ms = m.add_subparsers(dest="motion", required=True)

    s = ms.add_parser("verifier", help="Playwright et Chromium démarrent-ils ?")
    s.set_defaults(action=_verifier)

    s = ms.add_parser("preparer", help="crée ou complète un projet de motion (mots.js depuis mots.json)")
    s.add_argument("racine"); s.add_argument("--mots", help="mots.json canonique"); s.add_argument("--jusqua", type=float)
    s.set_defaults(action=_preparer)

    s = ms.add_parser("rendre", help="rend modules/<module>.js (verrou des rendus lourds, cache par empreinte)")
    s.add_argument("racine"); s.add_argument("module"); s.add_argument("--sortie")
    s.add_argument("--images", type=int); s.add_argument("--ips", type=int); s.add_argument("--format", type=_format)
    s.add_argument("--t0", type=float, help="départ de l'horloge du module sur l'horloge des mots")
    s.add_argument("--sons", help="banque de bruitages (défaut : [banques] sons)"); s.add_argument("--clic")
    s.add_argument("--webm", action="store_true"); s.add_argument("--forcer", action="store_true")
    s.set_defaults(action=_rendre)

    s = ms.add_parser("palette", help="la palette des sons de la banque : rôles, prises, attaques, fichiers absents")
    s.add_argument("--banque", help="dossier de la banque (défaut : [banques] sons)")
    s.add_argument("--squelette", action="store_true", help="affiche un palette.json à remplir (n'écrit rien)")
    s.set_defaults(action=_palette)

    s = ms.add_parser("planche", help="planche de contrôle aux instants donnés (secondes locales)")
    s.add_argument("racine"); s.add_argument("module"); s.add_argument("instants", type=_instants)
    s.add_argument("--colonnes", type=int, default=4)
    s.set_defaults(action=_planche)

    s = ms.add_parser("determinisme", help="deux rendus des mêmes instants doivent être identiques")
    s.add_argument("racine"); s.add_argument("module"); s.add_argument("instants", type=_instants)
    s.set_defaults(action=_determinisme)

    s = ms.add_parser("comparer", help="planche proposition contre référence pour chaque passage")
    s.add_argument("passages", help="JSON : [{id, refs: [idA, idB, idC]}]")
    s.add_argument("--refs", required=True, help="bibliothèque de références"); s.add_argument("--rendus", required=True)
    s.add_argument("--sortie", required=True); s.add_argument("--moment", type=float, default=0.6)
    s.set_defaults(action=_comparer)
    return m
