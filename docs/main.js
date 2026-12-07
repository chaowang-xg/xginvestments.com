/* XG Investments: portfolio map and hero motion. The page reads fully without this script. */
(function () {
  "use strict";

  // marker-ring radius on the 760 x 620 desktop map, per asset type (geometry only; all copy lives in the HTML)
  var RADIUS = { "public": 240, "private": 165, "vc": 90 };

  var root = document.getElementById("portfolio");
  if (root) initPortfolio(root);
  var hero = document.querySelector("[data-hero]");
  if (hero) initHero(hero);

  function initPortfolio(root) {
    var state = { lens: "public", hot: null };
    var all = function (sel) { return Array.prototype.slice.call(root.querySelectorAll(sel)); };

    var types = {};
    all(".ghead").forEach(function (g) {
      types[g.dataset.lens] = { name: g.dataset.name, line: g.dataset.line, mini: g.dataset.mini };
    });
    var aiSrc = root.querySelector(".ai-btn[data-name]");
    var AI = { label: aiSrc.dataset.label, name: aiSrc.dataset.name, line: aiSrc.dataset.line };

    var items = {};
    all(".chip").forEach(function (c) {
      items[c.dataset.id] = { id: c.dataset.id, t: c.dataset.t, ai: c.hasAttribute("data-ai"), name: c.textContent, line: c.dataset.line };
    });
    var deg = {};
    all(".mnode").forEach(function (n) { deg[n.dataset.id] = Number(n.dataset.deg); });

    var nodes = all(".mnode, .onode, .chip");
    var lensBtns = all("[data-lens]");
    var aiBtns = all(".ai-btn");
    var edges = all(".orb-edge, .oring");
    var spoke = root.querySelector(".spoke");
    var map = root.querySelector("[data-map]");
    var orbit = root.querySelector("[data-orbit]");
    var cap = { label: root.querySelector(".cap-label"), name: root.querySelector(".cap-name"), line: root.querySelector(".cap-line") };
    var ocap = { label: root.querySelector(".ocap-label"), name: root.querySelector(".ocap-name"), line: root.querySelector(".ocap-mini") };
    var details = all("[data-detail]");

    function setText(el, v) { if (el && el.textContent !== v) el.textContent = v; }

    function render() {
      var lens = state.lens, hot = state.hot ? items[state.hot] : null;
      var isLit = function (it) { return lens === "ai" ? it.ai : it.t === lens; };

      nodes.forEach(function (el) {
        var it = items[el.dataset.id];
        if (!it) return;
        var h = hot && hot.id === it.id;
        el.classList.toggle("is-lit", isLit(it) && !h);
        el.classList.toggle("is-hot", !!h);
        if (el.classList.contains("chip")) el.setAttribute("aria-pressed", h ? "true" : "false");
      });
      lensBtns.forEach(function (b) {
        var on = b.dataset.lens === lens;
        b.classList.toggle("is-active", on);
        b.setAttribute("aria-pressed", on ? "true" : "false");
      });
      aiBtns.forEach(function (b) { b.setAttribute("aria-pressed", lens === "ai" ? "true" : "false"); });
      edges.forEach(function (el) {
        var t = el.dataset.t;
        el.classList.toggle("is-edge", lens === t || (!!hot && hot.t === t));
      });
      if (orbit) orbit.classList.toggle("is-ai", lens === "ai");

      var label, name, line, mini;
      if (hot) { label = types[hot.t].name; name = hot.name; line = hot.line; mini = hot.line; }
      else if (lens === "ai") { label = AI.label; name = AI.name; line = AI.line; mini = AI.line; }
      else { label = "Asset type"; name = types[lens].name; line = types[lens].line; mini = types[lens].mini; }
      setText(cap.label, label); setText(cap.name, name); setText(cap.line, line);
      setText(ocap.label, label); setText(ocap.name, name); setText(ocap.line, mini);

      details.forEach(function (d) { setText(d, hot && hot.t === d.dataset.detail ? hot.line : ""); });

      if (spoke) {
        if (hot && deg[hot.id] !== undefined) {
          spoke.style.width = (RADIUS[hot.t] / 7.6) + "%";
          spoke.style.transform = "rotate(" + deg[hot.id] + "deg)";
          spoke.style.opacity = "1";
        } else {
          spoke.style.opacity = "0";
        }
      }
    }

    function setHot(id) { if (state.hot !== id) { state.hot = id; render(); } }
    function setLens(l) { state.lens = l; state.hot = null; render(); }

    nodes.forEach(function (el) {
      var id = el.dataset.id;
      el.addEventListener("click", function () { setHot(id); });
      el.addEventListener("focus", function () { setHot(id); });
      if (el.classList.contains("mnode")) el.addEventListener("mouseenter", function () { setHot(id); });
    });
    if (map) map.addEventListener("mouseleave", function () { setHot(null); });
    lensBtns.forEach(function (b) { b.addEventListener("click", function () { setLens(b.dataset.lens); }); });
    aiBtns.forEach(function (b) { b.addEventListener("click", function () { setLens(state.lens === "ai" ? "public" : "ai"); }); });

    render();
  }

  function initHero(hero) {
    var fine = window.matchMedia("(hover: hover) and (pointer: fine)");
    var still = window.matchMedia("(prefers-reduced-motion: reduce)");
    var art = hero.querySelector(".hero-art");
    if (!art) return;
    var frame = 0, nx = 0, ny = 0;
    function apply() {
      frame = 0;
      art.style.setProperty("--px", nx.toFixed(3));
      art.style.setProperty("--py", ny.toFixed(3));
    }
    function queue() { if (!frame) frame = requestAnimationFrame(apply); }
    hero.addEventListener("mousemove", function (ev) {
      if (!fine.matches || still.matches) return;
      var r = hero.getBoundingClientRect();
      var x = (ev.clientX - r.left) / r.width - 0.5, y = (ev.clientY - r.top) / r.height - 0.5;
      if (Math.abs(x - nx) > 0.01 || Math.abs(y - ny) > 0.01) { nx = x; ny = y; queue(); }
    });
    hero.addEventListener("mouseleave", function () { nx = 0; ny = 0; queue(); });
  }
})();
