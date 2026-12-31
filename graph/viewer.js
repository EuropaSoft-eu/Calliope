(() => {
  "use strict";

  const data = window.CALLIOPE_GRAPH;
  const svgNS = "http://www.w3.org/2000/svg";
  const byId = id => document.getElementById(id);
  const svg = byId("graph");
  const container = byId("graph-container");
  const viewport = byId("viewport");
  const edgeLayer = byId("edges");
  const nodeLayer = byId("nodes");
  const search = byId("search");
  const details = byId("details-content");

  if (!data) {
    details.replaceChildren();
    const message = document.createElement("p");
    message.className = "error";
    message.textContent = "Impossible de charger graph-data.js.";
    details.append(message);
    byId("subtitle").textContent = "Erreur de chargement";
    return;
  }

  const colors = {
    file: "#38bdf8",
    module: "#818cf8",
    function: "#94a3b8",
    ui: "#2dd4bf",
    state: "#f472b6",
    storage: "#f59e0b",
    browser: "#fb923c",
    api: "#c084fc",
    method: "#e879f9",
    view: "#34d399",
    mode: "#4ade80",
    export: "#facc15",
    external: "#f87171",
    test: "#22d3ee",
    data: "#a3e635"
  };

  const nodes = data.nodes;
  const edges = data.edges;
  const nodeById = new Map(nodes.map(node => [node.id, node]));
  const edgeById = new Map(edges.map(edge => [edge.id, edge]));
  const typeLabels = Object.fromEntries(data.meta.types.map(type => [type.id, type.label]));
  const groupLabels = Object.fromEntries(data.meta.groups.map(group => [group.id, group.label]));
  const allTypes = new Set(data.meta.types.map(type => type.id));
  const allGroups = new Set(data.meta.groups.map(group => group.id));
  const adjacency = new Map(nodes.map(node => [node.id, []]));
  edges.forEach(edge => {
    adjacency.get(edge.source).push({ edge, other: edge.target, direction: "outgoing" });
    adjacency.get(edge.target).push({ edge, other: edge.source, direction: "incoming" });
  });

  const state = {
    activeTypes: new Set(allTypes),
    activeGroups: new Set(allGroups),
    query: "",
    preset: "architecture",
    focusIds: null,
    selected: null,
    positions: new Map(),
    autoFit: true
  };

  const view = { x: 0, y: 0, k: 1 };
  const nodeElements = new Map();
  const edgeElements = new Map();
  const sizes = new Map();
  let currentVisibleIds = new Set();
  let simulationVersion = 0;
  let rebuildTimer = null;
  let searchTimer = null;
  let pan = null;
  let nodeDrag = null;

  const normalize = value => value
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase();

  const svgElement = (name, attributes = {}) => {
    const element = document.createElementNS(svgNS, name);
    Object.entries(attributes).forEach(([key, value]) => element.setAttribute(key, value));
    return element;
  };

  const truncate = (value, length) => value.length > length ? `${value.slice(0, length - 1)}…` : value;

  function expand(seeds, depth) {
    const result = new Set(seeds);
    let frontier = new Set(seeds);
    for (let level = 0; level < depth; level += 1) {
      const next = new Set();
      frontier.forEach(id => {
        (adjacency.get(id) || []).forEach(item => {
          if (!result.has(item.other)) {
            result.add(item.other);
            next.add(item.other);
          }
        });
      });
      frontier = next;
    }
    return result;
  }

  function updatePresetButtons() {
    document.querySelectorAll("[data-preset]").forEach(button => {
      button.classList.toggle("active", button.dataset.preset === state.preset);
    });
  }

  function syncFilterInputs() {
    document.querySelectorAll("#type-filters input").forEach(input => {
      input.checked = state.activeTypes.has(input.value);
    });
    document.querySelectorAll("#group-filters input").forEach(input => {
      input.checked = state.activeGroups.has(input.value);
    });
  }

  function markCustom() {
    state.preset = "custom";
    state.focusIds = null;
    state.query = "";
    search.value = "";
    state.selected = null;
    updatePresetButtons();
    scheduleRebuild();
  }

  function buildFilters() {
    const typeContainer = byId("type-filters");
    const groupContainer = byId("group-filters");
    data.meta.types.forEach(type => {
      const count = nodes.filter(node => node.type === type.id).length;
      const label = document.createElement("label");
      const input = document.createElement("input");
      input.type = "checkbox";
      input.value = type.id;
      input.checked = true;
      input.addEventListener("change", () => {
        if (input.checked) state.activeTypes.add(type.id);
        else state.activeTypes.delete(type.id);
        markCustom();
      });
      const dot = document.createElement("span");
      dot.className = "type-dot";
      dot.style.setProperty("--dot", colors[type.id] || "#94a3b8");
      const text = document.createElement("span");
      text.className = "filter-label";
      text.textContent = type.label;
      const number = document.createElement("span");
      number.className = "count";
      number.textContent = count;
      label.append(input, dot, text, number);
      typeContainer.append(label);
    });
    data.meta.groups.forEach(group => {
      const count = nodes.filter(node => node.group === group.id).length;
      const label = document.createElement("label");
      const input = document.createElement("input");
      input.type = "checkbox";
      input.value = group.id;
      input.checked = true;
      input.addEventListener("change", () => {
        if (input.checked) state.activeGroups.add(group.id);
        else state.activeGroups.delete(group.id);
        markCustom();
      });
      const text = document.createElement("span");
      text.className = "filter-label";
      text.textContent = group.label;
      const number = document.createElement("span");
      number.className = "count";
      number.textContent = count;
      label.append(input, text, number);
      groupContainer.append(label);
    });
  }

  function applyPreset(name) {
    clearTimeout(rebuildTimer);
    clearTimeout(searchTimer);
    state.preset = name;
    state.activeTypes = new Set(allTypes);
    state.activeGroups = new Set(allGroups);
    state.focusIds = null;
    state.query = "";
    state.selected = null;
    search.value = "";
    if (name === "architecture") state.activeTypes.delete("function");
    if (name === "editing") {
      state.focusIds = expand([
        "ui-editor",
        "render-renderAll",
        "input-insert",
        "render-renderPreview",
        "prefs-saveDoc"
      ], 2);
    }
    if (name === "files") {
      state.focusIds = expand([
        "file-calliope",
        "file-sw",
        "module-files",
        "module-recents",
        "module-pwa"
      ], 2);
    }
    syncFilterInputs();
    updatePresetButtons();
    rebuild(true);
  }

  function visibleData() {
    const query = normalize(state.query.trim());
    if (query) {
      const matches = nodes.filter(node => normalize([
        node.id,
        node.label,
        node.description,
        node.path || "",
        typeLabels[node.type] || "",
        groupLabels[node.group] || ""
      ].join(" ")).includes(query));
      const ids = new Set(matches.map(node => node.id));
      matches.forEach(node => {
        (adjacency.get(node.id) || []).forEach(item => ids.add(item.other));
      });
      return {
        nodes: nodes.filter(node => ids.has(node.id)),
        matches: matches.length,
        searching: true
      };
    }
    const visibleNodes = nodes.filter(node =>
      state.activeTypes.has(node.type) &&
      state.activeGroups.has(node.group) &&
      (!state.focusIds || state.focusIds.has(node.id))
    );
    return { nodes: visibleNodes, matches: visibleNodes.length, searching: false };
  }

  function ensurePosition(node, index) {
    if (state.positions.has(node.id)) return state.positions.get(node.id);
    const angle = index * 2.399963229728653;
    const radius = 70 + Math.sqrt(index + 1) * 24;
    const position = {
      x: Math.cos(angle) * radius * 1.35,
      y: Math.sin(angle) * radius,
      vx: 0,
      vy: 0,
      fixed: false
    };
    state.positions.set(node.id, position);
    return position;
  }

  function ensureSize(node) {
    if (sizes.has(node.id)) return sizes.get(node.id);
    const factor = node.type === "function" ? 6.2 : 6.8;
    const maximum = node.type === "function" ? 176 : 214;
    const size = {
      w: Math.max(104, Math.min(maximum, node.label.length * factor + 28)),
      h: node.type === "function" ? 32 : 40
    };
    sizes.set(node.id, size);
    return size;
  }

  function boundary(size, dx, dy) {
    if (!dx && !dy) return { x: 0, y: 0 };
    const scale = 1 / Math.max(
      Math.abs(dx) / (size.w / 2 + 5),
      Math.abs(dy) / (size.h / 2 + 5)
    );
    return { x: dx * scale, y: dy * scale };
  }

  function updatePositions() {
    nodeElements.forEach((element, id) => {
      const position = state.positions.get(id);
      element.setAttribute("transform", `translate(${position.x.toFixed(2)} ${position.y.toFixed(2)})`);
    });
    edgeElements.forEach((element, id) => {
      const edge = edgeById.get(id);
      const source = state.positions.get(edge.source);
      const target = state.positions.get(edge.target);
      if (!source || !target) return;
      const dx = target.x - source.x;
      const dy = target.y - source.y;
      const start = boundary(ensureSize(nodeById.get(edge.source)), dx, dy);
      const end = boundary(ensureSize(nodeById.get(edge.target)), -dx, -dy);
      element.setAttribute("x1", (source.x + start.x).toFixed(2));
      element.setAttribute("y1", (source.y + start.y).toFixed(2));
      element.setAttribute("x2", (target.x + end.x).toFixed(2));
      element.setAttribute("y2", (target.y + end.y).toFixed(2));
    });
  }

  function applyView() {
    viewport.setAttribute("transform", `translate(${view.x.toFixed(2)} ${view.y.toFixed(2)}) scale(${view.k.toFixed(4)})`);
  }

  function fitView() {
    if (!currentVisibleIds.size) return;
    let minX = Infinity;
    let minY = Infinity;
    let maxX = -Infinity;
    let maxY = -Infinity;
    currentVisibleIds.forEach(id => {
      const position = state.positions.get(id);
      const size = sizes.get(id);
      if (!position || !size) return;
      minX = Math.min(minX, position.x - size.w / 2);
      maxX = Math.max(maxX, position.x + size.w / 2);
      minY = Math.min(minY, position.y - size.h / 2);
      maxY = Math.max(maxY, position.y + size.h / 2);
    });
    if (!Number.isFinite(minX)) return;
    const width = Math.max(1, container.clientWidth);
    const height = Math.max(1, container.clientHeight);
    const graphWidth = Math.max(1, maxX - minX);
    const graphHeight = Math.max(1, maxY - minY);
    view.k = Math.max(0.06, Math.min(1.35, (width - 70) / graphWidth, (height - 70) / graphHeight));
    view.x = width / 2 - (minX + maxX) / 2 * view.k;
    view.y = height / 2 - (minY + maxY) / 2 * view.k;
    applyView();
  }

  function zoomAt(factor, clientX, clientY) {
    const rect = svg.getBoundingClientRect();
    const px = clientX === undefined ? rect.width / 2 : clientX - rect.left;
    const py = clientY === undefined ? rect.height / 2 : clientY - rect.top;
    const worldX = (px - view.x) / view.k;
    const worldY = (py - view.y) / view.k;
    view.k = Math.max(0.06, Math.min(4, view.k * factor));
    view.x = px - worldX * view.k;
    view.y = py - worldY * view.k;
    state.autoFit = false;
    applyView();
  }

  function clientToWorld(event) {
    const rect = svg.getBoundingClientRect();
    return {
      x: (event.clientX - rect.left - view.x) / view.k,
      y: (event.clientY - rect.top - view.y) / view.k
    };
  }

  function createEdge(edge) {
    const line = svgElement("line", { class: `edge ${edge.kind}`, "data-id": edge.id });
    const title = svgElement("title");
    const source = nodeById.get(edge.source);
    const target = nodeById.get(edge.target);
    title.textContent = `${source.label} — ${edge.label || edge.kind} → ${target.label}`;
    line.append(title);
    edgeLayer.append(line);
    edgeElements.set(edge.id, line);
  }

  function beginNodeDrag(event, id, element) {
    if (event.button !== 0) return;
    event.stopPropagation();
    const position = state.positions.get(id);
    const point = clientToWorld(event);
    nodeDrag = {
      id,
      pointerId: event.pointerId,
      offsetX: position.x - point.x,
      offsetY: position.y - point.y,
      moved: false,
      startX: event.clientX,
      startY: event.clientY
    };
    element.setPointerCapture(event.pointerId);
    state.autoFit = false;
    selectNode(id);
  }

  function moveNodeDrag(event, id) {
    if (!nodeDrag || nodeDrag.id !== id || nodeDrag.pointerId !== event.pointerId) return;
    if (Math.abs(event.clientX - nodeDrag.startX) + Math.abs(event.clientY - nodeDrag.startY) > 3) {
      nodeDrag.moved = true;
    }
    const point = clientToWorld(event);
    const position = state.positions.get(id);
    position.x = point.x + nodeDrag.offsetX;
    position.y = point.y + nodeDrag.offsetY;
    position.vx = 0;
    position.vy = 0;
    position.fixed = true;
    updatePositions();
  }

  function endNodeDrag(event, id, element) {
    if (!nodeDrag || nodeDrag.id !== id || nodeDrag.pointerId !== event.pointerId) return;
    if (element.hasPointerCapture(event.pointerId)) element.releasePointerCapture(event.pointerId);
    nodeDrag = null;
  }

  function createNode(node) {
    const size = ensureSize(node);
    const element = svgElement("g", {
      class: `node ${node.type}`,
      "data-id": node.id,
      tabindex: "0",
      role: "button",
      "aria-label": `${node.label}, ${typeLabels[node.type] || node.type}`
    });
    element.style.setProperty("--node-color", colors[node.type] || "#94a3b8");
    const rect = svgElement("rect", {
      x: -size.w / 2,
      y: -size.h / 2,
      width: size.w,
      height: size.h,
      rx: node.type === "function" ? 6 : 8
    });
    const text = svgElement("text", { y: 1, "dominant-baseline": "middle" });
    text.textContent = truncate(node.label, node.type === "function" ? 25 : 29);
    const title = svgElement("title");
    title.textContent = `${node.label}\n${node.description}`;
    element.append(rect, text, title);
    element.addEventListener("pointerdown", event => beginNodeDrag(event, node.id, element));
    element.addEventListener("pointermove", event => moveNodeDrag(event, node.id));
    element.addEventListener("pointerup", event => endNodeDrag(event, node.id, element));
    element.addEventListener("pointercancel", event => endNodeDrag(event, node.id, element));
    element.addEventListener("keydown", event => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        selectNode(node.id);
      }
    });
    nodeLayer.append(element);
    nodeElements.set(node.id, element);
  }

  function startSimulation(visibleNodes, visibleEdges) {
    const version = ++simulationVersion;
    const simulationNodes = visibleNodes.map(node => ({
      id: node.id,
      group: node.group,
      position: state.positions.get(node.id)
    }));
    const positionIndexes = new Map(simulationNodes.map((node, index) => [node.position, index]));
    const simulationEdges = visibleEdges.map(edge => {
      const source = state.positions.get(edge.source);
      const target = state.positions.get(edge.target);
      return {
        source,
        target,
        sourceIndex: positionIndexes.get(source),
        targetIndex: positionIndexes.get(target),
        kind: edge.kind
      };
    }).filter(edge => edge.source && edge.target);
    const groupIndexes = new Map(data.meta.groups.map((group, index) => [group.id, index]));
    const maxSteps = simulationNodes.length > 160 ? 180 : 240;
    let step = 0;

    const frame = () => {
      if (version !== simulationVersion) return;
      for (let iteration = 0; iteration < 3 && step < maxSteps; iteration += 1) {
        step += 1;
        const forces = simulationNodes.map(() => ({ x: 0, y: 0 }));
        for (let i = 0; i < simulationNodes.length; i += 1) {
          const a = simulationNodes[i].position;
          for (let j = i + 1; j < simulationNodes.length; j += 1) {
            const b = simulationNodes[j].position;
            let dx = a.x - b.x;
            let dy = a.y - b.y;
            if (Math.abs(dx) + Math.abs(dy) < 0.01) {
              dx = ((i + 1) * 0.17) % 1;
              dy = ((j + 1) * 0.23) % 1;
            }
            const distanceSquared = Math.max(64, dx * dx + dy * dy);
            const distance = Math.sqrt(distanceSquared);
            const force = Math.min(3, 5200 / distanceSquared);
            const fx = dx / distance * force;
            const fy = dy / distance * force;
            forces[i].x += fx;
            forces[i].y += fy;
            forces[j].x -= fx;
            forces[j].y -= fy;
          }
        }
        simulationEdges.forEach(edge => {
          const dx = edge.source.x - edge.target.x;
          const dy = edge.source.y - edge.target.y;
          const distance = Math.max(1, Math.sqrt(dx * dx + dy * dy));
          const desired = edge.kind === "contains" ? 105 : 155;
          const force = (distance - desired) * 0.0028;
          const fx = dx / distance * force;
          const fy = dy / distance * force;
          forces[edge.sourceIndex].x -= fx;
          forces[edge.sourceIndex].y -= fy;
          forces[edge.targetIndex].x += fx;
          forces[edge.targetIndex].y += fy;
        });
        simulationNodes.forEach((node, index) => {
          const groupIndex = groupIndexes.get(node.group) || 0;
          const targetX = (groupIndex % 4 - 1.5) * 260;
          const targetY = (Math.floor(groupIndex / 4) - 1.5) * 230;
          forces[index].x += (targetX - node.position.x) * 0.0018 - node.position.x * 0.0005;
          forces[index].y += (targetY - node.position.y) * 0.0018 - node.position.y * 0.0005;
          if (node.position.fixed) {
            node.position.vx = 0;
            node.position.vy = 0;
            return;
          }
          node.position.vx = Math.max(-14, Math.min(14, (node.position.vx + forces[index].x) * 0.82));
          node.position.vy = Math.max(-14, Math.min(14, (node.position.vy + forces[index].y) * 0.82));
          node.position.x += node.position.vx;
          node.position.y += node.position.vy;
        });
      }
      updatePositions();
      if (step < maxSteps) requestAnimationFrame(frame);
      else if (state.autoFit) fitView();
    };
    requestAnimationFrame(frame);
  }

  function clearDetails() {
    details.replaceChildren();
    const message = document.createElement("p");
    message.className = "muted";
    message.textContent = "Sélectionnez un nœud pour afficher sa source, sa description et ses relations.";
    details.append(message);
  }

  function updateSelection() {
    const selected = state.selected;
    const neighbors = new Set();
    if (selected) {
      neighbors.add(selected);
      (adjacency.get(selected) || []).forEach(item => neighbors.add(item.other));
    }
    nodeElements.forEach((element, id) => {
      element.classList.toggle("selected", id === selected);
      element.classList.toggle("dimmed", Boolean(selected) && !neighbors.has(id));
      element.setAttribute("aria-pressed", id === selected ? "true" : "false");
    });
    edgeElements.forEach((element, id) => {
      const edge = edgeById.get(id);
      const incident = selected && (edge.source === selected || edge.target === selected);
      element.classList.toggle("selected", Boolean(incident));
      element.classList.toggle("dimmed", Boolean(selected) && !incident);
    });
  }

  function addBadge(container, text) {
    const badge = document.createElement("span");
    badge.className = "badge";
    badge.textContent = text;
    container.append(badge);
  }

  function relationGroup(title, relations) {
    const section = document.createElement("section");
    section.className = "relation-group";
    const heading = document.createElement("h4");
    heading.textContent = `${title} (${relations.length})`;
    const list = document.createElement("div");
    list.className = "relation-list";
    relations.forEach(item => {
      const other = nodeById.get(item.other);
      const button = document.createElement("button");
      button.type = "button";
      button.className = "relation-button";
      const label = document.createElement("strong");
      label.textContent = other.label;
      const kind = document.createElement("small");
      kind.textContent = `${item.edge.label || item.edge.kind} · ${typeLabels[other.type] || other.type}`;
      button.append(label, kind);
      button.addEventListener("click", () => revealAndSelect(other.id));
      list.append(button);
    });
    section.append(heading, list);
    return section;
  }

  function renderDetails(id) {
    const node = nodeById.get(id);
    details.replaceChildren();
    const title = document.createElement("h3");
    title.textContent = node.label;
    const badges = document.createElement("div");
    badges.className = "badges";
    addBadge(badges, typeLabels[node.type] || node.type);
    addBadge(badges, groupLabels[node.group] || node.group);
    const description = document.createElement("p");
    description.textContent = node.description;
    details.append(title, badges, description);

    if (node.path || node.url || node.module) {
      const source = document.createElement("div");
      source.className = "source-box";
      if (node.path) {
        const row = document.createElement("div");
        const label = document.createElement("span");
        label.textContent = "Source";
        const link = document.createElement("a");
        link.href = `../${node.path}`;
        link.textContent = `${node.path}${node.line ? `:${node.line}` : ""}`;
        row.append(label, link);
        source.append(row);
      }
      if (node.url) {
        const row = document.createElement("div");
        const label = document.createElement("span");
        label.textContent = "Lien";
        const link = document.createElement("a");
        link.href = node.url;
        link.textContent = node.url;
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        row.append(label, link);
        source.append(row);
      }
      if (node.module) {
        const row = document.createElement("div");
        const label = document.createElement("span");
        label.textContent = "Module";
        const button = document.createElement("button");
        button.type = "button";
        button.className = "text-button";
        button.textContent = nodeById.get(node.module).label;
        button.addEventListener("click", () => revealAndSelect(node.module));
        row.append(label, button);
        source.append(row);
      }
      details.append(source);
    }

    const relations = adjacency.get(id) || [];
    const incoming = relations.filter(item => item.direction === "incoming");
    const outgoing = relations.filter(item => item.direction === "outgoing");
    if (incoming.length) details.append(relationGroup("Relations entrantes", incoming));
    if (outgoing.length) details.append(relationGroup("Relations sortantes", outgoing));
  }

  function selectNode(id) {
    if (!nodeById.has(id)) return;
    state.selected = id;
    updateSelection();
    renderDetails(id);
  }

  function revealAndSelect(id) {
    if (!currentVisibleIds.has(id)) {
      state.preset = "complete";
      state.activeTypes = new Set(allTypes);
      state.activeGroups = new Set(allGroups);
      state.focusIds = null;
      state.query = "";
      search.value = "";
      syncFilterInputs();
      updatePresetButtons();
      rebuild(false);
    }
    selectNode(id);
    const element = nodeElements.get(id);
    if (element) element.focus({ preventScroll: true });
  }

  function rebuild(resetView) {
    clearTimeout(rebuildTimer);
    simulationVersion += 1;
    const visible = visibleData();
    const visibleIds = new Set(visible.nodes.map(node => node.id));
    const visibleEdges = edges.filter(edge => visibleIds.has(edge.source) && visibleIds.has(edge.target));
    currentVisibleIds = visibleIds;
    edgeLayer.replaceChildren();
    nodeLayer.replaceChildren();
    nodeElements.clear();
    edgeElements.clear();
    visible.nodes.forEach((node, index) => {
      ensurePosition(node, index);
      ensureSize(node);
    });
    visibleEdges.forEach(createEdge);
    visible.nodes.forEach(createNode);
    updatePositions();
    updateSelection();

    byId("visible-count").textContent = visible.nodes.length.toLocaleString("fr-FR");
    byId("total-count").textContent = `sur ${nodes.length} nœuds · ${visibleEdges.length} relations`;
    byId("filter-status").textContent = visible.searching
      ? `Recherche : ${visible.matches} résultat${visible.matches > 1 ? "s" : ""}, voisins inclus`
      : `${state.preset === "custom" ? "Filtres personnalisés" : document.querySelector(`[data-preset="${state.preset}"]`).textContent} · ${visible.nodes.length} nœuds`;
    byId("empty").hidden = visible.nodes.length > 0;
    if (state.selected && !visibleIds.has(state.selected)) {
      state.selected = null;
      clearDetails();
    } else if (state.selected) {
      renderDetails(state.selected);
    }
    if (resetView) {
      state.autoFit = true;
      fitView();
    }
    startSimulation(visible.nodes, visibleEdges);
  }

  function scheduleRebuild() {
    clearTimeout(rebuildTimer);
    rebuildTimer = setTimeout(() => rebuild(true), 60);
  }

  document.querySelectorAll("[data-preset]").forEach(button => {
    button.addEventListener("click", () => applyPreset(button.dataset.preset));
  });

  byId("toggle-types").addEventListener("click", () => {
    state.activeTypes = new Set(allTypes);
    syncFilterInputs();
    markCustom();
  });

  byId("toggle-groups").addEventListener("click", () => {
    state.activeGroups = new Set(allGroups);
    syncFilterInputs();
    markCustom();
  });

  byId("reset").addEventListener("click", () => {
    state.positions.clear();
    sizes.clear();
    applyPreset("architecture");
    clearDetails();
  });

  search.addEventListener("input", () => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => {
      state.query = search.value;
      state.selected = null;
      rebuild(true);
    }, 140);
  });

  byId("zoom-in").addEventListener("click", () => zoomAt(1.25));
  byId("zoom-out").addEventListener("click", () => zoomAt(0.8));
  byId("fit").addEventListener("click", () => {
    state.autoFit = false;
    fitView();
  });

  svg.addEventListener("wheel", event => {
    event.preventDefault();
    zoomAt(event.deltaY < 0 ? 1.12 : 0.89, event.clientX, event.clientY);
  }, { passive: false });

  svg.addEventListener("pointerdown", event => {
    if (event.button !== 0 || event.target.closest(".node")) return;
    pan = {
      pointerId: event.pointerId,
      x: event.clientX,
      y: event.clientY,
      viewX: view.x,
      viewY: view.y
    };
    svg.setPointerCapture(event.pointerId);
    svg.classList.add("panning");
    state.autoFit = false;
  });

  svg.addEventListener("pointermove", event => {
    if (!pan || pan.pointerId !== event.pointerId) return;
    view.x = pan.viewX + event.clientX - pan.x;
    view.y = pan.viewY + event.clientY - pan.y;
    applyView();
  });

  const endPan = event => {
    if (!pan || pan.pointerId !== event.pointerId) return;
    if (svg.hasPointerCapture(event.pointerId)) svg.releasePointerCapture(event.pointerId);
    pan = null;
    svg.classList.remove("panning");
  };
  svg.addEventListener("pointerup", endPan);
  svg.addEventListener("pointercancel", endPan);

  window.addEventListener("resize", () => {
    if (state.autoFit) fitView();
  });

  byId("subtitle").textContent = `Version ${data.meta.version} · commit ${data.meta.commit} · ${data.meta.counts.functions} fonctions`;
  buildFilters();
  applyPreset("architecture");
})();
