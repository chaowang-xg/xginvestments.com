/* XG Investments: portfolio map, hero motion and the small touches that answer the visitor.
   The page reads fully without this script, and everything that moves stays still when the device asks for less motion. */
(function () {
  "use strict";

  // marker-ring radius on the 760 x 620 desktop map, per asset type (geometry only; all copy lives in the HTML)
  var RADIUS = { "public": 240, "private": 165, "vc": 90 };

  var doc = document;
  var still = window.matchMedia("(prefers-reduced-motion: reduce)");
  var fine = window.matchMedia("(hover: hover) and (pointer: fine)");
  var hasIO = "IntersectionObserver" in window;
  var each = function (list, fn) { Array.prototype.forEach.call(list, fn); };
  doc.documentElement.classList.add("js");   // the styles lay the page out differently where this script is not running

  var root = doc.getElementById("portfolio");
  var portfolio = root ? initPortfolio(root) : null;
  initLayers(portfolio);
  var hero = doc.querySelector("[data-hero]");
  if (hero) initHero(hero);
  initRest();
  initArrival();
  initTopbar();
  initCompass();

  // ------------------------------------------------------------ portfolio map
  function initPortfolio(root) {
    var state = { lens: "public", hot: null };
    var all = function (sel) { return Array.prototype.slice.call(root.querySelectorAll(sel)); };

    var types = {};
    all(".ghead").forEach(function (g) {
      types[g.dataset.lens] = { name: g.dataset.name, line: g.dataset.line, mini: g.dataset.mini };
    });
    var aiSrc = root.querySelector(".ai-btn[data-name]");
    var AI = { label: aiSrc.dataset.label, name: aiSrc.dataset.name, line: aiSrc.dataset.line };

    var items = {}, order = [], aiGroup = null;
    all(".chip").forEach(function (c) {
      var it = { id: c.dataset.id, t: c.dataset.t, ai: c.hasAttribute("data-ai"), name: c.textContent, line: c.dataset.line };
      items[it.id] = it; order.push(it);
      if (it.ai && !aiGroup) aiGroup = it.t;
    });
    var deg = {};
    all(".mnode").forEach(function (n) { deg[n.dataset.id] = Number(n.dataset.deg); });

    var nodes = all(".mnode, .onode, .chip");
    var lensBtns = all("[data-lens]");
    var aiBtns = all(".ai-btn");
    var edges = all(".orb-edge, .oring");
    var panels = all(".gpanel");
    var live = all("[aria-live]");
    var spoke = root.querySelector(".spoke");
    var map = root.querySelector("[data-map]");
    var orbit = root.querySelector("[data-orbit]");
    var cap = { label: root.querySelector(".cap-label"), name: root.querySelector(".cap-name"), line: root.querySelector(".cap-line") };
    var ocap = { label: root.querySelector(".ocap-label"), name: root.querySelector(".ocap-name"), line: root.querySelector(".ocap-mini") };
    var oline = { label: root.querySelector(".oline-label"), line: root.querySelector(".oline-line") };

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

      // phones show one group's industries at a time; the AI stack view shows the group its industries sit in
      var shown = lens === "ai" ? (aiGroup || "public") : lens;
      panels.forEach(function (p) {
        p.classList.toggle("is-on", p.dataset.group === shown);
        p.classList.toggle("is-ai", lens === "ai");
      });

      var label, name, line, mini;
      if (hot) { label = types[hot.t].name; name = hot.name; line = hot.line; mini = hot.line; }
      else if (lens === "ai") { label = AI.label; name = AI.name; line = AI.line; mini = AI.line; }
      else { label = "Asset type"; name = types[lens].name; line = types[lens].line; mini = types[lens].mini; }
      setText(cap.label, label); setText(cap.name, name); setText(cap.line, line);
      setText(ocap.label, label); setText(ocap.name, name); setText(ocap.line, mini);
      setText(oline.label, label); setText(oline.line, line);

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

    // the visitor picks an industry. On the phone map a tap on another group's marker also brings that group forward
    function pick(id, follow) {
      tourStop(false);
      var it = id ? items[id] : null;
      if (follow && it && !(state.lens === "ai" ? it.ai : it.t === state.lens)) state.lens = it.t;
      state.hot = id; render();
    }
    function setLens(l) { tourStop(false); state.lens = l; state.hot = null; render(); }

    nodes.forEach(function (el) {
      var id = el.dataset.id, onPhoneMap = el.classList.contains("onode");
      el.addEventListener("click", function () { pick(id, onPhoneMap); });
      el.addEventListener("focus", function () { if (state.hot !== id) pick(id, false); });
      if (el.classList.contains("mnode")) el.addEventListener("mouseenter", function () { if (state.hot !== id) pick(id, false); });
    });
    if (map) map.addEventListener("mouseleave", function () { if (state.hot) pick(null, false); });
    lensBtns.forEach(function (b) { b.addEventListener("click", function () { setLens(b.dataset.lens); }); });
    aiBtns.forEach(function (b) { b.addEventListener("click", function () { setLens(state.lens === "ai" ? "public" : "ai"); }); });

    // The first time the map comes into view it lights a few industries in turn, to show that it answers.
    // It runs once, only from the untouched state, and stops for good at the first touch, key or pointer move.
    var tour = { on: false, done: false, timer: 0 };
    function tourStop(clear) {
      tour.done = true;
      clearTimeout(tour.timer);
      if (!tour.on) return;
      tour.on = false;
      live.forEach(function (el) { el.setAttribute("aria-live", "polite"); });
      if (clear) { state.hot = null; render(); }
    }
    function tourStart() {
      if (tour.done || tour.on || still.matches || state.hot || state.lens !== "public") return;
      var mine = order.filter(function (it) { return it.t === "public"; });
      var stops = [0, 2, 4, 6].map(function (i) { return mine[i]; }).filter(Boolean);
      if (stops.length < 2) return;
      tour.on = true;
      live.forEach(function (el) { el.setAttribute("aria-live", "off"); });   // screen readers are not read a tour nobody asked for
      var i = 0;
      (function step() {
        if (!tour.on) return;
        if (i >= stops.length) { tourStop(true); return; }
        state.hot = stops[i++].id; render();
        tour.timer = setTimeout(step, 1500);
      })();
    }
    if (hasIO && !still.matches) {
      var inView = 0;   // the desktop map or the phone map, whichever this layout shows
      var seen = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          if (en.isIntersecting === !!en.target.xgSeen) return;
          en.target.xgSeen = en.isIntersecting;
          inView += en.isIntersecting ? 1 : -1;
        });
        if (tour.done) return;
        if (tour.on) { if (inView <= 0) tourStop(true); return; }   // scrolled away mid-tour: it does not come back
        clearTimeout(tour.timer);   // passed by before it began: it waits for the next visit
        if (inView > 0) tour.timer = setTimeout(tourStart, 1700);   // after the rings have drawn
      }, { threshold: 0.6 });
      if (map) seen.observe(map);
      if (orbit) seen.observe(orbit);
      root.addEventListener("pointerdown", function () { tourStop(true); });
      root.addEventListener("keydown", function () { tourStop(true); });
      if (map) map.addEventListener("pointermove", function (ev) { if (ev.pointerType === "mouse" && tour.on) tourStop(true); });
    }

    render();
    // for the thesis picture: open the map on one view, with one industry picked if it names one
    return {
      show: function (lens, id) {
        tourStop(false);
        state.lens = lens; state.hot = id && items[id] ? id : null;
        render();
      }
    };
  }

  // ------------------------------------------------------------ thesis picture: pick a layer, read its line, follow it to the map
  function initLayers(portfolio) {
    var fig = doc.querySelector("[data-layers]");
    if (!fig) return;
    var rows = Array.prototype.slice.call(fig.querySelectorAll("[data-layer]"));
    var marks = Array.prototype.slice.call(fig.querySelectorAll("[data-mark]"));
    var cap = { label: fig.querySelector(".lcap-label"), name: fig.querySelector(".lcap-name"), line: fig.querySelector(".lcap-line") };
    var link = fig.querySelector("[data-layers-link]");
    if (!rows.length || !cap.label || !cap.name || !cap.line) return;
    var rest = { label: cap.label.getAttribute("data-hint") || cap.label.textContent, name: cap.name.textContent, line: cap.line.textContent };
    var state = { on: null, hot: null };   // on: picked with a tap or click; hot: under the pointer or the keyboard focus

    // a pick sends one pulse up from that plate through the plates above it and out along the ring: each layer carries the next
    var pic = fig.querySelector(".layers-pic");
    var tops = Array.prototype.slice.call(fig.querySelectorAll(".plate")).map(function (g) { return { id: g.getAttribute("data-mark"), el: g.querySelector(".ptop") }; });
    var fans = fig.querySelectorAll(".lfan"), dots = fig.querySelectorAll(".ldot");
    function climb(id) {
      if (still.matches || !pic || !pic.animate) return;
      var base = (getComputedStyle(pic).getPropertyValue("--p-top") || "").trim() || "#647b69";
      var from = -1, wait = 80;
      tops.forEach(function (t, i) { if (t.id === id) from = i; });
      if (from < 0) return;   // the ring is not a plate: its own change of state is its answer
      for (var i = from + 1; i < tops.length; i++, wait += 110) {
        tops[i].el.animate([{ fill: base }, { fill: "#d3dcd4", offset: 0.35 }, { fill: base }], { duration: 640, delay: wait, easing: "ease-out" });
      }
      each(fans, function (f, j) {
        f.animate([{ stroke: "rgba(251, 248, 243, 0.14)" }, { stroke: "rgba(251, 248, 243, 0.8)", offset: 0.35 }, { stroke: "rgba(251, 248, 243, 0.14)" }],
          { duration: 700, delay: wait + j * 40, easing: "ease-out" });
      });
      each(dots, function (d, j) {
        d.animate([{ transform: "scale(1)" }, { transform: "scale(1.65)", offset: 0.35 }, { transform: "scale(1)" }],
          { duration: 700, delay: wait + 120 + j * 40, easing: "ease-out" });
      });
    }

    function render() {
      var id = state.hot || state.on, src = rest;
      rows.forEach(function (b) {
        var mine = b.dataset.layer === id;
        b.classList.toggle("is-on", mine);
        b.setAttribute("aria-pressed", b.dataset.layer === state.on ? "true" : "false");
        if (mine) src = { label: b.dataset.label, name: b.dataset.name, line: b.dataset.line };
      });
      marks.forEach(function (m) { m.classList.toggle("is-on", m.getAttribute("data-mark") === id); });
      [["label", src.label], ["name", src.name], ["line", src.line]].forEach(function (t) {
        if (cap[t[0]].textContent !== t[1]) cap[t[0]].textContent = t[1];
      });
    }
    rows.forEach(function (b) {
      var id = b.dataset.layer;
      b.addEventListener("click", function () {
        state.on = state.on === id ? null : id; state.hot = null; render();
        if (state.on) climb(id);
      });
      b.addEventListener("pointerenter", function (ev) { if (ev.pointerType === "mouse") { state.hot = id; render(); } });
      b.addEventListener("pointerleave", function (ev) { if (ev.pointerType === "mouse" && state.hot === id) { state.hot = null; render(); } });
      b.addEventListener("focus", function () { if (b.matches && b.matches(":focus-visible")) { state.hot = id; render(); } });   // keyboard only
      b.addEventListener("blur", function () { if (state.hot === id) { state.hot = null; render(); } });
      b.addEventListener("keydown", function (ev) { if (ev.key === "Escape" && (state.on || state.hot)) { state.on = null; state.hot = null; render(); } });
    });
    // the link is a plain jump to the portfolio; with the script it also opens the matching view of the map
    if (link && portfolio) link.addEventListener("click", function () {
      if (state.on === "ring") portfolio.show("public", null); else portfolio.show("ai", state.on);
    });
    render();
  }

  // ------------------------------------------------------------ hero: plates drift with the pointer, the network answers it
  function initHero(hero) {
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

    // the network: one copy per layout, only one of them shown
    var nets = [];
    each(art.querySelectorAll(".art"), function (svg) {
      var net = { svg: svg, nodes: {}, links: [] };
      each(svg.querySelectorAll("[data-n]"), function (c) { net.nodes[c.dataset.n] = c; });
      each(svg.querySelectorAll("[data-l]"), function (l) { net.links.push({ a: l.dataset.l.charAt(0), b: l.dataset.l.charAt(1), el: l }); });
      nets.push(net);
    });
    function shown() {
      for (var i = 0; i < nets.length; i++) if (nets[i].svg.getBoundingClientRect().width) return nets[i];
      return null;
    }
    function centers(net) {
      var out = {};
      Object.keys(net.nodes).forEach(function (k) {
        var r = net.nodes[k].getBoundingClientRect();
        out[k] = { x: r.left + r.width / 2, y: r.top + r.height / 2 };
      });
      return out;
    }
    function nearest(net, x, y) {
      var c = centers(net), best = null, bd = Infinity;
      Object.keys(c).forEach(function (k) {
        var d = Math.pow(c[k].x - x, 2) + Math.pow(c[k].y - y, 2);
        if (d < bd) { bd = d; best = k; }
      });
      return best;
    }

    // a pulse travels out from one node along the links, one hop at a time
    function ping(net, start) {
      if (!net || !net.nodes[start] || !net.nodes[start].animate || still.matches) return;
      var depth = {}, todo = [start];
      depth[start] = 0;
      while (todo.length) {
        var k = todo.shift();
        net.links.forEach(function (l) {
          var other = l.a === k ? l.b : (l.b === k ? l.a : null);
          if (other && depth[other] === undefined) { depth[other] = depth[k] + 1; todo.push(other); }
        });
      }
      var HOP = 120;
      Object.keys(depth).forEach(function (k) {
        net.nodes[k].animate([
          { transform: "scale(1)", stroke: "rgba(251, 248, 243, 0.6)", strokeWidth: 0 },
          { transform: "scale(1.7)", stroke: "rgba(251, 248, 243, 0.35)", strokeWidth: 8, offset: 0.35 },
          { transform: "scale(1)", stroke: "rgba(251, 248, 243, 0)", strokeWidth: 14 }
        ], { duration: 700, delay: depth[k] * HOP, easing: "ease-out" });
      });
      net.links.forEach(function (l) {
        if (depth[l.a] === undefined || depth[l.b] === undefined) return;
        l.el.animate([
          { stroke: "#7e9381", strokeWidth: 1 },
          { stroke: "#fbf8f3", strokeWidth: 2.2, offset: 0.3 },
          { stroke: "#7e9381", strokeWidth: 1 }
        ], { duration: 640, delay: Math.min(depth[l.a], depth[l.b]) * HOP + 40, easing: "ease-out" });
      });
    }
    art.addEventListener("pointerdown", function (ev) {
      var net = shown();
      if (net) ping(net, nearest(net, ev.clientX, ev.clientY));
    });

    // nodes near the pointer brighten, with the links between them
    var near = 0, mx = 0, my = 0;
    function mark() {
      near = 0;
      var net = shown();
      if (!net) return;
      var c = centers(net), lit = {}, R2 = 78 * 78;
      Object.keys(c).forEach(function (k) { lit[k] = Math.pow(c[k].x - mx, 2) + Math.pow(c[k].y - my, 2) < R2; });
      Object.keys(lit).forEach(function (k) { net.nodes[k].classList.toggle("is-near", lit[k]); });
      net.links.forEach(function (l) { l.el.classList.toggle("is-near", !!(lit[l.a] || lit[l.b])); });
    }
    function clearNear() {
      nets.forEach(function (net) {
        Object.keys(net.nodes).forEach(function (k) { net.nodes[k].classList.remove("is-near"); });
        net.links.forEach(function (l) { l.el.classList.remove("is-near"); });
      });
    }
    art.addEventListener("pointermove", function (ev) {
      if (ev.pointerType !== "mouse" || still.matches) return;
      mx = ev.clientX; my = ev.clientY;
      if (!near) near = requestAnimationFrame(mark);
    });
    art.addEventListener("pointerleave", clearNear);

    // once, shortly after the page opens, the network wakes from its center
    if (!still.matches) setTimeout(function () { var net = shown(); if (net && window.scrollY < 200) ping(net, "F"); }, 1400);
  }

  // ------------------------------------------------------------ the compass needle follows the pointer and swings back to its heading
  function initCompass() {
    var needle = doc.querySelector("[data-needle]");
    if (!needle || !needle.closest) return;
    var card = needle.closest(".card"), zone = needle.closest(".cards") || card, svg = needle.ownerSVGElement;
    if (!card || !svg) return;
    var REST = 30;   // the heading the needle is drawn at, in degrees clockwise from north
    var angle = 0, frame = 0, px = 0, py = 0, timer = 0;
    function lead() {
      frame = 0;
      var r = svg.getBoundingClientRect();
      var cx = r.left + r.width * 0.5, cy = r.top + r.height * 0.5;
      var want = Math.atan2(py - cy, px - cx) * 180 / Math.PI + 90 - REST;
      angle += ((want - angle + 540) % 360) - 180;   // the short way round from where it is
      needle.classList.add("is-led");
      needle.style.transform = "rotate(" + angle.toFixed(1) + "deg)";
    }
    function release() {
      if (!needle.classList.contains("is-led")) return;
      var back = ((angle % 360) + 540) % 360 - 180;   // the same heading, written so that the swing home is the short one
      needle.style.transition = "none";
      needle.style.transform = "rotate(" + back.toFixed(1) + "deg)";
      needle.getBoundingClientRect();
      needle.style.transition = "";
      needle.classList.remove("is-led");
      needle.style.transform = "";
      angle = 0;
    }
    zone.addEventListener("pointermove", function (ev) {
      if (ev.pointerType !== "mouse" || still.matches) return;
      px = ev.clientX; py = ev.clientY;
      if (!frame) frame = requestAnimationFrame(lead);
    });
    zone.addEventListener("pointerleave", function (ev) { if (ev.pointerType === "mouse") release(); });   // a lifted finger also "leaves"
    card.addEventListener("pointerdown", function (ev) {
      if (ev.pointerType === "mouse" || still.matches) return;
      px = ev.clientX; py = ev.clientY; lead();
      clearTimeout(timer); timer = setTimeout(release, 650);
    });
  }

  // ------------------------------------------------------------ moving pieces rest while they are off screen
  function initRest() {
    if (!hasIO) return;
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { en.target.classList.toggle("is-resting", !en.isIntersecting); });
    }, { rootMargin: "120px 0px" });
    each(doc.querySelectorAll(".hero-art, .layers-pic, .cards, .pf-wide, .pf-narrow .orbit, .venn"), function (el) { io.observe(el); });
  }

  // ------------------------------------------------------------ sections ease in the first time they come into view
  function initArrival() {
    var blocks = doc.querySelectorAll("[data-reveal]");
    if (!hasIO || still.matches || !blocks.length) return;
    doc.documentElement.classList.add("js-motion");
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        en.target.classList.add("is-in");
        io.unobserve(en.target);
      });
    }, { threshold: 0.12, rootMargin: "0px 0px -6% 0px" });
    each(blocks, function (el) { io.observe(el); });
    // a picture that builds itself waits until about half of it is in view, so the first pieces are not set down unseen
    var built = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        en.target.classList.add("is-in");
        built.unobserve(en.target);
      });
    }, { threshold: 0.45 });
    each(doc.querySelectorAll("[data-build]"), function (el) { built.observe(el); });
  }

  // ------------------------------------------------------------ slim bar: shows once the header has scrolled away, marks the current section
  function initTopbar() {
    var bar = doc.querySelector("[data-topbar]"), head = doc.querySelector("[data-header]");
    if (!bar || !head || !hasIO) return;
    // Only one of the two menus takes the keyboard at a time: the page header while it is in view, the bar once it is not.
    // A menu that still holds the focus is left alone until the focus moves on.
    var on = false;
    function sync() {
      var show = on ? bar : head, hide = on ? head : bar;
      show.removeAttribute("inert");
      if (!hide.contains(doc.activeElement)) hide.setAttribute("inert", "");
    }
    new IntersectionObserver(function (entries) {
      on = !entries[entries.length - 1].isIntersecting;
      bar.classList.toggle("is-on", on);
      sync();
    }).observe(head);
    each([head, bar], function (el) { el.addEventListener("focusout", function () { setTimeout(sync, 0); }); });

    var links = {}, ids = [], inView = {};
    each(bar.querySelectorAll("nav a"), function (a) {
      var id = a.getAttribute("href").slice(1);
      if (doc.getElementById(id)) { links[id] = a; ids.push(id); }
    });
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { inView[en.target.id] = en.isIntersecting; });
      var now = null;
      ids.forEach(function (id) { if (inView[id]) now = id; });
      if (!now) return;   // between two sections the last one stays marked
      ids.forEach(function (id) {
        if (id === now) links[id].setAttribute("aria-current", "location"); else links[id].removeAttribute("aria-current");
      });
    }, { rootMargin: "-45% 0px -55% 0px" });   // a line a little above the middle of the window
    ids.forEach(function (id) { spy.observe(doc.getElementById(id)); });
  }
})();
