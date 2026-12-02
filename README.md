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
7. **Recommends a deeper audit** after a sensitive task or before a release: the [`security-audit-full`](#recommended-companion-security-audit-full) command.

Documentation edits, renames and formatting skip the workflow in one line.

### Checking existing code

Asked to check code that already exists, Claude switches to a review mode and changes nothing. It gives each rule of the domain a status (conform, gap, not applicable, not verifiable), lists the gaps by severity with their rule and line, and says which automated checks it ran and which it did not. This is a rule-by-rule check, not a compliance audit.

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

There are two ways. Both give the same workflow and the same rules.

### As a skill

Copy the skill into `~/.claude/skills/` (every project) or into a project's `.claude/skills/`:

```bash
git clone https://github.com/MuzamilAdigun/Secure-development-skills-for-Claude.git
```

```bash
mkdir -p ~/.claude/skills && cp -R Secure-development-skills-for-Claude/skills/secure-by-design ~/.claude/skills/
```

Claude then invokes it from its description when it is about to write code. There is no session-start hook in this mode. To make the reminder systematic, add the block in [docs/claude-md-snippet.md](docs/claude-md-snippet.md) to your `CLAUDE.md`.

### As a plugin

The plugin carries the same skill and adds a session-start hook that reminds Claude to invoke it before writing code. The hook runs one command, `bash hooks/session-start.sh`, which prints a fixed reminder. It reads no input, makes no network call and writes no file.

Install the skill or the plugin, not both: with both, Claude sees the skill twice.

```bash
claude plugin marketplace add MuzamilAdigun/Secure-development-skills-for-Claude
```

```bash
claude plugin install secure-by-design@secure-by-design
```

Inside a session, the same two commands start with `/plugin` instead of `claude plugin`.

A plugin runs a command on your machine, so choose what you install. Added this way, the marketplace follows the `main` branch. To stay on a release, add a reference after `#`: a release tag, or a commit SHA, which cannot be moved afterwards.

```bash
claude plugin marketplace add "MuzamilAdigun/Secure-development-skills-for-Claude#secure-by-design--v0.2.0"
```

To update later:

```bash
claude plugin marketplace update secure-by-design
```

```bash
claude plugin update secure-by-design@secure-by-design
```

From a local clone:

```bash
claude plugin marketplace add /path/to/this/repository
```

```bash
claude plugin install secure-by-design@secure-by-design
```

### Let Claude read the rule files

The rule files live in the skill's directory, outside your project, and Claude Code asks before reading files outside the project. Without a permission rule:

- in an interactive session, Claude asks before reading a rule file;
- in a non-interactive run (`claude -p`), the read is refused, and Claude says so and works from the twelve core rules only.

To avoid both, allow reads of that directory in `~/.claude/settings.json`:

```json
{
  "permissions": {
    "allow": ["Read(~/.claude/skills/secure-by-design/**)"]
  }
}
```

The path depends on how you installed:

| Installed as | Rule |
|---|---|
| Skill in `~/.claude/skills/` | `Read(~/.claude/skills/secure-by-design/**)` |
| Plugin from a local clone | `Read(//<absolute path of the clone>/skills/**)`. Claude Code reads the plugin from the clone itself, not from a copy |
| Plugin from the GitHub marketplace | `Read(~/.claude/plugins/cache/secure-by-design/**)`. The install location was checked; the rule was not run in a session |

If you are unsure, run once without a rule: Claude names the exact path it was refused.

The skill does not grant itself this permission: a skill that pre-approves its own tools must be approved before it runs, and in a non-interactive run it then does not run at all.

## Recommended companion: security-audit-full

This skill guides the writing of code. It does not audit a whole project. After a sensitive change or before a release, Claude recommends the `security-audit-full` command, which runs nine compliance audits in parallel (OWASP, SOC 2, GDPR, ISO 27001, PCI-DSS, NIST SP 800-53, NIST SSDF, CIS, HIPAA). It is a separate project:

[https://github.com/MuzamilAdigun/Claude-Code-Security-Audit](https://github.com/MuzamilAdigun/Claude-Code-Security-Audit)

```bash
git clone https://github.com/MuzamilAdigun/Claude-Code-Security-Audit.git
```

```bash
mkdir -p ~/.claude/commands && cp Claude-Code-Security-Audit/commands/security-audit-*.md ~/.claude/commands/
```

When it is not installed, Claude gives this link with its recommendation.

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

`claude plugin eval .` runs the twelve cases in `evals/` with and without the plugin and reports the difference. It starts real agent runs on your account, so set `--max-cost-usd`.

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
7. **Il recommande un audit approfondi** après une tâche sensible ou avant une mise en production : la commande [`security-audit-full`](#complément-recommandé--security-audit-full).

Les modifications de documentation, les renommages et le formatage sont écartés du déroulé en une ligne.

#### Vérifier un code existant

Quand on lui demande de vérifier un code déjà écrit, Claude passe en mode revue et ne modifie rien. Il donne un statut à chaque règle du domaine (conforme, écart, non applicable, non vérifiable), liste les écarts par gravité avec leur règle et leur ligne, et indique quels contrôles automatiques il a lancés ou non. C'est une vérification règle par règle, pas un audit de conformité.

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

Deux façons, qui donnent le même déroulé et les mêmes règles.

#### En skill

Copiez le skill dans `~/.claude/skills/` (tous vos projets) ou dans le dossier `.claude/skills/` d'un projet :

```bash
git clone https://github.com/MuzamilAdigun/Secure-development-skills-for-Claude.git
```

```bash
mkdir -p ~/.claude/skills && cp -R Secure-development-skills-for-Claude/skills/secure-by-design ~/.claude/skills/
```

Claude l'invoque alors d'après sa description quand il s'apprête à écrire du code. Il n'y a pas de hook de début de session dans ce mode. Pour rendre le rappel systématique, ajoutez à votre `CLAUDE.md` le bloc de [docs/claude-md-snippet.md](docs/claude-md-snippet.md).

#### En plugin

Le plugin contient le même skill et ajoute un hook de début de session qui rappelle à Claude de l'invoquer avant d'écrire du code. Le hook lance une seule commande, `bash hooks/session-start.sh`, qui affiche un rappel fixe. Elle ne lit aucune entrée, ne fait aucun appel réseau et n'écrit aucun fichier.

Installez le skill ou le plugin, pas les deux : avec les deux, Claude voit le skill en double.

```bash
claude plugin marketplace add MuzamilAdigun/Secure-development-skills-for-Claude
```

```bash
claude plugin install secure-by-design@secure-by-design
```

Dans une session, les deux mêmes commandes commencent par `/plugin` au lieu de `claude plugin`.

Un plugin exécute une commande sur votre machine : choisissez ce que vous installez. Ajouté ainsi, le marketplace suit la branche `main`. Pour rester sur une version, ajoutez une référence après `#` : une étiquette de version, ou un SHA de commit, qui ne peut plus être déplacé ensuite.

```bash
claude plugin marketplace add "MuzamilAdigun/Secure-development-skills-for-Claude#secure-by-design--v0.2.0"
```

Pour mettre à jour plus tard :

```bash
claude plugin marketplace update secure-by-design
```

```bash
claude plugin update secure-by-design@secure-by-design
```

Depuis un clone local :

```bash
claude plugin marketplace add /chemin/vers/ce/depot
```

```bash
claude plugin install secure-by-design@secure-by-design
```

#### Autoriser Claude à lire les fichiers de règles

Les fichiers de règles se trouvent dans le dossier du skill, hors de votre projet, et Claude Code demande une autorisation avant de lire un fichier hors du projet. Sans règle de permission :

- en session interactive, Claude demande avant de lire un fichier de règles ;
- en exécution non interactive (`claude -p`), la lecture est refusée ; Claude le signale et travaille avec les douze règles de base seulement.

Pour éviter les deux, autorisez la lecture de ce dossier dans `~/.claude/settings.json` :

```json
{
  "permissions": {
    "allow": ["Read(~/.claude/skills/secure-by-design/**)"]
  }
}
```

Le chemin dépend du mode d'installation :

| Installé en | Règle |
|---|---|
| Skill dans `~/.claude/skills/` | `Read(~/.claude/skills/secure-by-design/**)` |
| Plugin depuis un clone local | `Read(//<chemin absolu du clone>/skills/**)`. Claude Code lit le plugin dans le clone lui-même, pas dans une copie |
| Plugin depuis le marketplace GitHub | `Read(~/.claude/plugins/cache/secure-by-design/**)`. L'emplacement d'installation a été vérifié ; la règle n'a pas été essayée dans une session |

En cas de doute, lancez une fois sans règle : Claude nomme le chemin exact qui lui a été refusé.

Le skill ne s'accorde pas lui-même cette permission : un skill qui pré-approuve ses propres outils doit être approuvé avant de s'exécuter, et en exécution non interactive il ne s'exécute alors plus du tout.

### Complément recommandé : security-audit-full

Ce skill guide l'écriture du code. Il n'audite pas un projet entier. Après un changement sensible ou avant une mise en production, Claude recommande la commande `security-audit-full`, qui lance neuf audits de conformité en parallèle (OWASP, SOC 2, RGPD, ISO 27001, PCI-DSS, NIST SP 800-53, NIST SSDF, CIS, HIPAA). C'est un projet distinct :

[https://github.com/MuzamilAdigun/Claude-Code-Security-Audit](https://github.com/MuzamilAdigun/Claude-Code-Security-Audit)

```bash
git clone https://github.com/MuzamilAdigun/Claude-Code-Security-Audit.git
```

```bash
mkdir -p ~/.claude/commands && cp Claude-Code-Security-Audit/commands/security-audit-*.md ~/.claude/commands/
```

Quand elle n'est pas installée, Claude donne ce lien avec sa recommandation.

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
