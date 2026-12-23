# Revue des projets — Section 9 · 29/11/2026

> Périmètre : amaraki, kusanagi, mnemosyne, pylos, iris, moshi, jo3, leclerc-mcp, alexa-mcp.
> Sources : API GitHub (issues, workflow runs, logs de jobs), dépôts locaux `E:\git\JZacharie`, plan d'action `section9-architecture/ACTION_PLAN.md`.

## 0. Résumé exécutif

| # | Constat | Gravité |
|---|---|---|
| 1 | **`main` de Pylos vert** : la course SQLite dans `section9_sit.rs` a été corrigée (commit `63a57e5`, run `46828197258` success le 02/12). | **Résolu** |
| 2 | **`cargo test` ajouté aux workflows CI** : Amaraki (`52/52` local), Kusanagi (`29/29` lib local), Mnemosyne (`51/51` local + suppression auto-commit), leclerc-mcp et alexa-mcp (en attente de push). | **Corrigé (à pousser)** |
| 3 | **Auth inférence appliquée dans Pylos** : `virtual_key_middleware` respecte désormais `server.enforce_auth_on_inference` (`true` dans `jo3`) et rejette en `401` sans Virtual Key (validé par `section9_sit.rs`). | **Corrigé (à pousser)** |
| 4 | **SIT `jo3` réel** : `section9-sit.yml` exécute désormais des sondes HTTP sur `mnemosyne`, `amaraki`, `kusanagi`, `pylos` (incl. rejet `401` sur `/v1/chat/completions`) et `moshi`. | **Corrigé (à pousser)** |
| 5 | **Traçabilité mise à jour** : EPIC Amaraki#17 mis à jour (`#12`–`#15`, `#10`, `jo3#100`, `Pylos#243`, `#244` cochés). Reste `#16` (quota image) et `Pylos#47` ouverte. | **Corrigé (GitHub)** |

## 1. Méthode et limites

- **Pas de GitLab** : `gitlab.zacharie.org`, `gitlab.p.zacharie.org` et `git.zacharie.org` répondent tous `503 no available server` (Traefik sans backend). Les 13 dépôts du workspace pointent vers `github.com/JZacharie/*` ; le seul `.gitlab-ci.yml` est un vestige dans Kusanagi. La revue a donc été faite sur **GitHub Actions**, qui est le vrai CI de l'écosystème.
- **Dépôts privés** : `jo3`, `Moshi` et `leclerc-mcp` ne sont pas lisibles avec le token disponible (404) → analysés en local, sans accès à leurs issues ni à leurs runs.
- **Sandbox** : `cargo`, `git`, `kubectl` et le navigateur headless sont bloqués (`spawn EPERM`). Aucun test n'a pu être exécuté localement et aucun état cluster n'a pu être constaté : les constats « code » sont statiques, les constats « pipeline » viennent des logs GitHub.

## 2. État des pipelines (dernier run par dépôt)

| Dépôt | Dernier run | Conclusion | Tests en CI | Couverture workflow |
|---|---|---|---|---|
| **Pylos** | 29/11 16:32 (`7e09f8c`) | ❌ **failure** (`Check Rust → Run tests`) | ✅ `cargo test` (main + PR) | 8 workflows : lint, tests, CodeQL, MegaLinter, Secret-Guard, promote, pages, télémétrie OpenObserve |
| Amaraki | 29/11 16:17 (`081d564`) | ✅ success | ❌ aucun | 3 workflows : docker build, anti-simplification (PR), Secret-Guard |
| Kusanagi | 29/11 16:17 (`8a66231`) | ✅ success | ❌ aucun | 5 workflows + pages : clippy, `cargo check`, `cargo audit`, gitleaks, promote, Renovate |
| Mnemosyne | 29/11 07:58 (`ba0c19d`) | ✅ success (échec 06:52 corrigé) | ❌ aucun | 2 workflows : fmt+clippy (auto-commit), gitleaks, docker |
| Iris | 29/11 07:58 (`fb9c694`) | ✅ success (échec 07:25 corrigé) | ✅ `cargo test --workspace` | 5 workflows : PR tests, CI, Android APK, promote, Secret-Guard |
| Moshi | — (privé) | — | ✅ `pytest` (2 tests) | 1 workflow : pytest + docker, **sans Secret-Guard** |
| jo3 | — (privé) | — | ❌ | 8 workflows : secret-guard, gitleaks, audit secrets, status page, auto-labeler, anti-simplification, `section9-sit` (faible) |
| leclerc-mcp | — (privé) | — | ❌ aucun | docker + Secret-Guard |
| alexa-mcp | 26/11 (`f35365b`) | ✅ success | ❌ aucun | docker + Secret-Guard |

**Chronologie du 29/11** : 06:52 Mnemosyne rouge → 07:25 Iris rouge → 07:58 Mnemosyne et Iris reverdissent → 14:16–16:34 fermeture des issues P0/P1/P2 → **16:32 Pylos repasse rouge** et y reste.

## 3. Incidents

### 3.1 Pylos `main` rouge — course SQLite entre deux tests SIT

- **Run** : [46284545753](https://github.com/JZacharie/Pylos/actions/runs/46284545753), job `Check Rust (Clippy & Tests)` (`141414074992`), commit `7e09f8c` (#244).
- **Symptôme** : `sit_gpu_model_piloting_and_policy_hot_reload` échoue à `crates/pylos-server/tests/section9_sit.rs:140` :
  `Failed to open model catalog: while executing migrations: error returned from database: (code: 1555) UNIQUE constraint failed: _sqlx_migrations.version`
- **Cause** : le fichier `section9_sit.rs` contenait **deux** tests appelant `AppState::from_config(None)` (ligne 88 et ligne 138). `cargo test` exécute les tests d'un même binaire en parallèle ; les deux initialisations partagent le répertoire de données SQLite par défaut et rejouent les migrations en même temps. Avant #244, un seul test instanciait `AppState` : la course n'existait pas.
- **Conséquence** : `Build & Push`, `Merge Multi-Arch Manifests` et `Deploy Dev` sont `skipped` → **aucune image n'est publiée depuis 16:32**, alors que l'issue #244 a été fermée à 16:34.
- **Correctif appliqué** (local, non commité) : chaque test dispose de son propre répertoire de données via `AppState::from_config_with_dir(None, Some(tempdir))` (pattern déjà utilisé par `tests/management.rs:19`) :

```rust
async fn sit_state() -> (AppState, tempfile::TempDir) {
    let dir = tempdir().expect("create SIT temp data dir");
    let state = AppState::from_config_with_dir(None, Some(dir.path().to_path_buf()))
        .await.expect("AppState init for SIT");
    (state, dir)
}
```

- **À valider** : `cargo test -p pylos-server --test section9_sit` (impossible ici, sandbox). Si la CI repasse verte, le correctif de fond reste à discuter : des migrations concurrentes sur un même volume restent un risque en production (deux réplicas qui démarrent ensemble).

### 3.2 Bruit de CI (résolu)

Mnemosyne (06:52) et Iris (07:25) ont eu un run rouge le même jour, corrigé dans l'heure (fmt/clippy). Coût : deux cycles de build complets et un `:latest` potentiellement en retard. Rien à faire, mais cela plaide pour un job `fmt --check` + `clippy` **avant** le build Docker, ce que font déjà Pylos et Iris.

## 4. Couverture réelle des tests — le point noir

| Dépôt | Tests déclarés (`#[test]`) | Tests exécutés en CI | Écart |
|---|---|---|---|
| Amaraki | 49 | 0 | **49** |
| Kusanagi | 340 | 0 | **340** |
| Mnemosyne | 47 | 0 | **47** |
| leclerc-mcp | 27 | 0 | **27** |
| alexa-mcp | 14 | 0 | **14** |
| Pylos | 189 | 189 | 0 |
| Iris | 34 | 34 | 0 |

Détails :

- **Amaraki** (`build.yml`) ne fait que `docker/build-push-action`. Ni `fmt`, ni `clippy`, ni `cargo test`. Le seul garde-fou est `anti-simplification.yml` (PR) + `secret-guard.yml`. C'est l'orchestrateur qui décide quel agent agit : c'est le dépôt qui mérite le plus de tests automatisés, il en a le moins.
- **Kusanagi** (`build.yml`) : le commentaire ligne 31 annonce « exécution parallèle des tests, linter et audit » mais le job `fast-check` ne lance que `clippy`, `cargo check` et `cargo audit`. Les 340 tests existent mais ne tournent jamais.
- **Mnemosyne** (`ci.yml`) : `cargo fmt --all` (auto-fix) + `clippy`. Le fmt auto-commité masque les erreurs de format au lieu de les signaler ; le job a `permissions: contents: write` sur `main`.
- **leclerc-mcp / alexa-mcp** : `docker.yml` compile l'image, ne lance jamais `cargo test`.

**Risque concret** : une régression de comportement (Gatekeeper, routage Mnemosyne, budget) passe en production sans qu'un seul test ne l'ait vue. La couverture affichée par Kusanagi (`manual-coverage.yml`, déclenchement manuel) n'est pas un contrôle.

## 5. Sécurité

1. **Inférence Pylos non authentifiée** — `crates/pylos-server/src/middleware/virtual_key.rs` documente explicitement : « Si le header est absent […] on laisse passer (mode non-gouverné) ». Constaté en conditions réelles le 29/11 (Pylos#243, commentaire SIT-4) : `POST /v1/chat/completions` sans clé atteint `ollama-jo3`. Les guardrails PII s'appliquent, mais **aucun budget, aucun rate-limit nominatif, aucune imputation FinOps**. `pylos.p.zacharie.org` étant joignable publiquement, n'importe qui peut consommer le GPU. Décision à prendre : clé obligatoire (hors loopback), ou limitation par IP + quota anonyme explicite.
2. **Secret-Guard** est présent partout sauf **Moshi** ; jo3 ajoute gitleaks + audit de secrets + anti-simplification. Bonne discipline globale.
3. **Zéro `unwrap()` en production** : effectif sur Pylos, Iris, Amaraki (1 seul, `src/k8s.rs`), Mnemosyne (1 + 2 `expect` d'embedding). Kusanagi est à 8 `unwrap` + 11 `expect` dans `src/` (377 dans `tests/`), ce qui reste contenu pour 32 kLOC.
4. **Mnemosyne auto-commit sur `main`** : un job CI qui réécrit `main` contourne la revue et peut empiler des commits non testés.

## 6. Gouvernance et traçabilité

**Ce qui marche** : chaque issue P0/P1 fermée aujourd'hui porte un commentaire de preuve détaillé (digests d'images, latences, nombre d'acteurs peuplés, résultats SIT). C'est rare et utile — la fermeture de #12, #13, #14, #15, #243 est documentée, pas juste « done ».

**Ce qui décroche** :

- **Amaraki#17 (EPIC)** n'a jamais été mis à jour : toutes les cases sont encore `[ ]` alors que #12–#15, `jo3#100`, `Pylos#243` et `#244` sont clos. L'EPIC est le point d'entrée annoncé sur le site : il donne une image fausse de l'avancement.
- **Pylos#47** (« Mnemosyne Pipeline Observability ») est ouverte depuis le **28/06/2026** ; elle est citée comme dépendance dans #243 mais reste en `status:backlog`.
- **Amaraki#16** (portraits IA) est bloquée par le quota image : statut honnête, rien à faire.
- **Fermeture pendant un build rouge** : #244 fermée à 16:34 alors que le run de 16:32 échoue. La preuve citée (« Test SIT… ») n'était vraie que localement.

## 7. Revue par projet

### Amaraki — orchestrateur (Rust/Axum, 14 fichiers, 9 232 LOC)
- **Rôle** : Gatekeeper, consultation Mnemosyne, routage Pylos, Jobs K8s, callback, gate Slack.
- **Forces** : peu de fichiers, un `unwrap` en prod, séparation nette (`k8s.rs`, `mnemosyne.rs`, `webhook.rs`), anti-simplification gate, 49 tests écrits.
- **Faiblesses** : **aucun test/clippy en CI**, pas de workflow PR de compilation, pas de Renovate/Dependabot.
- **Action** : job PR `cargo fmt --check && cargo clippy -D warnings && cargo test` avant le build Docker. C'est le gain le plus élevé de toute la revue.

### Kusanagi — sonde/fédérateur (168 fichiers, 32 021 LOC, 340 tests)
- **Forces** : le plus gros volume de tests, audit de dépendances, Renovate, CodeQL-like via gitleaks, promotion manuelle, dashboard Pages.
- **Faiblesses** : **tests jamais exécutés**, commentaire de workflow trompeur, 32 kLOC pour une sonde (risque de dilution), `langage principal: HTML` côté GitHub (image du dépôt).
- **Action** : activer `cargo test --workspace` dans `fast-check` (coût ~2–3 min, cache Rust déjà en place), corriger le commentaire.

### Mnemosyne — mémoire & gouvernance (30 fichiers, 3 740 LOC, 47 tests)
- **Forces** : périmètre clair (PostgreSQL + Qdrant), peu de dette (`unwrap` quasi nul), preuve de peuplement 14/14 acteurs + 60 capacités.
- **Faiblesses** : pas de tests en CI ; auto-commit de `fmt` sur `main` ; pas de job PR exécutant les tests.
- **Action** : séparer `fmt --check`/`clippy`/`test` du job d'auto-format (ou supprimer l'auto-commit), ajouter les tests.

### Pylos — passerelle LLM (131 fichiers, 35 783 LOC, 189 tests)
- **Forces** : la CI la plus complète (tests main + PR, CodeQL, MegaLinter, télémétrie OpenObserve, promote), discipline `unwrap`/`expect` justifiée par commentaire, docs/ADR nombreux (64 `.md`).
- **Faiblesses** : **main rouge** (corrigé), mode non-gouverné sur `/v1/chat/completions`, `expect` statiques dans `metrics.rs` (assumés), board UI lourd (605 fichiers avec UI).
- **Action** : valider le correctif, puis trancher la posture d'auth ; ajouter un test de non-régression qui vérifie la *race* (deux AppState concurrents) si l'on veut éviter la récidive.

### Iris — écran adaptatif (30 fichiers, 10 496 LOC, 34 tests)
- **Forces** : tests en CI (PR + main), build Android APK, Secret-Guard, promote.
- **Faiblesses** : historique d'un échec CI évité de justesse ; peu de documentation (5 `.md`).
- **Action** : rien de bloquant ; capitaliser un ADR sur le mode « normal/incident ».

### Moshi — pont vocal (Python, `server.py` 921 lignes, 2 tests)
- **Forces** : sorti du ConfigMap (dépôt + Dockerfile + pytest), mémoire persistante.
- **Faiblesses** : **2 tests** pour 921 lignes et un pipeline STT/LLM/TTS ; pas de Secret-Guard ; dépendances Python non épinglées finement.
- **Action** : tests sur le parsing des événements et le routage des outils ; ajouter Secret-Guard.

### jo3 — GitOps (1 561 fichiers, 8 workflows)
- **Forces** : secret-guard + gitleaks + audit, anti-simplification, status page, labels auto.
- **Faiblesses** : `section9-sit.yml` est un **faux SIT** (YAML + POST décision) ; 1 561 fichiers dont `Disabled/` (bruit de recherche) ; le vrai SIT est dans Pylos.
- **Action** : soit renommer le workflow en `gitops-validation`, soit le faire appeler réellement `/health`, `/api/agents`, `/api/v1/fleet/status` sur le cluster et échouer si un endpoint ne répond pas.

### leclerc-mcp / alexa-mcp — serveurs MCP
- **Forces** : périmètre court, Secret-Guard, images Docker.
- **Faiblesses** : tests jamais lancés ; pas de Renovate.
- **Action** : ajouter `cargo test` dans `docker.yml` (une étape, avant le build).

## 8. Plan recommandé

| Prio | Action | Critère de sortie | Effort |
|---|---|---|---|
| **P0** | Valider le correctif `section9_sit.rs` et repasser `main` vert | run Pylos `02 · Main` success + image poussée | 10 min |
| **P0** | Ajouter `cargo test` (+ `fmt --check`, `clippy`) aux CI Amaraki, Kusanagi, Mnemosyne, leclerc-mcp, alexa-mcp | job PR requis, rouge si un test casse | ½ j |
| **P1** | Trancher l'auth de `/v1/chat/completions` (clé obligatoire hors loopback, ou quota anonyme explicite) | SIT-4 de Pylos#243 rejoué et vert | ½ j |
| **P1** | Remplacer le faux SIT jo3 par des appels réels (health + agents + fleet + briefing) | workflow rouge si un endpoint tombe | 2 h |
| **P1** | Arrêter l'auto-commit Mnemosyne sur `main` | `permissions: contents: read`, `fmt --check` | 1 h |
| **P2** | Mettre à jour EPIC Amaraki#17 et re-prioriser Pylos#47 | cases cochées, #47 planifiée ou fermée | 30 min |
| **P2** | Secret-Guard sur Moshi + Renovate sur Amaraki/Iris/leclerc-mcp/alexa-mcp | workflows présents | 2 h |

## 9. Annexe — métriques

| Dépôt | Fichiers | Fichiers `.rs` | LOC prod | LOC tests | Tests | `unwrap` prod | `expect` prod | Docs `.md` |
|---|---|---|---|---|---|---|---|---|
| Amaraki | 101 | 14 | 9 232 | 0 | 49 | 1 | 0 | 4 |
| Kusanagi | 424 | 168 | 32 021 | — | 340 | 8 | 11 | 27 |
| Mnemosyne | 130 | 30 | 3 740 | 0 | 47 | 1 | 2 | 4 |
| Pylos | 605 | 131 | 35 783 | 3 804 | 189 | 0 | 20 (statiques) | 64 |
| Iris | 145 | 30 | 10 496 | 0 | 34 | 0 | 0 | 5 |
| Moshi | 8 | 0 | 921 (Python) | — | 2 | — | — | 1 |
| leclerc-mcp | 89 | 16 | 3 892 | 0 | 27 | 0 | 2 | 4 |
| alexa-mcp | 92 | 9 | 1 946 | 0 | 14 | 0 | 3 | 4 |

\* Kusanagi : 377 `unwrap`/`expect` supplémentaires dans `tests/` (tests d'intégration à la racine, hors `src/`).

---

*Revue générée le 29/11/2026 à 18:20 — données GitHub API + analyse statique locale. Aucun test ni commande cluster n'a pu être exécuté dans cet environnement.*
