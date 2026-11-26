"""L'analyse acoustique de la voix : on ne cherche pas le silence, on cherche la parole.

Parole = trames voisées (YIN 60–400 Hz avec de l'énergie dans le bas du spectre) ou jugées parole par Silero, regroupées
en îlots et prolongées sur les consonnes sourdes qui les touchent. Un souffle, un reniflement, une déglutition ou un clic
ne sont pas voisés : ils tombent hors des îlots et sont retirés ou mis en sourdine. Tous les seuils sont relatifs au fond
de la pièce, mesuré sur l'enregistrement, pour qu'un micro plus ou moins sensible ne change rien.

Ces constantes sont celles de la méthode M4 mesurées sur le banc ; elles ne se règlent pas par créateur sans nouvelle
mesure, d'où leur place ici plutôt que dans `yi.toml`.
"""
import atexit
from pathlib import Path

import numpy as np

SR = 48000
PAS = 0.005          # une trame toutes les 5 ms
FEN = 0.025          # fenêtre d'analyse de 25 ms
PERIODICITE = 0.60   # voisement YIN minimal (1 − d' minimal, 60–400 Hz)
SEUIL_VAD = 0.50     # probabilité Silero minimale d'un événement jugé seul
AUDIBLE = 20.0       # un événement sonore dépasse le fond de tant de dB
SEPARE = 0.030       # deux événements sont séparés par au moins tant de calme
VOIX_MIN = 0.040     # un cœur voisé plus court est un bruit (clic)
BORD_APRES = 0.150   # prolongation sur la chute de mot (« -ste », « -que »)
BORD_AVANT = 0.090   # prolongation sur l'attaque (« s- », « ch- », « t- »)
MODELE = Path(__file__).resolve().parent / "modeles" / "silero_vad.onnx"


def t_trame(k):
    """Instant (s) du bord utile de la trame k (centre de sa fenêtre)."""
    return k * PAS + FEN / 2


def k_temps(t):
    return int(round((t - FEN / 2) / PAS))


def runs(masque):
    """Plages [i, j) où le masque est vrai."""
    m = np.concatenate([[False], masque, [False]]).astype(np.int8)
    d = np.diff(m)
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def _bandes(x, bandes):
    h, w = int(PAS * SR), int(FEN * SR)
    n = max(0, 1 + (len(x) - w) // h)
    sorties = [np.full(n, -120, np.float32) for _ in bandes]
    tot = np.full(n, -120, np.float32)
    win = np.hanning(w).astype(np.float32)
    f = np.fft.rfftfreq(w, 1 / SR)
    masques = [(f >= a) & (f <= b) for a, b in bandes]
    norme = 2 / (w * (win ** 2).sum())
    for k0 in range(0, n, 8000):
        k1 = min(n, k0 + 8000)
        fr = x[np.arange(w)[None, :] + h * np.arange(k0, k1)[:, None]]
        tot[k0:k1] = 10 * np.log10((fr ** 2).mean(1) + 1e-12)
        sp = np.abs(np.fft.rfft(fr * win, axis=1)) ** 2
        for s, m in zip(sorties, masques):
            s[k0:k1] = 10 * np.log10(sp[:, m].sum(1) * norme + 1e-12)
    return n, tot, sorties


def _yin(x, n):
    y = x[: len(x) // 3 * 3].reshape(-1, 3).mean(1)
    hy, wy, tmin, tmax = int(PAS * 16000), 640, 40, 267
    per = np.zeros(n, np.float32)
    centre = np.arange(n) * hy + int(FEN * 16000) // 2
    debut = np.clip(centre - wy // 2, 0, max(0, len(y) - wy - tmax - 1))
    lg = wy + tmax
    for k0 in range(0, n, 3000):
        k1 = min(n, k0 + 3000)
        fr = y[debut[k0:k1, None] + np.arange(lg)[None, :]]
        if fr.shape[1] < lg:
            continue
        fr = fr - fr.mean(1, keepdims=True)
        a = fr[:, :wy]
        cc = np.fft.irfft(np.conj(np.fft.rfft(a, 2 * lg, axis=1)) * np.fft.rfft(fr, 2 * lg, axis=1), axis=1)[:, :tmax + 1]
        c2 = np.concatenate([np.zeros((len(fr), 1), np.float32), np.cumsum(fr ** 2, axis=1)], axis=1)
        et = c2[:, wy:wy + tmax + 1] - c2[:, 0:tmax + 1]
        d = (a ** 2).sum(1, keepdims=True) + et - 2 * cc
        d[:, 0] = 0
        cm = np.cumsum(d[:, 1:], axis=1) / np.arange(1, tmax + 1)
        dn = d[:, 1:] / (cm + 1e-12)
        per[k0:k1] = np.clip(1 - dn[:, tmin - 1:tmax].min(1), 0, 1)
    return per


def profils(x):
    """Descripteurs par trame d'un signal mono 48 kHz : tot (énergie, dB), bas (100–1000 Hz), haut (> 3 kHz),
    aig (2,5–8 kHz) et per (voisement YIN 60–400 Hz, de 0 à 1)."""
    x = np.asarray(x, np.float32)
    n, tot, (bas, haut, aig) = _bandes(x, [(100, 1000), (3000, SR / 2), (2500, 8000)])
    return {"tot": tot, "bas": bas, "haut": haut, "aig": aig, "per": _yin(x, n)}


def fond(p):
    """Bruit de fond de la pièce (dB) : 5e percentile de l'énergie, hors silence numérique (≤ −115 dB)."""
    t = p["tot"][p["tot"] > -115]
    return float(np.percentile(t if len(t) > 100 else p["tot"], 5))


def fond_aigus(p):
    a = p["aig"][p["aig"] > -115]
    return float(np.percentile(a if len(a) > 100 else p["aig"], 5))


def voise(p, plancher):
    """Trames voisées : périodiques et porteuses d'énergie dans le bas du spectre."""
    return (p["per"] > PERIODICITE) & (p["bas"] > plancher + 22) & (p["bas"] > p["tot"] - 12)


def evenements(p, plancher):
    """Plages audibles séparées par au moins SEPARE de calme ; chacune est ensuite jugée parole ou bruit."""
    fus = []
    for i, j in runs(p["tot"] > plancher + AUDIBLE):
        if fus and (i - fus[-1][1]) * PAS < SEPARE:
            fus[-1][1] = j
        else:
            fus.append([i, j])
    return [(i, j) for i, j in fus if (j - i) * PAS >= 0.02]


def ilots(p, plancher, x=None, juge=None):
    """Îlots de parole en trames, [{i, j, voix, vad}] (j exclusif).

    Dans chaque événement, le cœur est voisé (YIN) ou donné parole par Silero jugeant l'événement seul ; un événement sans
    cœur est un bruit. L'îlot va du premier cœur − BORD_AVANT au dernier + BORD_APRES, sans sortir de l'événement."""
    v = voise(p, plancher)
    out = []
    for i, j in evenements(p, plancher):
        coeur = v[i:j].copy()
        pv = np.zeros(j - i, np.float32)
        if juge is not None and x is not None:
            pv = juge.evenement(x, t_trame(i), t_trame(j))
            coeur |= (pv > SEUIL_VAD) & (p["tot"][i:j] > plancher + 15)
        for a, b in runs(coeur):
            if (b - a) * PAS < VOIX_MIN:
                coeur[a:b] = False
        if not coeur.any():
            continue
        ks = np.flatnonzero(coeur)
        for g in np.split(ks, np.flatnonzero(np.diff(ks) * PAS > BORD_APRES + BORD_AVANT) + 1):
            a = max(i, i + int(g[0]) - int(BORD_AVANT / PAS))
            b = min(j, i + int(g[-1]) + 1 + int(BORD_APRES / PAS))
            out.append({"i": int(a), "j": int(b), "voix": float(v[a:b].mean()), "vad": float(pv.max()) if len(pv) else 0.0})
    out.sort(key=lambda d: d["i"])
    res = []
    for il in out:
        if res and il["i"] - res[-1]["j"] <= 2:
            res[-1]["j"] = max(res[-1]["j"], il["j"])
        else:
            res.append(il)
    return res


def vers_16k(x48):
    """48 kHz → 16 kHz : filtre passe-bas (sinus cardinal fenêtré de Kaiser, coupure 7,2 kHz) puis décimation par 3."""
    n = 97
    t = np.arange(n) - (n - 1) / 2
    h = np.sinc(t * 0.3) * np.kaiser(n, 8.0)
    h = (h / h.sum()).astype(np.float32)
    y = np.convolve(np.asarray(x48, np.float32), h, mode="same")
    return y[::3].astype(np.float32)


class Juge:
    """Silero VAD (ONNX, local), remis à zéro pour chaque événement.

    Silero a une mémoire : juste après de la parole, il continue d'en voir. On juge donc chaque événement seul, précédé
    de 250 ms de silence numérique. Sans onnxruntime, `Juge.creer()` rend None et seul le voisement décide."""

    _instance = None

    @classmethod
    def creer(cls):
        """Le juge partagé du processus (une seule session ONNX), ou None sans onnxruntime."""
        if cls._instance is None:
            try:
                cls._instance = cls()
            except ImportError:
                return None
            atexit.register(cls._liberer)
        return cls._instance

    @classmethod
    def _liberer(cls):
        # la session est libérée avant l'arrêt de l'interpréteur : sinon onnxruntime peut avorter à la sortie
        cls._instance = None

    def __init__(self):
        import onnxruntime as ort
        so = ort.SessionOptions()
        so.intra_op_num_threads = 2
        so.inter_op_num_threads = 1
        so.log_severity_level = 3
        self.sess = ort.InferenceSession(str(MODELE), so, providers=["CPUExecutionProvider"])
        self.v5 = "state" in [i.name for i in self.sess.get_inputs()]

    def probas(self, y16):
        sr = np.array(16000, dtype=np.int64)
        n = len(y16) // 512
        out = np.zeros(n, np.float32)
        if self.v5:
            state, ctx = np.zeros((2, 1, 128), np.float32), np.zeros(64, np.float32)
            for k in range(n):
                ch = y16[k * 512:(k + 1) * 512].astype(np.float32)
                o, state = self.sess.run(None, {"input": np.concatenate([ctx, ch])[None, :], "state": state, "sr": sr})
                ctx = ch[-64:]
                out[k] = float(o.reshape(-1)[0])
        else:
            h, c = np.zeros((2, 1, 64), np.float32), np.zeros((2, 1, 64), np.float32)
            for k in range(n):
                o, h, c = self.sess.run(None, {"input": y16[k * 512:(k + 1) * 512].astype(np.float32)[None, :],
                                               "sr": sr, "h": h, "c": c})
                out[k] = float(o.reshape(-1)[0])
        return out

    def evenement(self, x48, a, b):
        """Probabilité par trame acoustique sur [a, b], l'événement jugé seul."""
        i0, i1 = max(0, int((a - 0.02) * SR)), min(len(x48), int((b + 0.02) * SR))
        y = vers_16k(x48[i0:i1])
        pr = self.probas(np.concatenate([np.zeros(4000, np.float32), y, np.zeros(1024, np.float32)]))
        k0, k1 = int(round((a - FEN / 2) / PAS)), int(round((b - FEN / 2) / PAS))
        t = np.arange(k0, k1) * PAS + FEN / 2
        idx = np.clip((((t - i0 / SR) * 16000 + 4000) // 512).astype(int), 0, max(0, len(pr) - 1))
        return pr[idx] if len(pr) else np.zeros(k1 - k0, np.float32)


def analyser(x, juge=None):
    """Analyse complète d'un signal : profils, fonds, îlots (secondes) et événements (secondes)."""
    p = profils(x)
    plancher = fond(p)
    ils = ilots(p, plancher, x, juge)
    evs = evenements(p, plancher)
    meta = {"fond": plancher, "fond_aigus": fond_aigus(p),
            "ilots": [{"a": round(t_trame(d["i"]), 3), "b": round(t_trame(d["j"]), 3), "voix": d["voix"], "vad": d["vad"]}
                      for d in ils],
            "evenements": [{"a": round(t_trame(i), 3), "b": round(t_trame(j), 3), "crete": float(p["tot"][i:j].max())}
                           for i, j in evs]}
    return p, meta


def parole(p, plancher, x, juge):
    """Îlots de parole et masque des trames de parole d'une voix déjà montée (mesure de contrôle)."""
    ils = ilots(p, plancher, x, juge)
    masque = np.zeros(len(p["tot"]), bool)
    for il in ils:
        masque[il["i"]:il["j"]] = True
    return ils, masque


def moyenne_db(v, t0, t1):
    k0, k1 = max(0, k_temps(t0)), min(len(v), max(k_temps(t0) + 1, k_temps(t1)))
    if k1 <= k0:
        return -120.0
    return float(10 * np.log10(np.mean(10 ** (v[k0:k1] / 10)) + 1e-12))
