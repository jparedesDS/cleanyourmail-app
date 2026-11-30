<p align="center">
  <img src="docs/banner.png" alt="CleanYourMail — votre boîte de réception, sans le bruit" width="100%">
</p>

<p align="center">
  <a href="https://github.com/jparedesDS/cleanyourmail-app/actions/workflows/tests.yml"><img src="https://github.com/jparedesDS/cleanyourmail-app/actions/workflows/tests.yml/badge.svg" alt="tests"></a>
  <img src="https://img.shields.io/badge/license-MIT-b9f36a?labelColor=08110d" alt="MIT">
  <img src="https://img.shields.io/badge/python-3.12%2B-b9f36a?labelColor=08110d" alt="Python 3.12+">
  <img src="https://img.shields.io/badge/windows-10%2F11%20x64-b9f36a?labelColor=08110d" alt="Windows 10/11 x64">
  <img src="https://img.shields.io/badge/local--by--default-opt%20in%20feedback-b9f36a?labelColor=08110d" alt="Local par défaut ; retours facultatifs">
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.pt-BR.md">Português (BR)</a> ·
  <b>Français</b> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.it.md">Italiano</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.zh-TW.md">繁體中文</a> ·
  <a href="README.ko.md">한국어</a>
</p>

# Application CleanYourMail

**Votre boîte de réception, sans le bruit — en app native Windows.** CleanYourMail app est une
interface PySide6 pour la CLI [CleanYourMail](https://github.com/jparedesDS/cleanyourmail). Elle vous
guide pour connecter une boîte mail, choisir quoi nettoyer, relire un plan réversible et l’annuler.

Pas de navigateur, pas de serveur local, pas de compte, pas de télémétrie, pas de corps de message,
pas de suppression définitive. L’app ne contacte elle-même que le flux public des versions GitHub
(pour les mises à jour) et le Worker de retour (uniquement après **Envoyer** et le consentement).

> **État :** `0.7.0` est la version early-MVP Windows actuelle. Elle embarque le sidecar figé de la
> CLI CleanYourMail `2.0.1` et analyse toute la boîte de réception, sans limite de 365 jours, par
> lots des 5 plus gros expéditeurs. Les mises à jour automatiques restent : l’app installée consulte
> la version publique GitHub, vérifie le SHA-256 de l’installateur et installe après une
> confirmation. Gmail fonctionne ; Outlook.com et Hotmail fonctionnent via Microsoft Graph ;
> Microsoft 365 est conditionnel. Voir la section [État des fournisseurs](#provider-status).

## Téléchargement

[CleanYourMail app 0.7.0 pour Windows 10/11 x64](https://github.com/jparedesDS/cleanyourmail-app/releases/latest)
est un installateur par utilisateur qui embarque le sidecar figé de la CLI CleanYourMail `2.0.1` et
ne nécessite aucun droit administrateur.

L’installateur 0.7.0 n’est pas signé. Windows SmartScreen peut afficher un avertissement « Éditeur
inconnu » au premier lancement : choisissez **Informations complémentaires**, puis **Exécuter quand
même**, et comparez le SHA-256 publié avec la version à celui de `CleanYourMail-Setup-0.7.0.exe` :

```powershell
Get-FileHash .\CleanYourMail-Setup-0.7.0.exe -Algorithm SHA256
```

La version publie également un fichier `.sha256` au format `HASH  filename`.

## Mises à jour automatiques

L’app installée consulte la [version publique GitHub](https://github.com/jparedesDS/cleanyourmail-app/releases/latest)
au plus toutes les six heures, et le bouton **Updates** de l’en-tête vérifie à la demande. La requête
indique la version de l’app et votre IP à GitHub ; elle n’envoie ni données de compte, ni données de
boîte mail, ni jetons.

Quand une version plus récente existe, une bannière propose **Install update** et **Later**.
**Install update** demande une confirmation. L’app télécharge ensuite l’exécutable exact
`CleanYourMail-Setup-<version>.exe` et son `.sha256` en HTTPS, vérifie le SHA-256 avant d’exécuter
quoi que ce soit, se ferme, exécute l’installateur silencieusement pour l’utilisateur courant et
rouvre la nouvelle version.

Une mise à jour échouée ne boucle jamais et ne s’installe jamais pendant que l’app tourne.
Un contrôle automatique qui échoue reste silencieux ;
cliquez sur **Updates** pour réessayer à la main. Un contrôle manuel en échec affiche un message
localisé avec **Open GitHub**. Si la release n’a pas d’installateur ou de checksum valide, la
bannière propose **Open GitHub** au lieu de **Install update**. Un échec de téléchargement, de
vérification ou de hachage affiche une erreur localisée avec **Install update** pour réessayer et
**Open GitHub** pour la page de la release. Si l’assistant de mise à jour ne peut pas démarrer,
l’app reste ouverte et la bannière propose **Open GitHub**. Si l’installateur démarre mais échoue,
l’assistant rouvre l’ancienne app ; aucune bannière d’échec n’est enregistrée, donc utilisez
**Updates** pour réessayer ou ouvrez la page de la release à la main.

L’installateur 0.7.0 n’est pas signé, donc SmartScreen peut avertir pendant la mise à jour comme lors
d’une exécution manuelle : choisissez **Informations complémentaires**, puis **Exécuter quand même**.
Le SHA-256 prouve que le téléchargement est intact, pas qui l’a publié ; la signature de code est la
prochaine étape de sécurité. Si l’installation automatique n’est pas disponible (par exemple depuis
le code source), le même parcours propose la page de la version pour installer à la main.

Gmail fonctionne avec un mot de passe d’application et la validation en deux étapes. Outlook.com et
Hotmail fonctionnent avec la connexion Microsoft (Microsoft Graph). Les comptes professionnels ou
scolaires Microsoft 365 peuvent fonctionner si votre organisation l’autorise. Sinon, l’app affiche
un message à transmettre à votre administrateur informatique. macOS et Linux sont hors périmètre
pour 0.7.0.

## Pourquoi cette app

La CLI CleanYourMail est le moteur et la source de vérité. Elle gère déjà l’accès IMAP, la
classification, les plans, les déplacements réversibles et le journal d’annulation. Ce qu’elle
n’offre pas, c’est un chemin court pour qui ne veut pas passer par un terminal ni modifier un fichier
TOML.

Cette app ajoute ce chemin sans dupliquer le moteur :

- Choisir un fournisseur et se connecter sans écrire de configuration à la main.
- Choisir les catégories et le mode avec des cases à cocher et des boutons radio.
- Scanner, lire le rapport et inspecter le plan avant que quoi que ce soit ne change.
- Appliquer seulement après une relecture explicite, puis annuler depuis la même fenêtre.
- Lire chaque écran en anglais ou en espagnol.

L’app n’implémente jamais IMAP, la planification, les déplacements, l’annulation ni le désabonnement
elle-même. Elle appelle le sidecar figé de la CLI CleanYourMail et affiche le résultat : un seul
modèle de sécurité et un seul ensemble de règles.

## Captures d’écran

<p align="center">
  <img src="docs/images/app-provider.png" alt="Choisir un fournisseur et saisir l’adresse de la boîte mail" width="49%">
  <img src="docs/images/app-review.png" alt="Relire le plan avant de l’appliquer" width="49%">
</p>

<p align="center"><em>Données de démonstration synthétiques. Choisissez un fournisseur, puis vérifiez le plan avant d'appliquer quoi que ce soit.</em></p>

## Prérequis

- Windows 10/11 x64 pour l’installateur.
- Python **3.12+** uniquement pour lancer depuis les sources.
- Le sidecar de la CLI CleanYourMail `2.0.1`. L’installateur l’embarque ; pour le développement,
  pointez `CYM_CLI` vers un `cym-cli.exe` compilé avec le même contrat JSON. L’app n’exécute pas
  `mail.py` directement.

## Développement

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -e ".[dev]"
python -m cleanyourmail_app --version
```

`python -m cleanyourmail_app --version` affiche `CleanYourMail app 0.7.0`.

Lancez les tests :

```bash
python -m pytest -q
```

La suite utilise des fixtures de CLI factice. Elle n’a jamais besoin d’une vraie boîte mail,
d’identifiants ni d’accès réseau.

## Ce que fait l’app

1. **Accueil / fournisseur.** Gmail, Outlook / Microsoft 365, Yahoo, iCloud, Fastmail, Proton Bridge
   ou IMAP personnalisé, plus l’adresse e-mail.
2. **Connexion.** Un parcours guidé avec mot de passe d’application pour Gmail, la connexion
   Microsoft (Graph) pour Outlook.com, Hotmail et Microsoft 365, et une aide propre à chaque
   fournisseur pour les autres. Le mot de passe habituel n’est jamais demandé.
3. **Préférences.** Catégories à nettoyer, dossiers ou archivage, protections, limites et langue.
   Les limites par défaut suivent la CLI 2.0 : 500 déplacements et 200 par groupe. Les noms des
   dossiers suivent la langue de l’app.
4. **Vérifier et nettoyer, par lots.** Chaque lot regroupe les 5 plus gros expéditeurs. Un tableau
   par expéditeur montre ce qui est déplacé, ce qui reste et pourquoi. Après une confirmation, le
   lot entier est appliqué. L’analyse couvre toute la boîte de réception.
5. **Contrôle.** Regardez vos dossiers, puis continuez ou annulez ce lot. **Continuer avec le lot
   suivant** répète les étapes 4 et 5 jusqu’à ce qu’il ne reste plus rien.
6. **Désabonnement.** Proposé après chaque lot vérifié. Un essai à blanc passe d’abord et avertit
   qu’un désabonnement ne peut pas être annulé. L’envoi est facultatif et confirmé au préalable ;
   **Non, merci** l’ignore. Les liens manuels s’affichent uniquement sous forme de texte. Sur
   Outlook (Graph), le désabonnement par e-mail est désactivé.
7. **Fin.** Règles pour les nouveaux messages : un export XML Gmail ou un fichier Sieve (Fastmail,
   Proton, personnalisé) ; Outlook, Yahoo et iCloud reçoivent des étapes manuelles. La clôture
   affiche une ligne d’annulation par lot et vous rappelle de supprimer le mot de passe
   d’application ou l’accès Microsoft.

Au prochain démarrage, l’app reprend à la bonne étape grâce à `status --json` de la CLI. Les erreurs
de la CLI s’affichent sous forme de messages clairs en anglais ou en espagnol. Sur Microsoft 365, un
blocage de consentement affiche un message à transmettre à l’informatique, avec l’ID de l’app.

## Feedback

Les retours sont **facultatifs et manuels**. Ouvrez-les avec le bouton **Feedback** dans l’en-tête de
l’app ou utilisez le [formulaire du site](https://cleanyourmail.org/#feedback). Aucune donnée de
retour n’est collectée en arrière-plan, et le formulaire n’envoie rien tant que vous n’avez pas
cliqué sur **Envoyer** et accepté la ligne de consentement. La seule requête réseau automatique est
la vérification des mises à jour décrite plus haut.

- L’app préremplit une **liste de vérification modifiable** avec les versions de l’app et du
  sidecar, la version de Windows, le nom du fournisseur, le mode dossier/archivage, les catégories
  sélectionnées et la langue.
- Modifiez ou supprimez ce que vous ne voulez pas partager. **N’incluez pas** de mots de passe,
  jetons, adresses e-mail, objets d’e-mail, ID de message ni chemins de fichier dans le message ou la
  liste.
- Le champ de contact facultatif est le seul endroit où laisser un pseudo Discord, un nom
  d’utilisateur GitHub ou une adresse e-mail. Il n’est jamais obligatoire.
- La requête part vers un Worker Cloudflare (`cleanyourmail-feedback`), qui la valide et la transmet
  à un canal Discord privé. Le webhook Discord est un secret Cloudflare et n’est jamais livré avec
  l’app ni le site.
- **Aucun compte, aucune télémétrie, aucune analytique ni rapport de plantage.** Le Worker ne stocke
  aucun corps de message et applique une limite de débit à court terme basée sur une IP salée.

<a id="provider-status"></a>

## État des fournisseurs

| Fournisseur | Parcours dans l’app | État |
|---|---|---|
| Gmail | Mot de passe d’application + 2FA | OK, validé avec la CLI 2.0.1 |
| Outlook.com / Hotmail | Connexion Microsoft (Graph) | fonctionne ; le désabonnement par e-mail est désactivé |
| Microsoft 365 | Connexion Microsoft (Graph) | conditionnel : peut fonctionner si votre organisation l’autorise ; non validé en conditions réelles |
| Yahoo, iCloud | Mot de passe d’application | documenté, non validé en conditions réelles |
| Fastmail | Mot de passe d’application | documenté, sans smoke test |
| Proton Bridge | Mot de passe Bridge | documenté, sans smoke test |
| IMAP personnalisé | Hôte ; port fixe 993 avec TLS | documenté, sans smoke test |

L’app rapporte ces états honnêtement. Elle ne prétend pas que Microsoft 365, Yahoo ou iCloud soient
validés.

## Modèle de sécurité

- **Local par défaut, sauf retours facultatifs.** Aucun compte, cloud, télémétrie ni accès au corps
  des messages. L’app fait deux requêtes elle-même : la consultation publique des versions GitHub
  (version et IP seulement ; au plus toutes les six heures ou via **Updates**) et le POST de retour
  après Envoyer et consentement. L’accès réseau au mail appartient au sidecar.
- **Mises à jour vérifiées.** L’installateur est téléchargé en HTTPS depuis la version GitHub, vérifié
  avec le SHA-256 publié et exécuté seulement après une confirmation. L’installateur 0.7.0 n’est pas
  signé, donc SmartScreen peut avertir ; le SHA-256 prouve l’intégrité, pas l’auteur.
- **CLI uniquement.** L’app ne peut pas ajouter des capacités que la CLI n’a pas.
- **Aucun secret dans argv.** Les mots de passe d’application sont écrits dans le `password_file` de
  la CLI ; l’app ne les passe jamais en arguments de ligne de commande.
- **Aucun secret au repos dans les réglages de l’app.** Les secrets n’entrent jamais dans QSettings,
  les logs, les boîtes d’erreur ni la sortie des tests.
- **Relire d’abord.** Aucune écriture sans un plan relu ; l’annulation reste à un clic.
- **Aucune suppression définitive.** Les déplacements et archivages sont réversibles.
- **Le désabonnement est facultatif et confirmé.** Après un lot vérifié, l’app fait d’abord un essai
  à blanc et avertit que le désabonnement ne peut pas être annulé. Rien n’est envoyé sans votre
  confirmation, et **Non, merci** l’ignore.
- **Anglais et espagnol de premier ordre.** Chaque chaîne vit dans `i18n/*.json`.

Voir [SECURITY.md](SECURITY.md) pour savoir comment signaler une vulnérabilité.

## Structure du projet

| Chemin | Ce que c’est |
|---|---|
| `src/cleanyourmail_app/` | Paquet de l’app native. |
| `src/cleanyourmail_app/version.py` | Source unique de la version de l’app. |
| `src/cleanyourmail_app/__main__.py` | Point d’entrée de `python -m cleanyourmail_app`. |
| `src/cleanyourmail_app/app.py` | Construit les services locaux et ouvre l’assistant. |
| `src/cleanyourmail_app/ui/` | Fenêtre, pages, widgets, thème et ressources PySide6. |
| `src/cleanyourmail_app/domain/` | Catalogue de fournisseurs, réglages, préférences et modèles de plan. |
| `src/cleanyourmail_app/services/` | Client sidecar (`cli.py`), configuration (`config.py`), secrets (`secrets.py`), OAuth (`oauth.py`) et réglages (`settings.py`). |
| `src/cleanyourmail_app/i18n/` | Chaînes en anglais et en espagnol. |
| `scripts/` | Builds du sidecar et de l’app, et smoke test de l’installateur. |
| `packaging/` | Script Inno Setup et icônes. |
| `tests/` | Suite pytest et pytest-qt avec fixtures de CLI factice. |
| `docs/superpowers/specs/` | Docs de conception (app 0.3.0, retours 0.4.0). |
| `docs/superpowers/plans/` | Plan d’implémentation tâche par tâche. |

## Liens

- Versions publiées de l’app : <https://github.com/jparedesDS/cleanyourmail-app/releases/latest>
- Skill et CLI : <https://github.com/jparedesDS/cleanyourmail>
- Site : <https://cleanyourmail.org/>
- Modèle de sécurité : <https://github.com/jparedesDS/cleanyourmail/blob/master/docs/SAFETY.md>

## ❤️ Soutenir

Si ce projet vous est utile, vous pouvez soutenir mon travail sur Ko-fi ou Buy Me a Coffee ☕

<a href="https://ko-fi.com/jparedesds" target="_blank"><img src="https://storage.ko-fi.com/cdn/kofi2.png?v=6" alt="Support me on Ko-fi" width="222"/></a> <a href="https://buymeacoffee.com/jparedesds" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" width="200"/></a>

## Licence

MIT. Voir [LICENSE](LICENSE).

---

<div align="center">
  <sub>Built and maintained by <a href="https://jparedesds.com/">jparedesDS.com</a> · <a href="https://huggingface.co/jparedesDS">Hugging Face</a> · <a href="https://github.com/jparedesDS">GitHub</a></sub>
</div>
