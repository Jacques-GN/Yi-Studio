"""Le rendu du dérush : l'image par tranches, calée à moins d'une demi-image de la voix, puis multiplexée avec elle.

Chaque tranche décode une seule fois la plage de rush utile et sélectionne les images au numéro près (`fps` d'abord, pour
compter sur la grille de sortie quelle que soit la cadence du rush). Les tranches sont concaténées sans réencodage.
"""
import tempfile
from pathlib import Path

from ..media import champ_ffprobe, executer, option_filtre


def table(garder, fondu, ips):
    """Début de chaque morceau dans la voix (s) et sur la grille d'images de sortie."""
    cum, pos = [0.0], 0.0
    for i, (a, b) in enumerate(garder):
        pos += (b - a) - (fondu if i else 0)
        cum.append(pos)
    return cum, [round(c * ips) for c in cum]


def pieces(garder, rushes, fondu, ips):
    """Les morceaux à prendre dans chaque rush : {rush, s (première image), n (nombre d'images)}."""
    _, images = table(garder, fondu, ips)
    out = []
    for i, (a, _) in enumerate(garder):
        n = images[i + 1] - images[i]
        if n <= 0:
            continue
        rush = max((r for r in rushes if r["decalage_s"] <= a + 1e-6), key=lambda r: r["decalage_s"])
        out.append({"rush": rush, "s": round((a - rush["decalage_s"]) * ips), "n": n})
    return out, images[-1]


def compter_images(fichier, reglages=None):
    sortie = executer(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                       "stream=nb_read_packets", "-of", "csv=p=0", str(fichier)], reglages).stdout
    return int(champ_ffprobe(sortie) or 0)


def rendre_video(garder, rushes, travail, r, reglages=None):
    """Rend l'image seule du dérush dans `travail/video-seule.mp4`. Rend (chemin, bilan)."""
    ips, fondu = rushes[0]["ips"], r["fondu_s"]
    morceaux, total = pieces(garder, rushes, fondu, ips)
    tranches, cur, dur = [], [], 0
    for p in morceaux:
        if cur and (p["rush"]["chemin"] != cur[0]["rush"]["chemin"] or dur + p["n"] > r["tranche_s"] * ips):
            tranches.append(cur)
            cur, dur = [], 0
        cur.append(p)
        dur += p["n"]
    if cur:
        tranches.append(cur)
    dossier = Path(travail) / "tranches"
    dossier.mkdir(parents=True, exist_ok=True)
    ecarts, fils = [], str((reglages or {}).get("machine", {}).get("fils_ffmpeg", 2))
    for k, tr in enumerate(tranches):
        if not all(tr[i]["s"] + tr[i]["n"] <= tr[i + 1]["s"] for i in range(len(tr) - 1)):
            raise ValueError("morceaux non croissants dans une tranche : la sélection par numéro d'image serait fausse")
        sortie = dossier / f"t{k:04d}.mp4"
        f0, f1 = tr[0]["s"], max(p["s"] + p["n"] for p in tr)
        expr = "+".join(f"between(n,{p['s'] - f0},{p['s'] - f0 + p['n'] - 1})" for p in tr)
        attendu = sum(p["n"] for p in tr)
        executer(["ffmpeg", "-y", "-ss", f"{max(0.0, (f0 - 0.5) / ips):.6f}", "-t", f"{(f1 - f0 + 2) / ips:.6f}",
                  "-i", tr[0]["rush"]["absolu"], "-an", "-vf", f"fps={ips},select='{expr}',setpts=N/({ips}*TB)",
                  "-c:v", "libx264", "-threads", fils, "-preset", "veryfast", "-crf", str(r["video_crf"]),
                  "-pix_fmt", "yuv420p", "-r", str(ips), "-frames:v", str(attendu),
                  "-video_track_timescale", str(int(round(ips * 1000))), str(sortie)], reglages)
        obtenu = compter_images(sortie, reglages)
        if obtenu != attendu:
            ecarts.append({"tranche": k, "attendu": attendu, "obtenu": obtenu})
    liste = dossier / "liste.txt"
    liste.write_text("".join(f"file '{dossier / f't{k:04d}.mp4'}'\n" for k in range(len(tranches))), encoding="utf-8")
    video = Path(travail) / "video-seule.mp4"
    executer(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(liste), "-c", "copy", str(video)], reglages)
    for f in dossier.glob("t*.mp4"):
        f.unlink()
    return video, {"tranches": len(tranches), "morceaux": len(morceaux), "images": total, "ecarts_images": ecarts}


def rendre_plage(segments, chemin, ips, fondu, voix, sortie, debut_s=0.0, fin_s=None, tranche_s=45.0, reglages=None,
                 crf=18):
    """Une plage [debut_s, fin_s[ de la sortie du dérush, image et voix, rendue à la demande depuis les rushes bruts.

    `segments` : ceux de plan.json ({source, debut, fin, sortie_debut}), `chemin` : relatif → absolu. Même table que
    `rendre_video` (l'image k de la sortie est l'image `debut × ips + (k − début du morceau)` de son rush), donc une
    prise coupée ici tombe image pour image sur le montage. Toutes les images sortent à la taille du plus grand rush
    du dérush, les autres sont mises à l'échelle et bordées de noir : la taille ne change jamais en cours de fichier
    ni d'une prise à l'autre.
    Rend le nombre d'images écrites."""
    from ..media import sonder
    segments = sorted(segments, key=lambda s: s["sortie_debut"])
    _, images = table([(s["debut"], s["fin"]) for s in segments], fondu, ips)
    k0 = round(debut_s * ips)
    k1 = images[-1] if fin_s is None else min(images[-1], round(fin_s * ips))
    morceaux = []
    for i, s in enumerate(segments):
        a, b = max(images[i], k0), min(images[i + 1], k1)
        if b > a:
            morceaux.append({"source": s["source"], "s": round(s["debut"] * ips) + a - images[i], "n": b - a})
    if not morceaux:
        raise ValueError(f"aucune image du dérush entre {debut_s} et {fin_s} s de sa sortie")
    # la plus grande image des rushes du dérush : aucune n'est réduite, et chaque prise a la même taille
    tailles = [sonder(chemin(src), reglages)["video"] for src in sorted({s["source"] for s in segments})]
    W, H = max(((v["largeur"], v["hauteur"]) for v in tailles if v), key=lambda t: t[0] * t[1])
    tranches, cur = [], []
    for p in morceaux:
        if cur and (p["source"] != cur[0]["source"] or p["s"] < cur[-1]["s"] + cur[-1]["n"]
                    or sum(x["n"] for x in cur) + p["n"] > tranche_s * ips):
            tranches.append(cur)
            cur = []
        cur.append(p)
    if cur:
        tranches.append(cur)
    fils = str((reglages or {}).get("machine", {}).get("fils_ffmpeg", 2))
    Path(sortie).parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for k, tr in enumerate(tranches):
            f0, f1 = tr[0]["s"], max(p["s"] + p["n"] for p in tr)
            expr = "+".join(f"between(n,{p['s'] - f0},{p['s'] - f0 + p['n'] - 1})" for p in tr)
            vf = (f"fps={ips},select='{expr}',setpts=N/({ips}*TB),scale={W}:{H}:force_original_aspect_ratio=decrease,"
                  f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,setsar=1")
            executer(["ffmpeg", "-y", "-ss", f"{max(0.0, (f0 - 0.5) / ips):.6f}", "-t", f"{(f1 - f0 + 2) / ips:.6f}",
                      "-i", str(chemin(tr[0]["source"])), "-an", "-vf", vf, "-c:v", "libx264", "-threads", fils,
                      "-preset", "veryfast", "-crf", str(crf), "-pix_fmt", "yuv420p", "-r", str(ips),
                      "-frames:v", str(sum(p["n"] for p in tr)), "-video_track_timescale", str(int(round(ips * 1000))),
                      str(tmp / f"t{k:04d}.mp4")], reglages)
        liste = tmp / "liste.txt"
        liste.write_text("".join(f"file '{tmp / f't{k:04d}.mp4'}'\n" for k in range(len(tranches))), encoding="utf-8")
        image = tmp / "image.mp4"
        executer(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(liste), "-c", "copy", str(image)], reglages)
        executer(["ffmpeg", "-y", "-i", str(image), "-ss", f"{k0 / ips:.6f}", "-t", f"{(k1 - k0) / ips:.6f}",
                  "-i", str(voix), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k",
                  "-ar", "48000", "-movflags", "+faststart", str(sortie)], reglages)
    return k1 - k0


def multiplexer(video, voix, sortie, reglages=None):
    executer(["ffmpeg", "-y", "-i", str(video), "-i", str(voix), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
              "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", str(sortie)], reglages)
    return Path(sortie)


def extrait(source, morceaux, sortie, fondu=0.01, reglages=None):
    """Un extrait d'écoute : les morceaux [(début, fin)] de `source` mis bout à bout, fondus courts, en M4A."""
    Path(sortie).parent.mkdir(parents=True, exist_ok=True)
    filtres, noms = [], []
    for k, (a, b) in enumerate(morceaux):
        filtres.append(f"[0:a]atrim={max(0.0, a):.3f}:{b:.3f},asetpts=PTS-STARTPTS[m{k}]")
        noms.append(f"m{k}")
    courant = noms[0]
    for k, nom in enumerate(noms[1:], 1):
        filtres.append(f"[{courant}][{nom}]acrossfade=d={fondu}:c1=qsin:c2=qsin[x{k}]")
        courant = f"x{k}"
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
        f.write(";\n".join(filtres))
        script = f.name
    try:
        executer(["ffmpeg", "-y", "-i", str(source), option_filtre(), script, "-map", f"[{courant}]",
                  "-ac", "1", "-c:a", "aac", "-b:a", "128k", str(sortie)], reglages)
    finally:
        Path(script).unlink()
    return Path(sortie)


def plages_extrait(garder, rush, debut_s, fin_s, fondu, ips):
    """Les images d'un angle pour la plage [debut_s, fin_s[ de la sortie du dérush : [(première image du rush, nombre)].

    Même table que `rendre_video` : l'image k de la sortie est l'image `s + (k - début du morceau)` du rush, donc un
    extrait coupé ici tombe image pour image sur le même extrait coupé dans `derush.mp4`."""
    _, images = table(garder, fondu, ips)
    k0, k1 = round(debut_s * ips), round(fin_s * ips)
    out = []
    for p, (i0, i1) in zip(pieces(garder, [rush], fondu, ips)[0], [(images[i], images[i + 1]) for i in range(len(garder))
                                                                   if images[i + 1] > images[i]]):
        a, b = max(i0, k0), min(i1, k1)
        if b > a:
            out.append((p["s"] + a - i0, b - a))
    return out


def rendre_extrait(garder, rush, debut_s, fin_s, sortie, fondu=0.01, reglages=None, crf=18):
    """Un angle (un autre rush filmé en même temps) coupé comme le dérush, sur une plage de sa sortie, image et son.

    Sert aux Shorts d'un podcast : la seconde caméra et les micros de chacun, sur l'horloge de l'extrait. Le son suit
    les mêmes images (au 1/ips près), sans fondu : il ne sert qu'à savoir qui parle. Rend le nombre d'images écrites."""
    ips = rush["ips"]
    plages = plages_extrait(garder, rush, debut_s, fin_s, fondu, ips)
    if not plages:
        raise ValueError(f"aucune image du rush entre {debut_s} et {fin_s} s de la sortie du dérush")
    f0, f1 = plages[0][0], max(s + n for s, n in plages)
    if not all(plages[i][0] + plages[i][1] <= plages[i + 1][0] for i in range(len(plages) - 1)):
        raise ValueError("morceaux non croissants : la sélection par numéro d'image serait fausse")
    attendu = sum(n for _, n in plages)
    selection = "+".join(f"between(n,{s - f0},{s - f0 + n - 1})" for s, n in plages)
    ss = max(0.0, (f0 - 0.5) / ips)
    sons = [f"[0:a]atrim={(s / ips) - ss:.6f}:{(s + n) / ips - ss:.6f},asetpts=PTS-STARTPTS[a{k}]" for k, (s, n) in enumerate(plages)]
    filtres = [f"[0:v]fps={ips},select='{selection}',setpts=N/({ips}*TB)[v]", *sons,
               "".join(f"[a{k}]" for k in range(len(plages))) + f"concat=n={len(plages)}:v=0:a=1[a]"]
    Path(sortie).parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
        f.write(";\n".join(filtres))
        script = f.name
    try:
        executer(["ffmpeg", "-y", "-ss", f"{ss:.6f}", "-t", f"{(f1 - f0 + 2) / ips:.6f}", "-i", rush["absolu"],
                  option_filtre(), script, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast",
                  "-crf", str(crf), "-pix_fmt", "yuv420p", "-r", str(ips), "-frames:v", str(attendu),
                  "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(sortie)], reglages)
    finally:
        Path(script).unlink()
    return attendu
