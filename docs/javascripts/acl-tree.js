/*
 * Collapsible tree for hierarchical Arches controlled lists.
 *
 * Reads the nested <ul> generated in each .acl-tree container (label in .acl-label,
 * optional definition in .acl-def) and draws it as an indented SVG tree with elbow
 * connectors. Nodes with children toggle on click / Enter / Space. The original list
 * stays in the DOM (hidden) so that it remains searchable.
 *
 * Each <li> carries the item UUID as id. The id moves to the SVG node (only while the
 * node is drawn), and when the page is opened with #<uuid> (or the hash changes) the
 * ancestors of that item are opened, the item is highlighted and scrolled into view.
 * The item's .acl-uri link (#<uuid>, full URI as title) is drawn after its text.
 */
(function () {
  "use strict";

  var ROW = 28, INDENT = 26, PAD_X = 14, PAD_Y = 18, R = 6;
  var SVG_NS = "http://www.w3.org/2000/svg";

  function parse(ul, depth, parent, byId) {
    var nodes = [];
    Array.prototype.forEach.call(ul.children, function (li) {
      var label = li.querySelector(":scope > .acl-label");
      var def = li.querySelector(":scope > .acl-def");
      var sub = li.querySelector(":scope > ul");
      var uri = li.querySelector(":scope > .acl-uri");
      var node = {
        id: li.id || "",
        label: label ? label.textContent : "",
        def: def ? def.textContent : "",
        uri: uri ? uri.getAttribute("title") || "" : "",
        depth: depth,
        parent: parent,
        children: [],
        open: false
      };
      if (node.id) {
        // the anchor belongs to the drawn node, not to the hidden list
        byId[node.id] = node;
        li.removeAttribute("id");
        li.setAttribute("data-id", node.id);
      }
      if (sub) node.children = parse(sub, depth + 1, node, byId);
      nodes.push(node);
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
    var byId = {};
    var roots = parse(list, 0, null, byId);
    var target = null;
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
        if (n.id) g.setAttribute("id", n.id);
        if (n === target) g.classList.add("acl-target");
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
        if (n.id) {
          var a = el("a", { "class": "acl-tree-uri", href: "#" + n.id }, t);
          var at = el("tspan", {}, a);
          at.textContent = "   #" + n.id;
          if (n.uri) el("title", {}, a).textContent = n.uri;
          // a link click must not toggle the node
          a.addEventListener("click", function (ev) { ev.stopPropagation(); });
        }
        if (n === target) {
          // highlight band behind the targeted item
          var b = t.getBBox();
          var band = el("rect", { "class": "acl-target-band", x: -R - 4, y: -ROW / 2 + 2,
                                  width: b.x + b.width + R + 10, height: ROW - 4, rx: 4 });
          g.insertBefore(band, g.firstChild);
        }
      });

      // size the SVG to its content so long labels are not clipped
      var box = svg.getBBox();
      svg.setAttribute("width", Math.ceil(box.x + box.width + PAD_X));
      svg.setAttribute("height", PAD_Y * 2 + Math.max(rows.length - 1, 0) * ROW);
      if (focusEl) focusEl.focus();
    }

    // open the ancestors of the item with this id, highlight it and scroll to it
    container.aclReveal = function (id) {
      var n = byId[id];
      if (!n) return false;
      target = n;
      for (var p = n.parent; p; p = p.parent) p.open = true;
      render();
      var g = svg.querySelector('[id="' + id + '"]');
      if (g) g.scrollIntoView({ block: "center", inline: "nearest" });
      return true;
    };

    render();
  }

  function currentId() {
    try { return decodeURIComponent(location.hash.slice(1)); } catch (e) { return ""; }
  }

  function reveal() {
    var id = currentId();
    if (!id) return;
    document.querySelectorAll(".acl-tree").forEach(function (c) {
      if (c.aclReveal) c.aclReveal(id);
    });
  }

  function init() {
    document.querySelectorAll(".acl-tree").forEach(function (c) {
      if (!c.dataset.ready) { c.dataset.ready = "1"; build(c); }
    });
    reveal();
  }

  window.addEventListener("hashchange", reveal);

  // Material's instant navigation exposes document$; otherwise run on load.
  if (typeof window.document$ !== "undefined" && window.document$.subscribe) {
    window.document$.subscribe(init);
  } else if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
