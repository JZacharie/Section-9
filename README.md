# Section 9 — Agentic Software Factory

> *"Autonomy within boundaries. Specialized units. Zero bureaucracy."*

**Section 9** est une **Agentic Software Factory Kubernetes-native** conçue comme une organisation d'ingénierie d'élite. Au lieu d'exécuter un essaim incontrôlable de prompts, elle sépare strictement la **Gouvernance & RH (Control Plane)** de l'**Exécution des Missions (Execution Plane)** — couvrant l'intégralité du cycle de vie d'un projet : **de l'interview fonctionnelle [BMAD Method](https://www.bmadcode.com) ([documentation](https://docs.bmad-method.org) · [GitHub](https://github.com/bmad-code-org/BMAD-METHOD)) jusqu'au Run H24 Agentic SRE**.

---

## Objectifs du projet

1. **Industrialiser la fabrication logicielle sans sacrifier la rigueur métier** : l'interview fonctionnelle ([BMAD Method](https://docs.bmad-method.org)), les règles de développement et les arbitrages stratégiques restent pilotés par l'humain ; la **Software Factory** d'agents spécialisés produit le code, les tests, les scans de sécurité et les dossiers d'arbitrage.
2. **Garantir 0 % d'exfiltration de données sensibles** : routage LLM temps réel par sensibilité via une **AI Gateway (Pylos)** — les données confidentielles / PII restent strictement sur **GPU local souverain** (`Ollama` / `vLLM`), tandis que les données publiques/standard peuvent utiliser les API Cloud sous plafond FinOps.
3. **Découpler Compétences métiers et Skills exécutables (Skill Builder & Frugalité)** : l'escouade est **totalement extensible (sans nombre fixe)** — c'est au **Business** de créer de nouveaux spécialistes selon ses besoins (ex. *Placement Financier*, *Marketing*, *Formation*…). Un outil **Skill Builder & Formation d'Agents** (**Skills Factory**) prépare et calibre chaque agent pour qu'il soit **efficace et frugal** (ne pas dépenser de tokens sur des modèles trop puissants quand la tâche ne le nécessite pas), avec des *skills versionnés* injectés dynamiquement pour la durée du Job (**Kubernetes ou FaaS**).
4. **Unifier la connaissance d'entreprise (l'organisation de l'entreprise) sous ACL/RBAC** : RAG hybride 4-bases (**Mnemosyne** : Vectoriel Qdrant, Graphe de connaissances, SQL PostgreSQL, Cache Redis) filtré en amont selon le contrat de mission.
5. **Opérer en continu 24/7 (Agentic SRE)** : mises en production planifiées (Canary / Blue-Green) et supervision continue via **Kusanagi** + **OpenObserve** (OpenTelemetry), avec auto-remédiation bornée et boucle Post-Mortem / L&D.

![Cycle Agentic Complet : BMAD, Software Factory & Run H24 SRE](docs/assets/cycle_agentic_bmad_sre.jpg)

---

## Contenu du dépôt

| Dossier / Fichier | Description |
|---|---|
| [`site/index.html`](site/index.html) | **Site Pro — Software Factory (par défaut)** (`https://jzacharie.github.io/Section-9/`) — version directionnelle (charte Pierre & Terracotta `#A64B2A` / Vert `#1F5E4A`) présentant l'organisation de l'usine en 4 plans, le Skill Builder frugal, le cycle interactif BMAD → Run H24, l'escouade extensible de spécialistes (dont FinOps, Security/Trivy, News) et le RAG hybride 4-bases. |
| [`site/cyberpunk.html`](site/cyberpunk.html) | **Mode Fun — Portail 3D Cyberpunk** (`https://jzacharie.github.io/Section-9/cyberpunk.html`) — expérience interactive Three.js (10 slides : Bridge, Vue, Acteurs, Agents, Flux, Règles, Roadmap, Plan, Sécurité, Revue) avec télémétrie live. |
| [`site/status.html`](site/status.html) | **Page de Status Section 9** (`https://jzacharie.github.io/Section-9/status.html`) — suivi en temps réel des services plateforme (`Amaraki`, `Pylos`, `Mnemosyne`, `Kusanagi`, `Togusa`, `Iris`, `Moshi`, `OpenObserve`, `Vault`), de l'escouade extensible d'agents et des 4 phases (avec repli snapshot explicite hors SSO). |
| [`.github/workflows/pages.yml`](.github/workflows/pages.yml) | **CI GitHub Pages** — déploie automatiquement les 3 vues (`index.html`, `cyberpunk.html`, `status.html`) à chaque push sur `main`. |
| [`presentations/Plan_Action_Agentic_Talent_Squad_OS.pptx`](presentations/Plan_Action_Agentic_Talent_Squad_OS.pptx) | **Présentation Décideurs (PPTX)** — vision Agentic Talent & Squad OS, cycle BMAD → Software Factory → Run H24 SRE, 5 piliers et feuille de route en 4 phases. |
| [`presentations/Section9_Architecture_Cyberpunk.pptx`](presentations/Section9_Architecture_Cyberpunk.pptx) | **Présentation Architecture Section 9 (PPTX)** — vue d'ensemble 5 couches, acteurs, agents éphémères, flux de sécurité et gouvernance. |
| [`docs/Plan_Action_Agentic_Talent_Squad_OS.md`](docs/Plan_Action_Agentic_Talent_Squad_OS.md) | Document de synthèse décideurs (diagnostic, 5 piliers d'architecture cible, feuille de route Phases 1–4, arbitrages). |
| [`docs/ACTION_PLAN.md`](docs/ACTION_PLAN.md) | Plan d'action opérationnel post-Waves 1–4 sur le cluster `jo3` et intégration de la télémétrie live. |
| [`docs/REVIEW-PROJETS-2026-11-29.md`](docs/REVIEW-PROJETS-2026-11-29.md) | Revue technique des dépôts de l'écosystème Section 9 (CI/CD, couverture tests, sécurité, gouvernance). |
| [`scripts/build_pptx.py`](scripts/build_pptx.py) | Script Python de génération de `Section9_Architecture_Cyberpunk.pptx`. |
| [`scripts/build_agent_portraits.py`](scripts/build_agent_portraits.py) | Générateur des portraits SVG des agents de l'escouade. |
| [`scripts/sync_to_jo3.py`](scripts/sync_to_jo3.py) | Script de synchronisation GitOps du site (`site/`) vers les ConfigMaps Kubernetes du cluster `jo3`. |

---

## Architecture : Control Plane vs. Execution Plane

Déployée sur un cluster **Kubernetes** (`jo3`) avec Namespaces isolés (`Standard` vs `Sensible`), RBAC, NetworkPolicies, Pods éphémères, Vault/ExternalSecrets et OpenTelemetry :

### 1. Control Plane (Gouvernance, RH & Routage)
* **Amaraki (Talent Broker & Engagement Lead) :** Registre des capacités agents, contrats de mission, injection des skills (**Skills Factory**), lancement de Jobs éphémères (**Kubernetes ou FaaS**) et validation humaine (Slack).
* **AI Gateway — Pylos (Compliance, FinOps & LLM Router) :** Classification de sensibilité en temps réel, guardrails PII, cache sémantique/préfixe, clés virtuelles et routage **GPU local souverain** vs **API Cloud**.
* **Mnemosyne (Connaissance & Organisation de l'Entreprise · RAG Hybride) :** Registre des règles métier, ADR, piste d'audit immuable et RAG hybride 4-bases (Vectoriel, Graphe, SQL, Cache) sous filtrage ACL/RBAC.
* **Togusa (Cockpit & Validation) :** Supervision GitHub PRs/Issues, planification agentique et gates d'approbation.

### 2. Execution Plane (Pods Agents Éphémères & Interfaces)
* **Escouade Extensible de Spécialistes (aucun nombre fixe) :** créée et enrichie directement par le **Business** selon les besoins (ex. *Placement Financier*, *Marketing*, *Formation*…) et calibrée par le **Skill Builder** pour la frugalité en tokens. Exemples d'agents techniques/ops actifs : `agent-finops` (contrôle budget & frugalité tokens), `agent-security-posture` (posture sécurité, failles CIS & scan Trivy), `agent-news-curator` (récupération & synthèse de news), `agent-code-reviewer`, `agent-incident-responder`, `agent-k8s-diagnostician`, `antigravity-dev`, `antigravity-cli`, `antigravity-pr-updater`, `opencode-mail`, `worker-google`.
* **Iris & Moshi :** Interface vocale full-duplex souveraine (STT/TTS) déclenchant les missions Section 9.

### 3. Observabilité & Agentic SRE (Run H24)
* **Kusanagi :** Sonde Kubernetes, topologie cluster, recommandations GPU, API `/api/section9/status` et auto-remédiation bornée.
* **OpenObserve :** Collecte OTLP centralisée (traces, tokens LLM, coûts FinOps, métriques qualité logicielle).

---

## Cycle de vie complet (BMAD → Run H24)

1. **Interview (BMAD) :** Cadrage métier Humain + IA, spécifications explicites, règles de dev et critères d'acceptation.
2. **Software Factory (Planification & Dev) :** La ferme d'agents produit l'analyse d'impact, le code, les tests et un **deck d'arbitrage**.
3. **Arbitrage Décideur :** *Go / No-Go* humain explicite sur l'architecture, les risques et le budget.
4. **SIT & Auto-Approvals :** Tests d'intégration système, scans de sécurité et quality gates déterministes.
5. **Vérification Pré-Prod :** Recette fonctionnelle humaine validant la conformité au besoin métier.
6. **Bascule & MEP SRE :** Déploiement planifié (Canary / Blue-Green) avec plan de repli prêt.
7. **Run H24 (Agentic SRE) :** Surveillance continue, diagnostics, remédiation bornée, escalade et boucle Post-Mortem / L&D.

---

## Site en ligne (GitHub Pages) & Prévisualisation locale

Le workflow [`.github/workflows/pages.yml`](.github/workflows/pages.yml) publie automatiquement le dossier `site/` sur GitHub Pages :

- **Software Factory Pro (par défaut · Pierre & Terracotta) :** `https://jzacharie.github.io/Section-9/`
- **Mode Fun — Cyberpunk 3D :** `https://jzacharie.github.io/Section-9/cyberpunk.html`
- **Page de Status Section 9 :** `https://jzacharie.github.io/Section-9/status.html`
- **Status global du cluster `jo3` :** [JZacharie/jo3-status](https://github.com/JZacharie/jo3-status)

Pour prévisualiser en local :

```bash
python -m http.server 8080 --directory site
```

- `http://localhost:8080/` (Software Factory Pro — par défaut)
- `http://localhost:8080/cyberpunk.html` (Mode Fun — Cyberpunk 3D)
- `http://localhost:8080/status.html` (Status Live)

---

## Licence

MIT — Built for resilient, governed, and sovereign agentic engineering.
