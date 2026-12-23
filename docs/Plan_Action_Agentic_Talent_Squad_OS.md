# Plan d'Action — Agentic Talent & Squad OS (Document Décideurs)

> **Objet** : Structuration de nos microservices existants en une plateforme d'agents IA souveraine, gouvernée et modulaire sur Kubernetes, couvrant l'intégralité du cycle de vie — **de l'interview métier [BMAD Method](https://docs.bmad-method.org) ([bmadcode.com](https://www.bmadcode.com) · [GitHub](https://github.com/bmad-code-org/BMAD-METHOD)) jusqu'au Run H24 Agentic SRE**.

---

## 1. Synthèse Exécutive

- **~65 % du socle est déjà opérationnel** : passerelle d'inférence LLM, 4 moteurs de bases de données, exécution Kubernetes, coffre à secrets et observabilité OpenTelemetry.
- **0 % d'exfiltration tolérée** : les données sensibles restent strictement sur GPU local souverain ; chaque accès à la connaissance est filtré par **ACL/RBAC** selon le contrat de mission.
- **4 phases incrémentales** : sécurisation immédiate et élimination des contournements dès la Phase 1, puis montée en puissance modulaire sans réécriture globale.

---

## 2. Les 3 Invariants : de l'Interview BMAD au Run H24

Le développement agentique ne remplace ni la rigueur de l'interview métier ni la responsabilité du Run H24 : il transforme surtout la manière de **fabriquer** (via une *Software Factory* interne pilotée par agents) et d'**opérer en continu** (via un *Agentic SRE*).

Trois invariants restent stables :

1. **La découverte & les spécifications (BMAD)** : aucun agent ne devine à la place du client un besoin ambigu, une règle de gestion ou une contrainte réglementaire.
2. **La fabrication interne (Software Factory)** : la construction du code, des tests, des manifests et des dossiers d'arbitrage est industrialisée par la ferme d'agents.
3. **L'exploitation 24/7 (Agentic SRE)** : une fois en production, la continuité de service, la détection, la remédiation bornée et l'escalade sont orchestrées en continu.

![Cycle Agentic Complet : BMAD, Software Factory & Run H24 SRE](assets/cycle_agentic_bmad_sre.jpg)

### Cycle de vie complet : de l'interview BMAD au Run H24

| Étape | Acteur principal | Entrées clés | Sorties / Artefacts | Garde-fou / Décision |
|---|---|---|---|---|
| **1. Interview BMAD** | Humain + IA BMAD + Client | Besoin fonctionnel, contexte métier, contraintes | Spécifications structurées, règles de dev, critères d'acceptation | Interview assistée Humain + IA, clarification des zones grises avant codage |
| **2. Software Factory — Planification** | Ferme d'agents (Archi, Sécu, FinOps) | Specs BMAD, ADR, contraintes entreprise | Rapport d'impact (Terraform, ressources, budgets), deck d'arbitrage | Étude d'atterrissage sécurisé avant tout codage |
| **3. Arbitrage Décideur** | Sponsor / Décideur | Deck d'arbitrage, options, impacts coûts / risques / ROI | Choix validé, budget approuvé, périmètre figé | Go / No-Go humain explicite |
| **4. Software Factory — Dev & Intégration** | Ferme d'agents (Dev, QA, Sécu) + CI/CD | Périmètre validé, ADR, skills & politiques | Code, tests fonctionnels, rapports SIT, checks conformité, auto-gates | Règles déterministes : tout échec bloque la promotion |
| **5. Vérif Pré-Prod** | Décideur + Key Users + QA | Environnement pré-prod (mode Canari), preuves SIT & tests système | Approbation fonctionnelle & ressenti UX (réinjecté dans l'issue BMAD) | Validation humaine assistée par l'IA |
| **6. Bascule & MEP SRE** | Équipe SRE + Orchestrateur | Fenêtre planifiée, runbook, rollback prêt | Mise en production contrôlée (canary / blue-green) & données sensibles | Planification humaine + exécution cadrée |
| **7. Run H24 Agentic SRE** | Agentic SRE + Astreinte | Télémétrie Pré-Prod & Prod, SLO/SLI, alertes, FinOps | Auto-remédiation, tickets enrichis, escalade, métriques ressources | Plafonds d'action, human-in-the-loop sur critique |

### Détail des phases critiques

- **Interview BMAD (specs et règles inchangées)** : l'approche agentique n'allège pas le cadrage ; elle exige des spécifications plus explicites (invariants, cas limites, exigences non fonctionnelles, règles de développement). Si la spec est floue, la Software Factory industrialise le malentendu à grande vitesse.
- **Software Factory interne & arbitrage du décideur** : la ferme d'agents consomme les specs BMAD pour produire l'implémentation, les tests, les arbitrages techniques (compromis performance / coût / sécurité) et une **présentation synthétique pour le décideur**, afin qu'il valide et approuve les choix avant l'effort d'intégration complet.
- **SIT, auto-approvals et recette Pré-Prod** : les tests d'intégration système et contrôles techniques déclenchent des *auto-approvals* uniquement sur des critères objectifs et vérifiables. En pré-production, le décideur vérifie l'état réel du site pour confirmer la valeur fonctionnelle attendue ; sans cette approbation, la bascule n'est pas armée.
- **Bascule planifiée SRE & Run H24 Agentic SRE** : la mise en production reste planifiée par l'équipe SRE (créneaux, dépendances, plan de repli) et exécutée de manière cadrée. En Run H24, l'Agentic SRE assure la surveillance continue, les diagnostics rapides et la remédiation bornée, tout en alimentant la **boucle post-mortem** (nouveaux tests SIT, ajustement des règles de dev, mise à jour des skills).

---

## 3. Diagnostic par Rôle Fonctionnel

| Rôle fonctionnel | Acquis existants | Écart principal vers la cible | Priorité |
|---|---|---|---|
| **Talent Broker & Engagement Lead** | Orchestration Jobs K8s, validation humaine tracée, catalogue d'outils | Couplage statique agent / outils ; pas de contrat ni de quality gates automatisés | **P2** |
| **LLM Router & FinOps Gateway** | Routage par règles, guardrails PII, budgets, clés virtuelles, GPU local | Accès directs résiduels ; clés éphémères par mission à généraliser | **P1** |
| **Mémoire d'Entreprise & Politiques** | Registre règles métier, piste d'audit immuable, documentation versionnée | 3 mémoires non séparées ; pas d'injection auto des règles dans les contrats | **P3** |
| **RAG Hybride Multi-Bases** | 4 moteurs disponibles (Vectoriel, Graphe, SQL, Cache) + recherche hybride | Absence de filtrage ACL/RBAC en amont ; graphe & cache non raccordés | **P3** |
| **Exécution K8s & Sécurité** | Pods éphémères, politiques cluster, coffre à secrets, CNI avancée | Cloisonnement par sensibilité et secrets temporaires à généraliser | **P1** |
| **Observabilité & Boucle RH / L&D** | Collecte OpenTelemetry centralisée, sonde de topologie cluster | Pas de notation post-mission ni de boucle d'apprentissage automatisée | **P4** |

---

## 4. Les 5 Piliers de l'Architecture Cible

1. **Compétence métier vs Skill exécutable** : séparer la *compétence* (rôle métier pour lequel l'agent est recruté et noté après chaque mission) du *skill* (brique versionnée — MCP, script, runbook, linter, prompt — injectée uniquement pour la durée du contrat sans modifier l'identité de l'agent).
2. **Switch de LLM selon la sensibilité des données** : routeur placé dans le Plan de Contrôle (couplé à Compliance & FinOps) inspectant chaque requête avant inférence — données sensibles / PII / critiques vers le **GPU local souverain**, données standard vers les **API Cloud** optimisées coût/qualité, avec clé virtuelle éphémère et plafond budgétaire par mission.
3. **Mémoire d'entreprise & politiques de bonnes pratiques** : centralisation des standards de code, ADR et gates qualité injectés comme contraintes contractuelles et vérifiés par l'Engagement Lead ; séparation stricte entre mémoire **épisodique** (missions/incidents), **décisionnelle** (pourquoi un choix d'architecture) et **contexte global** d'organisation, enrichie automatiquement par la boucle Post-Mortem / L&D.
4. **RAG hybride 4-bases avec filtrage ACL/RBAC** : combinaison d'une base **vectorielle** (docs, runbooks, post-mortems), d'un **graphe de connaissances** (services, équipes, dépendances), d'une base **relationnelle SQL** (contrats, compétences, FinOps) et d'un **cache mémoire courte** (sessions, verrous, rate-limiting) derrière un filtrage ACL/RBAC strict aligné sur le contrat de mission.
5. **Exécution Kubernetes isolée & télémétrie RH** : séparation des namespaces (`Standard` vs `Sensible` sans egress externe), Pods Specialists éphémères avec secrets temporaires (bail aligné sur la durée du Job) et télémétrie OpenTelemetry corrélée par identifiant de mission pour alimenter l'évaluation RH et la boucle Agentic SRE.

---

## 5. Feuille de Route en 4 Phases

| Phase | Objectif | Chantiers clés | Critère de sortie (Go / No-Go) |
|---|---|---|---|
| **Phase 1 — Socle Sécurité & Zero-Bypass** | Fermer les risques immédiats et imposer le Plan de Contrôle | Authentification stricte passerelle LLM & gouvernance ; migration des secrets statiques vers baux temporaires ; namespaces isolés (`Standard` / `Sensible`) + NetworkPolicies | `0` secret en clair · `0` contournement LLM |
| **Phase 2 — Talent Broker & Skills** | Passer au modèle contrat / compétences découplées | Schéma Compétences, Skills versionnés & Contrats ; clés virtuelles LLM éphémères par mission ; injection dynamique Skills/MCP ; externalisation des états sur Cache | `100 %` des missions exécutées sous contrat |
| **Phase 3 — RAG Hybride 4-Bases & ACL** | Unifier et sécuriser la connaissance d'entreprise | Filtrage ACL/RBAC obligatoire en amont du RAG ; raccordement Graphe (alimenté par topologie) & Cache ; séparation des 3 mémoires d'entreprise | `0` fuite inter-périmètres · 4 bases actives |
| **Phase 4 — Engagement Lead, BMAD & Boucle L&D / SRE** | Industrialiser la qualité bout-en-bout et le Run H24 | Injection auto des règles + Quality Gates ; intégration flux BMAD → Software Factory → SIT/Auto-Approvals → Pré-Prod → MEP SRE ; corrélation OpenTelemetry & post-mortem auto | Boucle d'évaluation RH & Agentic SRE active |

---

## 6. Arbitrages Attendus pour Engager la Phase 1

1. **Isolation Kubernetes** : valider la séparation en deux namespaces d'exécution (*Standard* vs *Sensible*) avec blocage strict d'egress Internet sur *Sensible*.
2. **Gouvernance du catalogue de Skills** : trancher entre registre centralisé piloté par API ou synchronisation contrôlée par revue de code (PR).
3. **Go Phase 1 immédiat** : autoriser la priorisation sécurité (secrets éphémères, auth LLM obligatoire, NetworkPolicies) sur les 4 prochaines semaines (`S+1` à `S+4`) avant d'ouvrir de nouvelles fonctionnalités.
