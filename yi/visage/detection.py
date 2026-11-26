"""Trouver les visages (YuNet), les aligner, en tirer l'empreinte (SFace) et mesurer la pose et l'expression.

Tout est écrit en numpy : le décodage de YuNet, la suppression des doublons et l'alignement sur le gabarit de SFace.
YuNet en onnxruntime n'accepte qu'une entrée de 640 px : sur une grande image, une seconde détection sur un carré
autour de chaque visage redonne des points précis (sans elle, le score bouge jusqu'à 0,08 sur une miniature 2K).
"""
import numpy as np

from . import VisageIndisponible, modeles

# Les cinq points du gabarit de SFace (image alignée de 112 × 112) : œil droit, œil gauche, nez, coins de la bouche.
GABARIT = np.array([[38.2946, 51.6963], [73.5318, 51.5014], [56.0252, 71.7366],
                    [41.5493, 92.3655], [70.7299, 92.2041]], dtype=np.float64)
ENTREE = 640
_SESSIONS = {}


def _session(nom, chemin):
    if nom not in _SESSIONS:
        try:
            import onnxruntime as ort
        except ImportError as erreur:
            raise VisageIndisponible("onnxruntime manque au Python du kit : lance `yi installer`") from erreur
        if not chemin.is_file():
            raise VisageIndisponible(f"modèle {chemin.name} introuvable : lance `yi installer`")
        options = ort.SessionOptions()
        options.log_severity_level = 3
        _SESSIONS[nom] = ort.InferenceSession(str(chemin), options, providers=["CPUExecutionProvider"])
    return _SESSIONS[nom]


def ouvrir(chemin):
    """L'image en RGB (Pillow), quel que soit son format."""
    from PIL import Image
    with Image.open(chemin) as img:
        return img.convert("RGB")


def nms(boites, scores, seuil):
    """Les indices gardés après suppression des boîtes qui se recouvrent (IoU > seuil), du meilleur score au pire."""
    x1, y1 = boites[:, 0], boites[:, 1]
    x2, y2 = x1 + boites[:, 2], y1 + boites[:, 3]
    aire = boites[:, 2] * boites[:, 3]
    ordre = scores.argsort()[::-1]
    garde = []
    while ordre.size:
        i = ordre[0]
        garde.append(int(i))
        xx1, yy1 = np.maximum(x1[i], x1[ordre[1:]]), np.maximum(y1[i], y1[ordre[1:]])
        xx2, yy2 = np.minimum(x2[i], x2[ordre[1:]]), np.minimum(y2[i], y2[ordre[1:]])
        inter = np.clip(xx2 - xx1, 0, None) * np.clip(yy2 - yy1, 0, None)
        ordre = ordre[1:][inter / (aire[i] + aire[ordre[1:]] - inter + 1e-9) <= seuil]
    return garde


def detecter(rgb, seuil=0.7):
    """[(boîte x, y, l, h ; score ; 5 points)] de YuNet sur un tableau RGB (réduit et posé en haut à gauche de 640²)."""
    from PIL import Image
    det = _session("yunet", modeles.yunet())
    h, w = rgb.shape[:2]
    e = ENTREE / max(h, w)
    nw, nh = max(1, int(round(w * e))), max(1, int(round(h * e)))
    fond = np.zeros((ENTREE, ENTREE, 3), dtype=np.float32)
    fond[:nh, :nw] = np.asarray(Image.fromarray(rgb).resize((nw, nh), Image.BILINEAR), dtype=np.float32)
    blob = fond[:, :, ::-1].transpose(2, 0, 1)[None].copy()   # BGR, 0-255, comme OpenCV
    sorties = dict(zip([s.name for s in det.get_outputs()], det.run(None, {det.get_inputs()[0].name: blob})))
    boites, scores, points = [], [], []
    for pas in (8, 16, 32):
        g = ENTREE // pas
        lig, col = np.divmod(np.arange(g * g), g)
        sc = np.sqrt(np.clip(sorties[f"cls_{pas}"][0, :, 0], 0, 1) * np.clip(sorties[f"obj_{pas}"][0, :, 0], 0, 1))
        b, k = sorties[f"bbox_{pas}"][0], sorties[f"kps_{pas}"][0]
        cx, cy = (col + b[:, 0]) * pas, (lig + b[:, 1]) * pas
        bw, bh = np.exp(b[:, 2]) * pas, np.exp(b[:, 3]) * pas
        boites.append(np.stack([cx - bw / 2, cy - bh / 2, bw, bh], -1))
        points.append(np.stack([(col[:, None] + k[:, 0::2]) * pas, (lig[:, None] + k[:, 1::2]) * pas], -1))
        scores.append(sc)
    boites, scores, points = np.concatenate(boites), np.concatenate(scores), np.concatenate(points)
    m = scores >= seuil
    boites, scores, points = boites[m] / e, scores[m], points[m] / e
    return [(boites[i], float(scores[i]), points[i]) for i in nms(boites, scores, 0.3)]


def affiner(rgb, boite):
    """Les points du visage redétectés sur un carré de deux fois sa taille autour de lui, ou None."""
    x, y, w, h = boite
    c = int(max(w, h) * 2.0)
    if c < 8:
        return None
    x0, y0 = int(x + w / 2 - c / 2), int(y + h / 2 - c / 2)
    H, W = rgb.shape[:2]
    carre = np.zeros((c, c, 3), dtype=np.uint8)
    sx0, sy0, sx1, sy1 = max(x0, 0), max(y0, 0), min(x0 + c, W), min(y0 + c, H)
    if sx1 <= sx0 or sy1 <= sy0:
        return None
    carre[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = rgb[sy0:sy1, sx0:sx1]
    trouves = detecter(carre, 0.5)
    if not trouves:
        return None
    centre = np.array([c / 2, c / 2])
    _, _, k = min(trouves, key=lambda d: np.linalg.norm(d[0][:2] + d[0][2:] / 2 - centre))
    return k + np.array([x0, y0])


def similitude(src, dst):
    """La similarité (Umeyama) qui envoie les points src sur dst, en matrice 2 × 3."""
    src, dst = np.asarray(src, dtype=np.float64), np.asarray(dst, dtype=np.float64)
    ms, md = src.mean(0), dst.mean(0)
    s, d = src - ms, dst - md
    u, sig, vt = np.linalg.svd(d.T @ s / len(src))
    sgn = np.eye(2)
    if np.linalg.det(u) * np.linalg.det(vt) < 0:
        sgn[1, 1] = -1
    r = u @ sgn @ vt
    c = (sig * np.diag(sgn)).sum() / s.var(0).sum()
    return np.hstack([c * r, (md - c * r @ ms)[:, None]])


def aligner(img, points, cote=112):
    """Le visage redressé sur le gabarit de SFace, à la taille cote × cote (image Pillow)."""
    from PIL import Image
    M = np.vstack([similitude(points, GABARIT * (cote / 112.0)), [0, 0, 1]])
    inverse = np.linalg.inv(M)[:2].flatten()
    return img.transform((cote, cote), Image.AFFINE, tuple(inverse), resample=Image.BILINEAR)


def empreinte(img, points, reglages=None):
    """L'empreinte SFace du visage (128 nombres de norme 1)."""
    rec = _session("sface", modeles.sface(reglages))
    blob = np.asarray(aligner(img, points), dtype=np.float32).transpose(2, 0, 1)[None].copy()   # RGB, 0-255
    v = rec.run(None, {rec.get_inputs()[0].name: blob})[0].flatten()
    return v / (np.linalg.norm(v) + 1e-12)


def pose(points):
    """La pose de la tête d'après les cinq points, dans le repère des yeux.

    lacet : décalage du nez au milieu des yeux, en écart entre les yeux (0 = de face, 0,35 et plus = de profil) ;
    tangage : place du nez entre les yeux et la bouche (bas = tête vue d'en dessous, contre-plongée) ;
    roulis : inclinaison de la ligne des yeux, en degrés ; bouche : largeur de la bouche sur l'écart des yeux.
    """
    p = np.asarray(points, dtype=np.float64)
    yeux = p[1] - p[0]
    d = float(np.linalg.norm(yeux)) + 1e-9
    angle = float(np.arctan2(yeux[1], yeux[0]))
    rot = np.array([[np.cos(-angle), -np.sin(-angle)], [np.sin(-angle), np.cos(-angle)]])
    q = (p - (p[0] + p[1]) / 2) @ rot.T
    bas = (q[3, 1] + q[4, 1]) / 2
    return {"lacet": round(float(q[2, 0] / d), 3),
            "tangage": round(float(q[2, 1] / bas), 3) if bas > 1e-6 else None,
            "roulis": round(float(np.degrees(angle)), 1),
            "bouche": round(float(np.linalg.norm(q[4] - q[3]) / d), 3)}


def _luminance(rgb):
    return rgb[..., 0] * 0.299 + rgb[..., 1] * 0.587 + rgb[..., 2] * 0.114


def expression(img, points):
    """Ce que montrent les pixels autour des points, sur le visage aligné en 224 × 224.

    yeux : contraste dans la fenêtre de l'œil le moins ouvert, rapporté à celui du visage (un œil fermé est de la peau) ;
    yeux_sombres : part d'iris et de pupille (pixels sombres) dans cette fenêtre ;
    bouche_ouverte : part de pixels très sombres (la bouche ouverte) ou clairs et gris (les dents) entre les lèvres ;
    nettete : variance du laplacien ; lumiere : luminance des joues (0-1) ; couleur : saturation des joues (0-1) ;
    _trame : le bas du visage normalisé, que la banque compare à la médiane du rush (main ou micro devant la bouche).
    """
    a = np.asarray(aligner(img, points, 224), dtype=np.float32) / 255.0
    lum = _luminance(a)
    g = GABARIT * 2
    contraste = float(lum[60:200, 50:174].std()) + 1e-6
    joues = np.concatenate([a[130:160, 58:88].reshape(-1, 3), a[130:160, 136:166].reshape(-1, 3)])
    peau = float(np.median(_luminance(joues))) + 1e-6
    fenetres = [lum[int(y - 8):int(y + 8), int(x - 16):int(x + 16)] for x, y in g[:2]]
    mx, my = (g[3] + g[4]) / 2
    bouche_rgb = a[int(my - 14):int(my + 18), int(g[3, 0] + 10):int(g[4, 0] - 10)]
    bl = _luminance(bouche_rgb)
    dents = (bl > peau) & (bouche_rgb.max(-1) - bouche_rgb.min(-1) < 0.10)
    lap = (lum[1:-1, 1:-1] * 4 - lum[:-2, 1:-1] - lum[2:, 1:-1] - lum[1:-1, :-2] - lum[1:-1, 2:])[60:200, 50:174]
    bas = lum[100:215, 60:164]
    return {"yeux": round(min(float(f.std()) for f in fenetres) / contraste, 3),
            "yeux_sombres": round(min(float((f < 0.45 * peau).mean()) for f in fenetres), 3),
            "bouche_ouverte": round(float(((bl < 0.40 * peau) | dents).mean()), 3),
            "nettete": round(float(lap.var() * 1000), 3), "lumiere": round(peau, 3),
            "couleur": round(float(np.median(joues.max(-1) - joues.min(-1))), 3),
            "_trame": ((bas - bas.mean()) / (bas.std() + 1e-6)).astype(np.float32)}


def visages(image, avec_empreinte=True, avec_expression=False, seuil=0.7, reglages=None, precis=True):
    """Chaque visage de l'image (chemin ou image Pillow), du plus grand au plus petit.

    {boite, score_det, taille, points, lacet, tangage, roulis, bouche[, emb][, yeux, bouche_ouverte, …]}
    `precis` refait la détection autour de chaque visage d'une grande image (indispensable au score de ressemblance,
    superflu pour trier des images de rush).
    """
    img = ouvrir(image) if not hasattr(image, "convert") else image.convert("RGB")
    rgb = np.asarray(img)
    sortie = []
    for boite, score, points in detecter(rgb, seuil):
        if precis and max(rgb.shape[:2]) > ENTREE:
            fins = affiner(rgb, boite)
            if fins is not None:
                points = fins
        v = {"boite": [int(round(float(x))) for x in boite], "score_det": round(score, 3),
             "taille": int(round(float(min(boite[2], boite[3])))), "points": np.round(points, 1).tolist(),
             **pose(points)}
        if avec_empreinte:
            v["emb"] = empreinte(img, points, reglages)
        if avec_expression:
            v.update(expression(img, points))
        sortie.append(v)
    return sorted(sortie, key=lambda v: -v["taille"])
