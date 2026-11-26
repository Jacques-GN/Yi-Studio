"""Les raccords du montage long : comment chaque élément visuel entre et sort, et les clés qui le disent à Palmier.

Le champ `raccord` d'un élément de `scenes.json` (insert, calque, motion, texte, carton) décrit son entrée :

- `glisse` : il entre en glissant depuis la droite. Un visuel qui finit au même instant sort par la gauche, du même
  pas, allongé de la durée du raccord (effet « pousse ») ;
- `zoom` : il entre de l'échelle 1,12 à 1 avec un flou de 18 à 0 px ;
- `continuite` : rien n'est posé (la carte motion assure elle-même la continuité avec la précédente) ;
- `burn` : un burn de pellicule sur la borne (même pose que les burns de partie).

Un élément suivi de la caméra (rien ne commence à sa fin, aucun média opaque ne la couvre) sort en rejouant son entrée
à l'envers (`glisse`, `zoom`) ; entré en `continuite` ou en `burn`, il coupe vers la caméra sous un burn de sortie,
posé et sonorisé comme un raccord d'entrée `burn`. Sans `raccord`, l'élément prend `glisse` (la pose le signale).
Une transition dure `[montage] raccord_s` (10 images à 60 i/s). Ce module ne parle pas à Palmier : il calcule, la pose (`palmier.py`) appelle.

Géométrie : un rectangle (x, y, largeur, hauteur) en coordonnées normalisées du cadre, coin haut-gauche ; les clés
`position` et `scale` de Palmier en sont la traduction directe.
"""
from dataclasses import dataclass

VISUELS = {"insert", "calque", "motion", "texte", "carton"}
SORTIES_ANIMEES = ("pousse", "glisse", "zoom")     # les sorties qui bougent l'image du clip (pas `burn`)
ZOOM_ENTREE = 1.12
FLOU_PX = 18.0


def images_raccord(ips, raccord_s):
    return max(2, int(round(float(raccord_s) * float(ips))))


def opaque(c):
    """Un clip qui cache la caméra."""
    return c["sorte"] in ("insert", "carton", "plan", "motion", "fond") and not c.get("alpha")


def planifier(clips, ips):
    """Le raccord de chaque clip visuel. Renvoie ({id: {entree, sortie, defaut}}, [instants des burns de raccord]).

    `entree` : glisse, zoom, continuite ou burn. `sortie` : None, `pousse` (sort par la gauche pendant l'entrée glissée
    du suivant : le clip est allongé d'un raccord), `glisse` ou `zoom` (sortie vers la caméra, entrée à l'envers), ou
    `burn` (coupe vers la caméra sous un burn, pour une entrée `continuite` ou `burn` : l'image ne bouge pas, le burn
    est dans la liste des instants).
    `defaut` : vrai quand l'élément n'avait pas de raccord (la pose a pris `glisse`)."""
    def f(s):
        return int(round(float(s) * ips))

    visuels = [c for c in clips if c["sorte"] in VISUELS and c.get("fin", 0) > c.get("debut", 0)]
    plan = {c["id"]: {"entree": c.get("raccord") or "glisse", "sortie": None, "defaut": not c.get("raccord")}
            for c in visuels}
    burns = []
    for c in visuels:
        p, d = plan[c["id"]], f(c["debut"])
        if p["entree"] == "burn":
            burns.append(float(c["debut"]))
        elif p["entree"] == "glisse":
            for q in visuels:
                if q is not c and abs(f(q["fin"]) - d) <= 1 and f(q["debut"]) < d:
                    plan[q["id"]]["sortie"] = "pousse"
    for c in visuels:
        p = plan[c["id"]]
        if p["sortie"]:
            continue
        e = f(c["fin"])
        if any(q is not c and abs(f(q["debut"]) - e) <= 1 for q in visuels):
            continue        # le suivant décide (glisse : pousse ; zoom, continuite, burn : coupe franche)
        if any(q is not c and opaque(q) and f(q["debut"]) <= e and f(q["fin"]) > e + 1 for q in clips
               if q["sorte"] in VISUELS | {"plan"}):
            continue        # pas suivi de la caméra : un média opaque continue
        if p["entree"] in ("burn", "continuite"):
            burns.append(float(c["fin"]))       # une coupe sèche vers la caméra sort sous un burn
            p["sortie"] = "burn"
        elif p["entree"] in ("glisse", "zoom"):
            p["sortie"] = p["entree"]
    return plan, sorted({round(b, 3) for b in burns})


def _lisse(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


@dataclass
class Mouvement:
    """Le mouvement d'un clip posé, en images de clip (0 = première image du clip)."""
    duree: int                    # images du clip, allongement compris
    n: int                        # images d'une transition
    entree: str = None            # glisse, zoom ou None
    sortie: str = None            # pousse, glisse, zoom, burn (l'image ne bouge pas) ou None
    zoom: tuple = (1.0, 1.0)      # zoom lent de l'élément…
    duree_zoom: int = None        # … sur tant d'images (la durée de l'élément, sans allongement)
    course: float = 1.0           # déplacement d'une glisse, en largeurs de cadre

    def _debut_sortie(self):
        # la sortie finit pile sur la coupe (clé sur l'image de fin du clip, que Palmier accepte) : une sortie
        # poussée avance ainsi du même pas que l'entrée glissée du suivant, sans jour entre les deux
        return self.duree - self.n

    def etat(self, k):
        """(facteur d'échelle autour du centre du cadre, décalage horizontal, flou en px) à l'image k."""
        p_in = _lisse(k / self.n) if self.entree in ("glisse", "zoom") else 1.0
        p_out = _lisse((k - self._debut_sortie()) / self.n) if self.sortie in SORTIES_ANIMEES else 0.0
        dz = max(1, (self.duree_zoom or self.duree) - 1)
        z0, z1 = self.zoom
        facteur = z0 + (z1 - z0) * min(k, dz) / dz
        dx, flou = 0.0, 0.0
        if self.entree == "zoom":
            facteur *= ZOOM_ENTREE + (1 - ZOOM_ENTREE) * p_in
            flou += FLOU_PX * (1 - p_in)
        elif self.entree == "glisse":
            dx += self.course * (1 - p_in)
        if self.sortie == "zoom":
            facteur *= 1 + (ZOOM_ENTREE - 1) * p_out
            flou += FLOU_PX * p_out
        elif self.sortie == "glisse":
            dx += self.course * p_out
        elif self.sortie == "pousse":
            dx -= self.course * p_out
        return facteur, dx, flou

    def statique(self):
        return not self.entree and self.sortie not in SORTIES_ANIMEES and tuple(self.zoom) == (1.0, 1.0)

    def points(self):
        """Les images où une clé est posée, et pour chaque segment s'il est dans une transition."""
        pts = {0, self.duree - 1}
        transitions = []
        if self.entree in ("glisse", "zoom"):
            pts.add(min(self.n, self.duree - 1))
            transitions.append((0, self.n))
        if self.sortie in SORTIES_ANIMEES:
            d = max(0, self._debut_sortie())
            pts |= {d, self.duree}
            transitions.append((d, self.duree))
        return sorted(p for p in pts if 0 <= p <= self.duree), transitions


def cles(m, rect, decalage=0, balayage=0):
    """Les clés Palmier d'un clip qui suit le mouvement `m` (celui de son élément).

    `rect` : (x, y, largeur, hauteur) au repos. `decalage` : images entre le début de l'élément et celui du clip (un
    surlignage commence après sa capture). `balayage` : le clip se trace de gauche à droite sur tant d'images depuis
    son début. Renvoie {position, scale[, blur]} (lignes `[image, …, interpolation]`), ou None pour un clip immobile."""
    duree = m.duree - decalage
    if duree <= 0:
        return None
    if m.statique() and not balayage:
        return None
    pts, transitions = m.points()
    locaux = {p - decalage for p in pts if 0 <= p - decalage <= duree} | {0, duree - 1}
    segments = [(a - decalage, b - decalage) for a, b in transitions]
    if balayage:
        locaux.add(min(balayage, duree - 1))
        segments.append((0, balayage))
    # une clé par image pendant les transitions, en linéaire : la courbe est celle du kit, pas l'interpolation
    # « smooth » de Palmier (qui dépend des clés voisines et désaccorderait une pousse entre deux clips)
    for a, b in segments:
        locaux |= {k for k in range(max(0, a), min(b, duree) + 1)}
    locaux = sorted(locaux)
    x, y, w, h = rect
    position, echelle, flous = [], [], []
    for k in locaux:
        interp = "linear"
        facteur, dx, flou = m.etat(k + decalage)
        part = min(1.0, k / balayage) if balayage else 1.0
        part = max(1e-3, _lisse(part) if balayage else part)
        largeur, hauteur = facteur * w * part, facteur * h
        gauche, haut = 0.5 + facteur * (x - 0.5) + dx, 0.5 + facteur * (y - 0.5)
        position.append([k, round(gauche, 5), round(haut, 5), interp])
        echelle.append([k, round(largeur, 5), round(hauteur, 5), interp])
        flous.append([k, round(flou, 2), interp])
    sortie = {"position": position, "scale": echelle}
    if any(f[1] for f in flous):
        sortie["blur"] = flous
    return sortie


def cles_appui(duree, debut, rect, zooms):
    """Les clés `scale` et `position` d'un plan caméra posé aux images [debut, debut + duree) du film pour les zooms
    d'appui [(debut, fin, echelle)] en images du film : 1 → echelle sur la plage, retour au cadrage du plan après.
    Renvoie None si aucun zoom ne touche le plan."""
    x, y, w, h = rect
    lignes = {}
    for zs, ze, e in zooms:
        a, b = max(zs, debut), min(ze, debut + duree)
        if b <= a:
            continue

        def f(t):
            return 1 + (e - 1) * (t - zs) / max(1, ze - zs)
        lignes[a - debut] = (f(a), "linear")
        lignes[b - debut - 1] = (f(b), "hold")
        if b < debut + duree:
            lignes[b - debut] = (1.0, "hold")
    if not lignes:
        return None
    if 0 not in lignes:
        lignes[0] = (1.0, "hold")
    position, echelle = [], []
    for k in sorted(lignes):
        facteur, interp = lignes[k]
        ww, hh = w * facteur, h * facteur
        cx, cy = x + w / 2, y + h / 2
        position.append([k, round(cx - ww / 2, 5), round(cy - hh / 2, 5), interp])
        echelle.append([k, round(ww, 5), round(hh, 5), interp])
    return {"position": position, "scale": echelle}


def expression_glisse(mouvement, t0, t1, ips, n, largeur_px):
    """L'abscisse ffmpeg (`overlay=x=…`, en fonction de t) d'un clip affiché de t0 à t1 : entrée glissée, sortie
    glissée ou poussée. "0" sans glisse. Le repli ffmpeg ne pose que ces mouvements-là."""
    if not mouvement:
        return "0"

    def lisse(depart):
        u = f"clip((t-{depart:.4f})*{ips / n:.4f},0,1)"
        return f"({u}*{u}*(3-2*{u}))"
    termes = []
    if mouvement.get("entree") == "glisse":
        termes.append(f"{largeur_px}*(1-{lisse(t0)})")
    if mouvement.get("sortie") == "glisse":
        termes.append(f"{largeur_px}*{lisse(t1 - n / ips)}")
    elif mouvement.get("sortie") == "pousse":
        termes.append(f"-{largeur_px}*{lisse(t1 - n / ips)}")
    return "+".join(termes).replace("+-", "-") if termes else "0"


def course(rect):
    """Déplacement d'une glisse pour sortir entièrement du cadre (au moins une largeur)."""
    x, _, w, _ = rect
    return round(max(1.0, 1.0 - x, x + w), 4)


__all__ = ["SORTIES_ANIMEES", "VISUELS", "Mouvement", "planifier", "cles", "cles_appui", "images_raccord", "opaque", "course"]
