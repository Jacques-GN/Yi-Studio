"""Les réglages du kit : le seul endroit où vivent les valeurs chiffrées et les chemins.

Un créateur règle son kit dans un fichier `yi.toml`. Les valeurs par défaut marchent chez un acheteur sans rien régler.
Ordre de recherche (le premier trouvé gagne, puis les clés manquantes prennent la valeur par défaut) :

1. le chemin donné dans la variable d'environnement `YI_REGLAGES` ;
2. `.claude/youtube/yi.toml` dans le dossier courant ou l'un de ses parents (le projet du créateur) ;
3. `~/.config/yi/yi.toml`.

Aucune clé d'API ne va dans ce fichier : elles restent dans l'environnement.
"""
import copy
import os
import tomllib
from pathlib import Path

DEFAUTS = {
    "travail": {
        "dossier": "~/YouTube Ingénieur",   # contient <chaîne>/<vidéo>/projet.json
    },
    "machine": {
        "nice": 17,          # priorité basse : le créateur utilise son ordinateur pendant les traitements
        "fils_ffmpeg": 2,
        "verrou_lourd": "/tmp/yi-rendu-lourd.lock",   # un seul traitement lourd à la fois sur la machine
    },
    "son": {
        "sonie_lufs": -14.0,         # sonie intégrée visée à la livraison (plateformes vidéo)
        "tolerance_lu": 1.0,
        "crete_vraie_dbtp": -1.0,    # crête vraie maximale
        "frequence_hz": 48000,
    },
    "shorts": {
        "vitesse": 1.1,              # voix et image accélérées avant toute autre étape
    },
    "transcription": {
        "service": "auto",           # auto (la clé rangée, sinon whisper.cpp sur l'ordinateur), whisper, elevenlabs
                                     # ou replicate
        "langue": "fr",
    },
    "generation": {
        "fournisseur": "labs",       # labs (Google Labs dans le navigateur, recommandé) ou codex (abonnement Codex, images)
        "navigateur_cdp": "",        # vide = le Chrome ouvert du créateur ; sinon l'adresse du Chrome à piloter pour Flow
                                     # (ex. http://127.0.0.1:9333). La variable YI_NAVIGATEUR_CDP passe avant.
        "navigateur_commande": "",   # vide = dev-browser --connect ; sinon la commande qui lit un script dev-browser
                                     # sur son entrée et pilote le Chrome du créateur. YI_NAVIGATEUR_COMMANDE passe avant.
    },
    "diffusion": {
        "voie": "navigateur",        # navigateur ou postiz (CLI officielle)
        "postiz_url": "",            # vide = Postiz cloud ; sinon l'API de l'instance auto-hébergée (POSTIZ_API_URL)
    },
    "methode": {
        # la méthode que suit chaque skill à méthodes (`yi methodes` les liste) ; vide = le défaut du kit, qui suit
        # ses mises à jour. Une vidéo commencée garde sa méthode, et `/yi:miniatures v1` en impose une pour une fois.
        "emballer": "",
        "miniatures": "",
    },
    "ressemblance": {
        # `yi ressemblance` : similarité (0-1) entre le visage d'une image et l'empreinte du créateur. Calés le
        # 8/11/2026 sur un vrai lot de 156 images Flow : aucune n'atteint 0,80, les visages gardés à l'œil font
        # 0,74-0,77, sa miniature publiée 0,78. Le score attrape les ratés grossiers, pas une tête peu flatteuse.
        "lui": 0.70,                 # à partir de là, c'est lui
        "a_revoir": 0.60,            # entre ce seuil et `lui` : à revoir, marqué dans la planche ; dessous : pas lui
        "source": 0.60,              # reprise : au-delà, le visage de la miniature source est resté (rejet)
        "profil": 0.35,              # lacet au-delà duquel le visage est de profil (score moins fiable)
        "taille_min_px": 48,         # un visage plus petit n'est pas noté
    },
    "banques": {
        "sons": "",                  # dossier des bruitages ; vide = banque fournie avec le kit, si elle est installée
    },
    "pub": {
        "duree_s": 45.0,             # durée exacte de la pub sponsor (nombre entier d'images à la cadence ci-dessous)
        "ips": 30,
        "largeur": 1920,
        "hauteur": 1080,
        "tolerance_duree_s": 0.02,   # écart toléré sur la durée du conteneur ; le nombre d'images, lui, est exact
        "debit_mots_s": 2.7,         # débit de la voix clonée tant qu'aucune prise ne l'a mesuré
        "marge_budget_min_s": 4.25,  # budget de mots : débit × (durée − marge min) à débit × (durée − marge max)
        "marge_budget_max_s": 1.5,
        "tete_s": 0.25,              # silence avant la première syllabe
        "marge_fin_s": 1.0,          # la voix se tait au plus tard à durée − marge : la fin tient l'offre à l'écran
        "fenetre_parole_s": 1.75,    # parole tenue entre (durée − tête − marge fin − fenêtre) et (durée − tête − marge fin)
        "vitesse_min": 0.85,         # bornes de la vitesse demandée à ElevenLabs
        "vitesse_max": 1.15,
        "etirement_max": 0.03,       # étirement résiduel par atempo, au plus ; au-delà, on retouche le script
        "prises_max": 3,
        "modele_voix": "eleven_multilingual_v2",
        "voix_elevenlabs": "",       # identifiant de la voix clonée ; vide = variable ELEVENLABS_VOICE_ID
        "prix_1000_caracteres_usd": 0.30,
        "voix_dans_abonnement": False,  # vrai si les caractères sont pris sur le forfait : pas de carte de dépense
        "passage_duree_min_s": 2.0,  # un passage de motion reste au moins ça à l'écran
        "passage_parole_max_s": 5.5,  # et porte au plus ça de parole
        "musique_db": -24.0,         # niveau de la musique facultative sous la voix
        "direction_sons": "sombre",  # direction des bruitages repris de la banque
    },
    "dessin": {
        "ips": 24,                   # cadence des dessins animés (les vidéos générées y sont recalées)
        "largeur": 1920,
        "hauteur": 1080,
        "moment_min_s": 1.5,         # un moment de la partition dure au moins ça…
        "moment_cible_s": 4.0,       # … vise ça…
        "moment_max_s": 6.5,         # … et jamais plus
        "bloc_cible_s": 60.0,        # un bloc (une page de choix, un plan d'animation) couvre environ une minute de voix
        "propositions": 3,           # images proposées par moment, sur des idées vraiment différentes
        "durees_video": [4, 6, 8],   # durées que le générateur vidéo sait faire, en secondes
        "credits_video": [7, 10, 12],  # crédits pris par le générateur pour chacune de ces durées (Flow, Omni 720p)
        "vitesse_min": 0.8,          # une vidéo générée est recalée sur sa voix entre ces deux vitesses
        "vitesse_max": 1.3,
        "ecart_debut_max": 8.0,      # écart moyen (sur 255) toléré entre la 1re image d'une vidéo et l'image de départ
        "tolerance_duree_video_s": 0.6,  # écart toléré entre la durée d'une vidéo générée et celle demandée
        "planche_images": 12,        # images de la planche de contrôle d'une vidéo générée
        "controle_ips": 4,           # cadence de la seconde planche, celle qui attrape les doublons de personnage
        "calque_seuil": 38.0,        # différence (sur 255) au-delà de laquelle un pixel appartient à un calque
        "calque_lissage": 2,         # rayon du lissage de la différence avant le seuil, en pixels
        "calque_aire_min": 0.0004,   # un calque plus petit (part de l'image) est du bruit d'édition, laissé au fond
        "calque_ecart_max": 8.0,     # écart moyen toléré hors calques entre l'image et son fond édité (alignement)
        "voix_lufs": -20.0,          # sonie de la voix nivelée de chaque bloc, la même dans tous les blocs
        "son_avance_crete_s": 0.04,  # la crête d'un bruitage tombe une image après l'instant vu à l'écran
        "son_ecart_cretes_s": 0.25,  # écart minimal entre deux crêtes de bruitage
        "son_silence_avant_burn_s": 0.15,  # aucun bruitage autour d'un burn, qui porte déjà son son
        "son_silence_apres_burn_s": 0.30,
        "son_sous_voix_fort_db": 1.0,      # crête du bruitage sous la sonie de la voix, selon son niveau
        "son_sous_voix_moyen_db": 5.0,
        "son_sous_voix_leger_db": 10.0,
    },
    "derush": {
        "pause_phrase_cible_s": 0.20,     # pause visée entre deux mots d'une même phrase
        "pause_phrase_max_s": 0.25,       # pause gardée telle quelle en dessous
        "pause_fin_cible_s": 0.38,        # pause visée après un point
        "pause_fin_max_s": 0.45,          # plafond de toute pause naturelle gardée
        "pause_question_cible_s": 0.42,   # pause visée après « ? » ou « ! »
        "pause_question_max_s": 0.45,
        "pause_effet_cible_s": 0.55,      # respiration voulue après un suspens écrit « ... » dans le script
        "pause_effet_max_s": 0.62,
        "pause_max_s": 0.45,              # porte : aucune pause entendue plus longue, hors suspens écrit
        "fondu_s": 0.010,                 # fondu enchaîné du son à chaque jointure
        "boucle_tours": 3,                # passes de mesure et de correction sur la voix reconstruite
        "jointure_seuil_s": 0.09,         # silence de jointure au-delà duquel on resserre
        "jointure_cible_s": 0.06,         # silence visé à une jointure resserrée
        "jointure_tete_max_s": 0.03,      # silence gardé au plus avant l'attaque de la prise suivante
        "jointure_min_s": 0.05,           # silence minimal gardé, garde contre un mot rogné
        "jointure_queue_serree": True,    # fin de mot prise sur son dernier voisement, pas sur la queue d'îlot
        "jointure_max_s": 0.15,           # porte : silence entendu maximal à une jointure (zéro silence entre prises)
        "morceau_min_s": 0.40,            # morceau sans parole plus court retiré, et porte fermée s'il en reste
        "bruit_db": 30.0,                 # bruit hors parole : au-dessus du fond de la pièce de tant de dB…
        "bruit_min_s": 0.040,             # … pendant au moins tant
        "redite_fenetre_mots": 12,        # porte : une suite redite à moins de tant de mots est une redite
        "ecart_rushes_s": 1.0,            # écart entre deux rushes posés bout à bout (jamais entendu)
        "video_crf": 17,                  # qualité de l'image rendue (libx264)
        "tranche_s": 45.0,                # durée d'une tranche d'image rendue d'un seul décodage
        # méthode : M5 = Palmier transcrit et coupe, puis zéro silence sur la forme d'onde (la méthode de la machine
        # à Shorts) ; M4 = transcription whisper ou ElevenLabs et pose acoustique du kit ; auto = M5 si Palmier répond
        "methode": "auto",
        "palmier_pause_min_s": 0.3,       # M5 : tout blanc entre deux mots lus (Palmier ou whisper) au-delà part…
        "palmier_marge_s": 0.12,          # … en gardant tant de son autour de chaque mot transcrit
        "forme_onde_seuil_db": -42.0,     # M5 : le son, au-dessus de ce niveau (RMS 20 ms)
        "forme_onde_fusion_s": 0.15,      # creux plus court gardé dans le son
        "forme_onde_son_min_s": 0.05,     # son isolé plus court retiré
        "forme_onde_marge_s": 0.02,       # gardé de part et d'autre de chaque son
        "respiration_max_s": 0.8,         # son sans aucun voisement plus court : respiration ou bruit, retiré
    },
    "montage": {
        "ips": 0,                    # cadence de la timeline ; 0 = celle de la caméra dérushée (30 sans caméra)
        "largeur": 1920,
        "hauteur": 1080,
        "hauteur_apercu": 720,       # l'aperçu de revue ; le rendu final garde la hauteur de la timeline
        "encodeur": "auto",          # auto (matériel si la machine en a un), libx264 ou h264_videotoolbox
        "crf_final": 17,
        "debit_apercu": "6M",
        "debit_final": "20M",        # encodeur matériel : 20M = environ 9 Go par heure de vidéo
        "punch_zoom": 1.06,          # cadrage alterné aux jointures du dérush (recette punch-in-motive)
        "camera_min_s": 1.5,         # plan caméra visible minimal entre deux inserts (recette zero-flash-camera)
        "trou_min_s": 0.6,           # trou plus court entre deux inserts : comblé par l'insert précédent
        "visage_nu_max_s": 3.0,      # visage seul sans événement au-delà : signalé à la revue
        "passage_min_s": 4.0,        # passage habillé : durée conseillée
        "passage_max_s": 10.0,
        "references_par_passage": 3,
        "musique_gain_db": -20.0,    # musique sous la voix quand un élément ne donne pas son gain
        "tolerance_duree_s": 0.1,    # écart toléré entre la durée du montage et celle de la voix
        "burn": "",                  # clip de transition lumineuse (burn) du créateur ; vide = pas de burn
        "burn_debut_s": 0.0,         # début de la phase utile dans le clip
        "burn_duree_s": 0.37,
        "burn_avance_s": 0.12,       # le burn démarre avant la coupe pour que son pic la couvre
        "burn_gain_db": 0.0,         # son du burn, au niveau de son clip : à −10 dB, il ne s'entendait plus sous la voix
        "son_silence_avant_burn_s": 0.15,  # le burn est prioritaire : aucune pose de carte ne sonne de tant avant sa
        "son_silence_apres_burn_s": 0.30,  # coupe à tant après, et aucune queue de son ne couvre le sien
        "son_fenetre_s": 0.8,        # obsolète, plus lu : le moteur fait entendre un son à la fois d'après la durée
                                     # audible de chaque prise ; gardé pour que les yi.toml qui le donnent restent valides
        "son_passe_haut_hz": 100.0,  # passe-haut sur les effets de la palette des sons
        "son_timbre_max_part": 0.35, # `yi monter valider` : alerte quand un même fichier fait plus que cette part des effets
        "raccord_s": 0.17,           # durée d'une transition d'entrée ou de sortie (glisse, zoom) : 10 images à 60 i/s
        "camera_bouche_images": 3,   # trou de la piste caméra comblé par le plan d'avant, jusqu'à tant d'images
        "fond_plein": "#F3ECE2",     # fond des captures avec marge et des médias d'un autre format (jamais la caméra)
        "surligne_couleur": "#FF6A1A",  # surlignage d'un texte cité dans une capture (champ `surligne`)
        "surligne_opacite": 0.4,
        "catalogue": "",             # catalogue des gestes du créateur ; vide = .claude/youtube/montage/catalogue.md
                                     # de son projet (premier parent du dossier vidéo qui a .claude/youtube/), s'il existe
        # équilibre d'un plan qui a son realisation.json (`yi monter valider`)
        "visage_nu_emotion_max_s": 6.0,  # visage seul toléré pour un passage `visage` dont la raison est l'émotion
        "camera_trou_max_s": 0.5,    # bout de caméra plus court entre deux éléments : ils doivent se toucher
        "ouverture_s": 120.0,        # l'ouverture de la vidéo…
        "ouverture_ecart_max_s": 4.0,  # … change d'image au moins toutes les tant de secondes
        "labs_max_par_tranche": 2,   # plans générés (atelier labs) au plus par tranche de…
        "labs_tranche_s": 120.0,     # … tant de secondes : le réel d'abord, Labs en dernier recours
        "police": "",                # fichier de police des textes de secours (ffmpeg) ; vide = police du système
        "references": "",            # bibliothèque de références indexée du créateur ; vide = aucune
        "runtime_rendu": "~/.local/share/yi-runtime",   # dossier où Playwright et Chromium sont installés
    },
}


class ReglagesInvalides(ValueError):
    pass


def _fusionner(base, ajout, chemin=""):
    for cle, valeur in ajout.items():
        if cle not in base:
            raise ReglagesInvalides(f"réglage inconnu : {chemin}{cle}")
        if isinstance(base[cle], dict):
            if not isinstance(valeur, dict):
                raise ReglagesInvalides(f"{chemin}{cle} doit être une section")
            _fusionner(base[cle], valeur, f"{chemin}{cle}.")
        else:
            attendu = float if isinstance(base[cle], float) else type(base[cle])
            if attendu is float and isinstance(valeur, int) and not isinstance(valeur, bool):
                valeur = float(valeur)
            if not isinstance(valeur, attendu) or isinstance(valeur, bool) != isinstance(base[cle], bool):
                raise ReglagesInvalides(f"{chemin}{cle} : {attendu.__name__} attendu")
            base[cle] = valeur


def trouver(depart=None):
    """Le fichier yi.toml qui s'applique, ou None."""
    if os.environ.get("YI_REGLAGES"):
        return Path(os.environ["YI_REGLAGES"]).expanduser()
    dossier = Path(depart or Path.cwd()).resolve()
    for d in (dossier, *dossier.parents):
        candidat = d / ".claude" / "youtube" / "yi.toml"
        if candidat.is_file():
            return candidat
    global_ = Path("~/.config/yi/yi.toml").expanduser()
    return global_ if global_.is_file() else None


def charger(fichier=None, depart=None):
    """Les réglages complets : valeurs par défaut, complétées par le fichier trouvé."""
    reglages = copy.deepcopy(DEFAUTS)
    fichier = Path(fichier) if fichier else trouver(depart)
    if fichier is not None:
        with open(fichier, "rb") as f:
            try:
                _fusionner(reglages, tomllib.load(f))
            except tomllib.TOMLDecodeError as erreur:
                raise ReglagesInvalides(f"{fichier} : {erreur}") from erreur
    from .methodes import controler_reglages
    controler_reglages(reglages)
    reglages["_fichier"] = str(fichier) if fichier else None
    return reglages


def chemin(valeur):
    return Path(valeur).expanduser() if valeur else None
