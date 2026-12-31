# Graphe de Calliope

Cartographie statique et interactive de **Calliope 1.2.1**, générée depuis le code source.

## Ouvrir le graphe

Ouvrir **`index.html`** dans un navigateur. La visualisation fonctionne en `file://` comme en HTTP, sans serveur, dépendance, police distante ni requête réseau.

- **Architecture** masque les fonctions pour lisibilité.
- **Complet** affiche les 246 nœuds et 493 relations.
- Les cases à gauche filtrent les types ; la recherche porte sur les libellés, descriptions et identifiants.
- Un clic sur un nœud affiche sa description, sa source et ses relations entrantes/sortantes.
- La molette zoome, le fond se déplace par glisser-déposer et les nœuds peuvent être repositionnés.

## Contenu

| Élément | Quantité |
|---|---:|
| Nœuds | 246 |
| Relations | 493 |
| Fonctions déclarées extraites de `Calliope.html` | 122 |
| Fonctions Rust du wrapper desktop | 8 |

| Type | Quantité |
|---|---:|
| API JavaScript | 5 |
| API navigateur | 14 |
| Donnée | 3 |
| Export | 5 |
| Lien externe | 7 |
| Fichier | 16 |
| Fonction | 130 |
| Méthode IA | 8 |
| Mode | 4 |
| Module | 28 |
| État | 3 |
| Stockage | 7 |
| Test | 1 |
| Interface | 12 |
| Vue | 3 |

Le graphe couvre les fichiers de l’application, les modules, les fonctions JavaScript et Rust, les principaux appels directs, les événements DOM, les appels IPC Tauri, les vues et modes, les flux de données, les stockages, les API navigateur, les exports, l’API `window.calliope`, le test d’alignement et les liens internes/externes. Les fonctions anonymes et callbacks sont rattachés à leur module plutôt qu’à des nœuds individuels.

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

Le générateur relit `Calliope.html`, `sw.js`, `src-tauri/src/main.rs` et `src-tauri/tauri.conf.json`. Il localise les sections et les références par ancres textuelles, extrait les fonctions JavaScript avec leurs numéros de ligne, valide les extrémités de chaque relation et réécrit `graph.json`, `graph-data.js`, `calliope.mmd` et ce README.

## Instantané

- Version applicative : **1.2.1**
- Commit source : **`3f65186`**
- Cache PWA : **`calliope-v3`**
- SHA-256 de `Calliope.html` : **`aa635c9ca827876e4507a1cc377c4a4ea98787e14db20026e44ed52f32f38b9b`**
- SHA-256 de `sw.js` : **`363f7831f59e0a476bbbe6d8d482f9dcedcf62584f3291a4f0f76cdded21da77`**
- SHA-256 de `src-tauri/src/main.rs` : **`4369ab0195b524c990f9ea9bf88def66d8290d7c2935afd09d7b7522f9ef1290`**
- SHA-256 de `src-tauri/tauri.conf.json` : **`40fe79e2547837c74b47b3eff6b7a2c804a0c7559c7d5e5ccabf460cd61ce2d2`**

Les liens et images présents dans un document Markdown sont représentés séparément : ils dépendent du contenu utilisateur et ne sont pas requis par l’éditeur. Le service worker effectue les seules requêtes réseau de l’application elle-même, limitées à la même origine.
