# Journal du projet Calliope

Mémoire de suivi : une entrée par modification, la plus récente en haut.

## 2026-12-31 — Correction de la bande grise supérieure

- Cause mesurée dans la WebView : le sprite SVG des icônes, censé être invisible, occupait 150 px dans le flux et repoussait toute l’interface vers le bas.
- Le sprite utilise maintenant la classe `.icon-sprite` : position absolue, largeur et hauteur nulles, contenu masqué. Les symboles restent disponibles pour les balises `<use>` et les icônes de l’interface sont inchangées.
- Le test desktop vérifie ce garde-fou de mise en page. Test réel sous Xvfb avant/après : la barre d’outils passe du décalage de 150 px au bord supérieur de la fenêtre, avec toutes les icônes visibles. `npm run test:desktop`, `cargo fmt --check`, `cargo test` et `cargo check` réussissent.
- Cache PWA incrémenté à `calliope-v4` pour publier la correction aux applications installées depuis le site.

## 2026-12-31 — Applications de bureau Tauri

- Ajout d’un wrapper Tauri 2.13.1 pour macOS universel, Windows x64 et Linux x64. `Calliope.html` reste la source unique embarquée ; le pont desktop est inactif dans les navigateurs.
- Ouverture native des `.md` / `.markdown` par arguments Windows/Linux et `RunEvent::Opened` sur macOS, file d’attente commune, dialogues `rfd`, enregistrement sur le même chemin et Enregistrer sous. Associations `text/markdown` avec rôle `Editor` ; `.txt` volontairement exclu.
- Ajout des icônes natives, du code de mise à jour MSI stable, des tests du pont JavaScript et d’un workflow GitHub Actions publiant les installers comme artefacts, sans release ni signature.
- Testé : `cargo check`, deux tests Rust, `npm run test:desktop`, build Tauri Linux debug et paquet `.deb`. Le fichier `.desktop` généré contient `Exec=calliope %F` et `MimeType=text/markdown`.
- Test réel sous Xvfb local sans TCP : ouverture d’un `.md` passé en argument, saisie clavier dans la WebView et `Ctrl+S` ; le fichier a bien été réécrit. Les builds macOS et Windows ont ensuite été validés par la CI le 2026-12-31.

## 2026-12-30 — Graphe complet de l’application

- Ajout du dossier `graph/` : cartographie interactive hors ligne, données JSON, copie chargeable en `file://`, diagramme Mermaid et générateur Python sans dépendance.
- Le graphe couvre 246 nœuds et 493 relations : fichiers, modules, 122 fonctions JavaScript et 8 fonctions Rust, principaux appels et IPC Tauri, événements DOM, stockages, API navigateur, exports, API IA, tests et liens.
- `generate.py` localise les sections par ancres et relit `Calliope.html`, `sw.js`, `src-tauri/src/main.rs` et `src-tauri/tauri.conf.json`, puis valide les relations et synchronise les artefacts. Ouvrir `graph/index.html` pour explorer le graphe.
- Testé : génération, syntaxe Python et JavaScript, cohérence JSON, références de lignes, liens locaux, IDs DOM et tests d’exécution Node avec DOM simulé (vues, groupe Desktop, recherche Rust, détails et layout). Navigateur headless indisponible : pas de contrôle visuel dans un vrai navigateur.

## 2026-10-27 — Nouveau logo : plume (v1.2.1)

- Ancien logo (C blanc monoligne sur carré bleu) jugé « vraiment moche » par Yoann. Trois pistes présentées (plume, C Didot sur papier, C Didot sur encre) ; **plume retenue**.
- `dessinLogo(plein)` dans la section 11 : version arrondie (`LOGO`, onglet + À propos) et version pleine sans transparence, dessin réduit à 84 % (`LOGO_PLEIN_URL`) pour apple-touch-icon et icônes du manifeste (zone sûre maskable).
- Couleurs : fond dégradé `#3a3f9e` → `#1d1f5c`, plume `#f6efe1`, trait d'or `#e8b96a`.
- `sw.js` cache `calliope-v3` ; version 1.2.1.
- Testé : installable (aucune erreur Chromium), icônes rendues en carré arrondi, cercle et 96 px, fenêtre À propos OK, aucune erreur JS.
- Branche distante `claude/gracious-archimedes-4yic6g` : suppression bloquée par le proxy de session, à supprimer à la main sur GitHub.

## 2026-10-26 — Trois vues : Lecture / Lecture + Édition / Édition (v1.2.0)

- Bouton `#btnPreview` remplacé par le sélecteur `#segVue` (icônes `i-lire`, `i-split`, `i-editer`).
- `state.vue` (`lecture` | `double` | `edition`), `state.split` dérivé ; fonction `setVue()` + `vueSuivante()` (Ctrl/Cmd+P).
- Vue non mémorisée (demande de Yoann : « d'office ») : fichier ouvert → `double`, nouveau → `edition`, démarrage → `double` si texte. `split` retiré des préférences.
- Clic dans le rendu (vue double) → curseur sur la ligne `data-line` ; double-clic en lecture → bascule en double sur la ligne.
- En lecture : barre de mise en forme masquée, Format/Focus/Hemingway/Machine désactivés.
- Export PDF adapté ; `sw.js` cache `calliope-v2` ; version 1.2.0 (INFOS + AppInfo.json).
- Testé Chromium (Playwright) : 3 vues, Ctrl+P, ouverture, nouveau, clic/double-clic, mobile 390 px, test d'alignement 13/13, aucune erreur JS.
- Écarté volontairement : édition directe dans le rendu (WYSIWYG) — risque d'abîmer le Markdown, contraire au principe zéro dépendance.

## 2026-10-26 — Lien 404 corrigé, README allégé

- Cause du 404 : dépôt transféré vers `EuropaSoft-eu/Calliope` ; GitHub Pages ne redirige pas l'ancienne adresse `yoann-cramatte.github.io/calliope`. Le site est publié sur `https://europasoft-eu.github.io/Calliope/` (API GitHub : `has_pages: true`, dernier déploiement réussi sur `efb2ed0`).
- PWA vérifiée en local sous `/Calliope/` (Chromium) : installable, `sw.js` enregistré, aucune erreur JS.
- Adresse corrigée : `README.md` (2 liens) et `INFOS.adresse` dans `Calliope.html`.
- README réécrit (326 → ~95 lignes) : confidentialité, autonomie/portabilité, installation PWA, fonctionnalités condensées. Micro-serveur Python retiré du README.
- Partie technique déplacée dans `DEVELOPPEMENT.md` (structure, tests, coloration, défilement, PWA, guide agents, serveur local).
- Vérifié : aucun appel réseau dans `Calliope.html` (pas de fetch, XHR, beacon, cookie, script externe) → affirmations « aucun pistage » fondées.

## 2026-10-22 — README corrigé, guide agents élargi

- README : section « Tests » en double (renvoyait à `tests/alignement.html`, inexistant) supprimée ; la bonne reste `Calliope.html#test-alignement`.
- README « Structure » : taille de `Calliope.html` actualisée, tableau des fichiers compagnons.
- Guide agents (bloc `#guide-agents` + `llms.txt`, synchronisés) : section PDF remplacée par « Calliope comme réceptacle » — toute source (image, PDF, web, audio, consigne) analysée par l'agent puis écrite en Markdown.
- Vérifié : image `data:image/png;base64` rendue dans l'aperçu.

## 2026-10-22 — Guide et interface pour agents IA

- `Calliope.html` : bloc `<script type="text/markdown" id="guide-agents">` en tête du `<body>` (inerte, invisible) + commentaire dans `<head>` qui y renvoie.
- `llms.txt` (racine) : copie exacte du guide. **À resynchroniser à chaque modification du bloc.**
- Section 11 bis : `window.calliope` gelé — `version`, `lire`, `nom`, `ecrire(texte, nom, {remplacer})`, `inserer`, `ajouter`, `html`, `enregistrer`, `aide`.
- `ecrire()` : refuse si document modifié (sauf `remplacer: true`), remet `handle` à null pour ne pas réécrire l'ancien fichier, laisse le document « modifié ».
- `textarea#editor` : `aria-label="Document Markdown"` (lisible par l'arbre d'accessibilité des agents).
- Testé en http et file:// : tous les appels OK, aucune erreur JS.
- Non fait : WebMCP (`navigator.modelContext`), proposition encore en cours — à réévaluer.
- Constat (corrigé ensuite) : section « Tests » en double dans le README.

## 2026-10-22 — Bouton « Installer »

- En-tête : bouton `#btnInstall` (icône `i-install`), masqué par défaut. Menu : entrée `#menuInstall`.
- Section 11 de `Calliope.html` : `installer()`, `guideInstallation()`, `majBoutonInstall()`, `dejaInstalle()`.
- Chrome/Edge/Android : capture `beforeinstallprompt`, le bouton lance la vraie boîte d'installation.
- iOS/iPadOS, Safari Mac, Firefox, autres : fenêtre avec les gestes à faire.
- `file://` : bouton masqué, l'entrée de menu renvoie vers `INFOS.adresse`.
- Déjà lancé comme application : bouton et entrée de menu masqués.
- `INFOS.adresse` = adresse en ligne. **À modifier si le dépôt passe sous l'organisation EuropaSoft ou sur un domaine propre.**
- Fiche « À propos », ligne Réseau corrigée.
- Testé (Chromium) : Chrome en ligne, iPhone simulé, file://, mode application ; aucune erreur JS. Non testé sur vrais appareils iOS/Mac.

## 2026-10-22 — Application installable et utilisable hors ligne (PWA)

- Constat : manifeste déjà généré au démarrage (URL blob) ; test Chromium → installable, aucune erreur.
- Manque comblé : aucun service worker → l'app installée ne s'ouvrait pas hors ligne.
- Ajout `sw.js` (racine) : cache `calliope-v1`, réponse depuis le cache puis mise à jour en arrière-plan.
- `Calliope.html` : fonction `enregistrerHorsLigne()` (section 11), appelée au démarrage ; n'agit qu'en http(s), échec silencieux si `sw.js` absent.
- Vérifié : installable sur localhost, rechargement hors ligne OK, aucune erreur JS ; `file://` sans erreur.
- README : mention de `sw.js` et du fonctionnement hors ligne, phrase « aucun appel réseau » corrigée.
- **Bloquant hors code** : GitHub Pages non activé (toutes les adresses en 404). À faire par Yoann : Settings → Pages → Deploy from a branch → `main` / `(root)`.
- Pour publier une nouvelle version : incrémenter `CACHE` dans `sw.js` n'est pas obligatoire (mise à jour en arrière-plan), mais conseillé pour purger l'ancien cache.

## 2026-10-22 — Sortie de l'application du dossier `Calliope 0.0.1/`

- Fichiers déplacés à la racine : `Calliope.html`, `index.html`, `AppInfo.json`, `README.md`, `LICENSE`.
- Dossier `Calliope 0.0.1/` supprimé.
- But : rétablir l'adresse GitHub Pages `yoann-cramatte.github.io/calliope/Calliope.html` citée dans le README.
- Aucun fichier ne référençait le chemin `Calliope 0.0.1` : pas d'autre correction nécessaire.

## Structure actuelle

| Fichier | Rôle |
|---|---|
| `Calliope.html` | L'application entière (HTML, CSS, JS, un seul fichier) |
| `llms.txt` | Guide pour agents IA (copie du bloc `#guide-agents`) |
| `sw.js` | Service worker : hors ligne de l'app installée (mode en ligne seulement) |
| `index.html` | Redirection vers `Calliope.html` (adresse courte du site) |
| `AppInfo.json` | Métadonnées de l'application |
| `README.md` | Présentation pour l'utilisateur |
| `DEVELOPPEMENT.md` | Notes techniques pour qui modifie le code |
| `LICENSE` | Licence |
