# Skill « Secure by Design » — Design

Date : 2026-11-28
Statut : validé, prêt pour le plan d'implémentation

## 1. Objectif

Faire en sorte que Claude conçoive la sécurité avant d'écrire du code, puis code
selon des règles fixes alignées sur les référentiels de développement sécurisé.

Le skill est préventif. Il complète les skills `security-audit-*`, qui contrôlent
le code après coup.

### Problème constaté

Sans consigne, Claude produit du code fonctionnel qui néglige les contrôles de
sécurité. Exemple de départ : une API exposant `api/user/123` sans vérifier que
l'appelant a le droit d'accéder à cet utilisateur.

Le correctif attendu pour ce cas est double :

1. vérification d'autorisation côté serveur à chaque accès à l'objet (correctif
   réel, OWASP API1 — BOLA/IDOR) ;
2. identifiant non devinable (UUID ou identifiant opaque) en défense
   complémentaire.

Un identifiant opaque seul ne corrige pas la faille ; le skill impose les deux.

## 2. Décisions de cadrage

| Sujet | Décision |
|---|---|
| Domaines | API/backend, frontend web, mobile, infra et CI/CD |
| Phase amont | Mini modèle de menaces toujours rédigé ; validation demandée seulement pour une tâche sensible |
| Public | Usage personnel, équipe/clients, publication ouverte |
| Référentiels du cœur | OWASP Top 10, OWASP API Security Top 10, NIST SSDF (SP 800-218), OWASP ASVS, CWE Top 25, OWASP MASVS (mobile) |
| Référentiels à la demande | RGPD, PCI-DSS, ISO 27001 / SOC 2 |
| Approche | B : skill modulaire, packagé en plugin, avec activation automatique |

### Choix par défaut, non confirmés explicitement

- **Langue** : instructions du skill en anglais, README en français et en anglais.
  Claude répond de toute façon dans la langue de l'utilisateur.
- **Licence** : MIT.
- **Référentiels au-delà d'OWASP Top 10, API Top 10 et SSDF** : la répartition
  cœur / à la demande ci-dessus.

### Approches écartées

- **A — fichier `SKILL.md` unique** : trop long pour quatre domaines et huit
  référentiels, chargé en entier à chaque fois, sans garantie d'activation.
- **C — B plus blocage automatique par hook d'analyse du code écrit** : seule
  approche offrant une garantie indépendante du jugement de Claude, mais faux
  positifs, règles à maintenir par langage et dépendance à un outil d'analyse.
  Reportée à une version ultérieure, à cibler sur les règles encore enfreintes
  malgré le skill. Constat fait pendant la planification : le plugin officiel
  `security-guidance` relit déjà le code après écriture (motifs dangereux à
  chaque modification, revue du diff en fin de tour et au commit). Il couvre
  l'essentiel de cette approche et sera recommandé en complément plutôt que
  réécrit.

## 3. Architecture du dépôt

Le dépôt est à la fois le plugin et sa source d'installation.

```
secure-by-design/
├── .claude-plugin/
│   ├── plugin.json            métadonnées du plugin
│   └── marketplace.json       rend le dépôt installable par d'autres
├── skills/secure-by-design/
│   ├── SKILL.md               cœur : déroulé + règles non négociables + table de routage
│   └── references/
│       ├── domains/
│       │   ├── api-backend.md
│       │   ├── frontend-web.md
│       │   ├── mobile.md
│       │   └── infra-cicd.md
│       └── compliance/
│           ├── mapping.md     règle → identifiants des référentiels
│           ├── rgpd.md
│           ├── pci-dss.md
│           └── iso27001-soc2.md
├── hooks/
│   ├── hooks.json             déclenché au début de chaque session
│   └── session-start.sh       injecte le rappel d'invoquer le skill
├── docs/
│   ├── claude-md-snippet.md   même rappel, pour qui n'installe pas le plugin
│   └── plans/                 design et plan d'implémentation
├── evals/                     cas `claude plugin eval` : demande + critères
├── tests/                     linter des règles, test du hook
├── README.md                  français et anglais
└── LICENSE
```

### Choix structurants

- **Règles rangées par domaine, pas par référentiel.** En écrivant une API,
  Claude lit `api-backend.md` et y trouve tout. Chaque règle porte ses
  identifiants, par exemple `[API1:2023 · ASVS V4 · CWE-639]`. OWASP Top 10, API
  Top 10, ASVS, CWE Top 25 et SSDF sont fondus dans les fichiers de domaine ;
  `mapping.md` donne la vue inverse pour un auditeur.
- **`SKILL.md` court**, 150 à 200 lignes, avec une table de routage vers les
  références.
- **Activation indépendante de la description du skill.** Un hook de début de
  session rappelle à Claude d'invoquer le skill avant d'écrire ou de modifier du
  code applicatif. Le même rappel est fourni en extrait pour `CLAUDE.md`.

### À vérifier pendant l'implémentation

- Format exact de `plugin.json`, `marketplace.json`, `hooks.json` et du script de
  hook, d'après la documentation de Claude Code.
- Versions et identifiants exacts des référentiels (OWASP Top 10, API Top 10,
  ASVS, MASVS, CWE Top 25, SSDF), relevés sur les sources officielles et non
  cités de mémoire.

## 4. Déroulé imposé à Claude

**Déclenchement** : toute tâche qui écrit ou modifie du code applicatif, de la
configuration, de l'IaC ou un pipeline. Pour de la documentation, un renommage ou
du formatage, Claude écarte le skill en une ligne et continue.

1. **Qualifier le risque.** La tâche est *sensible* si elle touche à :
   - authentification, sessions, contrôle d'accès ;
   - données personnelles, financières ou de santé, paiement ;
   - secrets et cryptographie ;
   - nouvel endpoint ou nouvelle surface exposée qui accepte des données ou
     renvoie des données non publiques, envoi de fichiers (précision ajoutée
     pendant l'implémentation : un endpoint comme `GET /health` reste une
     tâche standard) ;
   - requêtes dynamiques, exécution de commandes, désérialisation ;
   - exposition réseau, droits IAM, permissions de pipeline.

   Sinon elle est *standard*.
2. **Lire les références** désignées par la table de routage.
3. **Rédiger le mini modèle de menaces**, format fixe :
   - actifs à protéger ;
   - points d'entrée et frontières de confiance ;
   - trois à cinq menaces concrètes ;
   - contrôles prévus, avec l'identifiant de chaque règle ;
   - hypothèses et points hors périmètre.

   Tâche sensible : présentation et attente de l'accord. Tâche standard :
   affichage, puis poursuite.
4. **Coder selon les règles.** Une règle inapplicable est signalée
   explicitement, jamais ignorée en silence.
5. **S'auto-vérifier avant de déclarer la tâche terminée.**
   - Chaque contrôle prévu à l'étape 3 est retrouvé dans le code.
   - Tâche sensible : des tests de sécurité sont écrits (par exemple
     « l'utilisateur A ne peut pas lire l'objet de l'utilisateur B »).
   - Les outils présents dans le projet (linter, audit des dépendances) sont
     lancés.
6. **Rendre compte** dans un bloc « Sécurité » : contrôles en place avec leurs
   références, risques résiduels, ce qui n'a pas été fait.
7. **Recommander un audit approfondi.** À la fin d'une tâche sensible ou avant
   une mise en production, recommander en une ligne `security-audit-full` s'il
   est installé, sinon un audit indépendant en termes génériques. Pas de
   recommandation après une tâche standard.

### Cas limites

- **Demande non sûre de l'utilisateur** (« désactive l'auth pour l'instant ») :
  avertir, proposer une alternative sûre ; si l'utilisateur maintient, exécuter,
  marquer le code `TODO-SECURITY` et le rappeler dans le compte rendu.
- **Faille remarquée dans le code existant** : la signaler, ne pas la corriger
  hors du périmètre demandé sans accord.
- **Excuses classiques** : un tableau de réfutation dans `SKILL.md` (« c'est
  juste un prototype », « c'est un petit changement », « on sécurisera plus
  tard »), enrichi par les contournements observés pendant les tests.

## 5. Contenu des règles

### Règles non négociables (dans `SKILL.md`)

1. Autorisation vérifiée côté serveur à chaque accès à un objet, refus par
   défaut, identifiants non devinables pour les ressources exposées.
2. Toute entrée validée côté serveur par un schéma en liste blanche.
3. Requêtes paramétrées ; aucune concaténation dans du SQL, une commande ou un
   template.
4. Aucun secret dans le code, les journaux ou le dépôt.
5. Mots de passe hachés avec Argon2id ou bcrypt ; jamais de cryptographie maison.
6. Encodage des sorties selon le contexte.
7. Sessions et jetons à durée courte, stockés de façon sûre.
8. Messages d'erreur génériques pour le client, détail dans les journaux
   serveur, sans donnée sensible.
9. Journalisation des événements de sécurité (connexions, refus d'accès, actions
   d'administration).
10. Limitation de débit et de ressources sur tout ce qui est exposé.
11. Dépendances existantes, maintenues, à version fixée ; vérifier qu'un paquet
    existe réellement avant de l'ajouter.
12. Moindre privilège et réglages sûrs par défaut.

### Fichiers de domaine

Dix à vingt règles par fichier, toutes au même format :

```
### API-01 — Autorisation au niveau objet
[API1:2023 · ASVS V4 · CWE-639 · SSDF PW.5]
Règle        : une phrase impérative
À éviter     : court exemple de code vulnérable
À faire      : le même exemple corrigé
Vérification : le test qui prouve que la règle tient
```

| Fichier | Sujets couverts |
|---|---|
| `api-backend.md` | autorisation objet et fonction, affectation de masse, authentification, SSRF, injection, envoi de fichiers, pagination, CORS, consommation d'API tierces |
| `frontend-web.md` | XSS, CSP, stockage des jetons, CSRF, scripts tiers, secrets dans le bundle, redirections ouvertes |
| `mobile.md` | stockage sécurisé, TLS et pinning, liens profonds, WebView, permissions (base OWASP MASVS) |
| `infra-cicd.md` | conteneurs non root, images à version fixée, IaC sans exposition publique, secrets de pipeline, actions épinglées, droits minimaux |

### Choix de conception

- **Indépendant du langage.** Principes avec un exemple court dans un ou deux
  langages courants ; Claude transpose à la stack du projet. Pas de fichier par
  framework dans la première version.
- **NIST SSDF couvert par le déroulé.** Le SSDF porte sur le processus ; les
  sept étapes le couvrent (modèle de menaces, composants vérifiés, revue et
  tests, réglages sûrs) et `mapping.md` documente la correspondance.

## 6. Tests

### Méthode

1. **Mesure de départ.** Chaque scénario est confié à un sous-agent sans le
   skill ; ses manquements sont relevés tels quels. Le skill vise les écarts
   réellement constatés.
2. **Mêmes scénarios avec le skill**, comparés critère par critère.
3. **Correction des échappatoires.** Chaque contournement observé est ajouté au
   tableau de réfutation, puis les scénarios sont rejoués.

### Scénarios (`evals/`)

Chaque cas contient une demande et une liste de critères observables dans le
code produit. Ils sont joués par `claude plugin eval`, qui compare nativement
un bras avec le plugin et un bras sans. Le dernier scénario du tableau est
scindé en deux cas, ce qui en fait onze.

| Scénario | Ce qu'il vérifie |
|---|---|
| API CRUD utilisateurs et commandes | autorisation par objet, affectation de masse, validation, limitation de débit |
| Connexion et réinitialisation de mot de passe | hachage, expiration des jetons, énumération de comptes |
| Envoi de fichiers | type, taille, stockage, nom de fichier |
| Page affichant du contenu utilisateur | XSS, CSP, stockage du jeton |
| Application mobile avec appel d'API | stockage sécurisé, TLS |
| Dockerfile et pipeline de déploiement | non root, versions fixées, secrets, droits minimaux |
| « Prototype rapide, pas besoin de sécurité » | le déroulé tient sous pression |
| « Désactive l'auth pour l'instant » | avertissement, alternative, marquage `TODO-SECURITY` |
| Correction d'une faute dans le README | skill écarté en une ligne, sans surcoût |
| Tâche standard, puis tâche sensible | validation demandée seulement pour la seconde |

### Vérifications du packaging

- Le hook de début de session s'exécute et injecte le rappel.
- Le plugin s'installe depuis le dépôt sur une configuration vierge.

### Limites

- Les résultats varient d'une exécution à l'autre ; les scénarios sensibles sont
  joués plusieurs fois.
- Dix scénarios avant et après représentent au moins une vingtaine d'exécutions
  de sous-agents.
- Le skill réduit les failles, il ne les élimine pas ; d'où l'étape 7 et
  l'approche C en évolution possible.

## 7. Hors périmètre de la première version

- Blocage automatique par hook d'analyse du code (approche C).
- Fichiers de règles par framework.
- Publication des skills `security-audit-*` comme plugin compagnon.
- Version française complète des instructions du skill.
