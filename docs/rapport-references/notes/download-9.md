# Notes d'analyse — Download 9 (73,97 s)

## Identité
- 720×1280, 30 fps, H.264, 73,97 s.
- Sujet : « Comment configurer Claude comme un pro en moins d'une heure » — tutoriel en 5 étapes (0. installer Claude Desktop ; 1. prompt de profil → instructions ; 2. coller les instructions ; 3. connecteurs MCP ; 4. second cerveau / fichiers ; 5. demander à Claude de relire et automatiser skill/tâche programmée) ; CTA « commente GUIDE » + abonné.
- Style : **« tutorial UI clair »** — fond beige/crème uni (#EFE9DF), captures d'écran de l'app Claude Desktop en cartes blanches flottantes (coins arrondis, ombre douce), **PiP photo du créateur** (cadre vertical arrondi avec ombre, homme barbu à casquette, t-shirt noir, pièce maison avec escalier) en bas à gauche, et **captions à surlignage orange** (texte noir 800, mots clés sur bloc orange/terracotta derrière le texte) superposées sur le PiP. Très proche du style V1 mais en version claire et « vraie capture d'app ».
- 73,97 s : vidéo longue (tutoriel), rythme régulier, ~30 changements de cartes.

## Mise en page
- **Fond** : beige crème #EFE9DF (bords légèrement plus sombres).
- **Zone mockups** : haut, x≈20–700, y≈50–650 ; fenêtres macOS-like blanches avec barre de titre (3 pastilles rouge/jaune/vert), ombres portées diffuses ; cartes secondaires qui s'empilent derrière.
- **PiP créateur** : grand rectangle arrondi (rayon ≈ 22 px, ombre) occupant presque toute la largeur : x≈36–690, y≈660–1160 (photo webcam, cadrage poitrine, pièce claire, escalier à gauche, il parle et gestue). Les captions passent **par-dessus** le haut du PiP (y≈640–700 environ), sous forme de blocs surlignés orange.
- **Captions** : sans 800 ~40 px, noir #111 ; chaque mot prononcé reçoit un **surlignage orange** (#F26B1D / #F47A3A) type marqueur (boîte arrondie 4 px) qui inclut le mot ; les mots non encore prononcés restent noirs sans fond ; parfois le mot-clé est blanc sur orange plein. Position : centrée, à cheval sur le bord supérieur du PiP.
- **Petit badge en haut** : parfois étiquette orange « Étape zéro », etc.

## Palette (à mesurer — measure_d9.py)
- Fond : #EFE9DF / #EDE7DC.
- Cartes : #FFFFFF, barre de titre #F6F4F0 ou blanche, séparateurs #E7E2DA, ombre douce.
- Orange accent : #F26B1D (surlignage captions, boutons publier, icône Claude) ; orange plus clair #F58A4B ; texte sur orange #FFFFFF.
- Encre : #16130F / #1A1A1A ; gris secondaire #7A746C ; bordures #DCD6CC ; vert #34C759 (interrupteurs iOS), bleu #007AFF.
- Icône Claude : étoile orange (logo 2025-2026).

## Typographie
- Captions : sans lourde (Inter/Helvetica 800) ~38–42 px.
- UI : SF Pro / Inter (macOS) : titres de fenêtres 22–28 px 700, labels 16–20 px 500–600, champs 16–18 px.
- Fin : carte-livre 3D avec serif « **Configurez Claude** » (titre) + « Les réglages et les deux prompts, prêts à copier. » ; carte finale « Yannis Haismann » en serif.

## Déroulé (repères 1 s)
- 0–2,5 s : mockups : carte « Settings » (rouge pastille, Memory/Artifacts) + horloge chrono noir « 22:12.19 » (boutons Tour / Arrêter) qui compte ; grille d'icônes d'apps (Safari, Messages, Notes, Mail…) ; caption « Voici comment » → « Claude comme un… » ; PiP.
- 2,5–4 s : horloge « 43:04.04 » / « 47:12.38 » + pastille verte « Démarrer » ; cartes « Settings », « Connectors » ; « d'une heure » ; 3–4 s : carte « Agis comme un expert… PASTED » (icône Claude) avec barres verticales vides ; « sur Claude ».
- 4–5 s : deux barres verticales : l'une se remplit en orange « 1 000× » vs l'autre vide « 0× » ; « sont 1 000 » (surligné orange) ; 5–6 s : « importants que » ; « tu vas coller » ; 6–7 s : PiP plein cadre (zoom) « configurer ».
- 7–9 s : retour layout ; carte blanche liste d'options : « Connecteurs », « Instructions » (toggle), « Interroge-moi sur moi » (champ) ; « alors voici cinq » ; 9–11 s : la liste s'enrichit : « Chaque matin ⏰ », « Second cerveau », « Connecteurs (Gmail, Drive, Notion…) », « Instructions » ; « les seules dont » / « pour avoir un » / « Claude configuré ».
- 11–13 s : liste complétée : « Chaque matin • Programmé » (vert), « Second cerveau », « Connecteurs », « Instructions » (toggle on), « Interroge-moi sur moi », icônes d'apps ; « étapes une à » / « une de pas » ; 13–15 s : coches oranges ✓ qui tombent sur chaque ligne ; « c'est toute la » / « qui tombe à ».
- 15–16 s : flou + bande bleue en bas de la liste (glitch) ; 16–17 s : fenêtre navigateur « Télécharger Claude » (claude.com/download, bouton noir « Télécharger pour macOS », onglets macOS/Windows) ; « évidemment » ; 17–18 s : « Claude pour » ; 18–19 s : fenêtre Claude Desktop (barre de titre, icône, « Bonjour, Yannis », champ « Comment puis-je vous aider ? », onglets Documents / Skills) ; « à ton ordinateur » ; « mets le prompt ».
- 19–21 s : fenêtre conversation « Entretien pour mes instructions » : Claude pose « Pose-moi des questions une par une pour tout savoir de moi : mon métier, mes projets, mon public, ma façon d'écrire. Quand tu as tout, rédige mes instructions pour Claude en quelques lignes. » ; « au-dessus ».
- 21–23 s : la conversation se remplit (Q : « Sur quoi tu travailles en ce moment ? » R : « Un kit pour monter des Shorts avec Claude. » — Q : « Comment tu préfères qu'on te parle ? » R : « Tuto-moi, sois direct, sans jargon. » — Q : « Pour qui tu crées tes vidéos ? » R : « Créateur YouTube, je fais des Shorts sur l'IA. ») ; « des questions » / « informations de » / « sujet et que ».
- 23–25 s : suite de la conversation (« Et ta façon d'écrire ? » R : « Des phrases courtes, des exemples concrets. » — Q : « Quels outils tu utilises chaque jour ? » R : « Claude, Première Pro et Notion. » — Q : « Merci, j'ai tout ce qu'il me faut. ») ; 24–25 s : fenêtre « Instructions » : texte généré « Je suis créateur YouTube, je fais des Shorts sur l'IA. Je prépare un kit pour monter des Shorts avec Claude. J'écris pour des créateurs qui débutent avec l'IA. Tuto-moi, sois direct et sans jargon. Phrases courtes, exemples concrets. » ; « jamais à te » / « étape deux ».
- 25–28 s : fenêtre Paramètres → Instructions (menus Général, Ton Claude, Compte, Confidentialité, Facturation, Capacités, Connecteurs) ; le texte est collé dans le champ avec curseur ; bouton « Enregistrer » ; « instructions » / « texte final que » / « à l'étape une ».
- 28–30 s : la fenêtre Paramètres se réduit, autres fenêtres derrière ; « il lit dans chaque » ; 30–32 s : fenêtre Claude « Aide-moi pour ma prochaine vidéo. » → réponse : « Salut ! Tu es créateur YouTube et tu veux lancer ton kit : voici des idées de Shorts, sans jargon et droit au but. » ; « Il sait qui » / « veux et comment ».
- 32–39 s : fenêtre « Connecteurs » (grille d'apps : Gmail, Google Agenda, Notion, Google Drive, Slack, GitHub, Stripe, LinkedIn, Chrome, Brevo, Mailchimp, Cloudflare, Reddit, X, Google Maps, Granola, Metacool, Lumail, DataForSEO, Higgsfield, Notes, Messages, Mail, Contacts ; champ Rechercher ; barre « Contexte ») ; les apps se chargent dans le désordre (32–33 s), la barre Contexte monte ; « Étape trois » / « outils à Claude » / « pas trop en » / « alourdir le » ; 36–38 s : PiP passé en grand à droite (zoom) « débile » ; 38–41 s : fenêtre Connecteurs filtrée « Gmail, Google Agenda, Notion » avec toggles bleus, barre Contexte orange, bouton blanc « Connecter » ; « quelques petits » / « outils dont tu » / « utilité et de ».
- 41–43 s : icône Claude orange seule + icône Treq (?) noire carrée ; « Exemple » ; 43–45 s : nœud central Treq + icônes TikTok, Instagram, YouTube reliées par des pointillés ; « outils qui me » / « toutes les bases » ; 45–46 s : « +212 % » badge, « Vidéo 3,7 M vues @studio.cousine », « Tendance +212 % » ; « TikTok » / « etc ».
- 46–49 s : fenêtre Claude « Bonjour, Yannis » avec prompt « Interroge-moi sur mon travail et ma vie perso, puis range tout ce que tu apprends dans des fichiers de mon dossier Second cerveau. » ; réponse « Avec plaisir. On commence par ton travail : quel est ton métier, et sur quoi tu avances en ce moment ? » ; « colle ce » / « que je te » / « t'interroge sur ».
- 49–51 s : conversation (réponse « Je fais des vidéos sur l'IA et je lance ma formation. ») ; puis fenêtre Finder « Second cerveau » (dossiers Amis, famille.md, santémd, projets, sport.md, Voix.md) ; « ta vie perso, » / « il range tout » / « dans ton second ».
- 51–55 s : la conversation crée des fichiers (marque.md, clients.md, veille.md, objectifs.md) ; Finder « Second cerveau » avec fichiers projets-en-cours.md, clients.md, marque.md… ; « une base de » / « contient toutes » / « à ton sujet » / « chaque fois à ».
- 55–59 s : la conversation continue : « Merci. Je range tout ça dans tes fichiers. [✓ Second cerveau mis à jour] », « D'après tes projets en cours, ta priorité est le lancement de ta formation. » ; « contexte » / « il va piocher » / « elle en aura ».
- 59–64 s : fenêtre Claude « Relis tout ce que tu sais de moi et propose la tâche qui me ferait gagner le plus de temps. » → liste de tâches (Préparer mes posts LinkedIn de la semaine / Monter mes Shorts / Répondre aux commentaires / Trier mes emails) ; « demande à Claude » / « de tout relire » / « tâche qui va » / « temps » ; sélection : la carte « Préparer mes posts LinkedIn de la semaine » passe en surbrillance orange → « Créer un skill : posts-linkedin-semaine / Skill · SKILL.md ✓ Créer un skill » ; « en créant un skill ».
- 64–67 s : fenêtre « Programmé » (toggle, « Nouvelle tâche », « Posts LinkedIn — Chaque lundi · 08:00 ») ; « programmée. » ; puis carte-livre 3D « **Configurez Claude** — Les réglages et les deux prompts, prêts à copier. » (couverture noire, titre serif blanc/rouge) ; « guide très » / « tu puisses setup ».
- 67–71 s : le livre s'ouvre : page « Au programme » (Ton profil / Tes instructions / Tes outils / Ta mémoire / Tes automatisations) et page « À copier » (cartes « Ton profil », « Ta mémoire » avec bouton « Copier », « Tes automatisations ») ; « la perfection » / « comme un guide et » ; puis carte commentaire « GUIDE » + bouton « Publier » (orange, curseur) ; « GUIDE ».
- 71–74 s : carte de fin fond crème à points bosselés + mains/visages sculptés qui se tendent + halo orange doux au centre ; avatar rond du créateur, « **Yannis Haismann** » (serif), carte « Commente ce mot / Je t'envoie tout dans la seconde. » (ou « Je t'envoie tout ça en DM »), champ « GUIDE » en cours de frappe + bouton orange « Publier » ; 73–74 s : champ « GUIDE » complet, clic Publier ; fin.

## Audio (à préciser avec extract/download-9.md)
- Voix off française (probable TTS ou voix du créateur) + musique d'ambiance + SFX discrets (clicks, whooshs, ding sur coches).

## Règles de reproduction (style V8 « tutoriel clair à surlignage orange »)
- Fond beige #EFE9DF, mockups macOS blancs en haut, PiP créateur arrondi en bas, captions bold noires sur surlignage orange à cheval sur le PiP.
- UI : reproduire fidèlement Claude Desktop (fenêtres, menus, conversation, instructions, connecteurs, Finder, Programmé) en HTML/CSS ; transitions par remplacement de fenêtre (slide/scale/fade) ; coches orange, toggles, barres « Contexte ».
- Fin : livre 3D « Configurez Claude » + carte commentaire + carte de fin « Yannis Haismann ».
