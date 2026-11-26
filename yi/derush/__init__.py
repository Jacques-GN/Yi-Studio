"""Le dérush M4 : transcription mot à mot, voix analysée (YIN et Silero), retraits jugés par l'assistant et validés par
le créateur, coupes posées dans le calme, boucle fermée de mesure, jointures resserrées, rendu et porte mesurée.

Il a besoin de numpy, et d'onnxruntime pour Silero (sans lui, seul le voisement juge la parole). Le point d'entrée est
`yi.derush.passage.Passage`, appelé par `yi derush …`.
"""
