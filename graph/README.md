# Graphe de Calliope

Cartographie statique et interactive de **Calliope 1.2.1**, générée depuis le code source.

## Ouvrir le graphe

Ouvrir **`index.html`** dans un navigateur. La visualisation fonctionne en `file://` comme en HTTP, sans serveur, dépendance, police distante ni requête réseau.

- **Architecture** masque les fonctions pour lisibilité.
- **Complet** affiche les 221 nœuds et 443 relations.
- Les cases à gauche filtrent les types ; la recherche porte sur les libellés, descriptions et identifiants.
- Un clic sur un nœud affiche sa description, sa source et ses relations entrantes/sortantes.
- La molette zoome, le fond se déplace par glisser-déposer et les nœuds peuvent être repositionnés.

## Contenu

| Élément | Quantité |
|---|---:|
| Nœuds | 221 |
| Relations | 443 |
| Fonctions déclarées extraites de `Calliope.html` | 116 |

| Type | Quantité |
|---|---:|
| API JavaScript | 4 |
| API navigateur | 14 |
| Donnée | 2 |
| Export | 5 |
| Lien externe | 7 |
| Fichier | 10 |
| Fonction | 116 |
| Méthode IA | 8 |
| Mode | 4 |
| Module | 26 |
| État | 2 |
| Stockage | 7 |
| Test | 1 |
| Interface | 12 |
| Vue | 3 |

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

- Version applicative : **1.2.1**
- Commit source : **`7c6fd83`**
- Cache PWA : **`calliope-v3`**
- SHA-256 de `Calliope.html` : **`7d552b37504493de5fa87c70e5461ac421f58bcdf2b0576b9897d33486d4d05c`**
- SHA-256 de `sw.js` : **`363f7831f59e0a476bbbe6d8d482f9dcedcf62584f3291a4f0f76cdded21da77`**

Les liens et images présents dans un document Markdown sont représentés séparément : ils dépendent du contenu utilisateur et ne sont pas requis par l’éditeur. Le service worker effectue les seules requêtes réseau de l’application elle-même, limitées à la même origine.
