/*
 * Collapsible tree for hierarchical Arches controlled lists.
 *
 * Reads the nested <ul> generated in each .acl-tree container (label in .acl-label,
 * optional definition in .acl-def) and draws it as an indented SVG tree with elbow
 * connectors. Nodes with children toggle on click / Enter / Space. The original list
 * stays in the DOM (hidden) so that it remains searchable.
 */
(function () {
  "use strict";

  var ROW = 28, INDENT = 26, PAD_X = 14, PAD_Y = 18, R = 6;
  var SVG_NS = "http://www.w3.org/2000/svg";

  function parse(ul, depth) {
    var nodes = [];
    Array.prototype.forEach.call(ul.children, function (li) {
      var label = li.querySelector(":scope > .acl-label");
      var def = li.querySelector(":scope > .acl-def");
      var sub = li.querySelector(":scope > ul");
      nodes.push({
        label: label ? label.textContent : "",
        def: def ? def.textContent : "",
        depth: depth,
        children: sub ? parse(sub, depth + 1) : [],
        open: false
      });
    });
    return nodes;
  }

  function count(nodes) {
    return nodes.reduce(function (n, c) { return n + 1 + count(c.children); }, 0);
  }

  function setAll(nodes, open) {
    nodes.forEach(function (n) { n.open = open; setAll(n.children, open); });
  }

  function el(name, attrs, parent) {
    var e = document.createElementNS(SVG_NS, name);
    Object.keys(attrs || {}).forEach(function (k) { e.setAttribute(k, attrs[k]); });
    if (parent) parent.appendChild(e);
    return e;
  }

  function build(container) {
    var list = container.querySelector(":scope > ul");
    if (!list) return;
    var roots = parse(list, 0);
    list.hidden = true;

    var toolbar = document.createElement("div");
    toolbar.className = "acl-tree-toolbar";
    [["Expand all", true], ["Collapse all", false]].forEach(function (b) {
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "md-button";
      btn.textContent = b[0];
      btn.addEventListener("click", function () { setAll(roots, b[1]); render(); });
      toolbar.appendChild(btn);
    });
    container.appendChild(toolbar);

    var svg = el("svg", { "class": "acl-tree-svg", role: "tree",
                          "aria-label": container.getAttribute("data-title") || "Controlled list" });
    container.appendChild(svg);

    function render(focusNode) {
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      var rows = [];
      (function walk(nodes, parentRow) {
        nodes.forEach(function (n) {
          var row = { node: n, index: rows.length, parent: parentRow };
          rows.push(row);
          if (n.open) walk(n.children, row);
        });
      })(roots, null);

      var x = function (r) { return PAD_X + r.node.depth * INDENT; };
      var y = function (r) { return PAD_Y + r.index * ROW; };

      var links = el("g", { "class": "acl-links" }, svg);
      rows.forEach(function (r) {
        if (r.parent) {
          el("path", { d: "M" + x(r.parent) + "," + (y(r.parent) + R) +
                          " V" + y(r) + " H" + (x(r) - R) }, links);
        }
      });

      var focusEl = null;
      rows.forEach(function (r) {
        var n = r.node, hasKids = n.children.length > 0;
        var g = el("g", { "class": "acl-node" + (hasKids ? " acl-parent" : "") +
                                   (n.open ? " acl-open" : ""),
                          transform: "translate(" + x(r) + "," + y(r) + ")",
                          role: "treeitem", "aria-level": n.depth + 1 }, svg);
        el("circle", { r: R }, g);
        if (hasKids) {
          // plus / minus sign inside the circle
          el("path", { "class": "acl-sign",
                       d: n.open ? "M-3,0 H3" : "M-3,0 H3 M0,-3 V3" }, g);
          g.setAttribute("tabindex", "0");
          g.setAttribute("aria-expanded", n.open ? "true" : "false");
          var toggle = function () { n.open = !n.open; render(n); };
          g.addEventListener("click", toggle);
          g.addEventListener("keydown", function (ev) {
            if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); toggle(); }
          });
          if (n === focusNode) focusEl = g;
        }
        var t = el("text", { x: R + 8, y: 0, "dominant-baseline": "central" }, g);
        var lab = el("tspan", { "class": "acl-tree-label" }, t);
        lab.textContent = n.label;
        if (hasKids) {
          var c = el("tspan", { "class": "acl-tree-count" }, t);
          c.textContent = " (" + count(n.children) + ")";
        }
        if (n.def && n.def !== n.label) {
          var d = el("tspan", { "class": "acl-tree-def" }, t);
          d.textContent = "  —  " + n.def;
        }
      });

      // size the SVG to its content so long labels are not clipped
      var box = svg.getBBox();
      svg.setAttribute("width", Math.ceil(box.x + box.width + PAD_X));
      svg.setAttribute("height", PAD_Y * 2 + Math.max(rows.length - 1, 0) * ROW);
      if (focusEl) focusEl.focus();
    }

    render();
  }

  function init() {
    document.querySelectorAll(".acl-tree").forEach(function (c) {
      if (!c.dataset.ready) { c.dataset.ready = "1"; build(c); }
    });
  }

  // Material's instant navigation exposes document$; otherwise run on load.
  if (typeof window.document$ !== "undefined" && window.document$.subscribe) {
    window.document$.subscribe(init);
  } else if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
