/* Interactive figures for "Polynomial functors: shapes and reverse wiring".
   Every figure is an inline SVG rendered by this file. No dependencies. */
(function () {
  "use strict";

  var P = {
    paper: "#FBF7F0",
    card: "#FFFDF8",
    ink: "#23272E",
    muted: "#7A7468",
    line: "#E6DCCB",
    lineSoft: "#EFE5D6",
    red: "#BF4A32",
    redDark: "#8E3324",
    redPale: "#FFF6EF",
    green: "#2F7D6B",
    greenPale: "#ECF4F0",
    amber: "#B8863B",
    amberDeep: "#946326",
    amberPale: "#F8F0E3"
  };

  var TOKENS = [
    { label: "A", fill: P.green },
    { label: "B", fill: P.red },
    { label: "C", fill: P.amberDeep }
  ];

  function esc(value) {
    return String(value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function tokenSpan(i) {
    var t = TOKENS[i % TOKENS.length];
    return '<span class="pf-inline-token" style="background:' + t.fill + '">' + t.label + "</span>";
  }

  function btn(label, key, pressed, extraAttrs) {
    extraAttrs = extraAttrs || "";
    var state = pressed === undefined ? "" : ' aria-pressed="' + (pressed ? "true" : "false") + '"';
    return '<button type="button" class="pf-btn" data-key="' + key + '"' + state + " " + extraAttrs + ">" + label + "</button>";
  }

  function group(label, inner) {
    return '<span class="pf-group" role="group" aria-label="' + esc(label) + '"><span class="pf-label">' + label + "</span>" + inner + "</span>";
  }

  function tokenLabel(i) {
    return TOKENS[i % TOKENS.length].label;
  }

  function tokenFill(i) {
    return TOKENS[i % TOKENS.length].fill;
  }

  function svgShell(id, height, title, desc, body, defs) {
    return (
      '<svg class="pf-svg" viewBox="0 0 820 ' + height + '" role="group" aria-labelledby="' + id + '-title ' + id + '-desc" xmlns="http://www.w3.org/2000/svg">' +
      '<title id="' + id + '-title">' + esc(title) + "</title>" +
      '<desc id="' + id + '-desc">' + esc(desc) + "</desc>" +
      "<defs>" + (defs || "") + "</defs>" +
      '<rect x="0" y="0" width="820" height="' + height + '" fill="' + P.paper + '"/>' +
      body +
      "</svg>"
    );
  }

  function markerDef(id, color) {
    return (
      '<marker id="' + id + '" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">' +
      '<path d="M 0 0 L 10 5 L 0 10 z" fill="' + color + '"/>' +
      "</marker>"
    );
  }

  function focusAfter(root, key) {
    if (!key) return;
    var el = root.querySelector('[data-key="' + key + '"]');
    if (el) el.focus({ preventScroll: true });
  }

  document.addEventListener("keydown", function (event) {
    if (event.key !== "Enter" && event.key !== " ") return;
    var target = event.target && event.target.closest ? event.target.closest('[role="button"][data-key]') : null;
    if (!target) return;
    event.preventDefault();
    target.dispatchEvent(new MouseEvent("click", { bubbles: true, cancelable: true, view: window }));
  });

  /* =========================================================
     1. Shapes and ports
     ========================================================= */
  function initShapes(root) {
    var toolbar = root.querySelector("[data-pf-controls]");
    var stage = root.querySelector("[data-pf-stage]");
    var readout = root.querySelector("[data-pf-readout]");

    var families = {
      maybe: {
        name: "Maybe",
        formula: "Maybe(X) = 1 + X",
        shapes: [
          { id: "nothing", name: "Nothing", short: "Nothing", arity: 0 },
          { id: "just", name: "Just", short: "Just", arity: 1 }
        ],
        total: function (k) { return "1 + k = " + (1 + k) + " 种"; }
      },
      pair: {
        name: "Pair",
        formula: "Pair(X) = X²",
        shapes: [
          { id: "pair", name: "Pair", short: "Pair", arity: 2 }
        ],
        total: function (k) { return "k² = " + (k * k) + " 种"; }
      },
      list: {
        name: "List",
        formula: "List(X) = Σₙ Xⁿ",
        shapes: [0, 1, 2, 3, 4, 5].map(function (n) {
          return { id: "list-" + n, name: "长度 " + n, short: String(n), arity: n, n: n };
        }),
        total: null
      },
      bool: {
        name: "Bool",
        formula: "Bool(X) = 1 + 1",
        shapes: [
          { id: "true", name: "True", short: "True", arity: 0 },
          { id: "false", name: "False", short: "False", arity: 0 }
        ],
        total: function () { return "1 + 1 = 2 种"; }
      }
    };

    var defaults = { maybe: "just", pair: "pair", list: "list-2", bool: "true" };
    var state = { family: "maybe", shape: "just", k: 3, fills: {} };

    Object.keys(families).forEach(function (f) {
      families[f].shapes.forEach(function (shape) {
        state.fills[shape.id] = Array.from({ length: shape.arity }, function (_, i) { return i % 3; });
      });
    });

    function family() { return families[state.family]; }
    function shape() { return family().shapes.filter(function (s) { return s.id === state.shape; })[0]; }
    function fills() { return state.fills[state.shape]; }
    function shapeFills(s) { return state.fills[s.id]; }

    function elementHTML() {
      var s = shape();
      var f = fills();
      if (state.family === "maybe") {
        return s.id === "nothing" ? "Nothing" : "Just(" + tokenSpan(f[0]) + ")";
      }
      if (state.family === "pair") {
        return "(" + tokenSpan(f[0]) + ", " + tokenSpan(f[1]) + ")";
      }
      if (state.family === "list") {
        if (!f.length) return "[]";
        return "[" + f.map(function (v) { return tokenSpan(v); }).join(", ") + "]";
      }
      return s.name;
    }

    function elementPlain() {
      var s = shape();
      var f = fills();
      if (state.family === "maybe") {
        return s.id === "nothing" ? "Nothing" : "Just(" + tokenLabel(f[0]) + ")";
      }
      if (state.family === "pair") {
        return "(" + tokenLabel(f[0]) + ", " + tokenLabel(f[1]) + ")";
      }
      if (state.family === "list") {
        if (!f.length) return "[]";
        return "[" + f.map(tokenLabel).join(", ") + "]";
      }
      return s.name;
    }

    function countHTML() {
      var s = shape();
      var k = state.k;
      var own = "这一形状：|X|<sup>" + s.arity + "</sup> = " + k + "<sup>" + s.arity + "</sup> = " + Math.pow(k, s.arity) + " 种填法";
      var total;
      if (state.family === "list") {
        total = "全部形状：长度 0,1,2,…；这里只画到长度 5。";
      } else {
        total = "全部形状：" + family().total(k) + "。";
      }
      return own + "。" + total;
    }

    function toolbarHTML() {
      var famButtons = Object.keys(families).map(function (key) {
        return btn(families[key].name, "family-" + key, state.family === key, 'data-family="' + key + '"');
      }).join("");
      var shapeButtons = family().shapes.map(function (s) {
        return btn(s.short, "tb-shape-" + s.id, state.shape === s.id, 'data-shape="' + s.id + '"');
      }).join("");
      var kButtons = [1, 2, 3].map(function (k) {
        return btn(k + " 个", "k-" + k, state.k === k, 'data-k="' + k + '"');
      }).join("");
      return (
        group("类型", famButtons) +
        group("形状", shapeButtons) +
        group("X 的值", kButtons) +
        '<span class="pf-hint">点端口换值 · 形状不随 X 改变</span>'
      );
    }

    function svgHTML() {
      var fam = family();
      var s = shape();
      var f = fills();
      var shapes = fam.shapes;
      var left = { x: 24, y: 82, w: 334, h: 360 };
      var right = { x: 382, y: 82, w: 414, h: 360 };
      var cols = shapes.length === 1 ? 1 : 2;
      var cardW = 144;
      var cardH = 80;
      var gapX = 12;
      var gapY = 12;
      var gridW = cols * cardW + (cols - 1) * gapX;
      var startX = left.x + (left.w - gridW) / 2;
      var startY = left.y + 62;

      var cards = shapes.map(function (item, i) {
        var col = i % cols;
        var row = Math.floor(i / cols);
        var x = startX + col * (cardW + gapX);
        var y = startY + row * (cardH + gapY);
        var selected = item.id === s.id;
        var dots = "";
        if (item.arity === 0) {
          dots = '<line x1="' + (x + cardW / 2 - 11) + '" y1="' + (y + cardH - 15) + '" x2="' + (x + cardW / 2 + 11) + '" y2="' + (y + cardH - 15) + '" stroke="' + (selected ? P.red : P.line) + '" stroke-width="2" stroke-linecap="round"/>';
        } else {
          var show = Math.min(item.arity, 7);
          var span = (show - 1) * 9;
          for (var d = 0; d < show; d++) {
            dots += '<circle cx="' + (x + cardW / 2 - span / 2 + d * 9) + '" cy="' + (y + cardH - 15) + '" r="2.4" fill="' + (selected ? P.red : "#B8AD9B") + '"/>';
          }
        }
        return (
          '<g class="pf-clickable' + (selected ? " pf-pop" : "") + '" data-shape="' + item.id + '" data-key="card-shape-' + item.id + '" tabindex="0" role="button" aria-label="形状 ' + esc(item.name) + "，" + item.arity + ' 个端口">' +
          '<rect x="' + x + '" y="' + y + '" width="' + cardW + '" height="' + cardH + '" rx="11" fill="' + (selected ? P.redPale : P.card) + '" stroke="' + (selected ? P.red : P.line) + '" stroke-width="' + (selected ? 2 : 1.2) + '"/>' +
          '<text x="' + (x + cardW / 2) + '" y="' + (y + 29) + '" text-anchor="middle" font-size="15.5" font-weight="600">' + esc(item.name) + "</text>" +
          '<text x="' + (x + cardW / 2) + '" y="' + (y + 49) + '" text-anchor="middle" font-size="11" class="pf-muted">' + item.arity + " 个端口</text>" +
          dots +
          "</g>"
        );
      }).join("");

      var cardX = right.x + 34;
      var cardY = right.y + 54;
      var cardW2 = right.w - 68;
      var cardH2 = 96;
      var selectedCard =
        '<g class="pf-pop">' +
        '<rect x="' + cardX + '" y="' + cardY + '" width="' + cardW2 + '" height="' + cardH2 + '" rx="14" fill="' + P.redPale + '" stroke="' + P.red + '" stroke-width="2"/>' +
        '<text x="' + (cardX + cardW2 / 2) + '" y="' + (cardY + 36) + '" text-anchor="middle" font-size="22" font-weight="600" class="pf-serif">' + esc(s.name) + "</text>" +
        '<text x="' + (cardX + cardW2 / 2) + '" y="' + (cardY + 60) + '" text-anchor="middle" font-size="11.5" class="pf-muted">形状决定了哪些端口存在</text>' +
        '<text x="' + (cardX + cardW2 / 2) + '" y="' + (cardY + 80) + '" text-anchor="middle" font-size="11.5" class="pf-muted">' + s.arity + " 个端口 · 与 X 无关</text>" +
        "</g>";

      var portCenterY = 300;
      var ports = "";
      if (s.arity === 0) {
        ports =
          '<g class="pf-pop">' +
          '<line x1="520" y1="' + portCenterY + '" x2="660" y2="' + portCenterY + '" stroke="' + P.line + '" stroke-width="2" stroke-linecap="round"/>' +
          '<text x="590" y="' + (portCenterY + 28) + '" text-anchor="middle" font-size="13" class="pf-muted">没有端口：X⁰ = 1，只有一种填法</text>' +
          "</g>";
      } else {
        var spacing = 62;
        var startPortX = 589 - (s.arity - 1) * spacing / 2;
        for (var p = 0; p < s.arity; p++) {
          var px = startPortX + p * spacing;
          var t = TOKENS[f[p] % 3];
          ports +=
            '<g class="pf-clickable" data-port="' + p + '" data-key="port-' + p + '" tabindex="0" role="button" aria-label="端口 ' + p + "，当前 " + t.label + '，点击换值">' +
            '<circle cx="' + px + '" cy="' + portCenterY + '" r="31" fill="transparent"/>' +
            '<circle cx="' + px + '" cy="' + portCenterY + '" r="26" fill="' + P.card + '" stroke="' + P.line + '" stroke-width="1.4"/>' +
            '<circle cx="' + px + '" cy="' + portCenterY + '" r="21" fill="' + t.fill + '" class="pf-pop"/>' +
            '<text x="' + px + '" y="' + (portCenterY + 6) + '" text-anchor="middle" font-size="18" font-weight="700" fill="#FFF9F0">' + t.label + "</text>" +
            '<text x="' + px + '" y="' + (portCenterY - 37) + '" text-anchor="middle" font-size="11" class="pf-mono pf-muted">' + p + "</text>" +
            '<text x="' + px + '" y="' + (portCenterY + 50) + '" text-anchor="middle" font-size="10" class="pf-muted">点击 ↻</text>' +
            "</g>";
        }
      }

      var body =
        '<text x="410" y="36" text-anchor="middle" font-size="23" class="pf-math">' + esc(fam.formula) + "</text>" +
        '<text x="410" y="61" text-anchor="middle" font-size="12.5" class="pf-muted">P(X) 的一个元素：先选一个形状，再给它的每个端口填入 X</text>' +
        '<rect x="' + left.x + '" y="' + left.y + '" width="' + left.w + '" height="' + left.h + '" rx="16" fill="' + P.card + '" stroke="' + P.line + '"/>' +
        '<rect x="' + right.x + '" y="' + right.y + '" width="' + right.w + '" height="' + right.h + '" rx="16" fill="' + P.card + '" stroke="' + P.line + '"/>' +
        '<text x="' + (left.x + 18) + '" y="' + (left.y + 28) + '" font-size="12" font-weight="600" fill="' + P.muted + '">① 形状 s</text>' +
        '<text x="' + (left.x + 18) + '" y="' + (left.y + 46) + '" font-size="11.5" class="pf-muted">不同的形状，端口数可以不同</text>' +
        '<text x="' + (right.x + 18) + '" y="' + (right.y + 28) + '" font-size="12" font-weight="600" fill="' + P.muted + '">② 选中的形状 + 端口填值</text>' +
        cards +
        selectedCard +
        ports +
        '<rect x="' + (right.x + 34) + '" y="' + (right.y + 282) + '" width="' + (right.w - 68) + '" height="52" rx="10" fill="' + P.paper + '" stroke="' + P.lineSoft + '"/>' +
        '<text x="' + (right.x + 52) + '" y="' + (right.y + 303) + '" font-size="11" class="pf-muted">这个元素是</text>' +
        '<text x="' + (right.x + 52) + '" y="' + (right.y + 324) + '" font-size="17" font-weight="600">' + esc(elementPlain()) + "</text>" +
        '<text x="' + (right.x + 18) + '" y="' + (right.y + 352) + '" font-size="11.5" class="pf-muted">形状固定时，填法数是 |X| 的端口数次方</text>';

      return svgShell(
        "pf-shapes",
        456,
        "形状与端口：多项式函子的模板机器",
        "选择 Maybe、Pair、List 或 Bool，查看一个形状的端口如何被数据 X 填充；形状本身不依赖 X。",
        body
      );
    }

    function commit(focus) {
      toolbar.innerHTML = toolbarHTML();
      stage.innerHTML = svgHTML();
      readout.innerHTML =
        "<strong>当前元素：</strong>" + elementHTML() + "　·　" + countHTML() +
        '<br><span class="pf-hint">形状是模板，数据只是把每个端口填满；改变 X 的大小不会改变形状的个数与端口数。</span>';
      focusAfter(root, focus);
    }

    root.addEventListener("click", function (event) {
      var t = event.target.closest("[data-family], [data-shape], [data-port], [data-k]");
      if (!t) return;
      if (t.hasAttribute("data-family")) {
        state.family = t.getAttribute("data-family");
        state.shape = defaults[state.family];
        commit(t.getAttribute("data-key"));
        return;
      }
      if (t.hasAttribute("data-shape")) {
        state.shape = t.getAttribute("data-shape");
        commit(t.getAttribute("data-key"));
        return;
      }
      if (t.hasAttribute("data-k")) {
        state.k = Number(t.getAttribute("data-k"));
        Object.keys(state.fills).forEach(function (key) {
          state.fills[key] = state.fills[key].map(function (v) { return v % state.k; });
        });
        commit(t.getAttribute("data-key"));
        return;
      }
      if (t.hasAttribute("data-port")) {
        var port = Number(t.getAttribute("data-port"));
        var f = fills();
        f[port] = (f[port] + 1) % state.k;
        commit(t.getAttribute("data-key"));
      }
    });

    commit();
  }

  /* =========================================================
     2. A polynomial map: choose a shape, wire ports backwards
     ========================================================= */
  function initWiring(root) {
    var toolbar = root.querySelector("[data-pf-controls]");
    var stage = root.querySelector("[data-pf-stage]");
    var readout = root.querySelector("[data-pf-readout]");

    function listShapes() {
      return [0, 1, 2, 3, 4, 5].map(function (n) {
        return { id: "n" + n, name: "长度 " + n, short: String(n), arity: n, n: n };
      });
    }
    var maybeShapes = [
      { id: "nothing", name: "Nothing", short: "Nothing", arity: 0, n: 0 },
      { id: "just", name: "Just", short: "Just", arity: 1, n: 1 }
    ];

    var maps = {
      safeHead: {
        label: "safeHead",
        P: "List",
        Q: "Maybe",
        defaultSource: "n2",
        shapes: listShapes(),
        target: function (s) {
          return s.n === 0
            ? { name: "Nothing", arity: 0, ports: [] }
            : { name: "Just", arity: 1, ports: [0] };
        }
      },
      singleton: {
        label: "singleton",
        P: "Maybe",
        Q: "List",
        defaultSource: "nothing",
        shapes: maybeShapes,
        target: function (s) {
          return s.id === "nothing"
            ? { name: "[]", arity: 0, ports: [] }
            : { name: "[·]", arity: 1, ports: [0] };
        }
      },
      impossible: {
        label: "?",
        P: "Maybe",
        Q: "Pair",
        defaultSource: "nothing",
        shapes: maybeShapes,
        target: function (s) {
          return { name: "Pair", arity: 2, ports: s.id === "nothing" ? [null, null] : [0, 0] };
        }
      }
    };

    var state = { map: "safeHead", source: "n2", data: [0, 1, 2, 0, 1] };

    function map() { return maps[state.map]; }
    function source() { return map().shapes.filter(function (s) { return s.id === state.source; })[0]; }
    function target() { return map().target(source()); }

    function listLiteralHTML(values) {
      if (!values.length) return "[]";
      return "[" + values.map(tokenSpan).join(", ") + "]";
    }

    function resultHTML() {
      var s = source();
      var vals = state.data.slice(0, s.arity);
      if (state.map === "safeHead") {
        return s.n === 0 ? "Nothing" : "Just(" + tokenSpan(vals[0]) + ")";
      }
      if (state.map === "singleton") {
        return s.id === "nothing" ? "[]" : "[" + tokenSpan(vals[0]) + "]";
      }
      if (s.id === "nothing") return "——（无解）";
      return "Pair(" + tokenSpan(vals[0]) + ", " + tokenSpan(vals[0]) + ")";
    }

    function explanation() {
      var s = source();
      var vals = state.data.slice(0, s.arity);
      if (state.map === "safeHead") {
        if (s.n === 0) {
          return "长度 0 的 List 形状选到 Nothing；两边都没有端口，不需要接线。";
        }
        return "Just 的端口 0 接到 List 的端口 0；端口 1 以后没有目标端口读取，被丢弃。";
      }
      if (state.map === "singleton") {
        if (s.id === "nothing") return "Nothing 没有端口，选到长度 0 的 List；目标也没有端口。";
        return "长度 1 的 List 的端口 0 从 Maybe 的端口 0 读值；它必须喂给源数据的那个位置。";
      }
      if (s.id === "nothing") {
        return "Nothing 没有端口，Pair 却有两个端口，没有任何来源可接。取 X 为空集看最清楚：Maybe(∅) 有 Nothing，Pair(∅) 没有元素。";
      }
      return "Just 时可以把 Pair 的两个端口都接到 Maybe 的唯一端口 0，得到 Pair(" + tokenLabel(vals[0]) + ", " + tokenLabel(vals[0]) + ")；但只要 Nothing 无解，整个映射就不存在。";
    }

    function toolbarHTML() {
      var mapButtons = [
        btn("safeHead : List→Maybe", "map-safeHead", state.map === "safeHead", 'data-map="safeHead"'),
        btn("singleton : Maybe→List", "map-singleton", state.map === "singleton", 'data-map="singleton"'),
        btn("? : Maybe→Pair", "map-impossible", state.map === "impossible", 'data-map="impossible"')
      ].join("");
      var srcButtons = map().shapes.map(function (s) {
        return btn(s.short, "w-source-" + s.id, state.source === s.id, 'data-source="' + s.id + '"');
      }).join("");
      return (
        group("映射", mapButtons) +
        group(state.map === "safeHead" ? "源形状（List 长度）" : "源形状", srcButtons) +
        '<span class="pf-hint">点下方 P 的端口换数据</span>'
      );
    }

    function svgHTML() {
      var m = map();
      var s = source();
      var tg = target();
      var vals = state.data.slice(0, s.arity);
      var topY = 86;
      var cardH = 96;
      var srcX = 42;
      var tgtX = 502;
      var cardW = 278;
      var targetX = 502;
      var targetW = 276;

      var markers = markerDef("pf-w2-arrow-shape", P.ink);
      [0, 1, 2].forEach(function (i) { markers += markerDef("pf-w2-arrow-" + i, TOKENS[i].fill); });

      var sourceCard =
        '<g class="pf-pop">' +
        '<rect x="' + srcX + '" y="' + topY + '" width="' + cardW + '" height="' + cardH + '" rx="14" fill="' + P.card + '" stroke="' + P.ink + '" stroke-width="1.4"/>' +
        '<text x="' + (srcX + 18) + '" y="' + (topY + 23) + '" font-size="11.5" class="pf-muted">源 P = ' + esc(m.P) + "</text>" +
        '<text x="' + (srcX + cardW / 2) + '" y="' + (topY + 56) + '" text-anchor="middle" font-size="21" font-weight="600">' + esc(s.name) + "</text>" +
        '<text x="' + (srcX + cardW / 2) + '" y="' + (topY + 79) + '" text-anchor="middle" font-size="11" class="pf-muted">' + s.arity + " 个端口</text>" +
        "</g>";

      var targetCard =
        '<g class="pf-pop">' +
        '<rect x="' + targetX + '" y="' + topY + '" width="' + targetW + '" height="' + cardH + '" rx="14" fill="' + P.redPale + '" stroke="' + P.red + '" stroke-width="1.8"/>' +
        '<text x="' + (targetX + 18) + '" y="' + (topY + 23) + '" font-size="11.5" class="pf-muted">目标 Q = ' + esc(m.Q) + "</text>" +
        '<text x="' + (targetX + targetW / 2) + '" y="' + (topY + 56) + '" text-anchor="middle" font-size="21" font-weight="600">' + esc(tg.name) + "</text>" +
        '<text x="' + (targetX + targetW / 2) + '" y="' + (topY + 79) + '" text-anchor="middle" font-size="11" class="pf-muted">' + tg.arity + " 个端口</text>" +
        "</g>";

      var shapeArrow =
        '<g>' +
        '<line x1="342" y1="136" x2="486" y2="136" stroke="' + P.ink + '" stroke-width="1.4" marker-end="url(#pf-w2-arrow-shape)"/>' +
        '<text x="414" y="121" text-anchor="middle" font-size="12" class="pf-muted">选形状 shapeOf(s)</text>' +
        '<text x="414" y="155" text-anchor="middle" font-size="10.5" class="pf-muted">只依赖源形状</text>' +
        "</g>";

      var panel = { x: 30, y: 208, w: 760, h: 282 };
      var targetY = 304;
      var sourceY = 410;
      var tCount = tg.arity;
      var sCount = s.arity;
      var tXs = [];
      var sXs = [];
      var i;
      if (tCount === 1) tXs = [500];
      else if (tCount === 2) tXs = [420, 580];
      else if (tCount > 2) {
        for (i = 0; i < tCount; i++) tXs.push(500 + (i - (tCount - 1) / 2) * 70);
      }
      if (sCount === 1) sXs = [500];
      else if (sCount > 1) {
        var sGap = sCount >= 5 ? 70 : 78;
        for (i = 0; i < sCount; i++) sXs.push(500 + (i - (sCount - 1) / 2) * sGap);
      }

      var targetRow = "";
      if (!tCount) {
        targetRow = '<text x="500" y="' + (targetY + 5) + '" text-anchor="middle" font-size="12.5" class="pf-muted">（没有端口）</text>';
      } else {
        tg.ports.forEach(function (srcIndex, j) {
          var x = tXs[j];
          if (srcIndex === null) {
            targetRow +=
              '<g class="pf-pop">' +
              '<circle cx="' + x + '" cy="' + targetY + '" r="23" fill="' + P.card + '" stroke="' + P.red + '" stroke-width="1.6" stroke-dasharray="4 5"/>' +
              '<text x="' + x + '" y="' + (targetY + 5) + '" text-anchor="middle" font-size="14" fill="' + P.red + '">?</text>' +
              '<text x="' + x + '" y="' + (targetY + 42) + '" text-anchor="middle" font-size="10.5" fill="' + P.red + '">没有来源</text>' +
              "</g>";
          } else {
            var idx = vals[srcIndex] % 3;
            targetRow +=
              '<g class="pf-pop">' +
              '<circle cx="' + x + '" cy="' + targetY + '" r="26" fill="' + P.card + '" stroke="' + P.line + '" stroke-width="1.2"/>' +
              '<circle cx="' + x + '" cy="' + targetY + '" r="21" fill="' + tokenFill(idx) + '"/>' +
              '<text x="' + x + '" y="' + (targetY + 6) + '" text-anchor="middle" font-size="17" font-weight="700" fill="#FFF9F0">' + tokenLabel(idx) + "</text>" +
              "</g>";
          }
        });
      }

      var sourceRow = "";
      if (!sCount) {
        sourceRow = '<text x="500" y="' + (sourceY + 5) + '" text-anchor="middle" font-size="12.5" class="pf-muted">（没有端口）</text>';
      } else {
        for (i = 0; i < sCount; i++) {
          var val = vals[i] % 3;
          sourceRow +=
            '<g class="pf-clickable" data-port="' + i + '" data-key="w-port-' + i + '" tabindex="0" role="button" aria-label="源端口 ' + i + "，当前 " + tokenLabel(val) + '，点击换值">' +
            '<circle cx="' + sXs[i] + '" cy="' + sourceY + '" r="31" fill="transparent"/>' +
            '<circle cx="' + sXs[i] + '" cy="' + sourceY + '" r="26" fill="' + P.card + '" stroke="' + P.line + '" stroke-width="1.2"/>' +
            '<circle cx="' + sXs[i] + '" cy="' + sourceY + '" r="21" fill="' + tokenFill(val) + '" class="pf-pop"/>' +
            '<text x="' + sXs[i] + '" y="' + (sourceY + 6) + '" text-anchor="middle" font-size="17" font-weight="700" fill="#FFF9F0">' + tokenLabel(val) + "</text>" +
            '<text x="' + sXs[i] + '" y="' + (sourceY - 35) + '" text-anchor="middle" font-size="10" class="pf-mono pf-muted">' + i + "</text>" +
            "</g>";
        }
      }

      var wires = "";
      tg.ports.forEach(function (srcIndex, j) {
        if (srcIndex === null) return;
        var valIndex = vals[srcIndex] % 3;
        var x1 = tXs[j];
        var y1 = targetY + 24;
        var x2 = sXs[srcIndex];
        var y2 = sourceY - 24;
        wires +=
          '<path class="pf-wire" pathLength="1" d="M ' + x1 + " " + y1 + " C " + x1 + " " + (y1 + 40) + ", " + x2 + " " + (y2 - 44) + ", " + x2 + " " + y2 + '" fill="none" stroke="' + tokenFill(valIndex) + '" stroke-width="2" marker-end="url(#pf-w2-arrow-' + valIndex + ')"/>';
      });

      var body =
        '<text x="410" y="35" text-anchor="middle" font-size="22" class="pf-math">' + esc(m.label) + " : " + esc(m.P) + "(X) → " + esc(m.Q) + "(X)</text>" +
        '<text x="410" y="59" text-anchor="middle" font-size="12.5" class="pf-muted">形状向前：为每个源形状选目标形状　·　端口向后：每个目标端口找一个源端口</text>' +
        sourceCard +
        targetCard +
        shapeArrow +
        '<rect x="' + panel.x + '" y="' + panel.y + '" width="' + panel.w + '" height="' + panel.h + '" rx="16" fill="' + P.card + '" stroke="' + P.line + '"/>' +
        '<text x="' + (panel.x + 20) + '" y="' + (panel.y + 30) + '" font-size="12" font-weight="600" fill="' + P.muted + '">端口接线</text>' +
        '<text x="' + (panel.x + panel.w - 20) + '" y="' + (panel.y + 30) + '" text-anchor="end" font-size="11" class="pf-muted">可以复用同一个源端口　·　箭头指向“读自哪里”</text>' +
        '<text x="' + (panel.x + 18) + '" y="' + (targetY + 5) + '" font-size="12" fill="' + P.muted + '">Q 的端口</text>' +
        '<text x="' + (panel.x + 18) + '" y="' + (sourceY + 5) + '" font-size="12" fill="' + P.muted + '">P 的端口</text>' +
        wires +
        targetRow +
        sourceRow +
        '<text x="500" y="' + (panel.y + panel.h - 18) + '" text-anchor="middle" font-size="11" class="pf-muted">形状可以选，端口不能凭空造；但可以丢弃、复制和重排</text>';

      return svgShell(
        "pf-wiring",
        506,
        "多项式映射：形状向前，端口反向接线",
        "safeHead、singleton 和 Maybe 到 Pair 的映射。每个目标端口必须接回一个源端口；Maybe 到 Pair 在 Nothing 时无解。",
        body,
        markers
      );
    }

    function commit(focus) {
      toolbar.innerHTML = toolbarHTML();
      stage.innerHTML = svgHTML();
      var vals = state.data.slice(0, source().arity);
      var prefix;
      if (state.map === "safeHead") {
        prefix = "<strong>safeHead(" + listLiteralHTML(vals) + ") = " + resultHTML() + "。</strong>";
      } else if (state.map === "singleton") {
        prefix = "<strong>singleton(" + (source().id === "nothing" ? "Nothing" : "Just(" + tokenSpan(vals[0]) + ")") + ") = " + resultHTML() + "。</strong>";
      } else {
        prefix = "<strong>Maybe→Pair：" + (source().id === "nothing" ? "无解。" : "Nothing 时无解。") + "</strong>" + (source().id === "just" ? " Just 分支可以接：" + resultHTML() + "。" : "");
      }
      readout.innerHTML = prefix + " " + explanation() + '<br><span class="pf-hint">端口接线本身不看 X；改变端口里的 A/B/C 只会改变输出值，不会改变接线。</span>';
      focusAfter(root, focus);
    }

    root.addEventListener("click", function (event) {
      var t = event.target.closest("[data-map], [data-source], [data-port]");
      if (!t) return;
      if (t.hasAttribute("data-map")) {
        state.map = t.getAttribute("data-map");
        state.source = map().defaultSource;
        commit(t.getAttribute("data-key"));
        return;
      }
      if (t.hasAttribute("data-source")) {
        state.source = t.getAttribute("data-source");
        commit(t.getAttribute("data-key"));
        return;
      }
      if (t.hasAttribute("data-port")) {
        var port = Number(t.getAttribute("data-port"));
        state.data[port] = (state.data[port] + 1) % 3;
        commit(t.getAttribute("data-key"));
      }
    });

    commit();
  }

  /* =========================================================
     3. Composition: substitute an interface into every port
     ========================================================= */
  function initCompose(root) {
    var toolbar = root.querySelector("[data-pf-controls]");
    var stage = root.querySelector("[data-pf-stage]");
    var readout = root.querySelector("[data-pf-readout]");

    var source = { n: 3, just: [true, false, true, true], leaf: [0, 1, 2, 0] };

    function n() { return source.n; }
    function justAt(i) { return source.just[i]; }

    function leafValues() {
      var vals = [];
      for (var i = 0; i < n(); i++) {
        if (justAt(i)) vals.push(source.leaf[i]);
      }
      return vals;
    }

    function elementHTML() {
      var out = [];
      for (var i = 0; i < n(); i++) {
        if (justAt(i)) out.push("Just(" + tokenSpan(source.leaf[i]) + ")");
        else out.push("Nothing");
      }
      return "[" + out.join(", ") + "]";
    }

    function toolbarHTML() {
      var nButtons = [0, 1, 2, 3, 4].map(function (value) {
        return btn(String(value), "c-n-" + value, n() === value, 'data-n="' + value + '"');
      }).join("");
      var actions = "";
      if (n() > 0) {
        actions = btn("全部 Just", "c-all-just", undefined, 'data-all="just"') +
          btn("全部 Nothing", "c-all-nothing", undefined, 'data-all="nothing"');
      }
      return (
        group("外层 List 长度", nButtons) +
        (actions ? group("每个槽", actions) : "") +
        '<span class="pf-hint">点 Q 模块切换 Nothing / Just；点叶子换数据</span>'
      );
    }

    function svgHTML() {
      var count = n();
      var markers = "";
      var body = "";
      var title = '<text x="410" y="36" text-anchor="middle" font-size="22" class="pf-math">(List ∘ Maybe)(X) = List(Maybe(X)) = Σₙ (1+X)ⁿ</text>' +
        '<text x="410" y="60" text-anchor="middle" font-size="12.5" class="pf-muted">P = 外层 List：每个 P 端口都必须由一个 Q = Maybe 的形状来填</text>';

      if (count === 0) {
        body =
          '<rect x="160" y="110" width="500" height="300" rx="18" fill="' + P.card + '" stroke="' + P.line + '"/>' +
          '<text x="410" y="166" text-anchor="middle" font-size="13" class="pf-muted">列表的形状：长度 0</text>' +
          '<text x="410" y="216" text-anchor="middle" font-size="28" class="pf-serif" font-weight="600">[]</text>' +
          '<text x="410" y="260" text-anchor="middle" font-size="13" class="pf-muted">外层没有端口，所以没有 Q 形状要选。</text>' +
          '<text x="410" y="286" text-anchor="middle" font-size="13" class="pf-muted">复合形状只有 1 个；端口数为 0。</text>' +
          '<rect x="275" y="316" width="270" height="44" rx="22" fill="' + P.paper + '" stroke="' + P.lineSoft + '"/>' +
          '<text x="410" y="344" text-anchor="middle" font-size="13" class="pf-mono">总端口：0　·　元素：[]</text>';
        return svgShell("pf-compose", 460, "复合：List∘Maybe 在长度 0 时", "外层 List 长度为 0，没有端口，也就没有 Maybe 形状可选，复合后只有一个空列表形状。", title + body, markers);
      }

      var left = 140;
      var center = 410;
      var gap = count === 1 ? 0 : Math.min(140, 600 / (count - 1));
      var x0 = center - (count - 1) * gap / 2;
      var xs = [];
      for (var i = 0; i < count; i++) xs.push(x0 + i * gap);

      var pCard =
        '<rect x="' + left + '" y="80" width="540" height="116" rx="16" fill="' + P.card + '" stroke="' + P.line + '"/>' +
        '<text x="' + (left + 18) + '" y="105" font-size="12" font-weight="600" fill="' + P.muted + '">外层 P = List</text>' +
        '<text x="' + (left + 18) + '" y="127" font-size="12" class="pf-muted">长度 ' + count + "　·　" + count + " 个 P 端口</text>";

      var pPorts = "";
      for (i = 0; i < count; i++) {
        pPorts +=
          '<g class="pf-pop">' +
          '<line x1="' + xs[i] + '" y1="168" x2="' + xs[i] + '" y2="232" stroke="' + (justAt(i) ? P.red : P.amber) + '" stroke-width="1.6" stroke-dasharray="' + (justAt(i) ? "0" : "4 5") + '"/>' +
          '<circle cx="' + xs[i] + '" cy="152" r="16" fill="' + P.paper + '" stroke="' + P.ink + '" stroke-width="1.2"/>' +
          '<text x="' + xs[i] + '" y="157" text-anchor="middle" font-size="12" font-weight="600" class="pf-mono">P</text>' +
          "</g>";
      }

      var modules = "";
      var leaves = "";
      var leafIndex = 0;
      for (i = 0; i < count; i++) {
        var x = xs[i];
        var isJust = justAt(i);
        modules +=
          '<g class="pf-clickable' + (isJust ? " pf-pop" : "") + '" data-toggle="' + i + '" data-key="c-toggle-' + i + '" tabindex="0" role="button" aria-label="第 ' + i + " 个槽的 Maybe 形状，当前 " + (isJust ? "Just" : "Nothing") + '，点击切换">' +
          '<rect x="' + (x - 58) + '" y="232" width="116" height="78" rx="12" fill="' + (isJust ? P.redPale : P.amberPale) + '" stroke="' + (isJust ? P.red : P.amber) + '" stroke-width="' + (isJust ? 1.8 : 1.2) + '" stroke-dasharray="' + (isJust ? "0" : "5 4") + '"/>' +
          '<text x="' + x + '" y="252" text-anchor="middle" font-size="10.5" class="pf-muted">Q = Maybe</text>' +
          '<text x="' + x + '" y="279" text-anchor="middle" font-size="17" font-weight="600">' + (isJust ? "Just" : "Nothing") + "</text>" +
          '<text x="' + x + '" y="296" text-anchor="middle" font-size="10" class="pf-muted">点击切换</text>' +
          "</g>";
        if (isJust) {
          var val = source.leaf[i] % 3;
          leaves +=
            '<g class="pf-pop">' +
            '<path class="pf-wire" pathLength="1" d="M ' + x + " 310 L " + x + ' 382" fill="none" stroke="' + P.line + '" stroke-width="1.6"/>' +
            "</g>" +
            '<g class="pf-clickable" data-leaf="' + i + '" data-key="c-leaf-' + i + '" tabindex="0" role="button" aria-label="端口 ' + leafIndex + "，当前 " + tokenLabel(val) + '，点击换值">' +
            '<circle cx="' + x + '" cy="402" r="28" fill="transparent"/>' +
            '<circle cx="' + x + '" cy="402" r="23" fill="' + P.card + '" stroke="' + P.line + '" stroke-width="1.2"/>' +
            '<circle cx="' + x + '" cy="402" r="18" fill="' + tokenFill(val) + '" class="pf-pop"/>' +
            '<text x="' + x + '" y="408" text-anchor="middle" font-size="16" font-weight="700" fill="#FFF9F0">' + tokenLabel(val) + "</text>" +
            "</g>";
          leafIndex++;
        } else {
          leaves +=
            '<g class="pf-pop">' +
            '<line x1="' + x + '" y1="310" x2="' + x + '" y2="326" stroke="' + P.amber + '" stroke-width="1.5" stroke-dasharray="3 4"/>' +
            '<circle cx="' + x + '" cy="337" r="9" fill="' + P.card + '" stroke="' + P.amber + '" stroke-width="1.2"/>' +
            '<path d="M ' + (x - 3) + " 334 L " + (x + 3) + ' 340 M ' + (x + 3) + " 334 L " + (x - 3) + ' 340" stroke="' + P.amber + '" stroke-width="1.2" stroke-linecap="round"/>' +
            "</g>";
        }
      }

      var totalPorts = leafValues().length;
      var leafNote = totalPorts
        ? '<text x="410" y="454" text-anchor="middle" font-size="11.5" class="pf-muted">叶子 = 复合后的 X 端口：总端口数 ' + totalPorts + '</text>'
        : '<text x="410" y="410" text-anchor="middle" font-size="12.5" class="pf-muted">所有槽都封住了：总端口数 0，只有一个元素。</text>';

      body +=
        pCard +
        pPorts +
        modules +
        leaves +
        leafNote +
        '<text x="410" y="478" text-anchor="middle" font-size="11" class="pf-muted">形状数：每个槽 2 选 1 ⇒ 2ⁿ；端口数：Just 的个数</text>';

      return svgShell(
        "pf-compose",
        490,
        "复合：把 Maybe 插到 List 的每个端口",
        "选择外层 List 的长度，再点击每个槽的 Maybe 模块，在 Nothing 与 Just 之间切换，观察复合形状和端口数的变化。",
        title + body,
        markers
      );
    }

    function commit(focus) {
      toolbar.innerHTML = toolbarHTML();
      stage.innerHTML = svgHTML();
      var count = n();
      var ports = leafValues().length;
      var seq = [];
      for (var i = 0; i < count; i++) seq.push(justAt(i) ? "Just" : "Nothing");
      var shapes = Math.pow(2, count);
      var fills = Math.pow(3, ports);
      var intro = count === 0
        ? "<strong>n = 0：</strong>外层形状只有一个空列表；没有端口，所以没有 Q 选择。"
        : "<strong>n = " + count + "：</strong>Q 形状依次是 " + seq.join(", ") + "。每个槽 2 选 1，所以有 2<sup>" + count + "</sup> = " + shapes + " 个复合形状；当前总端口 " + ports + " 个。";
      var tail = count === 0
        ? "当前元素：" + elementHTML() + "；只有这一种填法。"
        : ports === 0
          ? "当前元素：" + elementHTML() + "；没有端口，所以只有 1 种填法。"
        : "当前元素：" + elementHTML() + "；每个端口有 3 种填法，所以这一形状有 3<sup>" + ports + "</sup> = " + fills + " 种元素。";
      readout.innerHTML = intro + " " + tail + '<br><span class="pf-hint">复合形状 = 外层形状 + 每个 P 端口上的一个 Q 形状；端口数相加。</span>';
      focusAfter(root, focus);
    }

    root.addEventListener("click", function (event) {
      var t = event.target.closest("[data-n], [data-all], [data-toggle], [data-leaf]");
      if (!t) return;
      var i;
      if (t.hasAttribute("data-n")) {
        source.n = Number(t.getAttribute("data-n"));
        commit(t.getAttribute("data-key"));
        return;
      }
      if (t.hasAttribute("data-all")) {
        for (i = 0; i < source.n; i++) source.just[i] = t.getAttribute("data-all") === "just";
        commit(t.getAttribute("data-key"));
        return;
      }
      if (t.hasAttribute("data-toggle")) {
        i = Number(t.getAttribute("data-toggle"));
        source.just[i] = !source.just[i];
        commit(t.getAttribute("data-key"));
        return;
      }
      if (t.hasAttribute("data-leaf")) {
        i = Number(t.getAttribute("data-leaf"));
        source.leaf[i] = (source.leaf[i] + 1) % 3;
        commit(t.getAttribute("data-key"));
      }
    });

    commit();
  }

  /* =========================================================
     4. Least fixed point: trees grow one layer at a time
     ========================================================= */
  function initFixpoint(root) {
    var toolbar = root.querySelector("[data-pf-controls]");
    var stage = root.querySelector("[data-pf-stage]");
    var readout = root.querySelector("[data-pf-readout]");

    var LEAF = { leaf: true };
    var counts = [1, 2, 5, 26, 677];
    var state = { level: 4 };

    function trees(level) {
      if (level <= 1) return [LEAF];
      var prev = trees(level - 1);
      var out = [LEAF];
      prev.forEach(function (left) {
        prev.forEach(function (right) {
          out.push({ leaf: false, left: left, right: right });
        });
      });
      return out;
    }

    function treeKey(t) {
      return t.leaf ? "L" : "N(" + treeKey(t.left) + "," + treeKey(t.right) + ")";
    }

    function config(level) {
      if (level === 1) return { cellW: 230, cellH: 170, cols: 1, gap: 0, rowGap: 0, top: 180, leafR: 8, nodeR: 8, stroke: 2.2 };
      if (level === 2) return { cellW: 180, cellH: 160, cols: 2, gap: 28, rowGap: 0, top: 172, leafR: 5.5, nodeR: 5.5, stroke: 2 };
      if (level === 3) return { cellW: 144, cellH: 140, cols: 5, gap: 12, rowGap: 0, top: 170, leafR: 4.4, nodeR: 4.4, stroke: 1.8 };
      return { cellW: 94, cellH: 82, cols: 7, gap: 9, rowGap: 9, top: 104, leafR: 2.6, nodeR: 2.6, stroke: 1.4 };
    }

    function drawTree(t, cx, top, cfg, maxDepth, color) {
      var D = maxDepth;
      var y0 = D === 0 ? top + cfg.cellH / 2 : top + 24;
      var yStep = D === 0 ? 0 : (cfg.cellH - 24 - cfg.leafR - 6) / D;
      var availableHalf = cfg.cellW / 2 - 7;
      var step0 = D === 0 ? 0 : availableHalf / (2 * (1 - Math.pow(2, -D)));

      function branch(node, x, y, step, depth) {
        if (node.leaf) {
          return '<circle cx="' + x + '" cy="' + y + '" r="' + cfg.leafR + '" fill="' + color + '"/>';
        }
        var ny = y + yStep;
        var childStep = step / 2;
        var childY = ny;
        var paths = "";
        paths += '<path d="M ' + x + " " + y + " L " + (x - step) + " " + childY + '" fill="none" stroke="' + color + '" stroke-width="' + cfg.stroke + '" stroke-linecap="round"/>';
        paths += '<path d="M ' + x + " " + y + " L " + (x + step) + " " + childY + '" fill="none" stroke="' + color + '" stroke-width="' + cfg.stroke + '" stroke-linecap="round"/>';
        return (
          paths +
          branch(node.left, x - step, childY, childStep, depth + 1) +
          branch(node.right, x + step, childY, childStep, depth + 1) +
          '<circle cx="' + x + '" cy="' + y + '" r="' + cfg.nodeR + '" fill="' + P.card + '" stroke="' + color + '" stroke-width="' + cfg.stroke + '"/>'
        );
      }

      return branch(t, cx, y0, step0, 0);
    }

    function toolbarHTML() {
      var buttons = [1, 2, 3, 4].map(function (level) {
        return btn("T" + level, "f-level-" + level, state.level === level, 'data-level="' + level + '"');
      }).join("");
      return (
        group("展开到", buttons) +
        '<span class="pf-hint"><span style="color:' + P.red + '">●</span> 本层新增　<span style="color:#B6AB99">●</span> 之前的树</span>'
      );
    }

    function svgHTML() {
      var level = state.level;
      var cfg = config(level);
      var list = trees(level).slice();
      var oldKeys = level === 1 ? {} : trees(level - 1).reduce(function (acc, t) { acc[treeKey(t)] = true; return acc; }, {});
      list.forEach(function (t) { t.fresh = !oldKeys[treeKey(t)]; });
      list.sort(function (a, b) { return Number(a.fresh) - Number(b.fresh); });

      var gridW = cfg.cols * cfg.cellW + (cfg.cols - 1) * cfg.gap;
      var startX = (820 - gridW) / 2;
      var cells = "";
      var freshIndex = 0;

      list.forEach(function (tree, index) {
        var col = index % cfg.cols;
        var row = Math.floor(index / cfg.cols);
        var x = startX + col * (cfg.cellW + cfg.gap);
        var y = cfg.top + row * (cfg.cellH + cfg.rowGap);
        var color = tree.fresh ? P.red : "#B6AB99";
        var delay = tree.fresh ? Math.min(freshIndex * 34, 720) : 0;
        if (tree.fresh) freshIndex++;
        cells +=
          '<g' + (tree.fresh ? ' class="pf-pop-new" style="--pf-delay:' + delay + 'ms"' : "") + '>' +
          '<rect x="' + x + '" y="' + y + '" width="' + cfg.cellW + '" height="' + cfg.cellH + '" rx="' + (level === 4 ? 8 : 12) + '" fill="' + P.card + '" stroke="' + (tree.fresh ? "#E7C0B5" : P.line) + '" stroke-width="1"/>' +
          drawTree(tree, x + cfg.cellW / 2, y, cfg, level - 1, color) +
          "</g>";
      });

      var body =
        '<text x="410" y="36" text-anchor="middle" font-size="24" class="pf-math">T = 1 + T²</text>' +
        '<text x="410" y="60" text-anchor="middle" font-size="12.5" class="pf-muted">从没有树开始，每层把所有“一对已有树”装进一个 node；任何有限树都会在某个有限层出现</text>' +
        cells +
        '<text x="410" y="486" text-anchor="middle" font-size="11.5" class="pf-muted">T₁ ⊂ T₂ ⊂ T₃ ⊂ T₄ ⊂ ⋯　·　T = ⋃ₙ Tₙ</text>';

      return svgShell(
        "pf-fixpoint",
        500,
        "最小不动点：第 " + level + " 层的所有有限二叉树",
        "第 " + level + " 层的二叉树形状，红色是这一层新出现的树，灰色是之前已经出现的树。",
        body
      );
    }

    function commit(focus) {
      toolbar.innerHTML = toolbarHTML();
      stage.innerHTML = svgHTML();
      var level = state.level;
      var total = counts[level - 1];
      var fresh = level === 1 ? 1 : counts[level - 1] - counts[level - 2];
      var next = level < 4 ? "下一层 T" + (level + 1) + " 会有 1 + " + total + "² = " + counts[level] + " 棵树。" : "再下一层 T₅ 会有 1 + 26² = 677 棵树。";
      var bodyText = level === 1
        ? "T₁ 只有叶子：还没有出现任何 node。"
        : "每个 node 的两个端口都放一棵 T" + (level - 1) + " 的树。";
      readout.innerHTML =
        "<strong>T" + level + "：</strong>" + total + " 棵树；其中 " + fresh + " 棵是本层新增的（红色），" + (total - fresh) + " 棵来自上一层（灰色）。" +
        " " + bodyText + " " + next +
        '<br><span class="pf-hint">这是最小不动点：只收集有限次构造出来的树。规则 T ↦ 1 + T² 的循环定义，在这个最小解上才变成可数的有限数据。</span>';
      focusAfter(root, focus);
    }

    root.addEventListener("click", function (event) {
      var t = event.target.closest("[data-level]");
      if (!t) return;
      state.level = Number(t.getAttribute("data-level"));
      commit(t.getAttribute("data-key"));
    });

    commit();
  }

  /* =========================================================
     5. Derivative: punch a hole in a list
     ========================================================= */
  function initHole(root) {
    var toolbar = root.querySelector("[data-pf-controls]");
    var stage = root.querySelector("[data-pf-stage]");
    var readout = root.querySelector("[data-pf-readout]");

    var state = { n: 4, hole: 1, values: [0, 1, 2, 0, 1, 2] };

    function chipsSVG(indices, x, y) {
      if (!indices.length) {
        return '<text x="' + (x + 4) + '" y="' + (y + 23) + '" font-size="12" class="pf-muted">空列表 []</text>';
      }
      return indices.map(function (i, k) {
        var val = state.values[i] % 3;
        return (
          '<g>' +
          '<rect x="' + (x + k * 42) + '" y="' + y + '" width="34" height="34" rx="9" fill="' + tokenFill(val) + '"/>' +
          '<text x="' + (x + k * 42 + 17) + '" y="' + (y + 23) + '" text-anchor="middle" font-size="14" font-weight="700" fill="#FFF9F0">' + tokenLabel(val) + "</text>" +
          "</g>"
        );
      }).join("");
    }

    function toolbarHTML() {
      var buttons = [1, 2, 3, 4, 5, 6].map(function (n) {
        return btn(String(n), "h-n-" + n, state.n === n, 'data-n="' + n + '"');
      }).join("");
      return (
        group("列表长度", buttons) +
        '<span class="pf-hint">点任意格子移动洞</span>'
      );
    }

    function svgHTML() {
      var n = state.n;
      var hole = state.hole;
      var cellW = 72;
      var cellH = 62;
      var gap = 10;
      var totalW = n * cellW + (n - 1) * gap;
      var startX = (820 - totalW) / 2;
      var top = 82;
      var cells = "";
      var i;

      for (i = 0; i < n; i++) {
        var x = startX + i * (cellW + gap);
        var isHole = i === hole;
        var val = state.values[i] % 3;
        cells +=
          '<g class="pf-clickable' + (isHole ? " pf-pop" : "") + '" data-hole="' + i + '" data-key="h-cell-' + i + '" tabindex="0" role="button" aria-label="列表位置 ' + i + "，" + (isHole ? "当前是洞" : "当前为 " + tokenLabel(val)) + '，点击把它变成洞">' +
          '<rect x="' + x + '" y="' + top + '" width="' + cellW + '" height="' + cellH + '" rx="12" fill="' + (isHole ? P.card : tokenFill(val)) + '" stroke="' + (isHole ? P.amber : "none") + '" stroke-width="' + (isHole ? 2 : 0) + '" stroke-dasharray="' + (isHole ? "6 5" : "0") + '"/>' +
          '<text x="' + (x + cellW / 2) + '" y="' + (top + 39) + '" text-anchor="middle" font-size="' + (isHole ? "24" : "18") + '" font-weight="700" fill="' + (isHole ? P.amber : "#FFF9F0") + '">' + (isHole ? "□" : tokenLabel(val)) + "</text>" +
          '<text x="' + (x + cellW / 2) + '" y="' + (top + 82) + '" text-anchor="middle" font-size="10.5" class="pf-mono pf-muted">' + i + "</text>" +
          "</g>";
      }

      var leftIndices = [];
      var rightIndices = [];
      for (i = 0; i < hole; i++) leftIndices.push(i);
      for (i = hole + 1; i < n; i++) rightIndices.push(i);

      var leftCard =
        '<rect x="32" y="194" width="352" height="130" rx="14" fill="' + P.card + '" stroke="' + P.line + '"/>' +
        '<text x="50" y="220" font-size="12" font-weight="600" fill="' + P.muted + '">左上下文 L　（' + leftIndices.length + ' 个元素）</text>' +
        chipsSVG(leftIndices, 50, 242);

      var rightCard =
        '<rect x="436" y="194" width="352" height="130" rx="14" fill="' + P.card + '" stroke="' + P.line + '"/>' +
        '<text x="454" y="220" font-size="12" font-weight="600" fill="' + P.muted + '">右上下文 R　（' + rightIndices.length + ' 个元素）</text>' +
        chipsSVG(rightIndices, 454, 242);

      var holeBadge =
        '<g class="pf-pop">' +
        '<rect x="386" y="236" width="48" height="48" rx="12" fill="' + P.amberPale + '" stroke="' + P.amber + '" stroke-width="1.6" stroke-dasharray="5 4"/>' +
        '<text x="410" y="266" text-anchor="middle" font-size="21" font-weight="600" fill="' + P.amber + '">X</text>' +
        '<text x="410" y="303" text-anchor="middle" font-size="10.5" class="pf-muted">缺少的 X</text>' +
        "</g>";

      var body =
        '<text x="410" y="36" text-anchor="middle" font-size="22" class="pf-math">List′(X) = 1·X⁰ + 2·X¹ + 3·X² + ⋯</text>' +
        '<text x="410" y="61" text-anchor="middle" font-size="12.5" class="pf-muted">求导 = 在某个端口上打洞；长度为 n 的列表有 n 个洞的位置</text>' +
        cells +
        leftCard +
        rightCard +
        holeBadge +
        '<text x="410" y="366" text-anchor="middle" font-size="13" class="pf-mono">zipper ＝ (L, X, R)</text>' +
        '<text x="410" y="392" text-anchor="middle" font-size="11.5" class="pf-muted">把 X 从洞里放回去，就得到原来的列表；上下文本身记录的是 L 与 R。</text>';

      return svgShell(
        "pf-hole",
        420,
        "求导：列表上的一个洞",
        "长度为 n 的列表，点击某个格子把它变成洞，查看左边的上下文和右边的上下文。",
        body
      );
    }

    function commit(focus) {
      toolbar.innerHTML = toolbarHTML();
      stage.innerHTML = svgHTML();
      var leftCount = state.hole;
      var rightCount = state.n - state.hole - 1;
      readout.innerHTML =
        "<strong>n = " + state.n + "，洞在位置 " + state.hole + "：</strong>固定 n 时有 n 个洞位置；挖掉这个 X，左边有 " + leftCount + " 个 X，右边有 " + rightCount + " 个。把 X 放回洞里，就恢复原列表。" +
        " 这就是 " + '<span class="pf-kv">List′(X)</span>' + " 的一项：n·Xⁿ⁻¹ 中的 n 来自洞的位置。" +
        '<br><span class="pf-hint">整个 Zipper 是 X × List′(X)；左边的上下文、当前焦点、右边的上下文，正好是函数式数据结构里的 zipper。</span>';
      focusAfter(root, focus);
    }

    root.addEventListener("click", function (event) {
      var t = event.target.closest("[data-n], [data-hole]");
      if (!t) return;
      if (t.hasAttribute("data-n")) {
        state.n = Number(t.getAttribute("data-n"));
        if (state.hole >= state.n) state.hole = state.n - 1;
        commit(t.getAttribute("data-key"));
        return;
      }
      if (t.hasAttribute("data-hole")) {
        state.hole = Number(t.getAttribute("data-hole"));
        commit(t.getAttribute("data-key"));
      }
    });

    commit();
  }

  /* =========================================================
     6. Lens as a coalgebra: get chooses a shape, put fills ports
     ========================================================= */
  function initLens(root) {
    var toolbar = root.querySelector("[data-pf-controls]");
    var stage = root.querySelector("[data-pf-stage]");
    var readout = root.querySelector("[data-pf-readout]");

    var colors = [
      { id: "ink", name: "墨黑", fill: "#23272E" },
      { id: "red", name: "朱红", fill: "#BF4A32" },
      { id: "green", name: "松绿", fill: "#2F7D6B" }
    ];
    var sizes = ["S", "M", "L"];
    var sizeScale = { S: 0.9, M: 1, L: 1.1 };
    var shirtPath = "M -44 -52 L -16 -64 Q 0 -42 16 -64 L 44 -52 L 65 -18 L 40 -4 L 32 -20 L 32 58 L -32 58 L -32 -20 L -40 -4 L -65 -18 Z";
    var state = { color: "green", size: "M", last: null };

    function color() {
      return colors.filter(function (c) { return c.id === state.color; })[0];
    }

    function shirt(cx, cy, scale, fill, label) {
      return (
        '<g transform="translate(' + cx + " " + cy + ") scale(" + scale + ')">' +
        '<path d="' + shirtPath + '" fill="' + fill + '" stroke="' + P.ink + '" stroke-width="1.7" stroke-linejoin="round"/>' +
        '<path d="M -16 -63 Q 0 -41 16 -63" fill="none" stroke="#FFF9F0" stroke-width="1.4" opacity=".55"/>' +
        '<rect x="-25" y="-38" width="19" height="16" rx="2" fill="none" stroke="#FFF9F0" stroke-width="1" opacity=".28"/>' +
        '<text x="0" y="22" text-anchor="middle" font-size="22" font-weight="700" fill="#FFF9F0">' + label + "</text>" +
        "</g>"
      );
    }

    function toolbarHTML() {
      var swatches = colors.map(function (c) {
        return btn('<span class="pf-swatch" style="background:' + c.fill + '"></span>' + c.name, "l-color-" + c.id, state.color === c.id, 'data-color="' + c.id + '"');
      }).join("");
      return (
        group("T 恤颜色", swatches) +
        '<span class="pf-hint">点右侧任意端口执行一次 put；颜色保持不变</span>'
      );
    }

    function svgHTML() {
      var c = color();
      var left = { x: 24, y: 82, w: 330, h: 350 };
      var right = { x: 370, y: 82, w: 426, h: 350 };
      var cardW = 116;
      var cardGap = 10;
      var startX = right.x + (right.w - (3 * cardW + 2 * cardGap)) / 2;
      var miniY = 150;
      var miniH = 238;
      var ports = "";

      sizes.forEach(function (size, index) {
        if (typeof size !== "string") return;
        var x = startX + index * (cardW + cardGap);
        ports +=
          '<g class="pf-clickable" data-port="' + size + '" data-key="l-port-' + size + '" tabindex="0" role="button" aria-label="端口 ' + size + '，执行 put，把尺寸改为 ' + size + '">' +
          '<rect x="' + x + '" y="' + miniY + '" width="' + cardW + '" height="' + miniH + '" rx="12" fill="' + P.card + '" stroke="' + P.line + '" stroke-width="1.2"/>' +
          '<text x="' + (x + cardW / 2) + '" y="' + (miniY + 23) + '" text-anchor="middle" font-size="11" class="pf-muted">新尺寸</text>' +
          '<text x="' + (x + cardW / 2) + '" y="' + (miniY + 44) + '" text-anchor="middle" font-size="24" font-weight="600" class="pf-serif">' + size + "</text>" +
          shirt(x + cardW / 2, miniY + 132, 0.58 * sizeScale[size], c.fill, size) +
          '<text x="' + (x + cardW / 2) + '" y="' + (miniY + 208) + '" text-anchor="middle" font-size="10.5" class="pf-muted">点击执行</text>' +
          '<text x="' + (x + cardW / 2) + '" y="' + (miniY + 226) + '" text-anchor="middle" font-size="11" class="pf-mono">put(a, ' + size + ")</text>" +
          "</g>";
      });

      var body =
        '<text x="410" y="36" text-anchor="middle" font-size="21" class="pf-math">a ↦ ( get(a),  b′ ↦ put(a, b′) )</text>' +
        '<text x="410" y="60" text-anchor="middle" font-size="12.5" class="pf-muted">状态 a 选出一个形状 get(a)；每个端口 b′ 填入下一个状态 put(a, b′)</text>' +
        '<rect x="' + left.x + '" y="' + left.y + '" width="' + left.w + '" height="' + left.h + '" rx="16" fill="' + P.card + '" stroke="' + P.line + '"/>' +
        '<rect x="' + right.x + '" y="' + right.y + '" width="' + right.w + '" height="' + right.h + '" rx="16" fill="' + P.card + '" stroke="' + P.line + '"/>' +
        '<text x="' + (left.x + 18) + '" y="' + (left.y + 27) + '" font-size="12" font-weight="600" fill="' + P.muted + '">状态 a（你手里的 T 恤）</text>' +
        '<text x="' + (left.x + 18) + '" y="' + (left.y + 48) + '" font-size="11.5" class="pf-muted">get 选出形状；put 为每个新视图准备状态</text>' +
        '<ellipse cx="189" cy="345" rx="86" ry="10" fill="#E8DDCB" opacity=".55"/>' +
        shirt(189, 234, 1.2 * sizeScale[state.size], c.fill, state.size) +
        '<rect x="' + (left.x + 40) + '" y="' + (left.y + 279) + '" width="' + (left.w - 80) + '" height="42" rx="10" fill="' + P.paper + '" stroke="' + P.lineSoft + '"/>' +
        '<text x="189" y="' + (left.y + 305) + '" text-anchor="middle" font-size="13">get(a) = <tspan font-weight="700" class="pf-mono">' + state.size + "</tspan>　·　颜色 = " + c.name + "</text>" +
        '<text x="189" y="' + (left.y + 342) + '" text-anchor="middle" font-size="11" class="pf-muted">形状（视图）不是数据；它是接口的一部分</text>' +
        '<text x="' + (right.x + 18) + '" y="' + (right.y + 27) + '" font-size="12" font-weight="600" fill="' + P.muted + '">put(a, ·) 的端口</text>' +
        '<text x="' + (right.x + 18) + '" y="' + (right.y + 48) + '" font-size="11.5" class="pf-muted">每个端口 b′ 给出“如果视图变成 b′，状态会是什么”</text>' +
        ports +
        '<text x="' + (right.x + right.w / 2) + '" y="' + (right.y + 326) + '" text-anchor="middle" font-size="11.5" class="pf-muted">点击端口 = 执行 put；put 不改变 T 恤颜色</text>';

      return svgShell(
        "pf-lens",
        450,
        "透镜作为 coalgebra：get 选形状，put 填端口",
        "一件 T 恤的状态由颜色和尺寸组成。get 返回当前尺寸作为形状，put 为每个可能的新尺寸给出下一个状态；点击端口切换尺寸。",
        body
      );
    }

    function commit(focus) {
      toolbar.innerHTML = toolbarHTML();
      stage.innerHTML = svgHTML();
      var c = color();
      var last = state.last;
      var head = last
        ? "刚刚执行 put(a, " + last + ")：新状态是（" + c.name + "，" + last + "），get 返回 " + last + "。"
        : "当前状态是（" + c.name + "，" + state.size + "），get(a) = " + state.size + "。";
      readout.innerHTML =
        "<strong>" + head + "</strong>" +
        " put-get 律成立：get(put(a, b′)) = b′；get-put 律也成立：put(a, get(a)) = a。" +
        " 这正是接口 <span class=\"pf-kv\">B × X<sup>B</sup></span> 上 coalgebra 的“选形状 + 填端口”。" +
        '<br><span class="pf-hint">切换颜色只改变状态，不改变 get(a)；这正是透镜的“视图”与“其余状态”分工。</span>';
      focusAfter(root, focus);
    }

    root.addEventListener("click", function (event) {
      var t = event.target.closest("[data-color], [data-port]");
      if (!t) return;
      if (t.hasAttribute("data-color")) {
        state.color = t.getAttribute("data-color");
        state.last = null;
        commit(t.getAttribute("data-key"));
        return;
      }
      if (t.hasAttribute("data-port")) {
        state.size = t.getAttribute("data-port");
        state.last = state.size;
        commit(t.getAttribute("data-key"));
      }
    });

    commit();
  }

  var INITIALIZERS = {
    shapes: initShapes,
    wiring: initWiring,
    compose: initCompose,
    fixpoint: initFixpoint,
    hole: initHole,
    lens: initLens
  };

  Array.prototype.forEach.call(document.querySelectorAll("[data-pf]"), function (root) {
    var init = INITIALIZERS[root.getAttribute("data-pf")];
    if (init) init(root);
  });
})();
