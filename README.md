# Calliope

### ▶ [Ouvrir l'application](https://europasoft-eu.github.io/Calliope/Calliope.html)

Éditeur de texte Markdown, sobre et sans distraction, qui fonctionne entièrement dans
votre navigateur. **Rien à télécharger, rien à inscrire** : le lien ouvre l'éditeur et
vous écrivez dans la seconde.

> *Calliope, muse de l'éloquence et de la poésie épique, sœur de Clio.*

## Vos textes restent chez vous

- **Aucun compte**, aucune inscription.
- **Aucun serveur** ne reçoit vos textes : ils ne quittent jamais votre appareil.
- **Aucun pistage**, aucune publicité, aucun cookie tiers.
- Le seul échange réseau est le chargement de l'application elle-même depuis son site.
  Ensuite, tout se passe sur votre machine.

## Autonome et portable

- **Un seul fichier** : `Calliope.html` contient toute l'application.
- **Zéro dépendance pour le fichier autonome** : ni framework, ni bibliothèque, ni ressource externe.
- **Hors ligne** : téléchargé, il s'ouvre d'un double-clic, sans connexion.
- **Portable** : copiez-le sur une clé USB, envoyez-le par courriel — il fonctionne
  partout où il y a un navigateur.

## L'installer comme une application

Ouvert depuis [le lien en ligne](https://europasoft-eu.github.io/Calliope/Calliope.html),
Calliope s'installe comme un logiciel : fenêtre propre, icône sur le bureau ou l'écran
d'accueil, **fonctionnement hors ligne** ensuite. Le bouton **Installer** (en haut à
droite) vous guide.

| Appareil | Comment faire |
|---|---|
| **Chrome, Edge** (ordinateur) | Bouton *Installer* de Calliope, ou icône d'installation dans la barre d'adresse |
| **Android** | Bouton *Installer*, ou menu du navigateur → *Ajouter à l'écran d'accueil* |
| **iPhone, iPad** | Safari → bouton *Partager* → *Sur l'écran d'accueil* |
| **Mac** (Safari, macOS 14 et plus) | Menu *Fichier* → *Ajouter au Dock* |

Une fois installée, l'application se met à jour d'elle-même quand une nouvelle version
est publiée.

> Ouvert par double-clic (fichier téléchargé), Calliope fonctionne pleinement mais ne
> peut pas s'installer : les navigateurs réservent l'installation aux sites en ligne.

## Applications de bureau

Calliope est également packagée avec **Tauri** pour **macOS** (binaire universel Intel et
Apple Silicon), **Windows x64** et **Linux x64**. Le [workflow desktop](.github/workflows/desktop.yml)
produit les applications et installers comme artefacts GitHub Actions : `.app` / `.dmg`,
installers NSIS / MSI, AppImage / `.deb`. Il ne publie aucune release automatiquement.

Dans la version desktop, **Ouvrir** utilise le dialogue natif du système, `Ctrl/Cmd+S`
réécrit le fichier ouvert et **Enregistrer sous** permet de choisir un nouveau chemin.

### Choisir Calliope pour ouvrir les Markdown

Les installers déclarent les extensions **`.md`** et **`.markdown`** avec le type MIME
`text/markdown`. L'extension `.txt` n'est pas associée, pour ne pas prendre en charge tous
les fichiers texte. Après installation :

| Système | Définir Calliope comme application par défaut |
|---|---|
| **Windows** | Clic droit sur un `.md` → *Ouvrir avec* → *Choisir une autre application* → **Calliope** → *Toujours* |
| **macOS** | Clic droit sur un `.md` → *Lire les informations* → *Ouvrir avec* → **Calliope** → *Tout modifier…* |
| **Linux** | Installer de préférence le `.deb`, puis clic droit → *Ouvrir avec une autre application* → **Calliope** → *Définir comme application par défaut* |

Le système peut demander une confirmation : Calliope ne change jamais silencieusement
l'application par défaut. Sous Linux, l'AppImage ne modifie pas toujours les associations
système ; le paquet `.deb` est recommandé pour cet usage. Les dialogues natifs Linux
utilisent `xdg-desktop-portal`, déclaré comme dépendance du `.deb`.

> **Builds non signés :** les artefacts actuels ne sont ni signés ni notariés. macOS et
> Windows peuvent donc afficher un avertissement. Une distribution publique nécessitera
> vos certificats et la notarisation macOS. Sous Windows, l'installer peut télécharger
> WebView2 si le système ne l'a pas déjà. Les builds desktop n'ont pas encore de mécanisme
> de mise à jour automatique.

## Ce qu'on peut faire

- **Trois vues**, en haut à droite : *Lecture* (le document mis en forme, sans
  aucun `#` ni `*`), *Lecture + Édition* (texte brut et rendu côte à côte, défilement
  synchronisé), *Édition* (texte brut seul). Un fichier ouvert s'affiche d'office en
  *Lecture + Édition* ; un double-clic sur un passage en *Lecture* permet de le modifier.
- **Trois modes d'écriture** : *Focus* (seul le paragraphe en cours reste net),
  *Hemingway* (pas de retour arrière), *Machine à écrire* (ligne centrée).
- **Barre de mise en forme** : titres, gras, italique, listes, cases à cocher,
  citations, tableaux, liens, images, notes de bas de page, formules. Chaque bouton
  indique son raccourci clavier.
- **Coloration dans l'éditeur**, avec une couleur par niveau de titre.
- **Ouvrir, enregistrer** des fichiers `.md` ; sur Chrome et Edge, le fichier est
  réécrit en place. Liste des **documents récents**.
- **Sauvegarde automatique** locale : rien n'est perdu si l'onglet se ferme.
- **Export** en page HTML autonome ou en **PDF**.
- **Quatre thèmes** (clair, sombre, nuit bleue, sépia), choix de la police, de la
  taille et de la largeur de colonne.
- **Mode sans distraction** (`F11`) : seul le texte reste à l'écran.

## Pour les assistants IA

Un assistant IA qui pilote le navigateur peut lire et écrire dans Calliope, par
exemple pour transformer une photo, un PDF ou une page web en document Markdown. Son
mode d'emploi est publié dans [`llms.txt`](llms.txt).

## Signaler un défaut, proposer une amélioration

Par courriel à **contact@europasoft.eu**, ou en ouvrant une *issue* sur ce dépôt.
Préciser le navigateur et, si possible, le texte qui pose problème.

Pour modifier le code : voir [`DEVELOPPEMENT.md`](DEVELOPPEMENT.md).

## Nom et inspiration

**Calliope** — muse de l'éloquence et de la poésie épique, la première des neuf Muses,
sœur de Clio. Dans la lignée des noms mythologiques des projets EuropaSoft
(Clio, Morphée, Oralia, Poséidon).

Interface et modes inspirés de l'application GNOME
[Apostrophe](https://flathub.org/en/apps/org.gnome.gitlab.somas.Apostrophe), réécrits
de zéro pour le navigateur : aucun code n'en est repris.

## Licence

MIT — EuropaSoft, Yoann CRAMATTE.
