# Section 9 — Agentic Software Factory

> *"Autonomy within boundaries. Specialized units. Zero bureaucracy."*

**Portail en ligne (GitHub Pages) :**
- **Software Factory (FR — site principal) :** https://jzacharie.github.io/Section-9/
- **Software Factory (EN — English version) :** https://jzacharie.github.io/Section-9/en.html
- **Mode Fun — Portail 3D Cyberpunk :** https://jzacharie.github.io/Section-9/cyberpunk.html
- **Page de Status Live :** https://jzacharie.github.io/Section-9/status.html

---

## Présentation du projet

**Section 9** est une **usine logicielle agentique (Agentic Software Factory)** conçue comme une véritable organisation d'ingénierie sur **Kubernetes / FaaS**.

Plutôt que d'empiler des prompts isolés sans gouvernance, Section 9 structure l'ensemble du cycle de vie d'un produit numérique — **de l'interview métier [BMAD Method](https://www.bmadcode.com) ([documentation](https://docs.bmad-method.org) · [GitHub](https://github.com/bmad-code-org/BMAD-METHOD)) jusqu'au Run H24 Agentic SRE** — en séparant strictement :

- **Le contexte utilisateur & décideurs (Plan 0)** : cadrage métier BMAD, arbitrages humains *Go / No-Go*, recette pré-production, et interrogation directe des statuts de la plateforme sans déclencher de changement de code (passerelle vocale `Iris` / `Moshi` entre BMAD et l'observabilité).
- **La Gouvernance, RH & Routage (Control Plane)** : recrutement sous contrat des agents (`Amaraki`), routage LLM souverain et anti-exfiltration via une **AI Gateway** (`Pylos`), connaissance et organisation unifiée de l'entreprise sous ACL/RBAC (`Mnemosyne`), **Skill Builder & Formation Frugale** (`Skills Factory`), et cockpit PRs/Issues (`Togusa`).
- **L'Exécution Éphémère (Execution Plane)** : une **escouade totalement extensible (sans nombre fixe)** de spécialistes instanciés à la demande (Jobs **Kubernetes ou FaaS**) dans des namespaces isolés (`Standard` vs `Sensible` sans egress Internet).
- **L'Observabilité & l'Agentic SRE H24** : supervision continue du cluster (`Kusanagi`), télémétrie OTLP / FinOps (`OpenObserve`) et secrets éphémères (`Vault / OpenBao`).

![Cycle Agentic Complet : BMAD, Software Factory & Run H24 SRE](docs/assets/cycle_agentic_bmad_sre.jpg)

---

## Objectifs clés

1. **Industrialiser la fabrication sans sacrifier la rigueur métier** : l'interview fonctionnelle ([BMAD Method](https://docs.bmad-method.org)), les règles de développement et les arbitrages stratégiques restent pilotés par l'humain ; la **Software Factory** produit le code, les tests, les scans sécurité et les decks d'arbitrage.
2. **Garantir 0 % d'exfiltration de données sensibles** : routage LLM temps réel par sensibilité via une **AI Gateway ([Pylos](https://github.com/JZacharie/Pylos))** — les données confidentielles / PII restent strictement sur **GPU local souverain** (`Ollama` / `vLLM`), tandis que les données publiques/standard peuvent utiliser les API Cloud sous plafond FinOps.
3. **Escouade extensible créée par le Business & frugalité en tokens** : aucun nombre fixe d'agents — c'est au **Business** de créer de nouveaux spécialistes selon les besoins (ex. *Placement Financier*, *Marketing*, *Formation*…), en complément des spécialistes techniques/ops (ex. *FinOps*, *Security Posture / Trivy & CIS*, *News Curator*, *Code Reviewer*, *SRE*). L'outil **Skill Builder** (**Skills Factory**) forme et calibre chaque agent pour qu'il reste efficace et **frugal en tokens**, avec injection dynamique de skills versionnés pour la durée du Job (**Kubernetes ou FaaS**).
4. **Unifier la connaissance et l'organisation de l'entreprise sous ACL/RBAC** : RAG hybride 4-bases ([Mnemosyne](https://github.com/JZacharie/Mnemosyne) : Vectoriel Qdrant, Graphe de connaissances, SQL PostgreSQL, Cache Redis) filtré en amont selon le contrat de mission.
5. **Opérer en continu 24/7 (Agentic SRE)** : mises en production planifiées (Canary / Blue-Green), supervision continue ([Kusanagi](https://github.com/JZacharie/Kusanagi) + OpenObserve), auto-remédiation bornée et boucle Post-Mortem / L&D.

---

## Écosystème & Projets liés

| Rôle fonctionnel | Projet | Dépôt |
|---|---|---|
| Orchestrateur RH & Missions (Talent Broker & Engagement Lead) | **Amaraki** | [JZacharie/Amaraki](https://github.com/JZacharie/Amaraki) |
| Passerelle IA Souveraine, Anti-Exfiltration PII & FinOps | **Pylos** | [JZacharie/Pylos](https://github.com/JZacharie/Pylos) |
| Connaissance & Organisation d'Entreprise (RAG Hybride 4-Bases) | **Mnemosyne** | [JZacharie/Mnemosyne](https://github.com/JZacharie/Mnemosyne) |
| Cockpit PRs, Issues & Validation Humaine | **Togusa** | [JZacharie/Togusa](https://github.com/JZacharie/Togusa) |
| Supervision Cluster & Agentic SRE H24 | **Kusanagi** | [JZacharie/Kusanagi](https://github.com/JZacharie/Kusanagi) |
| Interrogation Directe & Statuts (Voix entre BMAD & Observabilité) | **Iris & Moshi** | [JZacharie/Iris](https://github.com/JZacharie/Iris) · [JZacharie/Moshi](https://github.com/JZacharie/Moshi) |
| Status global du cluster `jo3` | **jo3-status** | [JZacharie/jo3-status](https://github.com/JZacharie/jo3-status) |

---

## Contenu de ce dépôt

| Dossier / Fichier | Description |
|---|---|
| [`site/index.html`](site/index.html) | **Site Pro — Software Factory FR (page d'accueil GitHub Pages)** — organisation en 4 plans, Skill Builder frugal, cycle interactif BMAD → Run H24, escouade extensible, RAG 4-bases et sélecteur `FR / EN`. |
| [`site/en.html`](site/en.html) | **Site Pro — Software Factory EN (Full English)** — version anglaise complète avec sélecteur `FR / EN`. |
| [`site/cyberpunk.html`](site/cyberpunk.html) | **Mode Fun — Portail 3D Cyberpunk** — présentation interactive Three.js en 10 slides avec télémétrie live. |
| [`site/status.html`](site/status.html) | **Page de Status Section 9** — suivi live des composants plateforme, des spécialistes et des 4 phases (avec repli snapshot hors SSO). |
| [`.github/workflows/pages.yml`](.github/workflows/pages.yml) | **CI GitHub Pages** — déploie automatiquement `site/` à chaque push sur `main`. |
| [`presentations/Plan_Action_Agentic_Talent_Squad_OS.pptx`](presentations/Plan_Action_Agentic_Talent_Squad_OS.pptx) | **Présentation Décideurs (PPTX)** — vision Agentic Talent & Squad OS, cycle BMAD → Run H24, 5 piliers et feuille de route en 4 phases. |
| [`presentations/Section9_Architecture_Cyberpunk.pptx`](presentations/Section9_Architecture_Cyberpunk.pptx) | **Présentation Architecture Section 9 (PPTX)** — vue 5 couches, acteurs, flux de sécurité et gouvernance. |
| [`docs/Plan_Action_Agentic_Talent_Squad_OS.md`](docs/Plan_Action_Agentic_Talent_Squad_OS.md) | Document de synthèse décideurs (objectifs, 5 piliers, feuille de route Phases 1–4). |
| [`docs/ACTION_PLAN.md`](docs/ACTION_PLAN.md) | Plan d'action opérationnel et branchement de la télémétrie live. |
| [`docs/REVIEW-PROJETS-2026-11-29.md`](docs/REVIEW-PROJETS-2026-11-29.md) | Revue technique des dépôts de l'écosystème (CI/CD, tests, sécurité). |
| [`scripts/`](scripts/) | Scripts de génération (`build_pptx.py`, `build_agent_portraits.py`) et synchronisation GitOps (`sync_to_jo3.py`). |

---

## Prévisualisation locale

```bash
python -m http.server 8080 --directory site
```

- `http://localhost:8080/` — Software Factory Pro (par défaut)
- `http://localhost:8080/cyberpunk.html` — Mode Fun · Cyberpunk 3D
- `http://localhost:8080/status.html` — Page de Status Live

---

## Licence

MIT — Built for resilient, governed, and sovereign agentic engineering.
