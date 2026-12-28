# Notes d'analyse — Download 8 (34,3 s)

## Identité
- 720×1280, 30 fps, H.264, 34,3 s.
- Sujet : « Nvidia vient de tuer Claude Code et Codex. Ils ont lancé Nemotron 3 Ultra, une IA 100 % open source et gratuite » — 1M de tokens de contexte, 5,9× plus rapide que les autres modèles ouverts, un seul prompt → code/plan/tests/débogage → landing page 3D ; installation : OpenCode + API gratuite + choisir Nemotron 3 Ultra ; CTA « abonne-toi et commente GUIDE ».
- Style : **« dark violet + mascotte cartoon + cartes data »**, cousin de Download 1 (même famille de mascotte cartoon et de cartes UI) mais en violet électrique sur fond aubergine/noir.
- Structure très rapide (34 s), ~25 cartes d'UI qui défilent, captions centrées en haut (y≈150–240) mot-à-mot.

## Mise en page
- **Bandeau supérieur fixe** (y≈40–75) : « **NEMOTRON 3 ULTRA** » en blanc 900 ~26 px + pilule violette arrondie « **GRATUIT** » (fond #8B5CF6, texte blanc 800 18 px) ; aligné à gauche.
- **Zone carte** : centre, x≈60–660, y≈240–800 ; cartes sombres (#150F1E / #1A1226) avec bord violet fin, radius 16–20 px, glow violet doux.
- **Mascotte** : cartoon en bas au centre (homme châtain barbu à lunettes, veste bleu marine sur t-shirt clair, cheveux en bataille), buste ~300–340 px, y≈960–1270 ; change d'expression/pose selon les cartes (mains levées, index dressé, bouche ouverte « wow », clin d'œil).
- **Captions** : centrées, y≈165–240, sans 600–700 ~34–36 px, gris clair pour les mots dits, blanc pour le mot courant ; **mot-clé actif en violet clair #C084FC avec soulignement épais violet** (ou encadré violet pour « million », « 100 % », « gratuité », « 5 fois », « code », « seul prompt », « terminal », « Nemotron 3 Ultra »). Le texte se remplace phrase par phrase.
- **Petits labels** sous les cartes (fine ligne mono/sans 12 px gris #7C6F8F) : « hoppigface.cn/nvidia · NVIDIA Nemotron-3-Ultra model card », « Relative output throughput, 8k in / 4k out, NVIDIA model card », « Official install command — opencode.ai ».

## Palette (à mesurer — measure_d8.py)
- Fond : #0B0710 → #140B1F (aubergine presque noir), halo violet (#5B21B6 à 15 %) en haut à droite, léger bruit/grain.
- Violet primaire : #8B5CF6 / #A855F7 ; violet clair : #C084FC ; rose-violet #E879F9 ; lavande pâle #DDD6FE.
- Cartes : #150F1E, bord #3B2A5A, ombre violette.
- Encre : blanc #F8F5FF, gris #A79BB8, gris foncé #6B5F7E.
- Accents : jaune ambre #FBBF24 (barre de vitesse), vert doux #4ADE80 (coches), rose #F472B6 (gras « 5.9× » violet clair).

## Typographie
- Sans géométrique ronde (Inter / Poppins / Geist-like) : bandeau 900 24–26 px, captions 600–700 34–36 px, chiffres 800 90–110 px (« 1,000,000 », « 59,065 », « 5.9× », « $0 »), titres de cartes 700 24–30 px, labels 500 14–18 px, mono pour terminal.
- Énorme chiffre central : « 3 steps » 800 64 px, « 4% » 700 96 px.

## Déroulé (repères 1 s)
- 0–3,2 s : bandeau NEMOTRON 3 ULTRA [GRATUIT] ; « NVIDIA » ; nuage de points violet formant le logo NVIDIA ; caption « NVidia vient de tuer » (tuer en violet souligné) ; logos « Claude Code / Anthropic » (astérisque bleu-vert en particules) et « Codex / OpenAI » (nœud en particules) ; « Claude Code et Codex. » ; 3 s : « Ils ont ».
- 3,2–5,1 s : carte repo huggingface « NVIDIA-Nemotron-3-Ultra-… » (badge « 25.4k », étoiles) ; « NVIDIA NEMOTRON 3 ULTRA » avec plaque 3D noire et connecteurs « MTP » ; « Ils ont lancé **Nemotron 3** » ; puis 5,1–7,7 s : jauges circulaires « 4% » (arc violet) ; cercle « Négligeable Poids » (tête de mort) avec tags « Open weights », « Open datasets » ; « une IA **100 %** open » ; puis 6–7 s carte prix « $0 / FREE TO DOWNLOAD / Downloads last month 537,139 » ; « open source et **gratuite.** ».
- 7,7–10,6 s : « Tu as une fenêtre **de contexte** » ; carte « 59,065 TOKENS » (chiffre blanc) ; grille de tokens flous ; barre « CONTEXT WINDOW » avec blocs ACT/EAT, TRACE, SPAN, BUILD, TEST, handlers ; « géante d'un » ; carte « 1,000,000 TOKENS » + grand cadre violet « CONTEXT WINDOW » ; « **million** » (encadré violet) + « de tokens, » ; 10,6–13,2 s : jauge « OUTPUT SPEED · RELATIVE / TOK/S / VS GLM-5.1 » + « **5.9×** » violet ; barres horizontales comparatives GLM-5.1 1.0×, Kimi K2.6 1.2×, **Nemotron 3 Ultra 5.6×** (barre violette) ; « et il est **cinq fois plus** » ; « que les autres **outils open** ».
- 13,2–14,5 s : « Donne-lui **un seul prompt** : » ; carte input prompt sombre (icône bulle violette, placeholder « Build a stunning 3D landing page ») ; le texte se tape : « Build me a stunning 3D landing page ».
- 14,5–17,8 s : « Il gère le **code**, » ; cartes en éventail : « CODE / CODING / const scene = new Scene() / function makeHero() / renderer.render(scene, camera) / export default Landing », « PLANNING / Hero with 3D object / Nav + call to action / Pricing table / 3D » ; apparaît « TESTS / TESTING / PASS 12/12 tests » ; puis « DEBUGGING / DEBUGGING / Fix hero camera → camera.position.set(0, 2, 8) / patch landing.tsx:42 / fixed: re-render tests » ; « les tests et le **débogage**, tout ».
- 17,8–20,2 s : « et il te livre une **superbe** landing page » ; fenêtre navigateur « nordved.B100 » : logo « orbit », nav « Produit / Pricing / Docs », bouton violet « Get started », hero « **Ship ideas at orbit speed** », bouton « Start free », visuel 3D abstrait violet (anneau + sphère), puis labels « 3D hero », « three.js » ; « 3D ».
- 20,2–21,8 s : « L'installation » ; carte « 3 steps / OPENCODE · FREE API » (1 INSTALL, 2 CONNECT, 3 PICK MODEL) ; « est super **simple.** ».
- 21,8–24,8 s : « Ouvre ton **terminal** » ; fenêtre terminal « zsh — ~/projects » avec prompt `$` ; « OpenCode » ; la commande se tape `curl -fsSL https://opencode.ai/install | bash` puis « ✓ opencode installed » ; « avec cette **seule** » ; « commande. ».
- 24,8–26,2 s : « Connecte ton **API** » ; carte terminal/home OpenCode « /connect — OpenCode Zen — API key •••••••••••••• — connected · Free tier », champ « Add another provider » ; « gratuite » ; 26,2–28,9 s : « choisis » ; carte « Select model » : « Claude Opus 5.5 (Anthropic) », « Kimi K2.6 (Moonshot AI) », « GLM-5.1 (Z.ai) », « Qwen3.5 (Alibaba) », « Nemotron 3 Ultra [FREE] (NVIDIA) » (surbrillance violette, curseur) ; « choisis **Nemotron 3** Ultra » ; « et c'est **tout.** ».
- 28,9–32 s : « Si tu veux **le guide** » ; carte dossier « STEP-BY-STEP / Free API guide » avec liste à puces (Get your free API key / Install OpenCode / Connect the provider / Pick Nemotron 3 Ultra / Prompt your first app), icône document violette ; « étape par » / « pour l'API gratuite, ».
- 32–34,1 s : CTA — « abonne-toi » ; carte profil (avatar, bouton « Suivant ✓ »), champ commentaire « Ajouter un commentaire… [Post] » où « GUIDE » se tape en violet ; « Abonne-toi et commande **guide.** » ; « Je te l'envoie. ».

## Audio (à préciser avec extract/download-8.md)
- Voix off française rapide (probable TTS) + musique électronique montante + SFX (pops, clicks, typing).

## Règles de reproduction (style V7 « dark violet + mascotte + data cards »)
- Bandeau fixe marque + pilule « GRATUIT » ; carte centrale data/UI ; mascotte cartoon en bas ; captions mot-à-mot au-dessus de la carte avec mot-clé violet souligné.
- Palette : aubergine #0C0714, violet #8B5CF6/#A855F7, lavande #C084FC, blanc cassé #F8F5FF.
- Chiffres géants (1,000,000 / 5.9× / $0 / 4%) en 90–110 px 800 ; jauges en arc ; barres comparatives horizontales ; terminal et listes de modèles en cartes sombres bord violet.
- SFX et transitions cut/fade rapides.
