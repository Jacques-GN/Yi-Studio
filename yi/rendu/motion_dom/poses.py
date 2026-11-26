"""Le son qui vient de l'animation : les poses mesurées des éléments marqués, et le contrôle à l'image.

Une carte ne donne plus d'instant de son. Elle marque l'élément animé, `data-son="carte"` (et `data-poids="secondaire"`
s'il le faut) ou `E.son(element, 'carte', 'secondaire')` dans `build`. Pendant le rendu, le moteur relève à chaque image
l'état de chaque élément marqué (opacité calculée avec ses parents, matrice de sa propre transformation, place et taille
dans son parent, tracé d'un trait, texte) : la caméra d'un parent qui dézoome ne compte pas, seul bouge ce que
l'élément fait lui-même.

Un mouvement est une suite d'images où l'état change ; il finit quand l'élément est au repos et visible (un élément qui
disparaît ne sonne pas). Un mouvement encore en cours à la dernière image ne se pose pas : il ne sonne que pour un rôle
qui sonne au départ (un soulignement qui se trace encore à la fin), avec sa pose et son repos à la dernière image. Deux instants en sortent :

- **la pose** : l'image où l'élément touche, à l'œil : il a son opacité finale (à 10 % près) et a fait 90 % de sa course
  vers son état de repos (ou il ne lui reste que 5 % de sa propre taille à faire). Un amorti qui traîne ensuite sous le pixel ne retarde pas le son, car l'œil voit la carte
  posée bien avant qu'elle soit immobile au pixel. Le repos (`repos_s`), l'image d'où l'élément ne bouge plus d'un
  pixel, reste dans le journal ;
- **le départ** : la première image où l'élément s'écarte à l'œil de son état d'avant.

Règle par rôle : `glisse`, `transition`, `trace`, `frappe` et `compteur` sonnent au départ du geste (le déplacement, le
trait, la frappe, le défilement commencent) ; tous les autres (`carte`, `impact`, `tampon`, `mot`, `notif`, `coche`,
`clic`, `entree`) sonnent à la pose (la carte se pose, la coche est tracée, le bouton est enfoncé).

Contrôle après chaque rendu (`controler`) : erreur si un son tombe à plus de 2 images de l'instant de l'élément qui le
porte, ou si un son posé à la main (`E.son(t, …)`) tombe à plus de 2 images de toute pose d'un élément de son rôle ;
alerte si un élément principal se pose sans son.
"""
import json
from pathlib import Path

ROLES_DEPART = ("glisse", "transition", "trace", "frappe", "compteur")
TOLERANCE_PX = 1.0           # écart visible d'une place, d'une taille, d'un tracé
TOLERANCE_OPACITE = 0.02
REPOS_PX = 0.01              # en dessous, deux images de suite sont identiques
REPOS_OPACITE = 0.001
VISIBLE = 0.02               # opacité calculée au-dessus de laquelle l'élément se voit
ECART_MAX_IMAGES = 2
CONTACT_COURSE = 0.10       # la pose : plus que 10 % de la course à faire…
CONTACT_OPACITE = 0.10      # … et l'opacité finale à 10 % près
CONTACT_TAILLE = 0.05       # ou plus que 5 % de sa propre taille à faire : une grande carte qui glisse encore de
                            # 20 px sur 520 est posée à l'œil

# état relevé par le moteur : [opacité, a, b, c, d, e, f, gauche, haut, largeur, hauteur, tracé, texte]
OP, A, B, C, D, E_, F_, X, Y, W, H, TRAIT, TEXTE = range(13)


def _ecart(s, r):
    """L'écart entre deux états en « pixels » (l'opacité ramenée à son seuil) ; l'infini si le texte change."""
    if s[TEXTE] != r[TEXTE]:
        return float("inf"), float("inf")
    demi = max(abs(s[W]), abs(s[H]), abs(r[W]), abs(r[H]), 1.0) / 2
    px = max(abs(s[E_] - r[E_]), abs(s[F_] - r[F_]), abs(s[X] - r[X]), abs(s[Y] - r[Y]), abs(s[W] - r[W]),
             abs(s[H] - r[H]), abs(s[TRAIT] - r[TRAIT]),
             *(abs(s[k] - r[k]) * demi for k in (A, B, C, D)))
    return px, abs(s[OP] - r[OP])


def _visible_ecart(s, r):
    px, op = _ecart(s, r)
    return px > TOLERANCE_PX or op > TOLERANCE_OPACITE


def _bouge(s, r):
    px, op = _ecart(s, r)
    return px > REPOS_PX or op > REPOS_OPACITE


def instant_du_role(role):
    return "depart" if role in ROLES_DEPART else "pose"


def mouvements(etats, inacheves=False):
    """Les mouvements d'un élément : [(image de départ, image de pose, image de repos)] des gestes qui finissent
    visibles. `inacheves` : garder aussi un geste encore en cours à la dernière image (pose et repos sur elle), pour
    un rôle qui sonne au départ."""
    n = len(etats)
    if n < 2:
        return []
    bouge = [_bouge(etats[f + 1], etats[f]) for f in range(n - 1)]   # l'image f change vers f+1
    sortie, f = [], 0
    while f < n - 1:
        if not bouge[f]:
            f += 1
            continue
        a = f
        while f < n - 1 and bouge[f]:
            f += 1
        repos = f                          # première image au repos (ou la dernière du rendu)
        final = etats[repos]
        if final[OP] <= VISIBLE:
            continue                       # disparition : pas de pose
        en_cours = repos == n - 1 and bouge[n - 2]
        if en_cours and not inacheves:
            continue                       # encore en mouvement à la fin : il ne se pose pas
        immobile = repos
        while immobile > a and not _visible_ecart(etats[immobile - 1], final):
            immobile -= 1
        avant = etats[a]
        depart = next((g for g in range(a, repos + 1) if _visible_ecart(etats[g], avant)), None)
        if depart is None:
            continue                       # mouvement invisible à l'œil
        if en_cours:
            sortie.append((depart, repos, repos))          # le départ existe ; pose et repos : la dernière image
            continue
        sortie.append((depart, _contact(etats, a, depart, immobile, final), immobile))
    return sortie


def _contact(etats, a, depart, immobile, final):
    """L'image où l'élément touche à l'œil, entre son départ et son immobilité : opacité finale à 10 % près, et plus que
    10 % de sa course ou 5 % de sa taille à faire (la course se mesure depuis l'état d'avant le geste ; un texte qui change compte au pixel)."""
    course, _ = _ecart(etats[a], final)
    taille = max(abs(final[W]), abs(final[H]))
    reste_max = TOLERANCE_PX if course == float("inf") else max(TOLERANCE_PX, CONTACT_COURSE * course,
                                                                 CONTACT_TAILLE * taille)
    op_min = final[OP] - max(TOLERANCE_OPACITE, CONTACT_OPACITE * final[OP])
    for g in range(depart, immobile + 1):
        reste, _ = _ecart(etats[g], final)
        if etats[g][OP] >= op_min and reste <= reste_max:
            return g
    return immobile


def poses(mesures):
    """Les poses de tous les éléments marqués d'un relevé {fps, elements: [{n, role, poids, nom}], images: [[état…]…]}.
    [{element, nom, role, poids, depart_s, pose_s, image_depart, image_pose, repos_s, t, image}] où `t` est l'instant du son selon
    le rôle."""
    fps = mesures["fps"]
    sortie = []
    for el in mesures["elements"]:
        etats = [image[el["n"]] for image in mesures["images"]]
        au_depart = instant_du_role(el["role"]) == "depart"
        for depart, pose, repos in mouvements(etats, inacheves=au_depart):
            image = depart if au_depart else pose
            sortie.append({"element": el["n"], "nom": el["nom"], "role": el["role"], "poids": el["poids"],
                           "depart_s": round(depart / fps, 4), "pose_s": round(pose / fps, 4), "image_depart": depart,
                           "image_pose": pose, "repos_s": round(repos / fps, 4), "image": image,
                           "t": round(image / fps, 4)})
    return sorted(sortie, key=lambda p: (p["t"], p["element"]))


def evenements(liste_poses):
    """Les événements de son des poses, au format du moteur, rattachés à leur élément."""
    return [{"t": p["t"], "role": p["role"], "poids": p["poids"], "gesture": p["nom"], "element": p["element"],
             "image": p["image"]} for p in liste_poses]


def lire(fichier):
    return json.loads(Path(fichier).read_text(encoding="utf-8"))


def controler(joues, tus, liste_poses, fps, ecart_max=ECART_MAX_IMAGES):
    """Compare les sons posés aux poses mesurées. Renvoie {ecarts, erreurs, alertes}.

    - un son d'élément à plus de `ecart_max` images de l'instant de son élément, ou dont l'attaque n'est pas calée sur
      son instant : erreur ;
    - un son posé à la main (`E.son(t, …)`) : alerte « sans élément », et erreur s'il tombe à plus de `ecart_max`
      images de toute pose d'un élément de son rôle ;
    - un élément principal qui se pose sans son (hors rôle muet) : alerte."""
    ecarts, erreurs, alertes = [], [], []
    par_element, par_role = {}, {}
    for p in liste_poses:
        par_element.setdefault(p["element"], []).append(p)
        par_role.setdefault(p["role"], []).append(p)
    for j in joues:
        if not j.get("role"):
            continue
        if j.get("element") is not None:
            candidates = par_element.get(j["element"], [])
        else:
            candidates = par_role.get(j["role"], [])
            alertes.append(f"son sans élément à {j['t']:.2f} s ({j['role']}) : marque plutôt l'élément animé")
            if not candidates:
                continue
        if not candidates:
            erreurs.append(f"son {j['role']} à {j['t']:.2f} s : son élément ({j.get('gesture')}) ne se pose jamais")
            continue
        proche = min(candidates, key=lambda p: abs(p["t"] - j["t"]))
        images = round(abs(proche["t"] - j["t"]) * fps, 2)
        ecarts.append({"t": j["t"], "role": j["role"], "element": j.get("element"), "pose_s": proche["t"],
                       "ecart_images": images})
        if images > ecart_max:
            qui = f"l'élément {proche['nom']}" if j.get("element") is not None else f"un élément {j['role']} ({proche['nom']})"
            erreurs.append(f"son désynchronisé : {j['role']} à {j['t']:.2f} s, {qui} se pose à {proche['t']:.2f} s "
                           f"({images:g} images d'écart, {ecart_max} au plus)")
        if j.get("debut_s") is not None and abs(j["debut_s"] + j.get("attaque_s", 0.0) - j["t"]) > 0.5 / fps:
            erreurs.append(f"son {j['role']} à {j['t']:.2f} s : attaque décalée de son instant")
    sonnes = {(j.get("element"), j.get("image")) for j in joues if j.get("element") is not None}
    muets = {(t.get("element"), t.get("image")) for t in tus if t.get("raison") == "rôle muet dans la palette"}
    raisons = {(t.get("element"), t.get("image")): t.get("raison") for t in tus}
    for p in liste_poses:
        cle = (p["element"], p["image"])
        if p["poids"] == "principal" and cle not in sonnes and cle not in muets:
            alertes.append(f"élément principal {p['nom']} ({p['role']}) posé à {p['t']:.2f} s sans son"
                           + (f" : {raisons[cle]}" if cle in raisons else ""))
    return {"ecarts": ecarts, "erreurs": erreurs, "alertes": alertes}


__all__ = ["ROLES_DEPART", "ECART_MAX_IMAGES", "instant_du_role", "mouvements", "poses", "evenements", "lire",
           "controler"]
