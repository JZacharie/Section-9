/**
 * Section 9 — Lightweight Native Excalidraw v2 Renderer (Zero External Dependencies)
 * Loads .excalidraw JSON directly, renders all elements (rectangles with subtle hand-drawn
 * roughness, embedded SVG icons from `files`, multi-line text, and arrows with markers),
 * and provides interactive pan & zoom controls.
 */
(function (global) {
  "use strict";

  const SVG_NS = "http://www.w3.org/2000/svg";

  function el(tag, attrs, parent) {
    const node = document.createElementNS(SVG_NS, tag);
    if (attrs) {
      for (const [k, v] of Object.entries(attrs)) {
        if (v !== undefined && v !== null) node.setAttribute(k, String(v));
      }
    }
    if (parent) parent.appendChild(node);
    return node;
  }

  // Deterministic pseudo-random for consistent hand-drawn Excalidraw strokes
  function mulberry32(seed) {
    let a = (seed || 1) >>> 0;
    return function () {
      a |= 0;
      a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function sketchyRectPath(x, y, w, h, r, seed, roughness) {
    const rad = Math.min(r, w / 4, h / 4);
    if (!roughness) {
      return (
        `M ${x + rad} ${y} H ${x + w - rad} Q ${x + w} ${y} ${x + w} ${y + rad} ` +
        `V ${y + h - rad} Q ${x + w} ${y + h} ${x + w - rad} ${y + h} ` +
        `H ${x + rad} Q ${x} ${y + h} ${x} ${y + h - rad} ` +
        `V ${y + rad} Q ${x} ${y} ${x + rad} ${y} Z`
      );
    }
    const rand = mulberry32(seed);
    const j = (amp) => (rand() - 0.5) * amp;
    const amp = 1.4 * roughness;
    const x1 = x + j(amp), y1 = y + j(amp);
    const x2 = x + w + j(amp), y2 = y + h + j(amp);
    const mx = (x1 + x2) / 2, my = (y1 + y2) / 2;
    return (
      `M ${x1 + rad} ${y1} ` +
      `Q ${mx + j(amp)} ${y1 + j(amp)} ${x2 - rad} ${y1 + j(amp * 0.5)} ` +
      `Q ${x2} ${y1} ${x2} ${y1 + rad} ` +
      `Q ${x2 + j(amp)} ${my + j(amp)} ${x2 + j(amp * 0.5)} ${y2 - rad} ` +
      `Q ${x2} ${y2} ${x2 - rad} ${y2} ` +
      `Q ${mx + j(amp)} ${y2 + j(amp)} ${x1 + rad} ${y2 + j(amp * 0.5)} ` +
      `Q ${x1} ${y2} ${x1} ${y2 - rad} ` +
      `Q ${x1 + j(amp)} ${my + j(amp)} ${x1 + j(amp * 0.5)} ${y1 + rad} ` +
      `Q ${x1} ${y1} ${x1 + rad} ${y1} Z`
    );
  }

  function fontFamilyCss(code) {
    if (code === 1) return "'Architects Daughter', 'Comic Sans MS', 'Segoe Print', cursive";
    if (code === 3) return "'IBM Plex Mono', Consolas, monospace";
    return "'DM Sans', 'Segoe UI', -apple-system, sans-serif";
  }

  function computeBounds(elements) {
    let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
    for (const item of elements) {
      if (item.isDeleted) continue;
      if (item.type === "arrow" && Array.isArray(item.points)) {
        for (const [px, py] of item.points) {
          const ax = item.x + px;
          const ay = item.y + py;
          if (ax < minX) minX = ax;
          if (ay < minY) minY = ay;
          if (ax > maxX) maxX = ax;
          if (ay > maxY) maxY = ay;
        }
      } else {
        const x1 = item.x;
        const y1 = item.y;
        const x2 = item.x + (item.width || 0);
        const y2 = item.y + (item.height || 0);
        if (x1 < minX) minX = x1;
        if (y1 < minY) minY = y1;
        if (x2 > maxX) maxX = x2;
        if (y2 > maxY) maxY = y2;
      }
    }
    if (!isFinite(minX)) return { x: 0, y: 0, w: 1200, h: 800 };
    const pad = 28;
    return {
      x: minX - pad,
      y: minY - pad,
      w: maxX - minX + pad * 2,
      h: maxY - minY + pad * 2,
    };
  }

  function renderSceneToSvg(data) {
    const elements = (data && data.elements) || [];
    const files = (data && data.files) || {};
    const bg = (data && data.appState && data.appState.viewBackgroundColor) || "#FFFDFA";
    const bounds = computeBounds(elements);

    const svg = el("svg", {
      xmlns: SVG_NS,
      viewBox: `${bounds.x} ${bounds.y} ${bounds.w} ${bounds.h}`,
      width: "100%",
      height: "100%",
      preserveAspectRatio: "xMidYMid meet",
      style: `display:block;background:${bg};user-select:none;`,
    });

    const defs = el("defs", null, svg);

    // Subtle Excalidraw dot grid pattern
    const pat = el("pattern", { id: "excal-grid", width: 20, height: 20, patternUnits: "userSpaceOnUse" }, defs);
    el("circle", { cx: 1, cy: 1, r: 0.75, fill: "#D9CFC3", opacity: "0.55" }, pat);

    const markerCache = new Map();
    function getMarkerId(color) {
      const key = color || "#4A525A";
      if (markerCache.has(key)) return markerCache.get(key);
      const mid = "excal-arr-" + markerCache.size;
      const m = el(
        "marker",
        { id: mid, viewBox: "0 0 10 10", refX: 8.5, refY: 5, markerWidth: 6.5, markerHeight: 6.5, orient: "auto" },
        defs
      );
      el("path", { d: "M 0 1.2 L 9.5 5 L 0 8.8 z", fill: key }, m);
      markerCache.set(key, mid);
      return mid;
    }

    const viewport = el("g", { class: "excal-viewport" }, svg);

    // Background grid rect
    el(
      "rect",
      { x: bounds.x - 400, y: bounds.y - 400, width: bounds.w + 800, height: bounds.h + 800, fill: "url(#excal-grid)" },
      viewport
    );

    for (const item of elements) {
      if (item.isDeleted) continue;

      if (item.type === "rectangle") {
        const dash = item.strokeStyle === "dashed" ? "8 5" : undefined;
        const fill = item.backgroundColor && item.backgroundColor !== "transparent" ? item.backgroundColor : "none";
        const d = sketchyRectPath(item.x, item.y, item.width, item.height, 10, item.seed, item.roughness || 0);
        el(
          "path",
          {
            d,
            fill,
            stroke: item.strokeColor || "#26221F",
            "stroke-width": item.strokeWidth || 2,
            "stroke-dasharray": dash,
            "stroke-linejoin": "round",
            opacity: (item.opacity ?? 100) / 100,
          },
          viewport
        );
      } else if (item.type === "image") {
        const fileObj = files[item.fileId];
        if (fileObj && fileObj.dataURL) {
          el(
            "image",
            {
              href: fileObj.dataURL,
              x: item.x,
              y: item.y,
              width: item.width,
              height: item.height,
              preserveAspectRatio: "xMidYMid meet",
              opacity: (item.opacity ?? 100) / 100,
            },
            viewport
          );
        }
      } else if (item.type === "arrow") {
        const pts = item.points || [];
        if (pts.length >= 2) {
          const dParts = pts.map((p, idx) => `${idx === 0 ? "M" : "L"} ${item.x + p[0]} ${item.y + p[1]}`);
          const dash = item.strokeStyle === "dashed" ? "7 5" : undefined;
          const mid = item.endArrowhead ? `url(#${getMarkerId(item.strokeColor)})` : undefined;
          el(
            "path",
            {
              d: dParts.join(" "),
              fill: "none",
              stroke: item.strokeColor || "#4A525A",
              "stroke-width": item.strokeWidth || 2,
              "stroke-dasharray": dash,
              "stroke-linecap": "round",
              "stroke-linejoin": "round",
              "marker-end": mid,
              opacity: (item.opacity ?? 100) / 100,
            },
            viewport
          );
        }
      } else if (item.type === "text") {
        const lines = String(item.text || "").split("\n");
        const fontSize = item.fontSize || 14;
        const lineHeight = (item.lineHeight || 1.25) * fontSize;
        const align = item.textAlign || "left";
        const anchor = align === "center" ? "middle" : align === "right" ? "end" : "start";
        const tx =
          align === "center"
            ? item.x + (item.width || 0) / 2
            : align === "right"
              ? item.x + (item.width || 0)
              : item.x;
        const weight = fontSize >= 13 && item.strokeColor !== "#524A43" ? "700" : "500";
        const tNode = el(
          "text",
          {
            x: tx,
            y: item.y + fontSize * 0.95,
            fill: item.strokeColor || "#26221F",
            "font-size": fontSize,
            "font-family": fontFamilyCss(item.fontFamily),
            "font-weight": weight,
            "text-anchor": anchor,
            opacity: (item.opacity ?? 100) / 100,
          },
          viewport
        );
        lines.forEach((line, idx) => {
          const sp = el("tspan", { x: tx, dy: idx === 0 ? 0 : lineHeight }, tNode);
          sp.textContent = line;
        });
      }
    }

    return { svg, viewport, bounds };
  }

  function mountExcalidraw(container, url, fallbackSvgUrl) {
    if (!container) return;
    container.innerHTML =
      '<div style="padding:48px;text-align:center;color:#524A43;font-family:IBM Plex Mono,monospace;font-size:13px;">Loading Excalidraw scene...</div>';

    fetch(url)
      .then((res) => {
        if (!res.ok) throw new Error("HTTP " + res.status);
        return res.json();
      })
      .then((data) => {
        const { svg, viewport } = renderSceneToSvg(data);
        container.innerHTML = "";
        container.style.position = "relative";
        container.style.overflow = "hidden";
        container.style.cursor = "grab";

        // Interactive pan & zoom state
        let scale = 1;
        let tx = 0;
        let ty = 0;
        let dragging = false;
        let startX = 0;
        let startY = 0;

        function applyTransform() {
          viewport.setAttribute("transform", `translate(${tx} ${ty}) scale(${scale})`);
          zoomReadout.textContent = Math.round(scale * 100) + "%";
        }

        // Excalidraw-style floating toolbar
        const bar = document.createElement("div");
        bar.className = "excal-toolbar";
        bar.innerHTML = `
          <span class="excal-badge">Excalidraw Live</span>
          <button type="button" class="excal-btn" data-act="out" title="Zoom out">−</button>
          <span class="excal-zoom">100%</span>
          <button type="button" class="excal-btn" data-act="in" title="Zoom in">+</button>
          <button type="button" class="excal-btn" data-act="reset" title="Reset view">Reset</button>
        `;
        const zoomReadout = bar.querySelector(".excal-zoom");

        bar.addEventListener("click", (ev) => {
          const btn = ev.target.closest("[data-act]");
          if (!btn) return;
          const act = btn.getAttribute("data-act");
          if (act === "in") scale = Math.min(3, +(scale * 1.2).toFixed(2));
          else if (act === "out") scale = Math.max(0.5, +(scale / 1.2).toFixed(2));
          else if (act === "reset") {
            scale = 1;
            tx = 0;
            ty = 0;
          }
          applyTransform();
        });

        svg.addEventListener("pointerdown", (ev) => {
          dragging = true;
          startX = ev.clientX;
          startY = ev.clientY;
          container.style.cursor = "grabbing";
          svg.setPointerCapture(ev.pointerId);
        });
        svg.addEventListener("pointermove", (ev) => {
          if (!dragging) return;
          const rect = svg.getBoundingClientRect();
          const vb = svg.viewBox.baseVal;
          const factor = vb.width / (rect.width || 1);
          tx += (ev.clientX - startX) * factor;
          ty += (ev.clientY - startY) * factor;
          startX = ev.clientX;
          startY = ev.clientY;
          applyTransform();
        });
        svg.addEventListener("pointerup", () => {
          dragging = false;
          container.style.cursor = "grab";
        });
        svg.addEventListener(
          "wheel",
          (ev) => {
            if (!ev.ctrlKey && !ev.metaKey) return;
            ev.preventDefault();
            scale = ev.deltaY < 0 ? Math.min(3, scale * 1.12) : Math.max(0.5, scale / 1.12);
            applyTransform();
          },
          { passive: false }
        );

        container.appendChild(svg);
        container.appendChild(bar);
      })
      .catch(() => {
        // Fallback for file:// local opens without HTTP server
        if (fallbackSvgUrl) {
          container.innerHTML = `<img src="${fallbackSvgUrl}" alt="Section 9 Architecture Diagram" style="width:100%;height:auto;display:block;" />`;
        }
      });
  }

  global.Section9Excalidraw = { mount: mountExcalidraw };
})(window);
