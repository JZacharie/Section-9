import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
OUT_PATH = os.path.join(BASE_DIR, "Section9_Architecture_Cyberpunk.pptx")

# Ghost in the Shell Cyberpunk Palette
BG_DARK = RGBColor(0x05, 0x0A, 0x16)
PANEL_BG = RGBColor(0x0B, 0x15, 0x28)
PANEL_ALT = RGBColor(0x10, 0x1D, 0x36)
CYAN = RGBColor(0x00, 0xF0, 0xFF)
MAGENTA = RGBColor(0xFF, 0x00, 0x7F)
EMERALD = RGBColor(0x00, 0xFF, 0x88)
AMBER = RGBColor(0xFF, 0xB8, 0x00)
VIOLET = RGBColor(0xA8, 0x55, 0xF7)
ROSE = RGBColor(0xFF, 0x33, 0x99)
RED = RGBColor(0xEF, 0x44, 0x44)
TEXT_MAIN = RGBColor(0xE6, 0xF1, 0xFF)
TEXT_MUTED = RGBColor(0x8A, 0xA4, 0xC2)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank_layout = prs.slide_layouts[6]


def set_dark_bg(slide):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = BG_DARK
    # Top neon accent line
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.06))
    bar.fill.solid()
    bar.fill.fore_color.rgb = CYAN
    bar.line.fill.background()
    # Bottom subtle footer bar
    fbar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(7.15), Inches(13.333), Inches(0.35))
    fbar.fill.solid()
    fbar.fill.fore_color.rgb = RGBColor(0x03, 0x07, 0x10)
    fbar.line.fill.background()


def add_footer(slide, page_num, total=10):
    tb = slide.shapes.add_textbox(Inches(0.4), Inches(7.18), Inches(9.0), Inches(0.28))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = "SECTION 9 // JO3 AUTONOMOUS ECOSYSTEM — GHOST IN THE CLUSTER (HLD & ROADMAP)"
    p.font.name = "Consolas"
    p.font.size = Pt(9)
    p.font.color.rgb = TEXT_MUTED

    tb2 = slide.shapes.add_textbox(Inches(11.5), Inches(7.18), Inches(1.4), Inches(0.28))
    p2 = tb2.text_frame.paragraphs[0]
    p2.text = f"{page_num:02d} / {total:02d}"
    p2.alignment = PP_ALIGN.RIGHT
    p2.font.name = "Consolas"
    p2.font.size = Pt(10)
    p2.font.bold = True
    p2.font.color.rgb = CYAN


def add_header(slide, kicker, title, accent=CYAN):
    tb = slide.shapes.add_textbox(Inches(0.5), Inches(0.25), Inches(12.3), Inches(0.3))
    p = tb.text_frame.paragraphs[0]
    p.text = kicker
    p.font.name = "Consolas"
    p.font.size = Pt(10)
    p.font.bold = True
    p.font.color.rgb = accent

    tb2 = slide.shapes.add_textbox(Inches(0.5), Inches(0.52), Inches(12.3), Inches(0.55))
    p2 = tb2.text_frame.paragraphs[0]
    p2.text = title
    p2.font.name = "Segoe UI"
    p2.font.size = Pt(24)
    p2.font.bold = True
    p2.font.color.rgb = WHITE

    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(1.12), Inches(12.333), Inches(0.02))
    line.fill.solid()
    line.fill.fore_color.rgb = accent
    line.line.fill.background()


def add_panel(slide, left, top, width, height, border_color=CYAN, fill_color=PANEL_BG):
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    shp.line.color.rgb = border_color
    shp.line.width = Pt(1.25)
    # Left neon accent bar
    accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(0.06), Inches(height))
    accent.fill.solid()
    accent.fill.fore_color.rgb = border_color
    accent.line.fill.background()
    return shp


def add_bullets(slide, left, top, width, height, title, items, accent=CYAN, title_size=13, body_size=10.5):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.name = "Segoe UI"
    p0.font.size = Pt(title_size)
    p0.font.bold = True
    p0.font.color.rgb = accent
    p0.space_after = Pt(6)

    for item in items:
        p = tf.add_paragraph()
        p.text = f"▸ {item}"
        p.font.name = "Segoe UI"
        p.font.size = Pt(body_size)
        p.font.color.rgb = TEXT_MAIN
        p.space_after = Pt(4)


# ==============================================================================
# SLIDE 1 : COVER (CYBERPUNK SECTION 9 CAST)
# ==============================================================================
s1 = prs.slides.add_slide(blank_layout)
set_dark_bg(s1)

tb = s1.shapes.add_textbox(Inches(0.6), Inches(0.55), Inches(12.1), Inches(0.4))
p = tb.text_frame.paragraphs[0]
p.text = "公安9課 // SECTION 9 — ARCHITECTURE SYSTÈME & HLD"
p.font.name = "Consolas"
p.font.size = Pt(13)
p.font.bold = True
p.font.color.rgb = MAGENTA

tb = s1.shapes.add_textbox(Inches(0.6), Inches(1.0), Inches(12.1), Inches(0.9))
p = tb.text_frame.paragraphs[0]
p.text = "ÉCOSYSTÈME AUTONOME JO3"
p.font.name = "Segoe UI"
p.font.size = Pt(42)
p.font.bold = True
p.font.color.rgb = WHITE

tb = s1.shapes.add_textbox(Inches(0.6), Inches(1.85), Inches(12.1), Inches(0.65))
tf = tb.text_frame
tf.word_wrap = True
p = tf.paragraphs[0]
p.text = "Iris  •  Moshi  •  Amaraki  •  Kusanagi  •  Mnemosyne  •  Pylos  •  Git & DevOps SIT"
p.font.name = "Consolas"
p.font.size = Pt(15)
p.font.color.rgb = CYAN

# 6 Cyberpunk Character Cards on Cover
CAST = [
    ("IRIS", "Écran Mobile & Notify", "iris.jpg", ROSE),
    ("MOSHI", "Téléphone + Mémoire", "moshi.jpg", CYAN),
    ("AMARAKI", "Chef Orchestrateur", "amaraki.jpg", AMBER),
    ("KUSANAGI", "Agent Sonde & Vision", "kusanagi.jpg", MAGENTA),
    ("MNEMOSYNE", "Mémoire Stratégique", "mnemosyne.jpg", VIOLET),
    ("PYLOS", "Anti-Exfiltration & 2 GPUs", "pylos.jpg", EMERALD),
]

start_x = 0.55
card_w = 1.92
gap = 0.14
for i, (name, role, fname, col) in enumerate(CAST):
    x = start_x + i * (card_w + gap)
    add_panel(s1, x, 2.75, card_w, 3.65, border_color=col)
    img_path = os.path.join(ASSETS_DIR, fname)
    if os.path.exists(img_path):
        s1.shapes.add_picture(img_path, Inches(x + 0.12), Inches(2.9), width=Inches(card_w - 0.24))
    t = s1.shapes.add_textbox(Inches(x + 0.1), Inches(4.78), Inches(card_w - 0.2), Inches(1.4))
    tf = t.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.text = name
    p1.alignment = PP_ALIGN.CENTER
    p1.font.name = "Segoe UI"
    p1.font.size = Pt(14)
    p1.font.bold = True
    p1.font.color.rgb = col
    p2 = tf.add_paragraph()
    p2.text = role
    p2.alignment = PP_ALIGN.CENTER
    p2.font.name = "Segoe UI"
    p2.font.size = Pt(10)
    p2.font.color.rgb = TEXT_MAIN
    p2.space_before = Pt(4)

add_footer(s1, 1)


# ==============================================================================
# SLIDE 2 : HLD (HIGH-LEVEL DESIGN)
# ==============================================================================
s2 = prs.slides.add_slide(blank_layout)
set_dark_bg(s2)
add_header(s2, "02 // HIGH-LEVEL DESIGN (HLD)", "Architecture 5 Couches : Dialogue, Orchestration, Sondes, Souveraineté & DevOps", CYAN)

LAYERS = [
    ("COUCHE 1\nINTERFACE & VOIX", ROSE, [
        ("📱 IRIS (App Mobile / Kiosque)", "Écran auto-adaptatif, dashboards temps réel, fil des dernières actions, notifications push (`notify`) et entrée vocale vers Moshi."),
        ("📞 MOSHI (Téléphone + Mémoire)", "Full-Duplex vocal (STT/TTS). Mémorise les conversations dans le temps et transmet les ordres contextualisés au Chef Amaraki."),
    ]),
    ("COUCHE 2\nORCHESTRATION & STRATÉGIE", AMBER, [
        ("🧠 AMARAKI (Chef Orchestrateur)", "Connaît et fait évoluer la liste des agents. Arbitre Cloud vs Pylos, pilote Kusanagi et délègue aux ODI Antigravity."),
        ("🏛️ MNEMOSYNE (PostgreSQL + Qdrant)", "Mémoire stratégique long terme : règles de gestion & statuts, identité/droits/sensibilité des agents, capacités fonctionnelles."),
    ]),
    ("COUCHE 3\nSONDES & FÉDÉRATEURS", MAGENTA, [
        ("🔮 KUSANAGI (Agent Principal Vision)", "Sonde continue (K8s, ArgoCD, Trivy, Cilium, Proxmox, News, GPU). Peuple les MCP et expose APIs + UI Web."),
        ("📡 FÉDÉRATEURS (MQTT + Prometheus + HA)", "Driver Home Assistant (IoT/Énergie), bus temps réel MQTT et métriques Prometheus qui fédèrent les statuts pour Kusanagi & Iris."),
    ]),
    ("COUCHE 4\nINFÉRENCE & EXÉCUTION", EMERALD, [
        ("🛡️ PYLOS (Anti-Exfiltration & 2 GPUs)", "Filtrage PII + règles Pydantic, Cache TinyLFU/Qdrant, routage Local 2 GPUs ou Cloud anonymisé. Réduit les tokens cloud."),
        ("🛠️ AGENTS ODI (Antigravity / OpenCode)", "Exécutent les tâches subalternes/opérationnelles et font évoluer le code (Moshi, Amaraki, Kusanagi, Pylos, Mnemosyne, Iris)."),
    ]),
    ("COUCHE 5\nGITOPS, DEVOPS & SECRETS", RED, [
        ("🔄 GIT + PIPELINES ASYNCHRONES + SIT", "Mémoire d'état Git, compilations synchronisées, SIT déterministes, données prédictives, Non-Régression & Gate Slack anti-simplification."),
        ("🔐 SECRETS (Vault / ExternalSecrets)", "Isolation stricte de tous les tokens, clés API et credentials dans des Secrets Kubernetes/Vault (zéro secret en clair)."),
    ]),
]

y = 1.32
h = 1.06
for label, col, boxes in LAYERS:
    add_panel(s2, 0.5, y, 2.35, h, border_color=col, fill_color=PANEL_ALT)
    tb = s2.shapes.add_textbox(Inches(0.62), Inches(y + 0.16), Inches(2.15), Inches(h - 0.2))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = label
    p.font.name = "Consolas"
    p.font.size = Pt(10.5)
    p.font.bold = True
    p.font.color.rgb = col

    bw = 4.86
    for j, (btitle, bdesc) in enumerate(boxes):
        bx = 3.0 + j * (bw + 0.14)
        add_panel(s2, bx, y, bw, h, border_color=col)
        t = s2.shapes.add_textbox(Inches(bx + 0.14), Inches(y + 0.08), Inches(bw - 0.24), Inches(h - 0.14))
        tf2 = t.text_frame
        tf2.word_wrap = True
        p1 = tf2.paragraphs[0]
        p1.text = btitle
        p1.font.name = "Segoe UI"
        p1.font.size = Pt(11.5)
        p1.font.bold = True
        p1.font.color.rgb = WHITE
        p2 = tf2.add_paragraph()
        p2.text = bdesc
        p2.font.name = "Segoe UI"
        p2.font.size = Pt(9.5)
        p2.font.color.rgb = TEXT_MAIN
        p2.space_before = Pt(3)
    y += h + 0.10

add_footer(s2, 2)


# ==============================================================================
# HELPER FOR 2-CHARACTER PAIR SLIDES (SLIDES 3, 4, 5)
# ==============================================================================
def add_pair_slide(page_num, kicker, title, accent, char1, char2):
    sl = prs.slides.add_slide(blank_layout)
    set_dark_bg(sl)
    add_header(sl, kicker, title, accent)

    for idx, ch in enumerate([char1, char2]):
        x = 0.5 + idx * 6.25
        w = 6.08
        add_panel(sl, x, 1.32, w, 5.65, border_color=ch["color"])
        img_path = os.path.join(ASSETS_DIR, ch["img"])
        if os.path.exists(img_path):
            sl.shapes.add_picture(img_path, Inches(x + 0.2), Inches(1.5), width=Inches(1.75))

        tb = sl.shapes.add_textbox(Inches(x + 2.1), Inches(1.48), Inches(w - 2.25), Inches(1.75))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = f"{ch['icon']} {ch['name']}"
        p1.font.name = "Segoe UI"
        p1.font.size = Pt(20)
        p1.font.bold = True
        p1.font.color.rgb = ch["color"]

        p2 = tf.add_paragraph()
        p2.text = ch["role"]
        p2.font.name = "Consolas"
        p2.font.size = Pt(10.5)
        p2.font.bold = True
        p2.font.color.rgb = WHITE
        p2.space_before = Pt(3)

        p3 = tf.add_paragraph()
        p3.text = ch["summary"]
        p3.font.name = "Segoe UI"
        p3.font.size = Pt(10)
        p3.font.color.rgb = TEXT_MUTED
        p3.space_before = Pt(6)

        add_bullets(sl, x + 0.2, 3.42, w - 0.35, 1.65, "ÉTAT ACTUEL", ch["current"], accent=TEXT_MUTED, title_size=11, body_size=10)
        add_bullets(sl, x + 0.2, 5.10, w - 0.35, 1.75, "ÉVOLUTION CIBLE", ch["target"], accent=ch["color"], title_size=11, body_size=10)

    add_footer(sl, page_num)


# SLIDE 3 : IRIS & MOSHI
add_pair_slide(
    3,
    "03 // COUCHE INTERFACE & DIALOGUE VOCAL",
    "Iris (Écran Mobile Adaptatif) & Moshi (Le Téléphone du Chef)",
    CYAN,
    {
        "name": "IRIS", "icon": "📱", "color": ROSE, "img": "iris.jpg",
        "role": "App Mobile de Statut, Dashboards, Notify & Entrée Vocale",
        "summary": "L'écran vivant du système qui s'adapte automatiquement à l'état du cluster et ouvre le dialogue vocal vers Moshi.",
        "current": [
            "Serveur Rust Clean Architecture + PWA Kiosque (OpenObserve/Grafana).",
            "Bascule automatique sur incident via MQTT (`rumqttc`) et Webhooks."
        ],
        "target": [
            "Application téléphone complète : dashboards adaptatifs + fil des dernières actions.",
            "Notifications push (`notify`) et bouton vocal intégré relié à Moshi → Amaraki."
        ]
    },
    {
        "name": "MOSHI", "icon": "📞", "color": CYAN, "img": "moshi.jpg",
        "role": "Dialogue Vocal Full-Duplex & Mémoire Conversationnelle",
        "summary": "Le téléphone intelligent qui appelle Amaraki, enregistre l'historique des échanges et restitue les résultats à la voix.",
        "current": [
            "Pipeline vocal Python aiohttp (Groq Whisper STT, Qwen LLM, Gradium/Edge TTS).",
            "Historique en RAM (non persistant) et liste de 11 agents codée en dur."
        ],
        "target": [
            "Mémoire conversationnelle persistante pour conserver le contexte dans le temps.",
            "Catalogue dynamique récupéré d'Amaraki/Mnemosyne + retour vocal de fin de mission."
        ]
    }
)

# SLIDE 4 : AMARAKI & KUSANAGI
add_pair_slide(
    4,
    "04 // ORCHESTRATION & AGENT PRINCIPAL DE SONDE",
    "Amaraki (Chef Orchestrateur) & Kusanagi (Agent Principal Sonde & Vision)",
    AMBER,
    {
        "name": "AMARAKI", "icon": "🧠", "color": AMBER, "img": "amaraki.jpg",
        "role": "Chef Orchestrateur Section 9 (Rust / Axum)",
        "summary": "Connaît et fait évoluer la flotte d'agents. Arbitre Cloud vs Pylos, pilote Kusanagi et délègue aux ODI Antigravity.",
        "current": [
            "Reçoit Slack/Moshi, vérifie les MCP et lance des Jobs K8s (`opencode` / `antigravity-cli`).",
            "Agents découverts statiquement par ConfigMaps ; état en RAM (`MetricsStore`)."
        ],
        "target": [
            "Registre dynamique d'agents dans Mnemosyne (création/évolution à chaud).",
            "Sélection intelligente (Pylos local/filtré vs Cloud) + validation DevOps/SIT avant bascule."
        ]
    },
    {
        "name": "KUSANAGI", "icon": "🔮", "color": MAGENTA, "img": "kusanagi.jpg",
        "role": "Agent Principal de Sonde, Collecte, MCP & Vision Web (Rust / Axum)",
        "summary": "Agent principal tournant en continu pour sonder l'infra, fédérer MQTT/Prometheus/HA, peupler les MCP et exposer ses APIs.",
        "current": [
            "Collecte K8s, ArgoCD, Trivy, Cilium, Proxmox, Home Assistant, MQTT, News, GPU, Pylos.",
            "Catalogue de 13+ MCP (`kusanagi-mcp-dashboard`), mais encore isolée d'Amaraki."
        ],
        "target": [
            "Pilotée par Amaraki comme source de vérité technique & productrice de sondes GPU.",
            "Alimente en temps réel les dashboards adaptatifs d'Iris et les décisions Pylos."
        ]
    }
)

# SLIDE 5 : MNEMOSYNE & PYLOS
add_pair_slide(
    5,
    "05 // MÉMOIRE STRATÉGIQUE & SOUVERAINETÉ IA",
    "Mnemosyne (Gouvernance & Règles) & Pylos (Anti-Exfiltration & 2 GPUs)",
    EMERALD,
    {
        "name": "MNEMOSYNE", "icon": "🏛️", "color": VIOLET, "img": "mnemosyne.jpg",
        "role": "Base de Connaissances Stratégique (Rust + PostgreSQL + Qdrant)",
        "summary": "Mémoire à long terme des règles de gestion, identités/droits des agents et capacités fonctionnelles du cluster.",
        "current": [
            "Moteur RAG hybride haute performance (PostgreSQL + Qdrant + TEI Reranker).",
            "Architecture hexagonale prête à recevoir les tables de gouvernance."
        ],
        "target": [
            "Peuplée par Amaraki et ses agents (`operational_actors`, `business_rules`, `functional_capabilities`).",
            "Guide la sélection d'agent et décide s'il faut créer ou améliorer un acteur."
        ]
    },
    {
        "name": "PYLOS", "icon": "🛡️", "color": EMERALD, "img": "pylos.jpg",
        "role": "AI Privacy Gateway, Filtrage Pydantic & 2 GPUs (Rust / Axum)",
        "summary": "Passerelle <2ms empêchant toute exfiltration sensible et optimisant le compromis 2 GPUs locaux vs tokens cloud.",
        "current": [
            "Gateway Rust multi-providers, Virtual Keys, Cache TinyLFU + Qdrant, guardrails regex.",
            "2 GPUs locaux sous-exploités ; forte consommation cloud Antigravity ; SIT à finaliser."
        ],
        "target": [
            "Filtrage PII sémantique + validation Pydantic avant tout appel cloud.",
            "Modèles locaux évolutifs sur les 2 GPUs pilotés par Amaraki via sondes Kusanagi."
        ]
    }
)


# ==============================================================================
# SLIDE 6 : KUSANAGI + MQTT / PROMETHEUS / HOME ASSISTANT + IRIS
# ==============================================================================
s6 = prs.slides.add_slide(blank_layout)
set_dark_bg(s6)
add_header(s6, "06 // FÉDÉRATEURS DE STATUTS & ÉCRAN ADAPTATIF", "MQTT, Prometheus & Driver Home Assistant → Kusanagi → Iris & Amaraki", MAGENTA)

add_panel(s6, 0.5, 1.35, 3.9, 5.55, border_color=CYAN)
add_bullets(s6, 0.7, 1.55, 3.55, 5.2, "📡 FÉDÉRATEURS DE SOURCES", [
    "Driver Home Assistant : fédère les capteurs IoT, énergie (Enphase), ESPHome et états domotiques.",
    "Broker MQTT : bus événementiel basse latence (statuts appareils, alertes temps réel, topics `iris/<id>/command/#`).",
    "Prometheus / OpenObserve : métriques CPU, RAM, latences, charge & VRAM des 2 GPUs, métriques Pylos.",
    "Autres sondes : API K8s, ArgoCD, Trivy CVE, Cilium/Hubble, Proxmox ZFS, News Internet."
], accent=CYAN, title_size=13, body_size=11)

add_panel(s6, 4.68, 1.35, 3.95, 5.55, border_color=MAGENTA)
add_bullets(s6, 4.88, 1.55, 3.6, 5.2, "🔮 KUSANAGI (AGENT PRINCIPAL)", [
    "Agrège les fédérateurs en une vision technique unifiée, fiable et requêtable par API.",
    "Ne fait pas de tâches subalternes (déléguées aux ODI) : se concentre sur la sonde, les métriques et la vision.",
    "Peuple dynamiquement l'écosystème MCP (13+ serveurs) utilisable par Amaraki et les agents.",
    "Produit les sondes GPU/latence/coût qui permettent à Amaraki de faire évoluer les modèles Pylos."
], accent=MAGENTA, title_size=13, body_size=11)

add_panel(s6, 8.9, 1.35, 3.93, 5.55, border_color=ROSE)
add_bullets(s6, 9.1, 1.55, 3.58, 5.2, "📱 IRIS (APP MOBILE ADAPTATIVE)", [
    "Écran de statut qui s'adapte automatiquement à l'état du système (mode normal vs alerte critique).",
    "Affiche les dashboards Kusanagi / OpenObserve et la vision des dernières actions Amaraki.",
    "Envoie des notifications (`notify`) à Joseph lors d'incidents ou de demandes d'approbation.",
    "Point de dialogue mobile connecté à Moshi pour lancer des instructions vocales à Amaraki."
], accent=ROSE, title_size=13, body_size=11)

add_footer(s6, 6)


# ==============================================================================
# SLIDE 7 : MNEMOSYNE STRATEGIC MEMORY vs KUSANAGI TECHNICAL STATE
# ==============================================================================
s7 = prs.slides.add_slide(blank_layout)
set_dark_bg(s7)
add_header(s7, "07 // MÉMOIRE STRATÉGIQUE & GOUVERNANCE", "Mnemosyne : Ce que le Cluster Sait Faire, a le Droit de Faire & Qui Agit", VIOLET)

add_panel(s7, 0.5, 1.35, 6.05, 5.55, border_color=VIOLET)
add_bullets(s7, 0.7, 1.55, 5.65, 5.2, "🏛️ TABLES STRATÉGIQUES POSTGRESQL + QDRANT", [
    "`operational_actors` : identité, version, niveau de sensibilité (`public`, `interne`, `sensible`), routage LLM (`pylos-local`, `pylos-cloud`, `cloud-direct`), statut.",
    "`business_rules` : règles de gestion émises, statut (`active`, `deprecated`, `violated`), émetteur, date, lien non-régression.",
    "`functional_capabilities` : cartographie des capacités fonctionnelles, permissions autorisées, taux de succès et lacunes détectées.",
    "`evolution_decisions` : historique des créations/améliorations d'agents décidées par Amaraki + statut des pipelines SIT."
], accent=VIOLET, title_size=13, body_size=11)

add_panel(s7, 6.78, 1.35, 6.05, 2.65, border_color=MAGENTA)
add_bullets(s7, 6.98, 1.52, 5.65, 2.35, "🔮 KUSANAGI — ÉTAT TECHNIQUE INSTANTANÉ", [
    "Répond à : « Combien de pods/nœuds tournent ? Quelles CVE Trivy ou alertes GPU sont actives ? »",
    "Alimenté par les sondes continues, MQTT, Prometheus et Home Assistant."
], accent=MAGENTA, title_size=12.5, body_size=11)

add_panel(s7, 6.78, 4.20, 6.05, 2.70, border_color=AMBER)
add_bullets(s7, 6.98, 4.38, 5.65, 2.4, "🧠 AMARAKI — PRISE DE DÉCISION CROISÉE", [
    "Avant toute action, Amaraki interroge Mnemosyne (règles & droits) + Kusanagi (état terrain).",
    "Permet aux agents de se sélectionner mutuellement et à Amaraki de savoir quand créer ou améliorer un agent."
], accent=AMBER, title_size=12.5, body_size=11)

add_footer(s7, 7)


# ==============================================================================
# SLIDE 8 : PYLOS ANTI-EXFILTRATION, 2 GPUS & ROADMAP
# ==============================================================================
s8 = prs.slides.add_slide(blank_layout)
set_dark_bg(s8)
add_header(s8, "08 // SOUVERAINETÉ, ANTI-EXFILTRATION & FINOPS", "Pylos : Routage Hybride (2 GPUs Locaux ↔ Cloud Filtré) & Roadmap", EMERALD)

add_panel(s8, 0.5, 1.35, 5.85, 5.55, border_color=EMERALD)
add_bullets(s8, 0.7, 1.55, 5.45, 5.2, "🛡️ ARBITRAGE AMARAKI → PYLOS vs CLOUD", [
    "Tâche simple ou confidentielle → Pylos Local First (2 GPUs) : 0 exfiltration, 0 token cloud.",
    "Donnée sensible + besoin puissance cloud → Pylos applique filtrage PII + validation Pydantic avant d'appeler le LLM distant.",
    "Tâche complexe non sensible (dev multi-repos) → ODI Antigravity / LLM Cloud direct sous suivi FinOps OpenObserve.",
    "Optimisation tokens : Cache Préfixe TinyLFU + Cache Sémantique Qdrant + Virtual Keys (`sk-pylos-*`) par agent."
], accent=EMERALD, title_size=13, body_size=11)

add_panel(s8, 6.55, 1.35, 6.28, 5.55, border_color=CYAN)
add_bullets(s8, 6.75, 1.55, 5.88, 5.2, "🗺️ ROADMAP D'ÉVOLUTION DE PYLOS (P1 → P5)", [
    "P1 — Pilotage Amaraki : API `/api/v1/fleet/status` (VRAM 2 GPUs, modèles actifs, budgets) + provisioning auto de Virtual Keys.",
    "P2 — Anti-Exfiltration Stricte : classifieur sémantique PII local + anonymisation réversible + validation Pydantic/JSON Schema.",
    "P3 — FinOps & Cache : routage CEL par complexité/sensibilité + maximisation TinyLFU/Qdrant pour réduire la facture Antigravity.",
    "P4 — Modèles Évolutifs 2 GPUs : sondes Kusanagi → décision Amaraki → déploiement GitOps & hot-reload de meilleurs modèles locaux.",
    "P5 — Validation SIT : campagne System Integration Tests complète (non-exfiltration, failover, non-régression) pour passer en production."
], accent=CYAN, title_size=13, body_size=10.5)

add_footer(s8, 8)


# ==============================================================================
# SLIDE 9 : GIT, ASYNC DEVOPS PIPELINES, SIT & SLACK GATE
# ==============================================================================
s9 = prs.slides.add_slide(blank_layout)
set_dark_bg(s9)
add_header(s9, "09 // GOUVERNANCE DEVOPS & NON-RÉGRESSION", "Git, Pipelines Asynchrones Déterministes, SIT & Gate Slack Anti-Simplification", RED)

STEPS = [
    ("1. GIT = MÉMOIRE D'ÉTAT", CYAN, "Chaque évolution demandée par un agent ODI est commitée/versionnée dans Git (`jo3`, `Amaraki`, `Kusanagi`, `Mnemosyne`, `Pylos`, `Iris`)."),
    ("2. PIPELINES ASYNCHRONES", AMBER, "Règles DevOps synchronisant compilations, tests unitaires et SIT (actions de pipelines déterministes, jamais auto-validées par un agent)."),
    ("3. DONNÉES PRÉDICTIVES & SIT", VIOLET, "Les pipelines produisent des statuts d'évolution + données prédictives alignés sur les règles de gestion Mnemosyne."),
    ("4. ZÉRO REMPLACEMENT PRÉMATURÉ", EMERALD, "Un agent actif n'est JAMAIS remplacé tant que la chaîne DevOps + retour de validation ne confirment pas 100% opérationnel."),
]

for i, (stitle, col, sdesc) in enumerate(STEPS):
    x = 0.5 + i * 3.12
    add_panel(s9, x, 1.38, 2.98, 3.15, border_color=col)
    tb = s9.shapes.add_textbox(Inches(x + 0.16), Inches(1.55), Inches(2.68), Inches(2.85))
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.text = stitle
    p1.font.name = "Consolas"
    p1.font.size = Pt(11.5)
    p1.font.bold = True
    p1.font.color.rgb = col
    p2 = tf.add_paragraph()
    p2.text = sdesc
    p2.font.name = "Segoe UI"
    p2.font.size = Pt(10.5)
    p2.font.color.rgb = TEXT_MAIN
    p2.space_before = Pt(8)

# Bottom Red Alert Box: Non-Regression & Slack Approval Gate
add_panel(s9, 0.5, 4.82, 12.33, 2.05, border_color=RED, fill_color=RGBColor(0x22, 0x0B, 0x12))
add_bullets(s9, 0.75, 4.98, 11.85, 1.8, "🚨 RÈGLE ABSOLUE : AMÉLIORER TOUJOURS, NE JAMAIS SIMPLIFIER SANS ACCORD SLACK", [
    "Les règles de gestion et les composants évoluent en fonction des inputs fournis aux agents, mais ne doivent JAMAIS régresser.",
    "Objectif permanent : enrichir et améliorer le système — toute tentative de simplification (suppression de capacité, garde-fou ou règle) est automatiquement bloquée.",
    "Si une simplification est jugée nécessaire → déclenchement obligatoire d'une demande d'approbation humaine sur Slack (`#ai`) auprès de Joseph avant toute fusion."
], accent=RED, title_size=13, body_size=11)

add_footer(s9, 9)


# ==============================================================================
# SLIDE 10 : GLOBAL ROADMAP & NEXT STEPS
# ==============================================================================
s10 = prs.slides.add_slide(blank_layout)
set_dark_bg(s10)
add_header(s10, "10 // PLAN D'EXÉCUTION & AMÉLIORATION", "Roadmap de Développement en 4 Vagues pour Unifier Section 9", CYAN)

PHASES = [
    ("VAGUE 1 — SOCLE MÉMOIRE", VIOLET, [
        "Créer les migrations PostgreSQL dans Mnemosyne (`operational_actors`, `business_rules`, `functional_capabilities`).",
        "Exposer les APIs/MCP Mnemosyne pour Amaraki et les agents.",
        "Ajouter la mémoire conversationnelle persistante dans Moshi."
    ]),
    ("VAGUE 2 — ORCHESTRATION & MOBILE", AMBER, [
        "Registre dynamique d'agents dans Amaraki (`register` / `list` / `trigger`).",
        "Brancher Moshi sur le catalogue dynamique + retour vocal de fin de mission.",
        "Faire évoluer Iris en app mobile adaptative : fil d'actions, `notify` et vocal Moshi."
    ]),
    ("VAGUE 3 — SONDES & PYLOS 2 GPUs", EMERALD, [
        "Fédérer MQTT + Prometheus + Home Assistant dans Kusanagi → briefing & sondes GPU.",
        "Connecter Amaraki ↔ Pylos : Virtual Keys auto, filtrage PII + Pydantic.",
        "Piloter l'évolution des modèles sur les 2 GPUs pour minimiser les tokens cloud."
    ]),
    ("VAGUE 4 — DEVOPS, SIT & GATE SLACK", RED, [
        "Déployer les campagnes SIT asynchrones sur les 6 composants.",
        "Garantir le remplacement atomique d'agent après validation DevOps complète.",
        "Activer le Gate Slack anti-simplification sur les PRs des ODI Antigravity."
    ]),
]

for i, (ptitle, col, pitems) in enumerate(PHASES):
    x = 0.5 + i * 3.12
    add_panel(s10, x, 1.4, 2.98, 5.45, border_color=col)
    add_bullets(s10, x + 0.16, 1.6, 2.68, 5.1, ptitle, pitems, accent=col, title_size=11.5, body_size=10.5)

add_footer(s10, 10)

prs.save(OUT_PATH)
print(f"PPTX_SAVED: {OUT_PATH}")
