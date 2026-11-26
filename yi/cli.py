"""Ligne de commande `yi` : ce que les skills appellent, toujours les mêmes commandes.

Codes de sortie : 0 réussi, 2 demande refusée (contrat, usage), 3 délai d'attente dépassé, 4 porte fermée,
5 outil ou service indisponible (ffmpeg, clé de transcription), 6 carte attendue remplacée ou retirée (`yi attendre`).
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

from . import VERSION
from .cartes import DejaRepondue, attendre, poser, repondre
from .contrat import STATUTS_ETAPE, ContratInvalide
from .projet import Projet, VerrouIndisponible
from .diffusion import EnvoiImpossible
from .generation import GenerateurIndisponible
from .reglages import ReglagesInvalides


class PorteFermee(Exception):
    pass


def _option(texte):
    valeur, separateur, libelle = texte.partition("=")
    if not separateur:
        raise argparse.ArgumentTypeError(f"option « {texte} » : format valeur=Libellé attendu")
    return valeur.strip(), libelle.strip()


def _creer(args):
    projet = Projet.creer(args.dossier, args.titre, args.chaine, args.type)
    print(projet.racine)


def _etat(args):
    projet = Projet(args.dossier)
    etat = projet.etat()
    if args.json:
        print(json.dumps(etat, ensure_ascii=False, indent=1))
        return
    print(projet.projet()["titre"])
    for nom, etape in etat["etapes"].items():
        methode = f" · méthode {etape['methode']}" if etape.get("methode") else ""
        print(f"  {nom:<10} {etape['statut']:<9} v{etape['version']}{methode}  {etape['message']}")
    ouvertes = [c for c in etat["cartes"] if c["statut"] == "ouverte"]
    for carte in ouvertes:
        print(f"  carte ouverte : {carte['id']} · {carte['question']}")


def _liste(args):
    from .reglages import charger, chemin
    travail = chemin(args.travail) if args.travail else chemin(charger()["travail"]["dossier"])
    trouves = sorted(set(travail.glob("*/projet.json")) | set(travail.glob("*/*/projet.json")))
    if not trouves:
        print(f"aucune vidéo dans {travail}")
    for fichier in trouves:
        projet = Projet(fichier.parent)
        etat = projet.etat()
        actives = [n for n, e in etat["etapes"].items() if e["statut"] != "fait"]
        ouvertes = sum(c["statut"] == "ouverte" for c in etat["cartes"])
        resume = ", ".join(f"{n} {etat['etapes'][n]['statut']}" for n in actives) or "rien en cours"
        alerte = f" · {ouvertes} à toi" if ouvertes else ""
        print(f"{fichier.parent.relative_to(travail).as_posix()}  ·  {projet.projet()['titre']}  ·  {resume}{alerte}")


def _version(args):
    from . import methodes
    projet = Projet(args.dossier)
    methode = None
    if args.etape in methodes.skills():
        # le passage d'un skill à méthodes porte la sienne : celle notée sur la vidéo, sinon le réglage ou le défaut
        methode, _ = methodes.choisir(args.etape, args.methode, projet)
    elif args.methode:
        raise ContratInvalide(f"l'étape {args.etape} n'a pas de méthodes (skills à méthodes : {', '.join(methodes.skills())})")
    _, relatif = projet.nouvelle_version(args.etape, methode)
    print(relatif)
    if methode:
        print(f"méthode {methode}", file=sys.stderr)


def _methodes(args):
    from . import methodes
    from .reglages import charger
    if args.action_methodes == "choisir":
        projet = Projet(args.dossier)
        nom, origine = methodes.choisir(args.skill, args.methode, projet)
        methodes.noter(projet, args.skill, nom)
        fichier = methodes.dossier(args.skill, nom) / methodes.FICHIER
        if args.json:
            _json({"skill": args.skill, "methode": nom, "origine": origine, "fichier": str(fichier),
                   "archivee": fichier.parent.parent.name == "archives"})
        else:
            print(nom)
            print(f"{fichier}  ({origine})")
        return
    if args.action_methodes == "verifier":
        problemes = methodes.verifier()
        for probleme in problemes:
            print(f"yi : {probleme}", file=sys.stderr)
        if problemes:
            raise PorteFermee()
        print(f"méthodes conformes : {', '.join(methodes.skills())}")
        return
    liste = methodes.lister(reglages=charger())
    if args.json:
        _json(liste)
        return
    for skill in liste:
        reglage = f", réglée sur {skill['reglage']} dans yi.toml" if skill["reglage"] else ""
        print(f"/yi:{skill['skill']} · par défaut {skill['defaut']}{reglage}")
        for m in skill["methodes"]:
            etat = " (par défaut)" if m["defaut"] else " (archivée)" if m["archivee"] else ""
            print(f"  {m['nom']}{etat} : {m['resume']}")
            if m["change"]:
                print(f"      ce qui change : {m['change']}")
        print(f"  pour une fois : /yi:{skill['skill']} <vN> · pour toujours : [methode] {skill['skill']} = \"vN\" dans yi.toml")


ETAPES_A_PORTE = ("derush", "monter", "shorts")   # celles dont la porte mesurée décide du « fait »


def _etape(args):
    projet = Projet(args.dossier)
    if args.statut == "fait":
        from .controles import derniere_porte
        porte = derniere_porte(projet, args.etape)
        if porte is None and args.etape in ETAPES_A_PORTE:
            print(f"yi : l'étape {args.etape} se fait après sa porte : lance d'abord son contrôle "
                  f"(`yi {'controler <dossier> shorts' if args.etape == 'shorts' else args.etape + ' controler <dossier>'}`)",
                  file=sys.stderr)
            raise PorteFermee()
        if porte is not None and not porte["ok"]:
            echecs = ", ".join(c["nom"] for c in porte["controles"] if not c["ok"])
            print(f"yi : la porte de {porte['passage']} est fermée ({echecs}) : l'étape ne peut pas être faite",
                  file=sys.stderr)
            raise PorteFermee()
    projet.etape(args.etape, args.statut, args.message)


def _carte(args):
    projet = Projet(args.dossier)
    options = [{"valeur": v, "libelle": l} for v, l in args.option]
    par_valeur = {o["valeur"]: o for o in options}
    for cle, couples in (("montre", args.option_montre), ("detail", args.option_detail)):
        for valeur, texte in couples:
            if valeur not in par_valeur:
                raise ContratInvalide(f"--option-{cle} : option « {valeur} » inconnue")
            par_valeur[valeur][cle] = texte
    revue = None
    if args.revue:
        revue = json.loads(projet.chemin(args.revue).read_text(encoding="utf-8"))
    tri = None
    if args.tri:
        if revue is not None:
            raise ContratInvalide("--revue et --tri ne vont pas ensemble")
        tri = json.loads(projet.chemin(args.tri).read_text(encoding="utf-8"))
    type_ = "revue" if revue is not None else "tri" if tri is not None else "choix"
    carte = poser(projet, args.id, args.etape, args.question, options, args.libre, args.montre, type_, revue,
                  args.recommande, tri, sujet=args.sujet, garder_ouverte=args.garder_ouverte)
    print(carte["id"])   # la carte déjà ouverte avec la même question, si la commande a été relancée
    if carte["id"] != args.id:
        print(f"yi : la même question est déjà ouverte sous « {carte['id']} », rien de neuf n'a été posé", file=sys.stderr)


def _retirer(args):
    from .cartes import retirer
    retirer(Projet(args.dossier), args.carte)
    print(args.carte)


def _battement(args):
    from . import presence
    projet = Projet(args.dossier)
    if args.fin:
        presence.lacher(projet, args.etape)
        return
    ancien = presence.lire(projet, args.etape) or {}
    presence.tenir(projet, args.etape, depuis=ancien.get("depuis"))


def _cout(args):
    print(json.dumps(Projet(args.dossier).cout(args.etape, args.montant, args.devise, args.libelle), ensure_ascii=False))


def _repondre(args):
    complements = {"lecture": args.lecture} if args.lecture else {}
    if args.rejeter:   # la revue d'un dérush, depuis le chat : les retraits que le créateur ne veut pas
        complements["retraits"] = {ident: {"statut": "rejeter"} for ident in args.rejeter}
    reponse = repondre(Projet(args.dossier), args.carte, args.valeur, args.texte, args.source, complements)
    print(json.dumps(reponse, ensure_ascii=False))


def _attendre(args):
    from .cartes import CarteFermee
    try:
        reponse = attendre(Projet(args.dossier), args.carte, args.delai)
    except CarteFermee as fermee:
        # l'attente réveille la session, qui suit la nouvelle carte (`remplacee_par`) au lieu d'un retour inventé
        print(json.dumps({"carte": fermee.carte_id, "remplacee_par": fermee.remplacee_par}, ensure_ascii=False))
        print(f"yi : {fermee}", file=sys.stderr)
        raise SystemExit(6) from None
    print(json.dumps(reponse, ensure_ascii=False))


def _json(donnees):
    print(json.dumps(donnees, ensure_ascii=False, indent=1))


# Lancé par un assistant, le terminal peut sembler interactif (Codex ouvre un pseudo-terminal) sans que personne ne
# puisse y répondre : la question attendrait, puis tomberait sur EOFError. L'assistant pose la question dans le chat.
_ASSISTANTS = ("CLAUDECODE", "CODEX_THREAD_ID", "CODEX_SANDBOX", "CODEX_SANDBOX_NETWORK_DISABLED", "CODEX_VERSION")


def _choix_generateur(args):
    """Le générateur d'images : celui demandé, sinon la question dans un terminal où quelqu'un tape, sinon rien
    (le choix déjà écrit, ou Labs par défaut, que /yi:demarrer fait confirmer)."""
    from . import generation
    if args.images:
        return generation.ecrire_choix(args.images)
    fichier = generation.fichier_reglages()
    deja = fichier.is_file() and "[generation]" in fichier.read_text(encoding="utf-8")
    if deja or not sys.stdin.isatty() or any(os.environ.get(v) for v in _ASSISTANTS):
        return None
    try:
        return generation.ecrire_choix(generation.demander_choix())
    except (EOFError, KeyboardInterrupt):
        print("", flush=True)
        return None


def _installer(args):
    """Code 0 quand tout est prêt, 4 quand quelque chose manque encore (la liste dit quoi)."""
    from . import installer
    if args.cle:
        print(installer.ranger_cle(args.cle))
        return
    if args.verifier:
        e = installer.etat(essayer=True)
        print(installer.resume(e))
        if not installer.complet(e):
            raise PorteFermee()
        return
    ecrit = _choix_generateur(args)
    if ecrit is not None:
        print(f"Générateur d'images écrit dans {ecrit}", flush=True)
    try:
        e = installer.installer(sans_motion=args.sans_motion)
    except (subprocess.CalledProcessError, RuntimeError, OSError) as erreur:
        print(f"yi : la préparation s'est arrêtée ({erreur})", file=sys.stderr)
        e = installer.etat()
    print(installer.resume(e))
    if not installer.complet(e):
        raise PorteFermee()


def _diffuser_valider(args):
    from . import controles
    from .diffusion import valider
    _, _, liste = valider(Projet(args.dossier))
    print(controles.resume({"etape": "diffuser", "passage": "plan.json", "ok": all(c["ok"] for c in liste),
                            "controles": liste}))
    if not all(c["ok"] for c in liste):
        raise PorteFermee()


def _comptes(textes):
    comptes = {}
    for texte in textes:
        plateforme, _, ident = texte.partition("=")
        if not ident:
            raise ContratInvalide(f"--compte {texte!r} : attendu plateforme=identifiant")
        comptes[plateforme] = ident
    return comptes


def _diffuser_commandes(args):
    from .diffusion import postiz_commandes
    print(postiz_commandes(Projet(args.dossier), _comptes(args.compte)), end="")


def _diffuser_noter(args):
    from .diffusion import noter
    _json(noter(Projet(args.dossier), args.plateforme, args.statut, args.url, args.detail))


def _diffuser_controler(args):
    from . import controles
    from .diffusion import controler
    projet = Projet(args.dossier)
    resultat = controles.porte(projet, "diffuser", controler(projet))
    print(controles.resume(resultat))
    if not resultat["ok"]:
        raise PorteFermee()


def _identite_etat(args):
    from .identite import MIN_PHOTOS, dossier, etat
    donnees = etat()
    if args.json:
        print(json.dumps(donnees, ensure_ascii=False, indent=1))
    elif donnees is None:
        print(f"aucune banque de visages validée dans {dossier()} (il en faut {MIN_PHOTOS} captures) : "
              "lance `yi identite proposer`")
    else:
        print(f"banque de visages validée le {donnees['valide_le']} ({dossier()}), par séance et expression :")
        for photo in sorted(donnees["photos"], key=lambda p: (p.get("eviter", False), p.get("seance", ""),
                                                              p.get("expression", ""))):
            classe = " · ".join(x for x in (photo.get("pose"), photo.get("expression")) if x)
            print(f"  {'(à éviter) ' if photo.get('eviter') else ''}{photo['chemin']}  ({classe + ' · ' if classe else ''}"
                  f"séance {photo.get('seance') or photo['source']}{', ' + photo['note'] if photo.get('note') else ''})")
    if donnees is None:
        raise PorteFermee()


def _identite_proposer(args):
    from .identite import proposer
    carte, nombre = proposer(Projet(args.dossier), args.source, args.par_video)
    print(f"{carte} · {nombre} candidates")


def _identite_valider(args):
    from .identite import valider
    donnees = valider(Projet(args.dossier), args.carte)
    print(f"{len(donnees['photos'])} photos d'identité gardées pour toujours")


def _identite_visuel(args):
    """`yi identite visuel` : le style en vigueur ; `<dossier>` : pose la carte ; `valider <dossier> [carte]` : l'écrit."""
    from . import visuel
    mots = list(args.mots)
    if not mots:
        choix = visuel.lire()
        f = visuel.chemin()
        if args.json:
            print(json.dumps({"fichier": str(f), "existe": f.is_file(), **visuel.resoudre(choix)}, ensure_ascii=False, indent=1))
        else:
            print(f"identité visuelle {'choisie' if f.is_file() else 'par défaut (aucun choix)'} : accent {choix['accent']}, "
                  f"fond {choix['fond']}, polices {choix['polices']} ({f})")
        return
    if mots[0] == "valider":
        if len(mots) not in (2, 3):
            raise ContratInvalide("usage : yi identite visuel valider <dossier> [carte]")
        projet = Projet(mots[1])
        fiche = visuel.valider_carte(projet, mots[2] if len(mots) == 3 else None,
                                     forcer={k: getattr(args, k) for k in ("accent", "fond", "polices")})
        print(f"identité visuelle écrite dans {visuel.chemin()} : accent {fiche['accent']}, fond {fiche['fond']}, "
              f"polices {fiche['polices']}")
        return
    if len(mots) != 1:
        raise ContratInvalide("usage : yi identite visuel <dossier> | yi identite visuel valider <dossier> [carte]")
    carte = visuel.proposer(Projet(mots[0]))
    print(f"{carte} · le style des cartes animées à choisir dans le chat (accent, fond, polices)")


def _ressemblance(args):
    """Code 0 : lui ou à revoir ; 4 : pas lui, visage de la source gardé ou sans visage (à rejeter sans le montrer)."""
    from .visage import ressemblance
    if args.empreinte:
        try:
            fiche = ressemblance.construire()
        except ressemblance.SansIdentite as erreur:
            print(f"yi : {erreur}", file=sys.stderr)
            raise PorteFermee() from erreur
        print(f"empreinte du créateur construite sur {fiche['visages']} visages de sa banque"
              + (f" ({len(fiche['ecartees'])} écartés, trop différents des autres)" if fiche["ecartees"] else ""))
        if not args.image:
            return
    if not args.image:
        raise ValueError("ressemblance : donne une image, ou --empreinte pour reconstruire l'empreinte")
    try:
        reference = ressemblance.charger()
    except ressemblance.SansIdentite as erreur:
        print(f"yi : {erreur}", file=sys.stderr)
        raise PorteFermee() from erreur
    resultats = []
    for image in args.image:
        if not Path(image).is_file():
            raise FileNotFoundError(image)
        resultats.append(ressemblance.noter(image, reference, args.source))
    if args.json:
        print(json.dumps(resultats[0] if len(resultats) == 1 else resultats, ensure_ascii=False, indent=1))
    else:
        for r in resultats:
            print(ressemblance.resume(r))
    if any(r["verdict"] in ressemblance.REJETS for r in resultats):
        raise PorteFermee()


def _flow(args):
    """Code 0 : fait ; 2 : usage ; 3 : navigateur injoignable ; 4 : Flow a refusé (crédits, libellé, aucun résultat)."""
    from . import flow
    if args.sous_commande == "logos":
        print(flow.logos(args.logo, Path(args.sortie).expanduser()))
        return
    if args.sous_commande == "flouter":
        sortie, n = flow.flouter(args.image, Path(args.sortie).expanduser())
        print(f"{sortie} · {n} visage(s) flouté(s)")
        return
    if args.sous_commande == "planche":
        sortie, notes = flow.planche(args.image, Path(args.sortie).expanduser(), args.noter, args.source, args.colonnes)
        for n in notes:
            print(f"{n['image']} · {n['verdict']}" + (f" · {n['score']:.2f}" if n["score"] is not None else ""))
        print(sortie)
        return
    if args.sous_commande is None:
        raise ValueError("flow : nouveau, importer, generer, telecharger, lister, etat, logos, flouter ou planche (yi flow --help)")
    if args.sous_commande == "generer":
        flow.liste_json(args.liste)
        arguments = ["generer", args.projet, args.liste, args.dossier]
    elif args.sous_commande == "telecharger":
        arguments = ["telecharger", args.projet, args.nom, args.fichier, args.taille]
    elif args.sous_commande == "nouveau":
        arguments = ["nouveau", args.titre]
    elif args.sous_commande == "importer":
        arguments = [args.projet, *args.fichier]
    else:
        arguments = [args.sous_commande, args.projet]
    try:
        code = flow.piloter(arguments, importer=args.sous_commande == "importer")
    except flow.PiloteIndisponible as erreur:
        print(f"yi : {erreur}", file=sys.stderr)
        raise SystemExit(3) from erreur
    if code:
        raise SystemExit(code)


def _image(args):
    from .generation import generer_image
    print(generer_image(args.prompt, Path(args.sortie).expanduser(), args.reference))


def _reglages(args):
    from .reglages import charger
    _json(charger())


def _mesurer(args):
    from .media import mesurer_sonie, sonder
    infos = sonder(args.fichier)
    if infos["audio"] is not None:
        infos["sonie"] = mesurer_sonie(args.fichier)
    _json(infos)


def _extraire_voix(args):
    from .media import extraire_voix
    print(extraire_voix(args.source, args.sortie))


def _normaliser(args):
    from .media import normaliser
    _json(normaliser(args.source, args.sortie))


def _accelerer(args):
    from .media import accelerer
    from .reglages import charger
    facteur = args.facteur if args.facteur is not None else charger()["shorts"]["vitesse"]
    _json(accelerer(args.source, args.sortie, facteur))


def _transcrire(args):
    from . import transcription
    canonique = transcription.transcrire(args.audio, args.sortie, args.terme)
    if args.lignes:
        Path(args.lignes).write_text("\n".join(transcription.lignes(canonique)) + "\n", encoding="utf-8")
    mots = transcription.mots(canonique)
    print(f"{len(mots)} mots · {canonique['duration_seconds']:.1f} s · {canonique['service']} → {args.sortie}")


def _duree(texte):
    valeur, _, tolerance = texte.partition(":")
    try:
        return float(valeur), float(tolerance or 0.5)
    except ValueError as erreur:
        raise argparse.ArgumentTypeError("durée attendue au format secondes[:tolérance], par exemple 60:1") from erreur


def _format(texte):
    try:
        taille, _, ips = texte.partition("@")
        largeur, hauteur = (int(x) for x in taille.lower().split("x"))
        return largeur, hauteur, float(ips) if ips else None
    except ValueError as erreur:
        raise argparse.ArgumentTypeError("format attendu : 1920x1080 ou 1080x1920@30") from erreur


def _controler(args):
    from . import controles
    projet = Projet(args.dossier)
    liste = []
    if args.fichier:
        fichier = projet.chemin(args.fichier)
        if args.sonie:
            liste += controles.sonie(fichier)
        if args.duree:
            liste += controles.duree(fichier, *args.duree)
        if args.format:
            liste += controles.format_video(fichier, *args.format)
        if args.synchro:
            liste += controles.synchro(fichier)
    if args.attendu:
        liste += controles.fichiers(projet.chemin(controles.dossier_passage(projet, args.etape)), args.attendu)
    if not liste:
        raise ContratInvalide("aucun contrôle demandé")
    resultat = controles.porte(projet, args.etape, liste)
    print(controles.resume(resultat))
    if not resultat["ok"]:
        raise PorteFermee()


def _passage():
    try:
        from .derush.passage import Passage
    except ImportError as erreur:
        from .media import ErreurMedia
        raise ErreurMedia(f"le dérush a besoin de numpy et d'onnxruntime ({erreur.name} manque) : "
                          "installe-les dans le Python qui lance yi") from erreur
    return Passage


def _derush_analyser(args):
    passage = _passage().analyser(args.dossier, args.rush, args.script, args.terme, args.transcription)
    analyse = passage.analyse()
    print(passage.relatif)
    print(f"{len(analyse['rushes'])} rush(es), {analyse['mots']} mots · transcript : {passage.rel('transcript.txt')}"
          f" · repères : {passage.rel('candidats.json')}")


def _derush_proposer(args):
    _json(_passage().courant(args.dossier).proposer())


def _derush_appliquer(args):
    _json(_passage().courant(args.dossier).appliquer())


def _derush_angle(args):
    """Un autre rush filmé en même temps (la seconde caméra d'un podcast), coupé comme le dérush sur une plage de sa sortie."""
    import json
    from .derush import rendu
    passage = _passage().courant(args.dossier)
    plan = json.loads(passage.fichier("plan.json").read_text(encoding="utf-8"))
    segments = sorted(plan.get("segments", []), key=lambda s: s["sortie_debut"])
    if not segments:
        raise ValueError(f"{passage.rel('plan.json')} n'a aucun segment : lance d'abord yi derush appliquer")
    source = passage.projet.chemin(args.rush)
    if not source.is_file():
        raise FileNotFoundError(f"rush introuvable : {source}")
    sortie = Path(args.sortie).resolve()
    rush = {"chemin": str(source), "absolu": str(source), "decalage_s": -args.decalage, "ips": float(plan.get("ips", 30.0))}
    n = rendu.rendre_extrait([(s["debut"], s["fin"]) for s in segments], rush, args.debut, args.fin, sortie,
                             plan.get("fondu_s", 0.0), passage.reglages)
    print(f"{sortie} · {n} images ({n / rush['ips']:.2f} s) de {args.rush}, horloge de la sortie de {passage.relatif}")


def _derush_extrait(args):
    """Une plage de la sortie du dérush, image et voix : le dérush ne rend plus derush.mp4, la prise se coupe à la source."""
    from .montage.derush import Derush
    from .reglages import charger
    projet = Projet(args.dossier)
    derush = Derush(projet, args.passage) if args.passage else Derush.dernier(projet)
    sortie = Path(args.sortie).resolve()
    n = derush.rendre_plage(sortie, args.debut, args.fin, charger(depart=projet.racine))
    print(f"{sortie} · {n} images de la sortie de {derush.relatif}, de {args.debut:g} à {args.fin:g} s")


def _derush_controler(args):
    from . import controles
    resultat, _ = _passage().courant(args.dossier).controler(args.accepter, args.redite_voulue, args.carte)
    print(controles.resume(resultat))
    if not resultat["ok"]:
        raise PorteFermee()


# Les commandes du kit complet, absentes de cette édition : `yi` répond par un renvoi, pas par une erreur d'usage.
_KIT_COMPLET = {('shorts',): ('les Shorts font', 'https://yannishaismann.com/youtube-ingenieur?utm_source=pack_gratuit&utm_medium=commande&utm_campaign=equipe_agents&utm_content=shorts', ''), ('pub',): ('la pub sponsor fait', 'https://yannishaismann.com/youtube-ingenieur?utm_source=pack_gratuit&utm_medium=commande&utm_campaign=equipe_agents&utm_content=pub', ''), ('dessins',): ('les dessins animés font', 'https://yannishaismann.com/youtube-ingenieur?utm_source=pack_gratuit&utm_medium=commande&utm_campaign=equipe_agents&utm_content=dessins', ''), ('veille',): ('le repérage des vidéos qui ont déjà percé fait', 'https://yannishaismann.com/youtube-ingenieur?utm_source=pack_gratuit&utm_medium=commande&utm_campaign=equipe_agents&utm_content=reperage', ''), ('regie',): ('la régie fait', 'https://yannishaismann.com/youtube-ingenieur?utm_source=pack_gratuit&utm_medium=commande&utm_campaign=equipe_agents&utm_content=regie', ' Dans cette édition, chaque décision se pose et se répond dans le chat.'), ('lien',): ('la régie fait', 'https://yannishaismann.com/youtube-ingenieur?utm_source=pack_gratuit&utm_medium=commande&utm_campaign=equipe_agents&utm_content=regie', ' Dans cette édition, chaque décision se pose et se répond dans le chat.'), ('exemple',): ('la première mission de la régie fait', 'https://yannishaismann.com/youtube-ingenieur?utm_source=pack_gratuit&utm_medium=commande&utm_campaign=equipe_agents&utm_content=regie', ' Dans cette édition, chaque décision se pose et se répond dans le chat.'), ('monter', 'intro'): ("l'intro de podcast fait", 'https://yannishaismann.com/youtube-ingenieur?utm_source=pack_gratuit&utm_medium=commande&utm_campaign=equipe_agents&utm_content=podcast', ''), ('monter', 'intro-moments'): ("l'intro de podcast fait", 'https://yannishaismann.com/youtube-ingenieur?utm_source=pack_gratuit&utm_medium=commande&utm_campaign=equipe_agents&utm_content=podcast', ''), ('monter', 'intro-ecarts'): ("l'intro de podcast fait", 'https://yannishaismann.com/youtube-ingenieur?utm_source=pack_gratuit&utm_medium=commande&utm_campaign=equipe_agents&utm_content=podcast', ''), ('diffuser', 'comptes'): ('la publication automatique fait', 'https://yannishaismann.com/youtube-ingenieur?utm_source=pack_gratuit&utm_medium=commande&utm_campaign=equipe_agents&utm_content=publication', ' Dans cette édition, /yi:diffuser publie depuis ton navigateur ou par Postiz.'), ('diffuser', 'publier'): ('la publication automatique fait', 'https://yannishaismann.com/youtube-ingenieur?utm_source=pack_gratuit&utm_medium=commande&utm_campaign=equipe_agents&utm_content=publication', ' Dans cette édition, /yi:diffuser publie depuis ton navigateur ou par Postiz.')}
_TYPES_DU_KIT = {'shorts': ('shorts',), 'pub': ('pub',)}


def _au_dela(argv):
    """Le renvoi vers le kit complet quand la commande demandée en fait partie, sinon None."""
    cle = None
    if argv[:1] == ["creer"]:
        for i, mot in enumerate(argv):
            valeur = mot[7:] if mot.startswith("--type=") else argv[i + 1] if mot == "--type" and i + 1 < len(argv) else None
            cle = _TYPES_DU_KIT.get(valeur, cle)
    for n in (2, 1):
        if cle is None and tuple(argv[:n]) in _KIT_COMPLET:
            cle = tuple(argv[:n])
    if cle is None:
        return None
    sujet, adresse, ici = _KIT_COMPLET[cle]
    return f"yi : {sujet} partie de YouTube Ingénieur, le kit complet.{ici}\n{adresse}"


def analyseur():
    p = argparse.ArgumentParser(prog="yi", description="Outils de YouTube Ingénieur v1.")
    p.add_argument("--version", action="version", version=f"yi {VERSION}")
    sous = p.add_subparsers(dest="commande", required=True)

    s = sous.add_parser("creer", help="crée le dossier d'une vidéo")
    s.add_argument("dossier"); s.add_argument("--titre", required=True); s.add_argument("--chaine", required=True)
    s.add_argument("--type", default="video", choices=["video"])
    s.set_defaults(action=_creer)

    s = sous.add_parser("etat", help="affiche où en est la vidéo")
    s.add_argument("dossier"); s.add_argument("--json", action="store_true")
    s.set_defaults(action=_etat)

    s = sous.add_parser("liste", help="les vidéos du dossier de travail et ce qui y attend")
    s.add_argument("--travail", help="dossier de travail (par défaut, celui des réglages)")
    s.set_defaults(action=_liste)

    s = sous.add_parser("version", help="ouvre le passage suivant d'une étape et affiche son dossier")
    s.add_argument("dossier"); s.add_argument("etape")
    s.add_argument("--methode", help="pour un skill à méthodes : impose la méthode de ce passage (v1, v2…)")
    s.set_defaults(action=_version)

    s = sous.add_parser("methodes", help="les méthodes de chaque skill (emballer, miniatures), celle par défaut et ce qui change")
    s.add_argument("--json", action="store_true")
    s.set_defaults(action=_methodes, action_methodes=None)
    methodes = s.add_subparsers(dest="action_methodes")
    d = methodes.add_parser("choisir", help="choisit la méthode d'un skill pour une vidéo, la note et affiche son fichier")
    d.add_argument("dossier"); d.add_argument("skill")
    d.add_argument("methode", nargs="?", help="la méthode demandée (v1, v2…) ; sans elle : vidéo, réglage, défaut")
    d.add_argument("--json", action="store_true")
    d = methodes.add_parser("verifier", help="porte : la méthode par défaut existe et aucune méthode gelée n'a changé")

    s = sous.add_parser("etape", help="change le statut d'une étape")
    s.add_argument("dossier"); s.add_argument("etape"); s.add_argument("statut", choices=sorted(STATUTS_ETAPE))
    s.add_argument("message", nargs="?", default="")
    s.set_defaults(action=_etape)

    s = sous.add_parser("carte", help="pose une décision pour l'humain")
    s.add_argument("dossier"); s.add_argument("--id", required=True); s.add_argument("--etape", required=True)
    s.add_argument("--question", required=True)
    s.add_argument("--option", action="append", type=_option, required=True, help="valeur=Libellé, répétable")
    s.add_argument("--libre", action="store_true", help="accepte une note en texte")
    s.add_argument("--montre", action="append", default=[], help="fichier à montrer, répétable")
    s.add_argument("--recommande", help="valeur de l'option conseillée (v1.1)")
    s.add_argument("--option-montre", action="append", default=[], type=_option,
                   help="valeur=chemin : média de cette option, pour une planche A/B/C (v1.1)")
    s.add_argument("--option-detail", action="append", default=[], type=_option,
                   help="valeur=phrase : explication de cette option (v1.1)")
    s.add_argument("--revue", help="fichier JSON du dossier vidéo qui décrit la revue : la carte devient une revue (v1.1)")
    s.add_argument("--tri", help="fichier JSON du dossier vidéo qui décrit le tri (section `tri`) : la carte devient un tri, "
                                 "à garder ou retirer élément par élément (demande --libre)")
    s.add_argument("--sujet", help="sujet de la carte (par défaut, son identifiant sans ses marques de version) : une "
                                   "carte ouverte du même sujet et de la même étape est remplacée")
    s.add_argument("--garder-ouverte", action="store_true",
                   help="ne remplace pas la carte ouverte du même sujet (plusieurs questions voulues en parallèle)")
    s.set_defaults(action=_carte)

    s = sous.add_parser("retirer", help="ferme une carte ouverte sans réponse, parce qu'elle n'est plus d'actualité")
    s.add_argument("dossier"); s.add_argument("carte")
    s.set_defaults(action=_retirer)

    s = sous.add_parser("battement", help="signe de vie d'une étape pour la régie, entre deux gestes longs d'un skill")
    s.add_argument("dossier"); s.add_argument("etape")
    s.add_argument("--fin", action="store_true", help="efface le signe de vie (l'étape a fini son geste)")
    s.set_defaults(action=_battement)

    s = sous.add_parser("cout", help="note une dépense réelle, hors abonnement, dans le journal (v1.1)")
    s.add_argument("dossier"); s.add_argument("etape"); s.add_argument("montant", type=float)
    s.add_argument("--devise", default="USD"); s.add_argument("--libelle", default="")
    s.set_defaults(action=_cout)

    s = sous.add_parser("repondre", help="écrit la réponse à une carte")
    s.add_argument("dossier"); s.add_argument("carte"); s.add_argument("valeur")
    s.add_argument("--texte", default=""); s.add_argument("--source", default="chat", choices=["chat", "regie"])
    s.add_argument("--lecture", default="", help="le texte lu par le créateur (sa lecture du script, avec ses changements)")
    s.add_argument("--rejeter", nargs="+", default=[], metavar="RETRAIT",
                   help="revue d'un dérush : les retraits rejetés par le créateur (r3 r7…), qui ne seront pas appliqués")
    s.set_defaults(action=_repondre)

    s = sous.add_parser("attendre", help="attend la réponse à une carte, puis l'affiche")
    s.add_argument("dossier"); s.add_argument("carte"); s.add_argument("--delai", type=float, default=3600)
    s.set_defaults(action=_attendre)

    s = sous.add_parser("installer", help="prépare le Python du kit (numpy, onnxruntime) et le moteur de motion")
    s.add_argument("--verifier", action="store_true", help="dit ce qui est prêt et ce qui manque, sans rien installer")
    s.add_argument("--sans-motion", action="store_true", help="n'installe pas Playwright ni Chromium")
    s.add_argument("--images", choices=["labs", "codex"],
                   help="générateur d'images et de vidéos : labs (Google Labs, recommandé) ou codex (abonnement Codex)")
    s.add_argument("--cle", choices=["elevenlabs", "replicate"],
                   help="range ta clé de transcription dans le trousseau macOS (elle t'est demandée, jamais affichée)")
    s.set_defaults(action=_installer)

    d = sous.add_parser("diffuser", help="diffusion : plan vérifié, publication par la voie choisie, notes, porte")
    ds = d.add_subparsers(dest="action_diffuser", required=True)
    s = ds.add_parser("valider", help="vérifie etapes/diffuser/v<N>/plan.json (longueurs, fichiers, date)")
    s.add_argument("dossier"); s.set_defaults(action=_diffuser_valider)
    s = ds.add_parser("commandes", help="écrit les commandes de la CLI officielle de Postiz pour ce plan")
    s.add_argument("dossier"); s.add_argument("--compte", action="append", default=[], help="plateforme=id d'intégration")
    s.set_defaults(action=_diffuser_commandes)
    s = ds.add_parser("noter", help="note le résultat d'une publication (toutes les voies)")
    s.add_argument("dossier"); s.add_argument("plateforme")
    s.add_argument("statut", choices=["programme", "publie", "brouillon", "erreur"])
    s.add_argument("--url", default=""); s.add_argument("--detail", default="")
    s.set_defaults(action=_diffuser_noter)
    s = ds.add_parser("controler", help="porte : chaque plateforme du plan est programmée ou publiée")
    s.add_argument("dossier"); s.set_defaults(action=_diffuser_controler)

    s = sous.add_parser("image", help="génère une image avec l'abonnement Codex (générateur codex seulement)")
    s.add_argument("prompt"); s.add_argument("--sortie", required=True, help="fichier .png, .jpg ou .webp à écrire")
    s.add_argument("--reference", action="append", default=[], help="image de référence (visage, style), répétable")
    s.set_defaults(action=_image)

    s = sous.add_parser("flow", help="Google Flow dans le navigateur du créateur pour les chaînes de miniatures : importer, "
                        "générer, télécharger (1K ou 2K), et les aides locales (logos, planche)")
    s.set_defaults(action=_flow)
    fl = s.add_subparsers(dest="sous_commande")
    projet = "adresse du projet Flow (https://flow.google.com/project/…)"
    d = fl.add_parser("nouveau", help="crée un projet Flow avec ce titre et affiche son adresse")
    d.add_argument("titre")
    d = fl.add_parser("importer", help="importe des images dans le projet ; chacune y prend le nom de son fichier "
                      "(PNG transparents et grandes captures convertis d'abord en JPG)")
    d.add_argument("projet", help=projet); d.add_argument("fichier", nargs="+")
    d = fl.add_parser("generer", help="lance une liste de générations (JSON : lab, prompt, refs, ratio, n, taille), "
                      "renomme chaque image <lab>-<k> et la range dans le dossier")
    d.add_argument("projet", help=projet); d.add_argument("liste"); d.add_argument("dossier")
    d = fl.add_parser("telecharger", help="télécharge une image renommée du projet ; en 2K, une relance si Flow échoue, "
                      "puis la 1K")
    d.add_argument("projet", help=projet); d.add_argument("nom", help="nom de l'image dans Flow (ex. m03-personne-2)")
    d.add_argument("fichier"); d.add_argument("--taille", choices=["1K", "2K"], default="2K")
    d = fl.add_parser("lister", help="les noms et identifiants des images du projet, en lignes JSON")
    d.add_argument("projet", help=projet)
    d = fl.add_parser("etat", help="capture d'écran de l'onglet Flow (affiche son chemin)")
    d.add_argument("projet", help=projet)
    d = fl.add_parser("logos", help="assemble plusieurs logos sur une image, donnée à Flow en un seul ingrédient")
    d.add_argument("logo", nargs="+"); d.add_argument("--sortie", required=True)
    d = fl.add_parser("flouter", help="copie d'une source aux visages floutés, du même nom, pour une source que Flow "
                      "refuse d'importer")
    d.add_argument("image"); d.add_argument("--sortie", required=True, help="dossier (ex. sources/flou) ou fichier .jpg")
    d = fl.add_parser("planche", help="planche des images d'une étape, avec leur score de ressemblance (--noter ou "
                      "--source), pour choisir à l'œil")
    d.add_argument("image", nargs="+"); d.add_argument("--sortie", required=True)
    d.add_argument("--noter", action="store_true", help="note chaque visage avec yi ressemblance")
    d.add_argument("--source", help="la miniature d'origine : son visage ne doit pas être resté (implique --noter)")
    d.add_argument("--colonnes", type=int, default=4)

    s = sous.add_parser("identite", help="la banque de visages du créateur, validée une fois pour toutes les miniatures")
    s.add_argument("--json", action="store_true")
    s.set_defaults(action=_identite_etat)
    identite = s.add_subparsers(dest="sous_commande")
    d = identite.add_parser("proposer", help="choisit dans tes photos et tes rushes les captures à ton avantage "
                            "(yeux ouverts, bouche fermée, de face) et pose la carte de tri de la banque de visages")
    d.add_argument("dossier"); d.add_argument("source", nargs="+", help="photo, rush vidéo ou dossier de rushes, répétable")
    d.add_argument("--par-video", type=int, default=8, help="captures gardées au plus par rush vidéo")
    d.set_defaults(action=_identite_proposer)
    d = identite.add_parser("valider", help="copie les photos gardées dans la banque, <travail>/.claude/youtube/identite/banque/")
    d.add_argument("dossier"); d.add_argument("carte")
    d.set_defaults(action=_identite_valider)
    d = identite.add_parser("visuel", help="le style des cartes animées (accent, fond, polices) : seul, l'affiche ; "
                            "<dossier>, pose la carte de choix dans la régie ; valider <dossier> [carte], l'écrit dans "
                            "<travail>/.claude/youtube/identite/visuel.json")
    d.add_argument("mots", nargs="*", metavar="[valider] dossier [carte]")
    d.add_argument("--accent", help="avec valider : un code #RRGGBB, à la place de celui de la réponse")
    d.add_argument("--fond", choices=["creme", "blanc", "sombre"], help="avec valider : à la place de celui de la réponse")
    d.add_argument("--polices", choices=["editorial", "moderne", "technique", "doux"],
                   help="avec valider : à la place de celui de la réponse")
    d.add_argument("--json", action="store_true")
    d.set_defaults(action=_identite_visuel)

    s = sous.add_parser("ressemblance", help="le visage d'une image est-il celui du créateur ? score, verdict, boîte, "
                        "profil et contrôle de la source")
    s.add_argument("image", nargs="*", help="image à noter (miniature générée), répétable")
    s.add_argument("--source", help="la miniature d'origine d'une reprise : son visage ne doit pas être resté")
    s.add_argument("--empreinte", action="store_true",
                   help="reconstruit l'empreinte du créateur depuis sa banque de visages")
    s.add_argument("--json", action="store_true")
    s.set_defaults(action=_ressemblance)

    s = sous.add_parser("reglages", help="affiche les réglages en vigueur (yi.toml et valeurs par défaut)")
    s.set_defaults(action=_reglages)

    s = sous.add_parser("mesurer", help="durée, flux et sonie d'un fichier")
    s.add_argument("fichier")
    s.set_defaults(action=_mesurer)

    s = sous.add_parser("extraire-voix", help="la piste son en FLAC mono, pour la transcription et le dérush")
    s.add_argument("source"); s.add_argument("sortie")
    s.set_defaults(action=_extraire_voix)

    s = sous.add_parser("normaliser", help="normalise la sonie à la cible des réglages")
    s.add_argument("source"); s.add_argument("sortie")
    s.set_defaults(action=_normaliser)

    s = sous.add_parser("accelerer", help="accélère voix et image ensemble (vitesse des Shorts par défaut)")
    s.add_argument("source"); s.add_argument("sortie"); s.add_argument("--facteur", type=float)
    s.set_defaults(action=_accelerer)

    s = sous.add_parser("transcrire", help="transcription horodatée mot par mot (mots.json)")
    s.add_argument("audio"); s.add_argument("sortie")
    s.add_argument("--terme", action="append", default=[], help="nom propre ou jargon à reconnaître, répétable")
    s.add_argument("--lignes", help="écrit aussi le transcript lisible horodaté dans ce fichier")
    s.set_defaults(action=_transcrire)

    s = sous.add_parser("controler", help="passe la porte mesurée du passage en cours d'une étape")
    s.add_argument("dossier"); s.add_argument("etape")
    s.add_argument("--fichier", help="fichier livré, relatif au dossier vidéo")
    s.add_argument("--sonie", action="store_true"); s.add_argument("--synchro", action="store_true")
    s.add_argument("--duree", type=_duree, help="secondes[:tolérance]")
    s.add_argument("--format", type=_format, help="LARGEURxHAUTEUR[@ips]")
    s.add_argument("--attendu", action="append", default=[], help="fichier attendu dans le passage, répétable")
    s.set_defaults(action=_controler)

    s = sous.add_parser("derush", help="dérush d'une vidéo parlée, depuis les rushes bruts (M5 avec Palmier Pro, M4 sinon)")
    derush = s.add_subparsers(dest="sous_commande", required=True)
    d = derush.add_parser("analyser", help="ouvre un passage, transcrit et analyse les rushes")
    d.add_argument("dossier"); d.add_argument("rush", nargs="+", help="rush dans le dossier vidéo, dans l'ordre")
    d.add_argument("--script", help="script de la vidéo, relatif au dossier vidéo")
    d.add_argument("--terme", action="append", default=[], help="nom propre ou jargon à reconnaître, répétable")
    d.add_argument("--transcription", action="append", default=[],
                   help="transcription déjà faite d'un rush (JSON Scribe ou canonique), une par rush, répétable")
    d.set_defaults(action=_derush_analyser)
    d = derush.add_parser("proposer", help="valide retraits.json et pose la carte des répétitions")
    d.add_argument("dossier")
    d.set_defaults(action=_derush_proposer)
    d = derush.add_parser("appliquer", help="applique les retraits validés : coupes, jointures, voix et image")
    d.add_argument("dossier")
    d.set_defaults(action=_derush_appliquer)
    d = derush.add_parser("controler", help="retranscrit la voix livrée, la mesure et écrit la porte")
    d.add_argument("dossier")
    d.add_argument("--accepter", action="append", default=[], help="compteur accepté par le créateur, répétable")
    d.add_argument("--carte", help="carte où le créateur a répondu « accepter »")
    d.add_argument("--redite-voulue", action="append", default=[], help="texte d'une redite voulue, répétable")
    d.set_defaults(action=_derush_controler)
    d = derush.add_parser("angle", help="un autre rush filmé en même temps, coupé comme le dérush sur une plage de sa sortie")
    d.add_argument("dossier"); d.add_argument("rush", help="rush dans le dossier vidéo (la seconde caméra, son micro)")
    d.add_argument("--debut", type=float, required=True, help="début de la plage, en secondes de la sortie du dérush")
    d.add_argument("--fin", type=float, required=True, help="fin de la plage, en secondes de la sortie du dérush")
    d.add_argument("--sortie", required=True, help="fichier .mp4 écrit (image et son de ce rush)")
    d.add_argument("--decalage", type=float, default=0.0, help="avance du rush sur celui du dérush, en secondes")
    d.set_defaults(action=_derush_angle)
    d = derush.add_parser("extrait", help="une plage de la sortie du dérush, image et voix, coupée dans les rushes bruts "
                                          "(la prise d'un Short)")
    d.add_argument("dossier")
    d.add_argument("--debut", type=float, required=True, help="début de la plage, en secondes de la sortie du dérush")
    d.add_argument("--fin", type=float, required=True, help="fin de la plage, en secondes de la sortie du dérush")
    d.add_argument("--sortie", required=True, help="fichier .mp4 écrit")
    d.add_argument("--passage", help="passage du dérush (par défaut le dernier livré)")
    d.set_defaults(action=_derush_extrait)

    from .montage.cli import ajouter as ajouter_montage
    from .rendu.motion_dom.cli import ajouter as ajouter_motion
    ajouter_montage(sous)
    ajouter_motion(sous)
    from .idees import ajouter_cli as ajouter_idees
    ajouter_idees(sous)
    return p


def main(argv=None):
    from .media import ErreurMedia
    from .transcription import CleManquante, ErreurTranscription
    from .visage import VisageIndisponible
    renvoi = _au_dela(sys.argv[1:] if argv is None else list(argv))
    if renvoi:
        print(renvoi, file=sys.stderr)
        return 2
    args = analyseur().parse_args(argv)
    try:
        args.action(args)
    except TimeoutError as erreur:
        print(f"yi : {erreur}", file=sys.stderr)
        return 3
    except PorteFermee:
        return 4
    except (ErreurMedia, CleManquante, ErreurTranscription, GenerateurIndisponible, EnvoiImpossible,
            VisageIndisponible) as erreur:
        print(f"yi : {erreur}", file=sys.stderr)
        return 5
    except (ContratInvalide, DejaRepondue, VerrouIndisponible, ReglagesInvalides, FileNotFoundError,
            FileExistsError, ValueError) as erreur:
        print(f"yi : {erreur}", file=sys.stderr)
        return 2
    return 0
