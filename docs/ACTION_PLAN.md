# Section 9 (Cluster `jo3`) — Plan d'Action Post-Waves 1–4

> **Date de référence** : 29/11/2026  
> **Site public** : https://section9.p.zacharie.org/ (slide `06 ROADMAP` & `07 PLAN`)  
> **EPIC de suivi** : [JZacharie/Amaraki#17](https://github.com/JZacharie/Amaraki/issues/17)

---

## 1. Constat au 29/11/2026

Les **Waves 1 à 4** sont mergées et la CI est verte sur l'ensemble des dépôts (`Amaraki #1–#7`, `Kusanagi #181–#185`, `Mnemosyne #60–#62`, `Pylos #235–#240`, `Iris #1–#4`, `jo3 #95–#99`).  
En revanche, la majorité des pods Kubernetes tournent encore sur des images antérieures aux derniers builds `:latest` :

| Composant | Pod démarré | Dernière CI verte | Statut réel |
|---|---|---|---|
| **amaraki** | 28/11 05:34 | 29/11 07:42 | Mergé · à déployer |
| **mnemosyne** | 24/11 12:49 | 29/11 07:58 | Mergé · à déployer |
| **pylos** | 24/11 12:49 | 29/11 08:38 | Mergé · à déployer |
| **iris** | 27/11 07:36 | 29/11 07:58 | Mergé · à déployer |
| **kusanagi** | 29/11 08:47 | 29/11 08:49 | À confirmer (digest) |
| **moshi** | 29/11 08:03 | via `jo3` | En prod |

**Conséquence** : la priorité absolue est de **déployer et prouver en cluster** ce qui est déjà codé avant d'ajouter de nouvelles fonctionnalités.

---

## 2. Plan d'Action Priorisé

### Étape 1 — P0 : Rendre réel (Déployer, Peupler, Prouver)
*Critère de sortie : tous les pods tournent sur le dernier digest, Mnemosyne contient les 14 acteurs et règles, l'E2E vocal passe.*

| Prio | Action | Dépendance | Issue |
|---|---|---|---|
| **P0** | **Déployer les Waves 1 à 4 sur `jo3`** (rollout/digest sur amaraki, mnemosyne, pylos, iris, kusanagi + smoke tests `/health`, `/api/agents/:name/routing`, `/api/v1/fleet/status`, `/api/agent/briefing`) | — | [Amaraki#12](https://github.com/JZacharie/Amaraki/issues/12) |
| **P0** | **Peupler Mnemosyne** : enregistrer les 9 agents ODI + 5 acteurs plateforme, règles de gestion initiales, capacités et indexation Qdrant (< 180 ms) | Déploiement | [Amaraki#14](https://github.com/JZacharie/Amaraki/issues/14) |
| **P0** | **Test E2E vocal complet** : Iris/Moshi → `POST /api/v1/trigger` → Job K8s (`opencode-mail`) → callback → restitution TTS | Déploiement | [Amaraki#13](https://github.com/JZacharie/Amaraki/issues/13) |

### Étape 2 — P1 : Fiabiliser & Boucler
*Critère de sortie : Pylos passe en production après SIT en cluster, la boucle d'auto-évolution tourne avec gate Slack, le site affiche le statut live.*

| Prio | Action | Dépendance | Issue |
|---|---|---|---|
| **P1** | **Passage en production de Pylos** : rejouer la campagne SIT en cluster (non-exfiltration, failover, budget, E2E) + observabilité Mnemosyne, lever le statut non-prod | Déploiement | [Pylos#243](https://github.com/JZacharie/Pylos/issues/243), [Pylos#47](https://github.com/JZacharie/Pylos/issues/47) |
| **P1** | **Boucle d'auto-évolution ODI de bout en bout** : `evolution_history` → PR → SIT → gate Slack anti-simplification → remplacement atomique + rollback | Déploiement, Mnemosyne, SIT | [Amaraki#15](https://github.com/JZacharie/Amaraki/issues/15) |
| **P1** | **Statut live sur le site Section 9** : brancher le footer et la roadmap sur `/api/section9/status` et les liens OpenObserve / Amaraki | Déploiement | [Amaraki#10](https://github.com/JZacharie/Amaraki/issues/10) |

### Étape 3 — P2 : Optimiser & Industrialiser
*Critère de sortie : les 2 GPUs évoluent par PR GitOps, Moshi dispose de son dépôt et de sa CI, les 9 portraits sont en rendu IA homogène.*

| Prio | Action | Dépendance | Issue |
|---|---|---|---|
| **P2** | **Pilotage des modèles locaux sur les 2 GPUs** : boucle `Kusanagi (/api/k8s/gpu/recommendation)` → `Amaraki` → PR GitOps `jo3` → hot-reload `Pylos` | Pylos prod, auto-évolution | [Pylos#244](https://github.com/JZacharie/Pylos/issues/244) |
| **P2** | **Extraire Moshi du ConfigMap `jo3`** vers un dépôt dédié `JZacharie/Moshi` avec Dockerfile figé et CI/SIT | — | [jo3#100](https://github.com/JZacharie/jo3/issues/100) |
| **P2** | **Portraits IA des 5 agents restants** (Borma, Ishikawa, Proto, Aramaki, Okonogi) dès le retour du quota image | Quota image | [Amaraki#16](https://github.com/JZacharie/Amaraki/issues/16) |

---

## 3. Évolution du site — télémétrie live branchée

Le site (slide `07 PLAN`) interroge désormais `GET /api/section9/status` (Kusanagi) en plus de `GET /api/v1/fleet/status` (Pylos) :

- **Panneau « TÉLÉMÉTRIE LIVE »** : joignabilité Amaraki / Mnemosyne, nombre d'agents enregistrés, jobs actifs, modèles et budget cloud Pylos, horodatage de synchronisation.
- **Colonne « REGISTRE LIVE »** du tableau de déploiement : `API OK` (Amaraki), `DÉCISIONS OK` (Mnemosyne), `VU PAR AMARAKI` / `NON VU` pour les autres composants. Le libellé reste factuel : le registre d'agents ne prouve pas un déploiement.
- **Footer** : compteur live (agents · jobs · modèles · heure de sync), rafraîchi toutes les 60 s (pause quand l'onglet est caché).
- **Repli explicite** : `/api/section9/status` est derrière l'SSO (`401` anonyme). Un visiteur non authentifié voit `SNAPSHOT 29/11 15:15` et la raison (`HTTP 401`, timeout…), jamais une fausse donnée live.

Publication : le `ConfigMap` `section9-html` (dépôt `jo3`, `values/ai/section9/manifests/configmap-html.yaml`) est régénéré depuis `section9-architecture/index.html` — toute modification du site doit être reportée dans les deux fichiers.
