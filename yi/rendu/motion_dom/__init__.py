"""Le moteur de motion DOM : le seul moteur de motion du kit (montage, pub, Shorts sans visage).

Un passage est un module JavaScript qui pose, pour chaque instant `t`, l'état exact d'une page HTML ; `rendu.cjs` capture
la page image par image dans Chromium sans interface (Playwright). Ce module Python est l'interface que le reste du kit
appelle : préparer un projet de motion, rendre un module (avec cache et verrou des rendus lourds), tirer des images de
contrôle, une planche, un contrôle de déterminisme et une comparaison avec les références. Voir LISEZMOI.md.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

from ...media import ErreurMedia, executer, verrou_lourd
from ...projet import ecrire_json
from ... import visuel
from ...reglages import charger, chemin
from ...systeme import options_priorite_basse, priorite_basse
from . import palette as P

MOTEUR = Path(__file__).resolve().parent
FICHIERS_MOTEUR = ("moteur.js", "moteur.css", "hote.html", "rendu.cjs")
SEUIL_PSNR_RASTER_DB = 40.0     # au-dessus : écart de rastérisation invisible ; en dessous : l'état dépend de l'historique


class MotionIndisponible(ErreurMedia):
    """Node, Playwright ou Chromium manque : le rendu de motion est impossible sur cette machine."""


class ErreurMotion(ErreurMedia):
    pass


def _reglages(reglages):
    return reglages if reglages is not None else charger()


def _env(reglages):
    env = dict(os.environ)
    r = _reglages(reglages)
    runtime = chemin(r["montage"]["runtime_rendu"])
    if runtime is not None:
        env["YI_RUNTIME_RENDU"] = str(runtime)
    # l'identité visuelle de la chaîne (yi/visuel.py), que rendu.cjs sert aux cartes : E.identite, --id-*, @font-face
    env["YI_IDENTITE_JSON"], env["YI_IDENTITE_CSS"], env["YI_POLICES"] = visuel.pour_le_moteur(r)
    return env


def _identite(reglages):
    """Ce que l'identité visuelle change à l'image d'une carte, pour son empreinte."""
    texte, feuille, _ = visuel.pour_le_moteur(_reglages(reglages))
    return (texte + feuille).encode()


def _node(arguments, reglages, verrou=False):
    """Lance rendu.cjs en priorité basse ; renvoie (code, sortie JSON de la dernière ligne ou None, stderr)."""
    r = _reglages(reglages)
    node = shutil.which("node")
    if node is None:
        raise MotionIndisponible("node est introuvable : installe Node.js pour rendre les motions")
    argv = priorite_basse([node, str(MOTEUR / "rendu.cjs"), *[str(a) for a in arguments]], r["machine"]["nice"])

    def lancer():
        return subprocess.run(argv, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", env=_env(r), **options_priorite_basse())

    if verrou:
        with verrou_lourd(r):
            resultat = lancer()
    else:
        resultat = lancer()
    if resultat.returncode == 5:
        raise MotionIndisponible(resultat.stderr.strip())
    donnees = None
    for ligne in reversed(resultat.stdout.strip().splitlines()):
        try:
            donnees = json.loads(ligne)
            break
        except json.JSONDecodeError:
            continue
    return resultat.returncode, donnees, resultat.stderr


def verifier(reglages=None):
    """{playwright, chromium} si le rendu peut tourner ; lève MotionIndisponible sinon."""
    code, donnees, stderr = _node(["--verifier"], reglages)
    if code != 0 or donnees is None:
        raise MotionIndisponible(stderr.strip() or "rendu de motion indisponible")
    return donnees


_DISPONIBILITES = {}


def disponible(reglages=None):
    """Le moteur est-il utilisable ? Une seule ouverture de Chromium par runtime et par processus.

    L'assembleur appelle cette fonction pour chaque texte ; sans ce cache, un plan avec dix textes
    lançait dix navigateurs avant même de commencer le rendu."""
    r = _reglages(reglages)
    cle = (os.environ.get("PLAYWRIGHT_PATH", ""), str(chemin(r["montage"]["runtime_rendu"])))
    if cle not in _DISPONIBILITES:
        try:
            verifier(r)
            _DISPONIBILITES[cle] = True
        except MotionIndisponible:
            _DISPONIBILITES[cle] = False
    return _DISPONIBILITES[cle]


# Projet de motion ------------------------------------------------------------------------------------------------

def mots_js(canonique):
    """Les mots de la voix au format du moteur, [{w, t, fin}] sur l'horloge du film, depuis un mots.json canonique."""
    sortie = []
    for m in canonique.get("words", []):
        if m.get("type") == "word" and str(m.get("text", "")).strip() and m.get("start") is not None:
            fin = m.get("end") if m.get("end") is not None else m["start"]
            sortie.append({"w": m["text"].strip(), "t": round(m["start"], 3), "fin": round(fin, 3)})
    return sorted(sortie, key=lambda x: x["t"])


def _liste_mots(mots):
    """Les mots au format du moteur, quelle que soit la forme reçue : mots.json canonique (chemin ou dictionnaire),
    liste de mots canoniques [{text, start, end}] ou liste déjà au format du moteur [{w, t, fin}]."""
    if isinstance(mots, (str, Path)):
        mots = json.loads(Path(mots).read_text(encoding="utf-8"))
    if isinstance(mots, dict):
        return mots_js(mots)
    if all("w" in m for m in mots):
        return sorted(({"w": m["w"], "t": round(m["t"], 3), "fin": round(m.get("fin", m["t"]), 3)} for m in mots),
                      key=lambda x: x["t"])
    return mots_js({"words": [dict(m, type=m.get("type", "word")) for m in mots]})


def preparer(racine, mots=None, reglages=None, jusqua=None):
    """Crée ou complète la racine d'un projet de motion : modules/, assets/, renders/, audio/, qa/, mots.js, theme.css
    et commun.js neutres, module exemple.

    `mots` : mots.json canonique (chemin ou dictionnaire), liste de mots canoniques ou liste {w, t, fin}. Un theme.css
    ou un commun.js déjà là n'est jamais remplacé ; mots.js suit toujours la voix. Renvoie {racine, mots}."""
    racine = Path(racine)
    for d in ("modules", "assets", "renders", "audio", "qa"):
        (racine / d).mkdir(parents=True, exist_ok=True)
    liste = []
    if mots is not None:
        liste = [m for m in _liste_mots(mots) if jusqua is None or m["t"] <= jusqua]
        _ecrire_texte(racine / "mots.js", "window.WORDS=" + json.dumps(liste, ensure_ascii=False) + ";\n")
    elif not (racine / "mots.js").exists():
        _ecrire_texte(racine / "mots.js", "window.WORDS=[];\n")
    exemple = MOTEUR / "exemple"
    for nom in ("theme.css", "commun.js", "modules/exemple.js"):
        if not (racine / nom).exists():
            shutil.copy(exemple / nom, racine / nom)
    return {"racine": str(racine), "mots": len(liste)}


def _ecrire_texte(chemin_, texte):
    chemin_ = Path(chemin_)
    chemin_.parent.mkdir(parents=True, exist_ok=True)
    temporaire = chemin_.with_name(f".{chemin_.name}.part")
    temporaire.write_text(texte, encoding="utf-8")
    os.replace(temporaire, chemin_)


def ecrire_module(racine, id_, code):
    """Écrit modules/<id>.js (écriture atomique) et renvoie son chemin."""
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,79}", id_):
        raise ValueError(f"identifiant de module « {id_} » invalide : minuscules, chiffres, - et _")
    chemin_ = Path(racine) / "modules" / f"{id_}.js"
    _ecrire_texte(chemin_, code)
    return chemin_


def empreinte(racine, id_, options=(), reglages=None):
    """L'empreinte de tout ce dont dépend le rendu d'un module : moteur, module, thème, commun, mots, assets cités,
    identité visuelle de la chaîne (yi/visuel.py), options."""
    h = _hacheur(racine, id_)
    h.update(_identite(reglages))
    h.update(json.dumps(list(options)).encode())
    return h.hexdigest()[:16]


def _entrees_image(racine, id_):
    """Les fichiers dont dépend l'image d'un module : moteur, thème, commun, mots, module, assets cités."""
    racine = Path(racine)
    module = racine / "modules" / f"{id_}.js"
    cites = sorted(set(re.findall(rb"assets/[^'\"`)\s]+", module.read_bytes()))) if module.is_file() else []
    return ([MOTEUR / n for n in FICHIERS_MOTEUR] + [racine / n for n in ("theme.css", "commun.js", "mots.js")]
            + [module] + [racine / c.decode(errors="ignore") for c in cites])


def _image_plus_recente(precedent, racine, id_):
    """Vrai si la vidéo d'un rendu est plus récente que chacun des fichiers dont dépend son image : un journal écrit
    avant la séparation des empreintes garde ainsi son image, même quand la palette a changé depuis."""
    video = Path(precedent["fichier"]).stat().st_mtime
    return all(f.stat().st_mtime <= video for f in _entrees_image(racine, id_) if f.is_file())


def _hacheur(racine, id_):
    """Le hacheur rempli de tout ce dont dépend l'image d'un module, sans ses options."""
    racine = Path(racine)
    h = hashlib.sha256()
    module = (racine / "modules" / f"{id_}.js").read_bytes()
    for f in [MOTEUR / n for n in FICHIERS_MOTEUR] + [racine / n for n in ("theme.css", "commun.js", "mots.js")]:
        h.update(f.name.encode())
        h.update(f.read_bytes() if f.is_file() else b"-")
    h.update(module)
    for cite in sorted(set(re.findall(rb"assets/[^'\"`)\s]+", module))):
        f = racine / cite.decode(errors="ignore")
        h.update(cite)
        if f.is_file():
            st = f.stat()
            h.update(f"{st.st_size}:{int(st.st_mtime)}".encode())
    return h


def _empreintes_anciennes(racine, id_, options, f_palette, passe_haut, sons, clic, reglages):
    """Les empreintes mêlées image et son qu'un journal écrit avant leur séparation porterait si son image était
    celle d'aujourd'hui (règles du son v1 à v4, avec ou sans la fenêtre de l'époque, palette d'aujourd'hui) : une
    carte déjà rendue n'est pas refaite pour autant, seul son son l'est."""
    if f_palette is None:
        return set()
    sig = P.signature(f_palette)
    fenetre = float(reglages["montage"].get("son_fenetre_s", 0.8))
    base = _hacheur(racine, id_)
    sortie = set()
    for v in range(1, 5):
        for son in (f"palette-v{v}:{sig}:{fenetre:g}:{passe_haut:g}:{sons}:{clic}",
                    f"palette-v{v}:{sig}:{passe_haut:g}:{sons}:{clic}"):
            h = base.copy()
            h.update(json.dumps(list(options) + [son]).encode())
            sortie.add(h.hexdigest()[:16])
    return sortie


def _evenements_bruts(precedent):
    """Les événements posés à la main d'un rendu (`E.son(t, …)`), tels que Node les a donnés avant la résolution."""
    if precedent.get("events_bruts") is not None:
        return [dict(e) for e in precedent["events_bruts"]]
    cles = ("t", "role", "sample", "poids", "gesture", "gainDb")
    return sorted(({k: e[k] for k in cles if k in e} for e in (precedent.get("events") or []) + (precedent.get("sons_tus") or [])
                   if e.get("sans_element")), key=lambda e: e["t"])


def journal(racine, id_):
    f = Path(racine) / "qa" / "logs" / f"{id_}.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else None


def rendre(racine, module, sortie=None, *, images=None, ips=None, largeur=None, hauteur=None, debut_s=None, sons=None,
           clic=None, webm=False, sous_images=1, forcer=False, verrou=None, reglages=None):
    """Rend modules/<module>.js en vidéo, et ses sons internes en WAV de même durée, sous le verrou des rendus lourds.

    Sans réglage imposé, la cadence, la durée, le format et le départ de l'horloge sont ceux du module (`E.module`).
    `images`, `ips`, `largeur`, `hauteur` et `debut_s` les imposent : la vidéo a alors exactement `images` images et
    l'horloge du module part de `debut_s` sur l'horloge des mots. Avec `sortie`, la vidéo y est copiée (H.264 yuv420p
    pour un module opaque). Un rendu dont l'empreinte n'a pas changé n'est jamais refait (sauf `forcer`).

    `verrou` : prendre le verrou des rendus lourds (`yi.media.verrou_lourd`, non réentrant). Par défaut
    oui, sauf avec `sortie` : dans l'interface de la pub, l'appelant tient déjà le verrou autour de l'appel.

    Son : avec un `palette.json` dans la banque (`palette.py`), chaque élément marqué (`data-son`) sonne à l'instant
    mesuré où il se pose (`poses.py`), avec une prise de la palette, un son à la fois (aucun son ne tombe pendant
    qu'un autre s'entend encore ; rafales d'un même rôle à 0,12 s). Le journal dit les poses mesurées (`poses`), les sons joués (`events`), ceux
    qui ont été tus et pourquoi (`sons_tus`), le contrôle à l'image (`controle_sons` : écarts, erreurs, alertes) et
    les sons hors palette (`alertes_son`). Sans palette, l'ancien comportement (`sample` de la banque, gain de la
    carte, 0,25 s), dit par `note_palette`.

    Deux empreintes : celle de l'image (moteur, module, mots, assets, options de Node) et celle du son (palette, règles
    du son, passe-haut). Quand seule celle du son change, Node ne repart pas : le son est refait depuis les mesures
    déjà relevées (`qa/<id>-etats-sons.json`) et le journal dit `son_seul`. Un journal écrit avant cette séparation
    garde son image si son ancienne empreinte se retrouve, ou si sa vidéo est plus récente que tous les fichiers dont
    dépend l'image (`_image_plus_recente`).

    Renvoie le journal du rendu complété : {video, audio, images, id, t0, fps, alpha, duree_s, fichier, erreurs_js,
    alertes_son, empreinte, cache…}. Toute erreur lève une sous-classe de yi.media.ErreurMedia."""
    id_ = module
    r = _reglages(reglages)
    racine = Path(racine).resolve()
    if sons is None:
        # une bibliothèque rangée (index.json, sons/…) garde ses fichiers dans `sons/` : le moteur les cherche à plat
        sons = P.banque_des_reglages(r)
    # palette.json dans la banque : le son de la carte se fait par rôle (palette.py) ; sinon l'ancien comportement
    f_palette = P.trouver(sons)
    passe_haut = float(r["montage"].get("son_passe_haut_hz", P.PASSE_HAUT_HZ))
    options = ["--fils", str(r["machine"]["fils_ffmpeg"])]
    if ips is not None:
        options += ["--ips", str(ips)]
    if images is not None:
        options += ["--images", str(int(images))]
    if largeur is not None or hauteur is not None:
        options += ["--format", f"{largeur or 1920}x{hauteur or 1080}"]
    if debut_s is not None:
        options += ["--t0", f"{debut_s:.4f}"]
    if f_palette is not None:
        options.append("--sons-bruts")
    elif sons:
        options += ["--sons", str(sons)]
    if clic and f_palette is None:
        options += ["--clic", str(clic)]
    if webm:
        options.append("--webm")
    if sous_images > 1:
        options += ["--sous-images", str(sous_images)]
    if r["montage"]["encodeur"] == "libx264":
        options += ["--encodeur", "x264"]
    son = [f"palette-v{P.VERSION_SONS}:{P.signature(f_palette)}:{passe_haut:g}:{sons}:{clic}"] \
        if f_palette is not None else []
    signature = empreinte(racine, id_, options + son, r)
    # l'image ne dépend pas de la façon dont Node rend les sons (`--sons-bruts`, `--sons`, `--clic`)
    options_image = [o for k, o in enumerate(options) if o not in ("--sons-bruts", "--sons", "--clic")
                     and (k == 0 or options[k - 1] not in ("--sons", "--clic"))]
    signature_image = empreinte(racine, id_, options_image, r)
    signature_son = hashlib.sha256(json.dumps(son).encode()).hexdigest()[:16]
    precedent = journal(racine, id_)
    video_la = bool(precedent and precedent.get("fichier") and Path(precedent["fichier"]).is_file())
    image_la = video_la and not forcer and (
        precedent.get("empreinte_image") == signature_image
        or (precedent.get("empreinte_image") is None and (precedent.get("empreinte") in _empreintes_anciennes(
            racine, id_, options, f_palette, passe_haut, sons, clic, r) or _image_plus_recente(precedent, racine, id_))))
    releve_la = bool(precedent) and (not precedent.get("elements_sonores") or bool(
        precedent.get("etats_sons") and Path(precedent["etats_sons"]).is_file()))
    if not forcer and video_la and precedent.get("empreinte") == signature:
        rendu = dict(precedent, cache=True)
    elif (image_la and releve_la and f_palette is not None and not precedent.get("erreurs_js")
          # un rendu d'avant la palette n'est repris que s'il n'avait rien à faire sonner
          and (precedent.get("palette") is not None or not (precedent.get("events") or precedent.get("elements_sonores")))
          and (images is None or precedent.get("frames") == int(images))
          and (largeur is None or precedent.get("largeur") == largeur)
          and (hauteur is None or precedent.get("hauteur") == hauteur)):
        # seule la partie son a changé : le son se refait depuis le relevé, sans relancer Node
        rendu = dict(precedent)
        mesures = json.loads(Path(rendu["etats_sons"]).read_text(encoding="utf-8")) if rendu.get("etats_sons") else None
        bruts = _evenements_bruts(precedent)
        P.appliquer(rendu, bruts, P.charger(f_palette, r), racine / "audio" / f"{id_}.wav", banque=sons, clic=clic,
                    passe_haut_hz=passe_haut, reglages=r, mesures=mesures)
        rendu.update(events_bruts=bruts, empreinte=signature, empreinte_image=signature_image,
                     empreinte_son=signature_son, son_seul=True)
        rendu.pop("cache", None)
        ecrire_json(racine / "qa" / "logs" / f"{id_}.json", rendu)
        rendu["cache"] = False
    else:
        code, _, stderr = _node([racine, id_, *options], r, verrou=(sortie is None) if verrou is None else verrou)
        rendu = journal(racine, id_)
        if code not in (0, 2) or rendu is None:
            raise ErreurMotion(f"rendu de {id_} impossible : {(stderr.strip().splitlines() or ['?'])[-1]}")
        rendu.update(empreinte=signature, empreinte_image=signature_image, empreinte_son=signature_son)
        rendu.pop("son_seul", None)
        mesures = json.loads(Path(rendu["etats_sons"]).read_text(encoding="utf-8")) if rendu.get("etats_sons") else None
        if rendu.get("erreurs_js"):
            pass                                # la carte est refusée plus bas : rien à entendre
        elif f_palette is not None:
            rendu["events_bruts"] = [dict(e) for e in rendu.get("events", [])]   # pour refaire le son sans Node
            P.appliquer(rendu, rendu.get("events", []), P.charger(f_palette, r), racine / "audio" / f"{id_}.wav",
                        banque=sons, clic=clic, passe_haut_hz=passe_haut, reglages=r,
                        mesures=mesures)
        else:
            if mesures and mesures.get("elements"):
                rendu["sons_manquants"] = sorted(set(rendu.get("sons_manquants") or []) | {
                    f"rôle {e['role']} (palette.json absente de la banque)" for e in mesures["elements"]})
            rendu["palette"] = None
            rendu["note_palette"] = (f"palette.json absent de la banque ({sons}) : ancien comportement, sample nommé par "
                                     "la carte, gain de la carte, un son au plus toutes les 0,25 s" if sons else
                                     "aucune banque de sons : carte muette")
        ecrire_json(racine / "qa" / "logs" / f"{id_}.json", rendu)
        if rendu.get("erreurs_js"):
            raise ErreurMotion(f"{id_} : erreurs JavaScript : {' | '.join(rendu['erreurs_js'])}")
        rendu["cache"] = False
    if images is not None and rendu["frames"] != int(images):
        raise ErreurMotion(f"{id_} : {rendu['frames']} images rendues, {images} demandées")
    video = Path(rendu["fichier"])
    if sortie is not None:
        sortie = Path(sortie)
        sortie.parent.mkdir(parents=True, exist_ok=True)
        if sortie.resolve() != video.resolve():
            temporaire = sortie.with_name(f".{sortie.name}.part")
            shutil.copyfile(video, temporaire)
            os.replace(temporaire, sortie)
        video = sortie
    rendu.update(video=video, audio=Path(rendu["audio"]) if rendu.get("audio") else None, images=rendu["frames"])
    return rendu


def controle(racine, id_, instants, dossier=None, reglages=None):
    """Images PNG du module aux instants donnés (secondes locales). Renvoie {images, hors_duree, duree_s, ...}."""
    arguments = [Path(racine).resolve(), id_, "--controle", ",".join(f"{t:g}" for t in instants)]
    if dossier:
        arguments += ["--dossier", dossier]
    code, sortie, stderr = _node(arguments, reglages)
    if sortie is None:
        raise ErreurMotion(f"contrôle de {id_} impossible : {stderr.strip()[-300:]}")
    if sortie.get("erreurs"):
        raise ErreurMotion(f"{id_} : erreurs JavaScript : {' | '.join(sortie['erreurs'])}")
    return sortie


def assembler_planche(images, sortie, colonnes=4, vignette=(480, 270), reglages=None):
    """Assemble des images en une planche (ffmpeg, grille de `colonnes`), plus une copie à 390 px pour le téléphone."""
    images = [str(i) for i in images]
    if not images:
        raise ValueError("aucune image pour la planche")
    sortie = Path(sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    w, h = vignette
    lignes = (len(images) + colonnes - 1) // colonnes
    entrees, filtres = [], []
    for i, image in enumerate(images):
        entrees += ["-i", image]
        filtres.append(f"[{i}:v]scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=0x5a5a5a,"
                       f"setsar=1,format=rgb24[c{i}]")
    vides = lignes * colonnes - len(images)
    for k in range(vides):
        filtres.append(f"color=c=0x5a5a5a:s={w}x{h}:d=1,format=rgb24[v{k}]")
    noms = "".join(f"[c{i}]" for i in range(len(images))) + "".join(f"[v{k}]" for k in range(vides))
    disposition = "|".join(f"{(i % colonnes) * w}_{(i // colonnes) * h}" for i in range(lignes * colonnes))
    filtres.append(f"{noms}xstack=inputs={lignes * colonnes}:layout={disposition}[p]" if lignes * colonnes > 1 else f"{noms}null[p]")
    executer(["ffmpeg", "-y", *entrees, "-filter_complex", ";".join(filtres), "-map", "[p]", "-frames:v", "1", "-q:v", "3",
              str(sortie)], reglages)
    petite = sortie.with_name(sortie.stem + "-390" + sortie.suffix)
    executer(["ffmpeg", "-y", "-i", str(sortie), "-vf", "scale=390:-2", "-frames:v", "1", "-q:v", "3", str(petite)], reglages)
    return sortie


def planche(racine, id_, instants, colonnes=4, reglages=None):
    """Planche de contrôle d'un module (début, chaque révélation, tenue, fin) : qa/<id>/planche.jpg et planche-390.jpg."""
    racine = Path(racine).resolve()
    dossier = racine / "qa" / id_
    for vieux in dossier.glob(f"{id_}-f*.png"):
        vieux.unlink()
    sortie = controle(racine, id_, instants, reglages=reglages)
    vertical = False
    if sortie["images"]:
        from ...media import sonder
        video = sonder(sortie["images"][0], reglages)["video"]
        vertical = bool(video and video["hauteur"] > video["largeur"])
    fichier = assembler_planche(sortie["images"], dossier / "planche.jpg", colonnes,
                                (270, 480) if vertical else (480, 270), reglages)
    return {"planche": str(fichier), "hors_duree": sortie.get("hors_duree", []), "duree_s": sortie.get("duree_s")}


def _psnr(a, b, reglages):
    stderr = executer(["ffmpeg", "-i", str(a), "-i", str(b), "-lavfi", "psnr", "-f", "null", "-"], reglages).stderr
    m = re.search(r"average:(inf|[\d.]+)", stderr)
    return float("inf") if m is None or m.group(1) == "inf" else float(m.group(1))


def determinisme(racine, id_, instants, reglages=None):
    """Rend deux fois chaque instant (séparés par d'autres images) et compare. Verdict par image : identique, écart de
    rastérisation (invisible) ou différent (l'état dépend de l'historique : horloge, aléatoire sans graine, cache)."""
    racine = Path(racine).resolve()
    code, sortie, stderr = _node([racine, id_, "--determinisme", ",".join(f"{t:g}" for t in instants)], reglages)
    if sortie is None:
        raise ErreurMotion(f"déterminisme de {id_} impossible : {stderr.strip()[-300:]}")
    verdicts, ok = [], True
    for res in sortie["determinisme"]:
        n = f"{res['image']:04d}"
        if res["egal"]:
            verdict, psnr = "identique", None
        else:
            psnr = _psnr(Path(sortie["paires"]) / f"{n}-1.png", Path(sortie["paires"]) / f"{n}-2.png", reglages)
            verdict = "écart de rastérisation" if psnr >= SEUIL_PSNR_RASTER_DB else "différent"
        ok = ok and verdict != "différent"
        verdicts.append({"image": res["image"], "verdict": verdict, "psnr_db": psnr})
    return {"id": id_, "ok": ok and not sortie.get("erreurs"), "images": verdicts, "erreurs": sortie.get("erreurs", [])}


def comparer(passages, references, rendus, sortie, moment=0.6, reglages=None):
    """Planche proposition contre référence pour chaque passage : en haut les trois références, dessous les propositions.

    `passages` : [{id, refs: [idA, idB, idC]}] ; les extraits sont cherchés sous `<references>/extraits/<id>.mp4`,
    les propositions sous `<rendus>/<passage>-<a|b|c>.mp4|.mov`. Renvoie la liste des planches écrites."""
    from ...media import sonder
    sortie = Path(sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    ecrites = []
    for p in passages:
        images = []
        for i, ref in enumerate(p["refs"][:3]):
            images.append(Path(references) / "extraits" / f"{ref}.mp4")
        for lettre in "abc"[:len(p["refs"][:3])]:
            trouve = next((Path(rendus) / f"{p['id']}-{lettre}{ext}" for ext in (".mp4", ".mov", ".webm")
                           if (Path(rendus) / f"{p['id']}-{lettre}{ext}").is_file()), None)
            images.append(trouve)
        tirees = []
        for k, video in enumerate(images):
            image = sortie / f".{p['id']}-{k}.png"
            if video is not None and Path(video).is_file():
                instant = sonder(video, reglages)["duree_s"] * moment
                executer(["ffmpeg", "-y", "-ss", f"{instant:.3f}", "-i", str(video), "-frames:v", "1", str(image)], reglages)
            else:
                executer(["ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=0x202020:s=640x360:d=1", "-frames:v", "1", str(image)],
                         reglages)
            tirees.append(image)
        fichier = assembler_planche(tirees, sortie / f"comparaison-{p['id']}.jpg", colonnes=3, vignette=(640, 360),
                                    reglages=reglages)
        for image in tirees:
            image.unlink(missing_ok=True)
        ecrites.append(str(fichier))
    return ecrites


__all__ = ["MotionIndisponible", "ErreurMotion", "verifier", "disponible", "mots_js", "preparer", "ecrire_module",
           "empreinte", "journal", "rendre", "controle", "planche", "assembler_planche", "determinisme", "comparer",
           "ErreurMedia", "palette"]
