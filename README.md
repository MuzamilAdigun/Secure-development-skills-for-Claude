# secure-by-design

*[Français plus bas](#français)*

A Claude Code plugin that makes Claude design the security of a change before writing it, then prove the controls exist before calling it done.

Without guidance, Claude already applies most secure-coding controls when a task is clearly specified. What it skips is the design step: no threat model, no stop before a sensitive change, and controls dropped when someone says "it's just a prototype". This plugin adds that discipline.

## What Claude does with the plugin

1. **Classifies the risk** of the task: sensitive (authentication, personal data, payments, secrets, a new exposed endpoint, permissions) or standard.
2. **Reads the rules** for the domain it is about to touch.
3. **Writes a short threat model.** On a sensitive task it stops there and waits for your approval; on a standard task it shows a few lines and continues.
4. **Writes the code following the rules.** A control that is declined or cannot be applied is marked `TODO-SECURITY` in the code, at the line, never only mentioned in the answer.
5. **Verifies** that each planned control is in the code and, for sensitive tasks, writes negative security tests.
6. **Reports**: controls in place, residual risks, what was not done.
7. **Recommends a deeper audit** after a sensitive task or before a release.

Documentation edits, renames and formatting skip the workflow in one line.

## What is inside

| File | Content |
|---|---|
| `skills/secure-by-design/SKILL.md` | The workflow, twelve non-negotiable rules, and the excuses it refuses |
| `references/domains/api-backend.md` | APIs and backend services |
| `references/domains/frontend-web.md` | Browser-side code |
| `references/domains/mobile.md` | iOS, Android, React Native |
| `references/domains/infra-cicd.md` | Containers, Kubernetes, Terraform, CI/CD pipelines |
| `references/compliance/gdpr.md`, `pci-dss.md`, `iso27001-soc2.md` | Read only when the task falls under that regime |
| `references/compliance/mapping.md` | Each rule and the framework entries it implements |
| `references/compliance/sources.md` | Framework editions and official sources |

Every rule has the same shape: the rule, a vulnerable example, the fixed example, and the test that proves it holds.

Rules are tagged with OWASP Top 10:2025, OWASP API Security Top 10 2023, OWASP ASVS 5.0.0, OWASP MASVS v2.1.0, CWE Top 25 2025 and NIST SSDF v1.1. Identifiers were copied from the publishers' pages, not from memory. GDPR articles were read on EUR-Lex. PCI DSS and ISO 27001/SOC 2 are covered by theme, without requirement numbers, because their texts could not be read from the publishers.

## Install

From a marketplace repository (Claude Code 2.1.275 or later):

```
/plugin install secure-by-design --marketplace <owner>/<repo>
```

From a local clone:

```bash
claude plugin marketplace add /path/to/this/repository
```

```bash
claude plugin install secure-by-design@secure-by-design
```

### Let Claude read the rule files

The rule files live in the plugin's directory, outside your project, and Claude Code asks before reading files outside the project. Without a permission rule:

- in an interactive session, Claude asks before reading a rule file;
- in a non-interactive run (`claude -p`), the read is refused, and Claude says so and works from the twelve core rules only.

To avoid both, allow reads of the plugin's `skills` directory in `~/.claude/settings.json`, using its absolute path with a leading double slash. Installed plugins are stored under `~/.claude/plugins/cache/`:

```json
{
  "permissions": {
    "allow": ["Read(//<your home directory>/.claude/plugins/cache/secure-by-design/**)"]
  }
}
```

The skill does not grant itself this permission: a skill that pre-approves its own tools must be approved before it runs, and in a non-interactive run it then does not run at all.

A session-start hook reminds Claude to invoke the skill before writing code. To use the skill without the plugin, copy `skills/secure-by-design/` and add the block in [docs/claude-md-snippet.md](docs/claude-md-snippet.md) to your `CLAUDE.md`.

## Limits

- This is guidance, not a guarantee. Claude can still make mistakes; the plugin lowers their number, it does not remove them.
- It does not replace a security review. Pair it with a tool that checks code after it is written, such as the official `security-guidance` plugin, and with an independent audit before release.
- It does not make an organization compliant with any framework. The tags show which entries a rule supports.
- The hook is a Bash script: macOS, Linux, or Git Bash on Windows.
- Examples are in a few common languages (JavaScript, Swift, Kotlin, Terraform, YAML); Claude transposes them to your stack.

## Develop and test

```bash
python3 tests/test_lint_rules.py
```

```bash
python3 tests/lint_rules.py
```

```bash
tests/test_session_start.sh
```

```bash
python3 scripts/build_mapping.py --check
```

```bash
claude plugin validate .
```

`claude plugin eval .` runs the eleven cases in `evals/` with and without the plugin and reports the difference. It starts real agent runs on your account, so set `--max-cost-usd`.

## License

MIT. See [LICENSE](LICENSE).

---

## Français

Un plugin Claude Code qui fait concevoir à Claude la sécurité d'un changement avant de l'écrire, puis prouver que les contrôles existent avant de déclarer le travail terminé.

Sans consigne, Claude applique déjà la plupart des contrôles de développement sécurisé quand la demande est claire. Ce qu'il saute, c'est la conception : pas de modèle de menaces, pas d'arrêt avant un changement sensible, et des contrôles abandonnés dès qu'on lui dit « c'est juste un prototype ». Ce plugin ajoute cette discipline.

### Ce que fait Claude avec le plugin

1. **Il qualifie le risque** de la tâche : sensible (authentification, données personnelles, paiement, secrets, nouvel endpoint exposé, permissions) ou standard.
2. **Il lit les règles** du domaine qu'il va toucher.
3. **Il rédige un court modèle de menaces.** Sur une tâche sensible il s'arrête là et attend votre accord ; sur une tâche standard il affiche quelques lignes et continue.
4. **Il écrit le code en suivant les règles.** Un contrôle refusé ou inapplicable est marqué `TODO-SECURITY` dans le code, à la ligne concernée, jamais seulement mentionné dans la réponse.
5. **Il vérifie** que chaque contrôle prévu est dans le code et, pour une tâche sensible, écrit des tests de sécurité négatifs.
6. **Il rend compte** : contrôles en place, risques résiduels, ce qui n'a pas été fait.
7. **Il recommande un audit approfondi** après une tâche sensible ou avant une mise en production.

Les modifications de documentation, les renommages et le formatage sont écartés du déroulé en une ligne.

### Contenu

| Fichier | Contenu |
|---|---|
| `skills/secure-by-design/SKILL.md` | Le déroulé, douze règles non négociables et les excuses refusées |
| `references/domains/api-backend.md` | API et services backend |
| `references/domains/frontend-web.md` | Code côté navigateur |
| `references/domains/mobile.md` | iOS, Android, React Native |
| `references/domains/infra-cicd.md` | Conteneurs, Kubernetes, Terraform, pipelines CI/CD |
| `references/compliance/gdpr.md`, `pci-dss.md`, `iso27001-soc2.md` | Lus seulement quand la tâche relève de ce régime |
| `references/compliance/mapping.md` | Chaque règle et les entrées de référentiel qu'elle met en œuvre |
| `references/compliance/sources.md` | Éditions des référentiels et sources officielles |

Toutes les règles ont la même forme : la règle, un exemple vulnérable, l'exemple corrigé, et le test qui prouve qu'elle tient. Le contenu du skill est en anglais ; Claude répond dans votre langue.

Les règles sont étiquetées avec l'OWASP Top 10:2025, l'OWASP API Security Top 10 2023, l'OWASP ASVS 5.0.0, l'OWASP MASVS v2.1.0, le CWE Top 25 2025 et le NIST SSDF v1.1. Les identifiants ont été relevés sur les pages des éditeurs, pas cités de mémoire. Les articles du RGPD ont été lus sur EUR-Lex. PCI DSS et ISO 27001/SOC 2 sont traités par thème, sans numéro d'exigence, leurs textes n'ayant pas pu être lus chez les éditeurs.

### Installation

Depuis un dépôt marketplace (Claude Code 2.1.275 ou plus récent) :

```
/plugin install secure-by-design --marketplace <owner>/<repo>
```

Depuis un clone local :

```bash
claude plugin marketplace add /chemin/vers/ce/depot
```

```bash
claude plugin install secure-by-design@secure-by-design
```

#### Autoriser Claude à lire les fichiers de règles

Les fichiers de règles se trouvent dans le dossier du plugin, hors de votre projet, et Claude Code demande une autorisation avant de lire un fichier hors du projet. Sans règle de permission :

- en session interactive, Claude demande avant de lire un fichier de règles ;
- en exécution non interactive (`claude -p`), la lecture est refusée ; Claude le signale et travaille avec les douze règles de base seulement.

Pour éviter les deux, autorisez la lecture du dossier `skills` du plugin dans `~/.claude/settings.json`, avec son chemin absolu précédé d'une double barre oblique. Les plugins installés sont rangés sous `~/.claude/plugins/cache/` :

```json
{
  "permissions": {
    "allow": ["Read(//<votre dossier personnel>/.claude/plugins/cache/secure-by-design/**)"]
  }
}
```

Le skill ne s'accorde pas lui-même cette permission : un skill qui pré-approuve ses propres outils doit être approuvé avant de s'exécuter, et en exécution non interactive il ne s'exécute alors plus du tout.

Un hook de début de session rappelle à Claude d'invoquer le skill avant d'écrire du code. Pour utiliser le skill sans le plugin, copiez `skills/secure-by-design/` et ajoutez à votre `CLAUDE.md` le bloc de [docs/claude-md-snippet.md](docs/claude-md-snippet.md).

### Limites

- C'est de la consigne, pas une garantie. Claude peut encore se tromper ; le plugin réduit les erreurs, il ne les supprime pas.
- Il ne remplace pas une revue de sécurité. Associez-le à un outil qui contrôle le code après écriture, comme le plugin officiel `security-guidance`, et à un audit indépendant avant mise en production.
- Il ne rend aucune organisation conforme à un référentiel. Les étiquettes indiquent quelles entrées une règle soutient.
- Le hook est un script Bash : macOS, Linux, ou Git Bash sous Windows.
- Les exemples sont écrits dans quelques langages courants ; Claude les transpose à votre stack.

### Développer et tester

Les commandes sont celles de la section anglaise « Develop and test ». `claude plugin eval .` lance de vraies exécutions d'agents sur votre compte : fixez `--max-cost-usd`.

### Licence

MIT. Voir [LICENSE](LICENSE).
