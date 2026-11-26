"""Le visage du créateur : le trouver dans une image, le mesurer et dire si c'est bien lui.

Chaîne libre de droits pour un kit vendu, sans OpenCV ni service en ligne, avec le Python du kit (onnxruntime, numpy,
Pillow) :

- YuNet (OpenCV Zoo, MIT, 0,23 Mo, livré dans `modeles/`) trouve les visages et leurs cinq points (yeux, nez,
  coins de la bouche) ;
- SFace (OpenCV Zoo, Apache-2.0, 38,7 Mo) en tire une empreinte de 128 nombres. Trop lourd pour l'archive, il est
  téléchargé et vérifié par SHA-256 par `yi installer` (`modeles.py`).

`detection` trouve et mesure les visages, `ressemblance` compare un visage à l'empreinte du créateur (`yi ressemblance`),
`banque` choisit dans ses rushes les captures qui le montrent à son avantage (`yi identite proposer`).
"""


class VisageIndisponible(RuntimeError):
    """Un modèle ou une bibliothèque manque : `yi installer` le prépare."""
