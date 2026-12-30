#!/usr/bin/env python3
"""Génère la cartographie statique de Calliope, sans dépendance externe."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "graph"
CALLIOPE = ROOT / "Calliope.html"
SERVICE_WORKER = ROOT / "sw.js"

TYPES = [
    ("file", "Fichier"),
    ("module", "Module"),
    ("function", "Fonction"),
    ("ui", "Interface"),
    ("state", "État"),
    ("storage", "Stockage"),
    ("browser", "API navigateur"),
    ("api", "API JavaScript"),
    ("method", "Méthode IA"),
    ("view", "Vue"),
    ("mode", "Mode"),
    ("export", "Export"),
    ("external", "Lien externe"),
    ("test", "Test"),
    ("data", "Donnée"),
]

GROUPS = [
    ("projet", "Projet"),
    ("interface", "Interface"),
    ("markdown", "Markdown"),
    ("coloration", "Coloration"),
    ("application", "Application"),
    ("fichiers", "Fichiers"),
    ("pwa", "PWA"),
    ("ia", "Assistants IA"),
    ("tests", "Tests"),
    ("donnees", "Données"),
    ("navigateur", "Navigateur"),
    ("exports", "Exports"),
    ("liens", "Liens"),
]

nodes: list[dict] = []
edges: list[dict] = []
node_ids: set[str] = set()
edge_keys: set[tuple[str, str, str, str]] = set()


def node(node_id: str, label: str, type_: str, group: str, description: str, **extra) -> None:
    if node_id in node_ids:
        raise ValueError(f"Nœud dupliqué : {node_id}")
    item = {
        "id": node_id,
        "label": label,
        "type": type_,
        "group": group,
        "description": description,
    }
    item.update({key: value for key, value in extra.items() if value is not None})
    nodes.append(item)
    node_ids.add(node_id)


def edge(source: str, target: str, kind: str, label: str = "") -> None:
    key = (source, target, kind, label)
    if key in edge_keys:
        return
    edge_keys.add(key)
    item = {"source": source, "target": target, "kind": kind}
    if label:
        item["label"] = label
    edges.append(item)


def call(source: str, target: str, label: str = "") -> None:
    edge(source, target, "calls", label)


source_text = CALLIOPE.read_text(encoding="utf-8")
source_lines = source_text.splitlines()
sw_text = SERVICE_WORKER.read_text(encoding="utf-8")

files = [
    ("file-calliope", "Calliope.html", "Application complète : styles, structure, parseur, coloration, logique et test.", "Calliope.html", 1),
    ("file-index", "index.html", "Redirection de l’adresse courte vers Calliope.html.", "index.html", 1),
    ("file-sw", "sw.js", "Service worker de la PWA et cache hors ligne.", "sw.js", 1),
    ("file-readme", "README.md", "Présentation utilisateur, fonctionnalités et installation.", "README.md", 1),
    ("file-dev", "DEVELOPPEMENT.md", "Architecture, conventions de modification et procédure de test.", "DEVELOPPEMENT.md", 1),
    ("file-appinfo", "AppInfo.json", "Identité, version, stack et historique des versions.", "AppInfo.json", 1),
    ("file-llms", "llms.txt", "Guide public pour les assistants IA, copie du bloc #guide-agents.", "llms.txt", 1),
    ("file-license", "LICENSE", "Licence MIT du projet.", "LICENSE", 1),
    ("file-gitignore", ".gitignore", "Exclusions Git du projet.", ".gitignore", 1),
    ("file-memory", ".memoire/journal.md", "Journal de suivi des modifications du projet.", ".memoire/journal.md", 1),
]
for file_id, label, description, path, line in files:
    node(file_id, label, "file", "projet", description, path=path, line=line)

modules = [
    ("module-css", "app.css", 18, 1121, "interface", None, "Thèmes, mise en page, éditeur, aperçu, impression et responsive."),
    ("module-guide", "#guide-agents", 1124, 1190, "ia", None, "Mode d’emploi Markdown pour les assistants qui pilotent la page."),
    ("module-icons", "Jeu d’icônes SVG", 1192, 1226, "interface", None, "Symboles SVG internes utilisés par les contrôles."),
    ("module-header", "Barre de titre", 1227, 1323, "interface", None, "Fichiers, modes, vues, thème, installation et menu principal."),
    ("module-toolbar", "Barre de mise en forme", 1324, 1381, "interface", None, "Commandes d’insertion et de transformation Markdown."),
    ("module-main", "Zone principale", 1382, 1393, "interface", None, "Superposition éditeur/coloration et panneau d’aperçu."),
    ("module-status", "Barre d’état", 1394, 1419, "interface", None, "Statistiques, contexte, modes et position du curseur."),
    ("module-export-css", "export-style.js", 1420, 1479, "exports", None, "CSS autonome injecté dans les exports HTML."),
    ("module-markdown", "markdown.js", 1480, 1827, "markdown", None, "Parseur Markdown maison en passes blocs puis inline."),
    ("module-highlighter", "highlight.js", 1828, 1954, "coloration", None, "Calque de coloration aligné au caractère près sur le textarea."),
    ("module-app", "app.js", 1955, 3942, "application", None, "Logique applicative et démarrage de Calliope."),
    ("module-prefs", "1. Préférences persistantes", 1997, 2053, "donnees", "module-app", "Chargement, migration et sauvegarde des préférences et du document."),
    ("module-look", "2. Apparence et modes", 2054, 2112, "application", "module-app", "Thème, police, dimensions, vues et états visuels des contrôles."),
    ("module-render", "3. Rendu", 2113, 2203, "application", "module-app", "Coloration, aperçu différé, statistiques et état du document."),
    ("module-scroll", "4. Défilement", 2204, 2322, "application", "module-app", "Machine à écrire et synchronisation bidirectionnelle par ancres."),
    ("module-input", "5. Saisie et formatage", 2323, 2810, "application", "module-app", "Événements du textarea, raccourcis, insertions et contexte au curseur."),
    ("module-recents", "6. Documents récents", 2811, 2975, "fichiers", "module-app", "Historique local et descripteurs de fichiers dans IndexedDB."),
    ("module-files", "7. Fichiers et exports", 2976, 3160, "fichiers", "module-app", "Ouverture, enregistrement, téléchargements, exports et glisser-déposer."),
    ("module-ui", "8. Interface et dialogues", 3161, 3564, "interface", "module-app", "Contrôles, vues, modes, raccourcis, plein écran et fenêtres modales."),
    ("module-tooltips", "9. Bulles d’aide", 3565, 3640, "interface", "module-app", "Infobulles thèmeés et adaptation des raccourcis à la plateforme."),
    ("module-sample", "10. Document d’exemple", 3641, 3685, "application", "module-app", "Contenu Markdown initial et commande de rechargement de l’exemple."),
    ("module-pwa", "11. Identité et installation", 3686, 3887, "pwa", "module-app", "Logo, manifeste dynamique, icônes, installation et service worker."),
    ("module-ai", "11 bis. API pour agents IA", 3888, 3920, "ia", "module-app", "Objet window.calliope gelé et protection des modifications non enregistrées."),
    ("module-startup", "12. Démarrage", 3921, 3942, "application", "module-app", "Initialisation des préférences, de l’interface, de la PWA et du document."),
    ("module-test", "Test d’alignement", 3943, 4125, "tests", None, "Treize mesures sur l’éditeur réel avec #test-alignement."),
    ("module-sw", "Service worker", 12, 54, "pwa", None, "Installation, activation, nettoyage des caches et stratégie cache puis réseau."),
]

module_by_id = {}
for module_id, label, start, end, group, parent, description in modules:
    path = "sw.js" if module_id == "module-sw" else "Calliope.html"
    node(module_id, label, "module", group, description, path=path, line=start, endLine=end)
    module_by_id[module_id] = {
        "id": module_id,
        "start": start,
        "end": end,
        "group": group,
        "path": path,
    }
    if parent:
        edge(parent, module_id, "contains")
    else:
        edge("file-sw" if module_id == "module-sw" else "file-calliope", module_id, "contains")

function_pattern = re.compile(r"^\s*(?:async\s+)?function\s+([A-Za-z_$][\w$]*)\s*\(")
prefixes = {
    "module-markdown": "markdown",
    "module-highlighter": "highlighter",
    "module-prefs": "prefs",
    "module-look": "look",
    "module-render": "render",
    "module-scroll": "scroll",
    "module-input": "input",
    "module-recents": "recents",
    "module-files": "files",
    "module-ui": "ui",
    "module-tooltips": "tooltips",
    "module-pwa": "pwa",
    "module-test": "test",
}
function_count = 0
for line_number, line in enumerate(source_lines, 1):
    match = function_pattern.match(line)
    if not match:
        continue
    candidates = [
        module for module in modules
        if module[0] in prefixes and module[2] <= line_number <= module[3]
    ]
    if not candidates:
        raise ValueError(f"Fonction sans module à la ligne {line_number} : {match.group(1)}")
    module = min(candidates, key=lambda item: item[3] - item[2])
    module_id = module[0]
    prefix = prefixes[module_id]
    name = match.group(1)
    function_id = f"{prefix}-{name}"
    node(
        function_id,
        f"{name}()",
        "function",
        module[4],
        f"Fonction déclarée dans {module[1]}.",
        path="Calliope.html",
        line=line_number,
        module=module_id,
    )
    edge(module_id, function_id, "contains")
    function_count += 1

node("api-export-css", "window.EXPORT_CSS", "api", "exports", "Feuille de style autonome pour les documents exportés.", path="Calliope.html", line=1477)
node("api-markdown", "window.Markdown", "api", "markdown", "API render, escapeHtml et slugify du parseur.", path="Calliope.html", line=1825)
node("api-highlighter", "window.Highlighter", "api", "coloration", "API render du calque de coloration.", path="Calliope.html", line=1952)
node("api-calliope", "window.calliope", "api", "ia", "Interface gelée destinée aux assistants et agents IA.", path="Calliope.html", line=3895)
node("test-result", "window.__resultatTest", "test", "tests", "Verdict booléen global du test d’alignement.", path="Calliope.html", line=4123)
edge("module-export-css", "api-export-css", "produces")
edge("module-markdown", "api-markdown", "produces")
edge("module-highlighter", "api-highlighter", "produces")
edge("module-ai", "api-calliope", "produces")
edge("module-test", "test-result", "produces")

ui_nodes = [
    ("ui-header", "Barre de titre", "module-header", "Contrôles généraux et sélecteur de vue.", 1228),
    ("ui-toolbar", "Barre de formatage", "module-toolbar", "Boutons de transformation du Markdown.", 1325),
    ("ui-editor", "textarea#editor", "module-main", "Zone de saisie Markdown et source de vérité du document.", 1386),
    ("ui-highlight", "pre#hl", "module-main", "Calque coloré superposé au textarea.", 1385),
    ("ui-preview", "article#preview", "module-main", "Rendu HTML avec ancres data-line.", 1390),
    ("ui-status", "Barre d’état", "module-status", "Compteurs, contexte et position du curseur.", 1395),
    ("ui-menu", "Menu principal", "module-header", "Préférences, exports, exemple, aide et à propos.", 1267),
    ("ui-recents", "Menu des documents récents", "module-recents", "Liste des douze derniers documents.", 1232),
    ("ui-modal", "Fenêtre modale", "module-ui", "À propos, raccourcis et guide d’installation.", 1408),
    ("ui-file-input", "input#fileInput", "module-files", "Repli de sélection de fichier local.", 1418),
    ("ui-install", "Contrôle Installer", "module-pwa", "Bouton et entrée de menu d’installation PWA.", 1256),
    ("ui-logo", "Logo vectoriel", "module-pwa", "Source SVG des icônes et du manifeste.", 3796),
]
for ui_id, label, parent, description, line in ui_nodes:
    node(ui_id, label, "ui", "interface", description, path="Calliope.html", line=line)
    edge(parent, ui_id, "contains")

node("state-app", "state", "state", "application", "Préférences, modes, vue, nom du fichier et indicateur dirty.", path="Calliope.html", line=1988)
node("state-handle", "handle", "state", "fichiers", "Descripteur FileSystemFileHandle du fichier courant, ou null.", path="Calliope.html", line=1994)
node("data-infos", "INFOS", "data", "application", "Fiche d’identité recopiée depuis AppInfo.json pour fonctionner en file://.", path="Calliope.html", line=3432)
node("data-sample", "SAMPLE", "data", "application", "Document Markdown d’exemple chargé si aucun texte n’est restauré.", path="Calliope.html", line=3644)
edge("module-look", "state-app", "reads")
edge("module-look", "state-app", "writes")
edge("module-render", "state-app", "reads")
edge("module-input", "state-app", "reads")
edge("module-input", "state-app", "writes")
edge("module-ui", "state-app", "reads")
edge("module-ui", "state-app", "writes")
edge("module-files", "state-handle", "reads")
edge("module-files", "state-handle", "writes")
edge("module-recents", "state-handle", "writes")
edge("module-ai", "state-handle", "writes")
edge("file-appinfo", "data-infos", "documents", "source recopiée")
edge("data-infos", "module-ui", "alimente")
edge("data-infos", "module-pwa", "alimente")
edge("module-sample", "data-sample", "produces")
edge("module-startup", "data-sample", "reads", "si le document est vide")

storage_nodes = [
    ("store-prefs", "localStorage calliope:prefs", "Préférences sérialisées, version PREFS_V = 2.", 2030),
    ("store-doc", "localStorage calliope:doc", "Sauvegarde automatique du Markdown après 400 ms.", 2043),
    ("store-name", "localStorage calliope:name", "Nom du document restauré au démarrage.", 2043),
    ("store-recents", "localStorage calliope:recents", "Métadonnées des douze documents récents.", 2840),
    ("store-legacy", "Clés apostrophe-vanilla:*", "Ancien stockage migré une seule fois vers calliope:*.", 2015),
    ("store-idb", "IndexedDB calliope / descripteurs", "Descripteurs de fichiers indexés par identifiant de document récent.", 2822),
    ("store-cache", "Cache Storage calliope-v3", "Copies de ./, index.html et Calliope.html pour le hors ligne.", 18),
]
for store_id, label, description, line in storage_nodes:
    path = "sw.js" if store_id == "store-cache" else "Calliope.html"
    node(store_id, label, "storage", "donnees", description, path=path, line=line)

browser_nodes = [
    ("browser-local-storage", "Local Storage", "Persistance synchrone des préférences, du texte et de l’historique.", "Calliope.html", 2003),
    ("browser-indexeddb", "IndexedDB", "Persistance asynchrone des descripteurs de fichiers.", "Calliope.html", 2825),
    ("browser-fs-access", "File System Access API", "Ouverture et réécriture des fichiers avec autorisation.", "Calliope.html", 2987),
    ("browser-download", "Blob + téléchargement", "Repli d’enregistrement et génération des fichiers exportés.", "Calliope.html", 3023),
    ("browser-print", "window.print()", "Boîte d’impression utilisée pour l’export PDF.", "Calliope.html", 3105),
    ("browser-clipboard", "Clipboard API", "Copie HTML et Markdown, avec repli execCommand.", "Calliope.html", 3110),
    ("browser-dragdrop", "Drag and Drop API", "Ouverture d’un fichier déposé et capture de son descripteur.", "Calliope.html", 3126),
    ("browser-fullscreen", "Fullscreen API", "Mode sans distraction et révélation de la barre en haut.", "Calliope.html", 3352),
    ("browser-media", "matchMedia", "Thème Auto selon prefers-color-scheme.", "Calliope.html", 2057),
    ("browser-canvas", "Canvas + Image", "Rasterisation du logo en icônes PNG 180, 192 et 512 px.", "Calliope.html", 3827),
    ("browser-manifest", "Manifeste via URL blob:", "Métadonnées et icônes de l’application installable.", "Calliope.html", 3861),
    ("browser-service-worker", "Service Worker API", "Enregistrement de sw.js uniquement en HTTP(S).", "Calliope.html", 3704),
    ("browser-cache-api", "Cache Storage API", "Lecture, écriture et purge des caches du service worker.", "sw.js", 18),
    ("browser-network", "Fetch same-origin", "Mise à jour en arrière-plan des ressources du site dans sw.js.", "sw.js", 43),
]
for browser_id, label, description, path, line in browser_nodes:
    node(browser_id, label, "browser", "navigateur", description, path=path, line=line)

edge("module-prefs", "browser-local-storage", "uses")
edge("module-prefs", "store-prefs", "reads")
edge("module-prefs", "store-prefs", "writes")
edge("module-prefs", "store-doc", "reads")
edge("module-prefs", "store-doc", "writes")
edge("module-prefs", "store-name", "reads")
edge("module-prefs", "store-name", "writes")
edge("module-prefs", "store-legacy", "reads")
edge("module-prefs", "store-legacy", "migrates")
edge("store-legacy", "store-doc", "migrates")
edge("store-legacy", "store-name", "migrates")
edge("module-prefs", "prefs-saveDoc", "calls")
edge("prefs-saveDoc", "store-doc", "writes")
edge("prefs-saveDoc", "store-name", "writes")
edge("browser-local-storage", "store-prefs", "stores")
edge("browser-local-storage", "store-doc", "stores")
edge("browser-local-storage", "store-name", "stores")
edge("browser-local-storage", "store-recents", "stores")
edge("module-recents", "browser-local-storage", "uses")
edge("module-recents", "browser-indexeddb", "uses")
edge("module-recents", "store-recents", "reads")
edge("module-recents", "store-recents", "writes")
edge("module-recents", "store-idb", "reads")
edge("module-recents", "store-idb", "writes")
edge("browser-indexeddb", "store-idb", "stores")
edge("module-sw", "browser-cache-api", "uses")
edge("module-sw", "browser-network", "uses", "GET same-origin")
edge("module-sw", "store-cache", "writes")
edge("browser-cache-api", "store-cache", "stores")
edge("module-sw", "file-index", "caches")
edge("module-sw", "file-calliope", "caches")
edge("store-cache", "file-index", "contient")
edge("store-cache", "file-calliope", "contient")
edge("browser-network", "store-cache", "writes", "mise à jour")

for view_id, label, description in [
    ("view-lecture", "Vue Lecture", "Rendu seul ; double-clic pour modifier un passage."),
    ("view-double", "Vue Lecture + Édition", "Source et rendu côte à côte avec défilement synchronisé."),
    ("view-edition", "Vue Édition", "Texte Markdown seul."),
]:
    node(view_id, label, "view", "interface", description, path="Calliope.html", line=3193)
    edge("ui-setVue", view_id, "manages")
for mode_id, label, description, line in [
    ("mode-focus", "Mode Focus", "Estompe tout sauf le paragraphe courant.", 2123),
    ("mode-hemingway", "Mode Hemingway", "Bloque effacement, coupe et annulation.", 2392),
    ("mode-typewriter", "Mode Machine à écrire", "Garde la ligne courante centrée.", 2207),
    ("mode-zen", "Mode Sans distraction", "Masque l’interface et demande le plein écran.", 3352),
]:
    node(mode_id, label, "mode", "application", description, path="Calliope.html", line=line)
edge("render-renderHighlight", "mode-focus", "implémente")
edge("module-input", "mode-hemingway", "implémente")
edge("scroll-scrollTypewriter", "mode-typewriter", "implémente")
edge("ui-setZen", "mode-zen", "implémente")
edge("ui-setZen", "browser-fullscreen", "uses")
edge("look-applyTheme", "browser-media", "uses")

for export_id, label, description, line in [
    ("export-md", "Export Markdown", "Enregistrement ou téléchargement du fichier .md.", 3032),
    ("export-html", "Export HTML autonome", "Document HTML avec CSS intégré et rendu Markdown.", 3076),
    ("export-pdf", "Export PDF", "Impression du rendu via la boîte de dialogue du navigateur.", 3101),
    ("export-copy-html", "Copie HTML", "Rendu Markdown copié dans le presse-papiers.", 3110),
    ("export-copy-md", "Copie Markdown", "Source du document copiée dans le presse-papiers.", 3110),
]:
    node(export_id, label, "export", "exports", description, path="Calliope.html", line=line)
edge("files-saveMd", "export-md", "produces")
edge("files-exportHtml", "export-html", "produces")
edge("files-exportPdf", "export-pdf", "produces")
edge("module-ui", "export-copy-html", "produces")
edge("module-ui", "export-copy-md", "produces")
edge("files-saveMd", "browser-fs-access", "uses")
edge("files-saveMd", "browser-download", "uses")
edge("files-openFile", "browser-fs-access", "uses")
edge("module-files", "browser-dragdrop", "uses")
edge("files-download", "browser-download", "implémente")
edge("files-exportHtml", "api-export-css", "uses")
edge("files-exportHtml", "api-markdown", "uses")
edge("files-exportHtml", "browser-download", "uses")
edge("files-exportPdf", "browser-print", "uses")
edge("files-copy", "browser-clipboard", "uses")
edge("files-legacyCopy", "browser-clipboard", "fallback")
edge("export-copy-html", "browser-clipboard", "uses")
edge("export-copy-md", "browser-clipboard", "uses")

edge("ui-editor", "module-input", "triggers", "input, click, keyup, select, keydown")
edge("ui-toolbar", "module-input", "triggers", "click")
edge("ui-header", "module-ui", "triggers", "click et raccourcis")
edge("ui-menu", "module-ui", "triggers", "click")
edge("ui-recents", "module-recents", "triggers", "click")
edge("ui-preview", "module-ui", "triggers", "click et double-clic")
edge("ui-file-input", "module-files", "triggers", "change")
edge("ui-install", "module-pwa", "triggers", "click")
edge("module-render", "ui-editor", "reads")
edge("render-renderHighlight", "ui-highlight", "writes")
edge("render-renderHighlight", "ui-editor", "reads")
edge("render-renderPreview", "ui-preview", "writes")
edge("render-renderStats", "ui-status", "writes")
edge("module-scroll", "ui-editor", "reads")
edge("module-scroll", "ui-highlight", "synchronize")
edge("module-scroll", "ui-preview", "synchronize")
edge("module-tooltips", "ui-header", "enhances")
edge("module-tooltips", "ui-toolbar", "enhances")
edge("module-ui", "ui-modal", "writes")
edge("pwa-preparerInstallation", "ui-logo", "produces")

calls = [
    ("markdown-render", "markdown-parse"),
    ("markdown-parse", "markdown-inline"),
    ("markdown-parse", "markdown-parseList"),
    ("markdown-parse", "markdown-marquerLigne"),
    ("markdown-parse", "markdown-slugify"),
    ("markdown-parse", "markdown-escapeHtml"),
    ("markdown-parse", "markdown-indentOf"),
    ("markdown-parse", "markdown-isBlockStart"),
    ("markdown-parseList", "markdown-parse"),
    ("markdown-parseList", "markdown-indentOf"),
    ("markdown-inline", "markdown-escapeHtml"),
    ("markdown-inline", "markdown-safeUrl"),
    ("markdown-inline", "markdown-slugify"),
    ("highlighter-render", "highlighter-line"),
    ("highlighter-line", "highlighter-inlineHl"),
    ("highlighter-line", "highlighter-esc"),
    ("highlighter-line", "highlighter-p"),
    ("highlighter-inlineHl", "highlighter-p"),
    ("render-renderAll", "render-renderHighlight"),
    ("render-renderAll", "render-schedulePreview"),
    ("render-renderAll", "render-renderStats"),
    ("render-renderAll", "scroll-scrollTypewriter"),
    ("render-renderHighlight", "render-caretLineIndex"),
    ("render-renderHighlight", "render-paragraphRange"),
    ("render-schedulePreview", "render-renderPreview", "après 120 ms"),
    ("render-renderStats", "input-majContexte"),
    ("scroll-scrollTypewriter", "scroll-lignesEditeur"),
    ("scroll-scrollTypewriter", "render-caretLineIndex"),
    ("scroll-ligneVisible", "scroll-lignesEditeur"),
    ("scroll-yApercuPourLigne", "scroll-ancresApercu"),
    ("scroll-yApercuPourLigne", "scroll-lignesEditeur"),
    ("scroll-ligneDepuisApercu", "scroll-ancresApercu"),
    ("scroll-ligneDepuisApercu", "scroll-lignesEditeur"),
    ("scroll-yEditeurPourLigne", "scroll-lignesEditeur"),
    ("scroll-prendreLaMain", "scroll-yApercuPourLigne"),
    ("scroll-prendreLaMain", "scroll-ligneVisible"),
    ("scroll-prendreLaMain", "scroll-proportionnel"),
    ("scroll-prendreLaMain", "scroll-ligneDepuisApercu"),
    ("scroll-prendreLaMain", "scroll-yEditeurPourLigne"),
    ("input-insert", "render-renderAll"),
    ("input-insert", "prefs-saveDoc"),
    ("input-insert", "render-setDirty"),
    ("input-basculerMarque", "input-marqueursAutour"),
    ("input-basculerMarque", "input-insert"),
    ("input-majContexte", "render-caretLineIndex"),
    ("input-majContexte", "input-blocCourant"),
    ("input-majContexte", "input-marquesCourantes"),
    ("input-transformLines", "input-selectedLines"),
    ("input-transformLines", "input-insert"),
    ("input-insertSnippet", "input-insert"),
    ("input-insertBlock", "input-currentLine"),
    ("input-insertBlock", "input-insert"),
    ("input-setHeading", "input-currentLine"),
    ("input-setHeading", "input-transformLines"),
    ("input-togglePrefix", "input-selectedLines"),
    ("input-togglePrefix", "input-transformLines"),
    ("input-decaler", "input-transformLines"),
    ("input-insertFootnote", "input-lignesDeCode"),
    ("input-insertFootnote", "input-estProse"),
    ("input-insertFootnote", "input-insert"),
    ("recents-ecrireRecents", "recents-afficherRecents"),
    ("recents-memoriserRecent", "recents-lireRecents"),
    ("recents-memoriserRecent", "recents-avecMagasin"),
    ("recents-memoriserRecent", "recents-ecrireRecents"),
    ("recents-oublierRecent", "recents-ecrireRecents"),
    ("recents-oublierRecent", "recents-lireRecents"),
    ("recents-oublierRecent", "recents-avecMagasin"),
    ("recents-viderRecents", "recents-ecrireRecents"),
    ("recents-viderRecents", "recents-avecMagasin"),
    ("recents-afficherRecents", "recents-lireRecents"),
    ("recents-afficherRecents", "recents-quand"),
    ("recents-ouvrirRecent", "files-openFile"),
    ("recents-ouvrirRecent", "recents-avecMagasin"),
    ("recents-ouvrirRecent", "files-loadText"),
    ("recents-ouvrirRecent", "recents-memoriserRecent"),
    ("recents-ouvrirRecent", "recents-oublierRecent"),
    ("files-newDoc", "render-setDirty"),
    ("files-newDoc", "render-renderAll"),
    ("files-newDoc", "prefs-saveDoc"),
    ("files-newDoc", "ui-setVue"),
    ("files-openFile", "files-loadText"),
    ("files-openFile", "recents-memoriserRecent"),
    ("files-loadText", "render-setDirty"),
    ("files-loadText", "render-renderAll"),
    ("files-loadText", "prefs-saveDoc"),
    ("files-loadText", "ui-setVue"),
    ("files-saveMd", "files-download"),
    ("files-saveMd", "render-setDirty"),
    ("files-saveMd", "recents-memoriserRecent"),
    ("files-saveAs", "files-saveMd"),
    ("files-exportHtml", "files-firstHeading"),
    ("files-exportHtml", "files-download"),
    ("files-exportPdf", "ui-setVue"),
    ("files-copy", "files-legacyCopy", "repli"),
    ("ui-vueSuivante", "ui-setVue"),
    ("ui-setVue", "look-applyModes"),
    ("ui-setVue", "render-renderPreview"),
    ("ui-setVue", "render-renderHighlight"),
    ("ui-setVue", "scroll-prendreLaMain"),
    ("ui-setVue", "scroll-ligneDepuisApercu"),
    ("ui-setVue", "scroll-yEditeurPourLigne"),
    ("ui-setVue", "scroll-ligneVisible"),
    ("ui-setVue", "scroll-yApercuPourLigne"),
    ("ui-placerCurseurLigne", "scroll-prendreLaMain"),
    ("ui-placerCurseurLigne", "scroll-yEditeurPourLigne"),
    ("ui-placerCurseurLigne", "render-renderHighlight"),
    ("ui-toggle", "look-applyModes"),
    ("ui-toggle", "prefs-savePrefs"),
    ("ui-toggle", "render-renderHighlight"),
    ("ui-toggle", "scroll-scrollTypewriter"),
    ("ui-toggleZen", "ui-setZen"),
    ("ui-showAbout", "ui-ouvrirModale"),
    ("ui-showShortcuts", "tooltips-prettyKeys"),
    ("ui-showShortcuts", "ui-ouvrirModale"),
    ("pwa-majBoutonInstall", "pwa-dejaInstalle"),
    ("pwa-guideInstallation", "ui-ouvrirModale"),
    ("pwa-installer", "pwa-guideInstallation", "si aucune invitation"),
    ("pwa-installer", "pwa-majBoutonInstall"),
    ("pwa-majCouleurTheme", "pwa-enHexa"),
    ("pwa-preparerInstallation", "pwa-dessinLogo"),
    ("pwa-preparerInstallation", "pwa-poserLien"),
    ("pwa-preparerInstallation", "pwa-rasteriser"),
    ("pwa-preparerInstallation", "pwa-enHexa"),
    ("test-ecartMax", "test-ecrire"),
    ("test-ecartMax", "test-rectAt"),
    ("test-ecartHauteur", "test-ecrire"),
]
for source, target, *label in calls:
    call(source, target, label[0] if label else "")

edge("render-renderHighlight", "api-highlighter", "calls")
edge("render-renderPreview", "api-markdown", "calls")
edge("ui-showShortcuts", "markdown-escapeHtml", "calls")
edge("test-texteIdentique", "api-highlighter", "calls")
edge("module-startup", "prefs-loadPrefs", "calls")
edge("module-startup", "look-applyTheme", "calls")
edge("module-startup", "look-applyLook", "calls")
edge("module-startup", "look-applyModes", "calls")
edge("module-startup", "tooltips-initTooltips", "calls")
edge("module-startup", "pwa-preparerInstallation", "calls")
edge("module-startup", "pwa-enregistrerHorsLigne", "calls")
edge("module-startup", "pwa-majBoutonInstall", "calls")
edge("module-startup", "recents-afficherRecents", "calls")
edge("module-startup", "render-renderAll", "calls")
edge("module-startup", "ui-setVue", "calls")

edge("pwa-enregistrerHorsLigne", "browser-service-worker", "uses")
edge("pwa-enregistrerHorsLigne", "file-sw", "registers")
edge("file-sw", "module-sw", "contains")
edge("pwa-preparerInstallation", "browser-canvas", "uses")
edge("pwa-preparerInstallation", "browser-manifest", "produces")
edge("pwa-installer", "ui-install", "writes")
edge("module-pwa", "ui-install", "manages")

external_nodes = [
    ("url-app", "Application en ligne", "https://europasoft-eu.github.io/Calliope/Calliope.html", "Adresse canonique affichée et lien d’installation."),
    ("url-contact", "contact@europasoft.eu", "mailto:contact@europasoft.eu", "Contact ouvert depuis la fenêtre À propos."),
    ("url-website", "europasoft.com", "https://europasoft.com", "Site de l’éditeur indiqué dans AppInfo.json."),
    ("url-apostrophe", "Apostrophe sur Flathub", "https://flathub.org/en/apps/org.gnome.gitlab.somas.Apostrophe", "Source d’inspiration documentée, sans code réutilisé."),
    ("url-localhost", "Serveur local de test", "http://localhost:8765/Calliope.html", "Origine sûre documentée pour tester la PWA."),
    ("url-user-links", "Liens du document Markdown", "", "URL http, https ou mailto produites par le parseur après safeUrl."),
    ("url-user-images", "Images du document Markdown", "", "Images référencées par le document ; leur chargement dépend de leur URL."),
]
for external_id, label, url, description in external_nodes:
    node(external_id, label, "external", "liens", description, url=url or None)
edge("file-readme", "url-app", "links")
edge("data-infos", "url-app", "contains")
edge("pwa-guideInstallation", "url-app", "links")
edge("ui-showAbout", "url-contact", "links")
edge("file-appinfo", "url-website", "documents")
edge("file-readme", "url-apostrophe", "documents")
edge("file-dev", "url-localhost", "documents")
edge("api-markdown", "url-user-links", "produces")
edge("api-markdown", "url-user-images", "produces")
edge("markdown-safeUrl", "url-user-links", "filters")
edge("markdown-safeUrl", "url-user-images", "filters")

edge("file-index", "file-calliope", "redirects")
edge("module-guide", "file-llms", "copies")
edge("file-llms", "api-calliope", "documents")
edge("file-readme", "file-calliope", "documents")
edge("file-dev", "file-calliope", "documents")
edge("file-memory", "file-calliope", "documents")
edge("file-license", "file-calliope", "licenses")
edge("module-test", "ui-editor", "tests")
edge("module-test", "ui-highlight", "tests")
edge("module-test", "store-doc", "saves")
edge("module-test", "store-doc", "restores")

ai_methods = [
    ("ai-lire", "lire()", "Renvoie le Markdown courant.", "ui-editor", "reads", 3897),
    ("ai-nom", "nom()", "Renvoie le nom du document.", "state-app", "reads", 3898),
    ("ai-ecrire", "ecrire(texte, nom, options)", "Remplace le document, sauf si des modifications non enregistrées sont présentes sans remplacer: true.", "files-loadText", "calls", 3899),
    ("ai-inserer", "inserer(texte)", "Insère du texte au curseur via la pile d’annulation native.", "input-insert", "calls", 3909),
    ("ai-ajouter", "ajouter(texte)", "Ajoute du texte à la fin du document.", "input-insert", "calls", 3910),
    ("ai-html", "html()", "Renvoie le rendu HTML du document courant.", "api-markdown", "calls", 3915),
    ("ai-enregistrer", "enregistrer()", "Déclenche l’enregistrement du fichier Markdown.", "files-saveMd", "calls", 3916),
    ("ai-aide", "aide()", "Renvoie le contenu du guide #guide-agents.", "module-guide", "reads", 3917),
]
for method_id, label, description, target, kind, line in ai_methods:
    node(method_id, label, "method", "ia", description, path="Calliope.html", line=line)
    edge("api-calliope", method_id, "contains")
    edge(method_id, target, kind)
edge("ai-ecrire", "state-app", "reads", "state.dirty")
edge("ai-ecrire", "state-handle", "writes", "handle = null")

missing = sorted({endpoint for item in edges for endpoint in (item["source"], item["target"]) if endpoint not in node_ids})
if missing:
    raise ValueError(f"Extrémités inconnues : {', '.join(missing)}")
for item in nodes:
    if item.get("path") and not (ROOT / item["path"]).is_file():
        raise ValueError(f"Chemin source introuvable : {item['path']}")

for index, item in enumerate(edges, 1):
    item["id"] = f"e{index}"

version_match = re.search(r"\bversion:\s*'([^']+)'", source_text)
cache_match = re.search(r"var CACHE = '([^']+)'", sw_text)
try:
    commit = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True).strip()
except (OSError, subprocess.CalledProcessError):
    commit = "inconnu"

def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

graph = {
    "meta": {
        "name": "Calliope — graphe complet de l’application",
        "version": version_match.group(1) if version_match else "inconnue",
        "commit": commit,
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "scope": "Fichiers de l’application, modules, toutes les fonctions déclarées, principaux appels directs, événements DOM, données, stockages, API navigateur, exports, API IA, tests et liens.",
        "notes": [
            "Les fonctions anonymes et callbacks sont rattachés à leur module plutôt qu’à des nœuds séparés.",
            "Les liens et images sont ceux du document Markdown ; ils ne sont pas nécessaires au fonctionnement de l’éditeur.",
            "Le service worker est le seul composant qui effectue des requêtes réseau pour l’application elle-même, limitées à la même origine.",
        ],
        "sources": {
            "Calliope.html": {"sha256": sha256(CALLIOPE)},
            "sw.js": {"sha256": sha256(SERVICE_WORKER)},
        },
        "cache": cache_match.group(1) if cache_match else "inconnu",
        "counts": {"nodes": len(nodes), "edges": len(edges), "functions": function_count},
        "types": [{"id": value, "label": label} for value, label in TYPES],
        "groups": [{"id": value, "label": label} for value, label in GROUPS],
    },
    "nodes": nodes,
    "edges": edges,
}

(OUT / "graph.json").write_text(json.dumps(graph, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(OUT / "graph-data.js").write_text(
    "window.CALLIOPE_GRAPH = "
    + json.dumps(graph, ensure_ascii=False, separators=(",", ":"))
    + ";\n",
    encoding="utf-8",
)

def mermaid_id(node_id: str) -> str:
    return re.sub(r"[^A-Za-z0-9_]", "_", node_id)


def mermaid_text(value: str) -> str:
    return value.replace('"', "'").replace("|", "/").replace("\n", " ").strip()

mermaid = ["flowchart LR"]
for item in nodes:
    mermaid.append(f'    {mermaid_id(item["id"])}["{mermaid_text(item["label"])}"]')
for item in edges:
    source_id = mermaid_id(item["source"])
    target_id = mermaid_id(item["target"])
    label = mermaid_text(item.get("label", item["kind"]))
    arrow = "-.->" if item["kind"] == "contains" else "-->"
    mermaid.append(f'    {source_id} {arrow}|"{label}"| {target_id}')
for type_, _ in TYPES:
    mermaid.append(f"    classDef {type_} stroke-width:1px;")
for item in nodes:
    mermaid.append(f'    class {mermaid_id(item["id"])} {item["type"]};')
(OUT / "calliope.mmd").write_text("\n".join(mermaid) + "\n", encoding="utf-8")

type_counts = Counter(item["type"] for item in nodes)
type_rows = "\n".join(
    f"| {dict(TYPES)[type_]} | {count} |" for type_, count in sorted(type_counts.items())
)
readme = f"""# Graphe de Calliope

Cartographie statique et interactive de **Calliope {graph['meta']['version']}**, générée depuis le code source.

## Ouvrir le graphe

Ouvrir **`index.html`** dans un navigateur. La visualisation fonctionne en `file://` comme en HTTP, sans serveur, dépendance, police distante ni requête réseau.

- **Architecture** masque les fonctions pour lisibilité.
- **Complet** affiche les {len(nodes)} nœuds et {len(edges)} relations.
- Les cases à gauche filtrent les types ; la recherche porte sur les libellés, descriptions et identifiants.
- Un clic sur un nœud affiche sa description, sa source et ses relations entrantes/sortantes.
- La molette zoome, le fond se déplace par glisser-déposer et les nœuds peuvent être repositionnés.

## Contenu

| Élément | Quantité |
|---|---:|
| Nœuds | {len(nodes)} |
| Relations | {len(edges)} |
| Fonctions déclarées extraites de `Calliope.html` | {function_count} |

| Type | Quantité |
|---|---:|
{type_rows}

Le graphe couvre les fichiers de l’application, les modules, toutes les fonctions déclarées, les principaux appels directs, les événements DOM, les vues et modes, les flux de données, les stockages, les API navigateur, les exports, l’API `window.calliope`, le test d’alignement et les liens internes/externes. Les fonctions anonymes et callbacks sont rattachés à leur module plutôt qu’à des nœuds individuels.

## Fichiers

- `graph.json` : données lisibles et réutilisables du graphe.
- `graph-data.js` : copie des données chargée par la visualisation pour fonctionner en `file://`.
- `index.html`, `styles.css`, `viewer.js` : visualisation SVG autonome.
- `calliope.mmd` : version Mermaid complète.
- `generate.py` : générateur Python standard, sans paquet externe.

## Régénérer

Depuis la racine du dépôt :

```bash
python3 graph/generate.py
```

Le générateur relit `Calliope.html` et `sw.js`, extrait les déclarations de fonctions avec leurs numéros de ligne, valide les extrémités de chaque relation et réécrit `graph.json`, `graph-data.js`, `calliope.mmd` et ce README. Après un déplacement important des sections, vérifier aussi les bornes de modules déclarées dans `generate.py`.

## Instantané

- Version applicative : **{graph['meta']['version']}**
- Commit source : **`{commit}`**
- Cache PWA : **`{graph['meta']['cache']}`**
- SHA-256 de `Calliope.html` : **`{graph['meta']['sources']['Calliope.html']['sha256']}`**
- SHA-256 de `sw.js` : **`{graph['meta']['sources']['sw.js']['sha256']}`**

Les liens et images présents dans un document Markdown sont représentés séparément : ils dépendent du contenu utilisateur et ne sont pas requis par l’éditeur. Le service worker effectue les seules requêtes réseau de l’application elle-même, limitées à la même origine.
"""
(OUT / "README.md").write_text(readme, encoding="utf-8")

print(f"Graphe généré : {len(nodes)} nœuds, {len(edges)} relations, {function_count} fonctions.")
