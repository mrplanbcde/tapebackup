/* TapeBackup.org homepage: an LTO-9 cartridge goes into an HPE MSL2024 and gets written.
   Plain ASCII (codes 32 to 126) drawn on a character grid. No dependencies.

   Every frame is a pure function of (cycle, step, progress), so pause, step and jump all work.
   Views: front() 106x11, plan() 106x29, drive() 62x30, log(). compose() lays them out per width.
   Facts used: MSL2024 = 2U, 24 slots, 3 mail slots, up to 2 half-height drives (HPE QuickSpecs);
   LTO-9 = 18 TB native, 300 MB/s half-height, 1035 m tape, 4 data bands, 280 wraps, 32 channels. */
(function () {
  "use strict";
  var root = document.getElementById("ascii-lib");
  if (!root) return;
  var screen = root.querySelector(".al-screen");
  var ASPECT = 1.95; // character height / width, for round reels

  /* ---------- character buffer ---------- */
  function Buf(w, h) { this.w = w; this.h = h; this.ch = new Array(w * h); this.cl = new Array(w * h); this.clear(); }
  Buf.prototype.clear = function () { this.ch.fill(" "); this.cl.fill(""); };
  Buf.prototype.set = function (x, y, c, k) {
    x = Math.round(x); y = Math.round(y);
    if (x < 0 || y < 0 || x >= this.w || y >= this.h) return;
    var i = y * this.w + x; this.ch[i] = c; this.cl[i] = k || "";
  };
  Buf.prototype.put = function (x, y, s, k) { for (var i = 0; i < s.length; i++) this.set(x + i, y, s[i], k); };
  Buf.prototype.fill = function (x, y, w, h, c, k) { for (var j = 0; j < h; j++) for (var i = 0; i < w; i++) this.set(x + i, y + j, c, k); };
  Buf.prototype.box = function (x, y, w, h, k, solid) {
    if (solid) this.fill(x, y, w, h, " ");
    for (var i = 1; i < w - 1; i++) { this.set(x + i, y, "-", k); this.set(x + i, y + h - 1, "-", k); }
    for (var j = 1; j < h - 1; j++) { this.set(x, y + j, "|", k); this.set(x + w - 1, y + j, "|", k); }
    this.set(x, y, "+", k); this.set(x + w - 1, y, "+", k); this.set(x, y + h - 1, "+", k); this.set(x + w - 1, y + h - 1, "+", k);
  };
  Buf.prototype.blit = function (src, dx, dy, sx, sw) {
    sx = sx || 0; sw = sw || src.w;
    for (var y = 0; y < src.h; y++) for (var x = 0; x < sw; x++) {
      var i = y * src.w + x + sx; this.set(dx + x, dy + y, src.ch[i], src.cl[i]);
    }
  };

  /* ---------- helpers ---------- */
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
  function ease(p) { return p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2; }
  function lerp(a, b, p) { return a + (b - a) * p; }
  function part(p, a, b) { return clamp((p - a) / (b - a), 0, 1); }
  function pad(s, n) { s = String(s); while (s.length < n) s += " "; return s.slice(0, n); }
  function lpad(s, n, c) { s = String(s); while (s.length < n) s = (c || " ") + s; return s; }
  function bar(p, n) { var f = Math.round(clamp(p, 0, 1) * n), s = ""; for (var i = 0; i < n; i++) s += i < f ? "#" : "."; return s; }

  /* ---------- the story ---------- */
  var STEPS = [
    { id: "inventory", s: 5.5, lcd: "INVENTORY", log: "robot: scanning barcodes, 24 slots" },
    { id: "unlock", s: 1.8, lcd: "MAIL SLOT UNLOCKED", log: "panel: mail slot unlocked by operator" },
    { id: "insert", s: 3.6, lcd: "INSERT CARTRIDGE", log: "operator: inserts cartridge $ in slot 1" },
    { id: "close", s: 1.8, lcd: "MAIL SLOT LOCKED", log: "panel: mail slot closed and locked" },
    { id: "goto", s: 1.6, lcd: "ROBOT TO SLOT 1", log: "robot: move to slot 1" },
    { id: "scan", s: 1.8, lcd: "READING BARCODE", log: "robot: barcode $ = LTO-9 data" },
    { id: "pick", s: 2.0, lcd: "PICK SLOT 1", log: "robot: gripper closed, cartridge on sled" },
    { id: "carry", s: 2.6, lcd: "MOVE TO DRIVE 1", log: "robot: move slot 1 -> drive 1" },
    { id: "load", s: 2.4, lcd: "LOADING DRIVE 1", log: "drive 1: cartridge seated, reading CM chip" },
    { id: "thread", s: 4.2, lcd: "THREADING TAPE", log: "drive 1: leader pin caught, threading" },
    { id: "servo", s: 2.0, lcd: "SERVO LOCK", log: "drive 1: servo lock on data band 0" },
    { id: "write", s: 21, lcd: "WRITING", log: "host: backup job started, 32 channels" },
    { id: "rewind", s: 3.2, lcd: "REWINDING", log: "drive 1: job done, 18.0 TB. rewinding" },
    { id: "unthread", s: 2.2, lcd: "UNLOADING", log: "drive 1: leader pin parked in cartridge" },
    { id: "eject", s: 2.0, lcd: "EJECT TO ROBOT", log: "drive 1: eject. robot takes cartridge" },
    { id: "return", s: 2.2, lcd: "MOVE TO SLOT @", log: "robot: move drive 1 -> slot @" },
    { id: "store", s: 2.0, lcd: "STORE IN SLOT @", log: "robot: cartridge $ stored in slot @" },
    { id: "done", s: 4.0, lcd: "READY", log: "library: $ is offline. no power, no path" }
  ];
  var IDX = {}; STEPS.forEach(function (s, i) { IDX[s.id] = i; });
  var HOMES = [8, 17, 14]; // empty storage slots the new cartridges go to, one per cycle
  var S = { cycle: 0, step: 0, t: 0, clock: 0 };

  function code(n) { return "TB" + lpad(n, 4, "0") + "L9"; }
  function newCode() { return code(31 + S.cycle); }
  function home() { return HOMES[S.cycle % HOMES.length]; }
  function txt(s) { return s.replace("$", newCode()).replace("@", lpad(home(), 2, "0")); }
  function slotCode(n) {
    if (n <= 3) return "";
    if (n === 24) return "CLNU01L1";
    var h = HOMES.indexOf(n);
    if (h >= 0) return h < S.cycle % HOMES.length ? code(31 + S.cycle - (S.cycle % HOMES.length) + h) : "";
    return code(n);
  }
  function is(id) { return STEPS[S.step].id === id; }
  function before(id) { return S.step < IDX[id]; }
  function after(id) { return S.step > IDX[id]; }
  function within(a, b) { return S.step >= IDX[a] && S.step <= IDX[b]; }

  // job numbers during the write: 18 TB at 300 MB/s is 60,000 s; one pass drawn stands for 35 wraps
  var PASSES = 8;
  function writeP() { return before("write") ? 0 : is("write") ? S.p : 1; }
  // how much tape is on the drive reel (0..1) and which way it runs
  function tape() {
    if (before("write") || after("rewind")) return { f: 0, dir: 0 };
    if (is("rewind")) return { f: 0, dir: 0 };
    var q = S.p * PASSES, n = Math.min(PASSES - 1, Math.floor(q)), r = q - n;
    return { f: n % 2 ? 1 - r : r, dir: n % 2 ? -1 : 1, pass: n, r: r };
  }

  /* ---------- plan view: library from above, front on the left ---------- */
  var plan = new Buf(106, 29);
  var BX = [17, 30, 43, 56], BW = 12;
  function bayOf(slot) { var i = slot - 1; return { side: i < 12 ? 0 : 1, bay: Math.floor((i % 12) / 3), tier: i % 3 }; }
  function sledFor(bay) { return BX[bay] - 1; }

  function robotX() {
    var park = sledFor(1), a = sledFor(0), d = sledFor(3), h = sledFor(bayOf(home()).bay);
    switch (STEPS[S.step].id) {
      case "inventory": {
        // stop at each bay on the way out, return to park
        var q = S.p * 5; if (q >= 4) return lerp(d, park, ease(q - 4));
        var n = Math.floor(q), r = ease(part(q - n, 0.55, 1));
        return n >= 3 ? d : lerp(sledFor(n), sledFor(n + 1), r);
      }
      case "goto": return lerp(park, a, ease(S.p));
      case "scan": case "pick": return a;
      case "carry": return lerp(a, d, ease(S.p));
      case "return": return lerp(d, h, ease(S.p));
      case "store": return h;
      case "done": return lerp(h, park, ease(part(S.p, 0.1, 0.6)));
      default: return within("load", "eject") ? d : park;
    }
  }
  function mailOut() { return is("unlock") ? ease(part(S.p, 0.25, 1)) : is("insert") ? 1 : is("close") ? 1 - ease(part(S.p, 0, 0.8)) : 0; }

  function sprite(b, x, y, name) {
    b.fill(x, y, 12, 5, " ");
    b.put(x, y, ".----------.", "o"); b.put(x, y + 4, "'----------'", "o");
    for (var j = 1; j < 4; j++) { b.set(x, y + j, "|", "o"); b.set(x + 11, y + j, "|", "o"); }
    b.put(x + 1, y + 1, name + " <", "w"); b.put(x + 1, y + 2, "|||||| (@)", "o"); b.put(x + 1, y + 3, "LTO-9 18TB", "o");
  }
  function fan(b, x, y, on) {
    var f = Math.floor(S.clock * (on ? 14 : 7)) % 4, F = [["\\ | /", "--@--", "/ | \\"], [" \\|/ ", "==@==", " /|\\ "], ["| \\ /", "--@--", "/ \\ |"], ["\\ / -", "=-@-=", "- / \\"]][f];
    b.put(x, y, "(" + F[0] + ")", "s"); b.put(x, y + 1, "(" + F[1] + ")", "s"); b.put(x, y + 2, "(" + F[2] + ")", "s");
  }

  function bay(b, x, y, side, n) {
    var scanning = false, rx = robotX();
    if (is("inventory") && S.p < 0.8) scanning = Math.abs(rx - (BX[n] - 1)) < 1;
    if (is("scan") && side === 0 && n === 0) scanning = true;
    b.box(x, y, BW, 6, scanning ? "g" : "s", true);
    var first = side * 12 + n * 3 + 1;
    for (var t = 0; t < 3; t++) {
      var slot = first + t, c = slotCode(slot), k = "t";
      if (slot === 1 && ((is("insert") && S.p > 0.93) || within("close", "scan") || (is("pick") && S.p < 0.12))) { c = newCode(); k = "o"; }
      if (slot === home() && (is("done") || (is("store") && S.p > 0.88))) { c = newCode(); k = "o"; }
      b.put(x + 1, y + 1 + t, (t + 1) + " ", "d");
      b.put(x + 3, y + 1 + t, c || "........", c ? (scanning ? "g" : k) : "d");
    }
    b.put(x + 1, y + 4, (side === 0 && n === 0 ? "MAIL " : "SLOT ") + lpad(first, 2, "0") + "-" + lpad(first + 2, 2, "0"), "d");
    // gripper notch faces the aisle
    b.put(x + 4, side ? y : y + 5, "[__]", scanning ? "g" : "s");
  }

  function sled(b, x) {
    var y = 10, f = Math.floor(x) % 2, up = within("goto", "pick") || (is("inventory") && Math.floor(S.p * 5 * 2) % 2 === 0), right = within("carry", "eject");
    if (within("return", "done")) up = bayOf(home()).side === 0;
    b.box(x, y, 14, 9, "w", true);
    b.put(x + 1, y + 1, f ? "(+)" : "(x)", "s"); b.put(x + 10, y + 1, f ? "(x)" : "(+)", "s");
    b.put(x + 1, y + 7, f ? "(x)" : "(+)", "s"); b.put(x + 10, y + 7, f ? "(+)" : "(x)", "s");
    b.put(x + 4, y + 1, up && !right ? "/^^^^\\" : "------", "t"); b.put(x + 4, y + 7, !up && !right ? "\\vvvv/" : "------", "t");
    b.put(x + 1, y + 3, "|", "t"); b.put(x + 1, y + 5, "|", "t"); b.put(x + 4, y + 4, "ROBOT", "d");
    if (right) for (var j = 2; j < 7; j++) b.set(x + 12, y + j, ">", "t");
  }

  function drawPlan() {
    var b = plan; b.clear();
    var rx = robotX(), out = mailOut(), i, x, y;
    // operator side
    b.put(0, 0, "FRONT", "d"); b.put(86, 0, "REAR", "d"); b.put(28, 0, "HPE MSL2024 FROM ABOVE, LID OFF: 24 SLOTS, 1 ROBOT", "s");
    // chassis
    b.box(14, 1, 85, 28, "s");
    b.put(14, 2, "|", "s");
    for (y = 2; y < 28; y++) if (y % 2) b.set(98, y, "#", "d");
    // aisle rails with rack teeth
    for (x = 15; x < 71; x++) { b.set(x, 9, (x % 2) ? "=" : "-", "s"); b.set(x, 19, (x % 2) ? "=" : "-", "s"); }
    // drive belt follows the sled
    for (x = 15; x < 71; x++) b.set(x, 14, (Math.floor(x - rx) % 4 + 4) % 4 === 0 ? "o" : "-", "d");
    // cover sensor dust floor
    for (y = 10; y < 19; y++) for (x = 16; x < 71; x += 6) if (y !== 14) b.set(x + (y % 2) * 3, y, ".", "k");

    sled(b, rx);

    // scan beams
    if (is("inventory") && S.p < 0.8 || is("scan")) {
      var q = (S.p * 5) % 1;
      if (is("scan") || q < 0.55) for (i = 0; i < 6; i++) if ((i + Math.floor(S.clock * 20)) % 2) { b.set(rx + 4 + i, 9, ":", "r"); b.set(rx + 4 + i, 8, "'", "r"); if (!is("scan")) { b.set(rx + 4 + i, 19, ":", "r"); b.set(rx + 4 + i, 20, ".", "r"); } }
    }

    // the moving cartridge
    var sx = rx + 1, sy = 12, cx = null, cy = null, p;
    var mailX = BX[0] - 14 * out;
    if (is("insert") && S.p <= 0.95) { p = ease(part(S.p, 0.05, 0.92)); cx = mailX; cy = lerp(24, 2, p); }
    else if (is("pick")) { p = ease(part(S.p, 0.12, 0.95)); cx = lerp(BX[0], sx, p); cy = lerp(2, sy, p); }
    else if (is("carry") || is("return")) { cx = sx; cy = sy; }
    else if (is("load")) { p = ease(part(S.p, 0.05, 0.75)); cx = lerp(sx, 78, p); cy = sy; }
    else if (is("eject")) { p = ease(part(S.p, 0.15, 0.95)); cx = lerp(78, sx, p); cy = sy; }
    else if (is("store")) { var h = bayOf(home()); p = ease(part(S.p, 0.08, 0.9)); cx = sx; cy = lerp(sy, h.side ? 22 : 2, p); if (S.p > 0.92) cx = null; }
    if (cx !== null) sprite(b, cx, cy, newCode());

    // magazines on top of the cartridge, so it slides under
    for (i = 0; i < 4; i++) { bay(b, i ? BX[i] : mailX, 2, 0, i); bay(b, BX[i], 21, 1, i); }
    b.put(15, 8, out > 0.05 ? "" : "'", "s");
    if (out > 0) { // mail slot door swings with the tray
      b.put(14, 2, out > 0.5 ? " " : "|", "s"); for (y = 2; y < 8; y++) b.set(14, y, out > 0.3 && mailX + BW < 15 ? "." : "|", "s");
      b.set(mailX - 1, 2, "/", "o"); for (y = 3; y < 7; y++) b.set(mailX - 1, y, "]", "o"); b.set(mailX - 1, 7, "\\", "o");
      if (out > 0.9 && is("insert") && S.p < 0.5) b.put(0, 8, "  ^ OPEN ^", "o");
    }

    // rear: power supply and fan
    b.box(71, 2, 27, 6, "s", true); b.put(73, 2, " POWER ", "d"); fan(b, 73, 3, true);
    b.put(82, 3, "AC [=] ~230V", "d"); b.put(82, 4, "+12V OK", "g"); b.put(82, 5, "+5V  OK", "g"); b.put(73, 6, "AIR >>>>", "d");
    if (Math.floor(S.clock * 2) % 2) b.set(95, 5, "*", "g");
    // rear: controller
    b.box(71, 21, 27, 6, "s", true); b.put(73, 21, " CONTROLLER ", "d");
    b.put(73, 22, "CPU [" + bar(0.3 + 0.25 * Math.sin(S.clock * 3), 8) + "]", "t"); b.put(73, 23, "ETH [##] USB [=] SER [::]", "s");
    b.put(73, 24, "LINK", "d"); for (i = 0; i < 8; i++) b.set(79 + i, 24, Math.sin(S.clock * 9 + i * 2.1) > 0 ? "*" : ".", "g");
    b.put(73, 25, "ROBOT X=" + lpad(Math.round((rx - 16) / 39 * 412), 3) + " MM", "t");

    // drive 1, from above
    var loaded = within("thread", "unthread") || (is("load") && S.p > 0.75) || (is("eject") && S.p < 0.15), busy = within("thread", "rewind");
    b.box(72, 9, 26, 11, busy ? "t" : "s", true); b.put(74, 9, " DRIVE 1  LTO-9 SAS ", busy ? "w" : "d");
    b.put(72, 12, loaded ? "#" : "[", "t"); for (y = 12; y < 17; y++) b.set(72, y, loaded ? "#" : ":", loaded ? "o" : "d");
    var tp = tape(), a1 = reelAngle(0), a2 = reelAngle(1);
    if (loaded) { mini(b, 80, 14, 4.8 * Math.sqrt(1 - 0.75 * tp.f), a1, "b"); } else mini(b, 80, 14, 0, 0, "d");
    if (within("thread", "unthread")) mini(b, 91, 14, 4.8 * Math.sqrt(0.2 + 0.75 * tp.f), a2, "b"); else mini(b, 91, 14, 0, 0, "d");
    b.put(74, 18, busy ? "* ACTIVE" : loaded ? "o LOADED" : "o EMPTY", busy ? (Math.floor(S.clock * 6) % 2 ? "g" : "t") : "d");
    b.put(84, 18, "DRIVE 2 BELOW", "d");
    // SAS cable with data packets
    for (x = 98; x < 106; x++) b.set(x, 14, is("write") ? "<=-= "[(((x - Math.floor(S.clock * 16)) % 5) + 5) % 5] === " " ? "=" : ((x + Math.floor(S.clock * 16)) % 4 ? "=" : "<") : "=", is("write") ? "g" : "d");
    b.put(100, 13, "SAS", "d"); b.put(100, 15, "HOST", "d");
  }
  function mini(b, cx, cy, r, a, k) {
    for (var y = -3; y <= 3; y++) for (var x = -5; x <= 5; x++) {
      var d = Math.sqrt(x * x + y * y * ASPECT * ASPECT * 0.72);
      if (d > 5.3) continue;
      var ang = Math.atan2(y * ASPECT, x);
      if (d < 1) b.set(cx + x, cy + y, "@", "w");
      else if (d <= r) b.set(cx + x, cy + y, Math.cos(3 * (ang - a)) > 0.2 ? "#" : "=", k);
      else if (d > 4.3) b.set(cx + x, cy + y, ".", "d");
    }
  }

  /* ---------- front view: 2U, 19 inch ---------- */
  var front = new Buf(106, 11);
  function drawFront() {
    var b = front; b.clear();
    var out = mailOut(), i, y, st = STEPS[S.step], name = newCode();
    b.box(0, 0, 106, 11, "s");
    for (y = 1; y < 10; y++) { b.set(4, y, "|", "s"); b.set(101, y, "|", "s"); }
    [2, 8].forEach(function (yy) { b.put(1, yy, "(+)", "d"); b.put(102, yy, "(+)", "d"); });
    // left magazine, with the mail slot door
    b.box(6, 1, 33, 9, "s");
    b.put(8, 1, " LEFT MAGAZINE ", "d"); b.put(27, 1, " 01-12 ", "d");
    var inPlace = (is("insert") && S.p > 0.55) || within("close", "scan");
    if (out > 0.15) {
      for (i = 0; i < 3; i++) {
        b.put(8, 2 + i * 2, "|" + "____________________________" + "|", "o"); b.put(8, 3 + i * 2, "|", "o"); b.put(37, 3 + i * 2, "|", "o");
        b.put(9, 3 + i * 2, "                            ", "");
        b.put(10, 3 + i * 2, "slot " + (i + 1) + "  empty", "d");
      }
      if (inPlace) {
        var n = Math.round(28 * ease(part(is("insert") ? S.p : 1, 0.55, 0.95)));
        b.put(9, 3, ("[" + name + "|LTO-9||||| 18 TB ]=").slice(0, n), "o");
      }
      b.put(8, 8, "\\____ MAIL SLOT OPEN ________/", "o");
    } else {
      for (y = 2; y < 9; y++) for (i = 8; i < 37; i++) b.set(i, y, (i + y) % 4 === 0 ? ":" : " ", "k");
      b.box(9, 3, 27, 5, "t", true); b.put(11, 4, "MAIL SLOT  1-3", "t"); b.put(11, 5, "[==================]", "s"); b.put(11, 6, inPlace ? "IN: " + name : "LOCKED", inPlace ? "o" : "d"); b.put(32, 6, "(o)", "s");
    }
    // operator panel
    b.box(40, 1, 26, 9, "s"); b.put(42, 1, " HPE MSL2024 ", "w");
    b.box(42, 2, 22, 5, "t", true);
    b.put(43, 3, pad(txt(st.lcd), 20), "g");
    b.put(43, 4, pad(lcd2(), 20), "g"); b.put(43, 5, bar(S.p, 20), "g");
    var bl = Math.floor(S.clock * 3) % 2, busy = !is("done");
    b.put(42, 7, "READY", "d"); b.set(48, 7, busy && bl ? "o" : "*", "g"); b.put(50, 7, "CLEAN", "d"); b.set(56, 7, "o", "d"); b.put(58, 7, "ERR", "d"); b.set(62, 7, "o", "d");
    b.put(42, 8, "[<] [>]  [ESC] [OK]", is("unlock") && S.p < 0.25 ? "w" : "s");
    // right magazine
    b.box(67, 1, 33, 9, "s"); b.put(69, 1, " RIGHT MAGAZINE ", "d"); b.put(88, 1, " 13-24 ", "d");
    for (y = 2; y < 9; y++) for (i = 69; i < 98; i++) b.set(i, y, (i + y) % 4 === 0 ? ":" : " ", "k");
    b.box(72, 4, 23, 3, "s", true); b.put(74, 5, "[=================]", "s");
    b.put(43, 10, " 2U / 24 SLOTS / 19 IN ", "d");
  }
  function lcd2() {
    switch (STEPS[S.step].id) {
      case "write": return lpad((18 * S.p).toFixed(2), 5) + "/18 TB 300MB/S";
      case "inventory": return "SLOT " + lpad(Math.min(24, 1 + Math.floor(S.p / 0.8 * 24)), 2, "0") + " OF 24";
      case "done": return (21 + S.cycle % 3 + 0) + " TAPES, 1 CLEANING";
      default: return newCode() + " LTO-9";
    }
  }

  /* ---------- inside the drive ---------- */
  var drv = new Buf(62, 30);
  var SUP = { x: 14, y: 9 }, TAK = { x: 47, y: 9 }, RMAX = 12, HUB = 4;
  // tape path from the cartridge door, over the rollers and the head, to the drive hub
  var PATH = [[24, 12], [25, 14], [27, 16], [29, 17], [33, 17], [36, 16], [38, 14], [44, 10]];
  function reelAngle(which) {
    var t = tape(), dir = t.dir, w = 0;
    if (is("write")) { // turns grow with the tape moved; smaller packs spin faster
      var f = which ? t.f : 1 - t.f; w = 34 * Math.sqrt(0.12 + f) * (which ? 1 : -1);
      return w + (dir ? 0 : 0);
    }
    if (is("thread")) return (which ? 1 : -1) * 8 * ease(part(S.p, 0.6, 1));
    if (is("rewind")) return -26 * ease(S.p) * (which ? 1 : 1);
    if (is("unthread")) return -5 * ease(S.p);
    return 0;
  }
  function reel(b, cx, cy, pack, ang, k, flange) {
    for (var y = -7; y <= 7; y++) for (var x = -13; x <= 13; x++) {
      var dy = y * ASPECT, d = Math.sqrt(x * x + dy * dy), a = Math.atan2(dy, x) - ang;
      if (d > RMAX + 0.7) continue;
      if (d < 1.2) b.set(cx + x, cy + y, "@", "w");
      else if (d < HUB) b.set(cx + x, cy + y, Math.cos(6 * a) > 0.1 ? "#" : ".", "w");
      else if (d < pack) { // wound tape: rings, with a light streak that turns
        var g = Math.cos(a * 2); b.set(cx + x, cy + y, g > 0.93 ? "#" : g > 0.8 ? "+" : Math.floor(d) % 2 ? "=" : "-", g > 0.8 ? "w" : k);
      } else if (flange) {
        if (d > RMAX - 0.4) b.set(cx + x, cy + y, ".", "s");
        else if (Math.abs(Math.cos(1.5 * a)) < 0.13) b.set(cx + x, cy + y, ":", "d");
      }
    }
  }
  function pathPoint(q) {
    // both ends follow the outer layer of the wound tape as the packs grow and shrink
    var f = tape().f, r0 = Math.sqrt(HUB * HUB + (1 - f) * 128), r1 = Math.sqrt(HUB * HUB + f * 128) + 0.9;
    PATH[0] = [SUP.x + r0 * 0.8, SUP.y + r0 * 0.6 / ASPECT]; PATH[7] = [TAK.x - r1 * 0.8, TAK.y + r1 * 0.6 / ASPECT];
    var n = PATH.length - 1, i = Math.min(n - 1, Math.floor(q * n)), r = q * n - i;
    return [lerp(PATH[i][0], PATH[i + 1][0], r), lerp(PATH[i][1], PATH[i + 1][1], r)];
  }
  function drawDrive() {
    var b = drv; b.clear();
    var t = tape(), i, x, y, p, seated = within("load", "eject");
    b.box(0, 0, 62, 21, "s"); b.put(2, 0, " INSIDE DRIVE 1: HALF-HEIGHT LTO-9, COVER OFF ", within("thread", "rewind") ? "w" : "d");
    for (y = 1; y < 20; y++) for (x = 2; x < 61; x += 8) b.set(x + (y % 2) * 4, y, ".", "k");
    [[1, 1], [60, 1], [1, 19], [60, 19]].forEach(function (c) { b.set(c[0], c[1], "o", "d"); });
    // take-up reel
    var f = t.f, pack2 = Math.sqrt(HUB * HUB + f * (RMAX * RMAX - HUB * HUB)) + (within("servo", "rewind") ? 0.9 : 0);
    if (is("rewind")) pack2 = HUB + 0.9;
    reel(b, TAK.x, TAK.y, pack2, reelAngle(1), "b", true);
    b.put(41, 2, "", "d");
    // cartridge shell
    if (seated) {
      var off = is("load") ? lerp(-29, 0, ease(part(S.p, 0.3, 0.9))) : is("eject") ? lerp(0, -29, ease(part(S.p, 0.05, 0.7))) : 0;
      b.fill(1 + off, 1, 27, 16, " ");
      for (i = 1; i < 26; i++) { b.set(1 + off + i, 1, "=", "o"); b.set(1 + off + i, 16, i > 20 && i < 25 ? " " : "=", "o"); }
      for (y = 2; y < 16; y++) { b.set(1 + off, y, "|", "o"); b.set(27 + off, y, "|", "o"); }
      b.set(1 + off, 1, "+", "o"); b.set(27 + off, 1, "+", "o"); b.set(1 + off, 16, "+", "o"); b.set(27 + off, 16, "+", "o");
      reel(b, SUP.x + off, SUP.y, Math.sqrt(HUB * HUB + (1 - f) * (RMAX * RMAX - HUB * HUB)), reelAngle(0), "b", true);
      b.put(3 + off, 2, "CM", is("load") && S.p > 0.8 ? "g" : "d");
      b.put(4 + off, 17, newCode(), "o");
      if (off === 0 && (is("load") || is("eject") || (is("unthread") && S.p > 0.95))) b.set(25, 14, "H", "w");
    } else b.put(6, 9, "[ no cartridge ]", "d");
    // rollers and head
    [[27, 16], [36, 16]].forEach(function (r) {
      b.put(r[0] - 1, r[1], "(", "w"); b.set(r[0], r[1], "|/-\\"[Math.floor(Math.abs(reelAngle(1)) * 2 + (t.dir ? S.clock * 12 : 0)) % 4], "w"); b.put(r[0] + 1, r[1], ")", "w");
    });
    var servo = within("servo", "write"), hy = 18;
    b.put(28, hy, "[||||||]", servo ? "g" : "s"); b.put(28, hy + 1, "  HEAD  ", "d");
    b.put(38, 18, servo ? "32 CH " + (Math.floor(S.clock * 14) % 2 ? "/\\/\\/\\/" : "\\/\\/\\/\\") : "32 CH -------", servo ? "g" : "d");
    // threading and running tape
    var len = 0;
    if (is("thread")) len = ease(part(S.p, 0.08, 0.62)); else if (within("servo", "rewind")) len = 1; else if (is("unthread")) len = 1 - ease(part(S.p, 0.1, 0.95));
    if (len > 0) {
      var N = 70, run = Math.floor(S.clock * 26 * (is("rewind") ? -1 : t.dir));
      for (i = 0; i <= N * len; i++) { p = pathPoint(i / N); b.set(p[0], p[1], ((i - run) % 6 + 6) % 6 < 2 && (t.dir || is("rewind")) ? "*" : "=", "b"); }
      if (is("thread") || is("unthread")) { p = pathPoint(len); b.set(p[0], p[1], "H", "w"); b.put(38, 19, "H = LEADER PIN", "w"); }
    }

    // tape map: 4 data bands between 5 servo bands, in their physical order
    var wp = writeP(), total = wp * 280, order = [3, 1, 0, 2], W = 40;
    for (i = 0; i < 5; i++) {
      b.put(0, 21 + i * 2, "SERVO", "d");
      for (x = 0; x < W; x++) b.set(8 + x, 21 + i * 2, "/\\"[(x + (t.dir ? Math.floor(S.clock * 16 * t.dir) : 0)) & 1], servo ? "s" : "k");
    }
    for (i = 0; i < 4; i++) {
      var band = order[i], done = clamp(total / 70 - band, 0, 1), yy = 22 + i * 2, active = is("write") && done > 0 && done < 1;
      b.put(0, yy, "BAND " + band, active ? "w" : "d"); b.set(7, yy, "|", "s"); b.set(8 + W, yy, "|", "s");
      var cover = Math.min(1, done * 2), pos = Math.round(t.f * (W - 1));
      for (x = 0; x < W; x++) {
        var c = ".", k = "k";
        if (done >= 1) { c = "#"; k = "t"; }
        else if (done > 0) { var second = done > 0.5, hit = second ? x >= pos : x <= pos; if (second) { c = hit ? "#" : "+"; k = "t"; } else if (hit) { c = "+"; k = "t"; } }
        b.set(8 + x, yy, c, k);
      }
      if (active) b.set(8 + pos, yy, t.dir > 0 ? ">" : "<", "o");
      b.put(50, yy, lpad(Math.floor(done * 70), 2) + "/70 WRAPS", active ? "w" : "d");
      void cover;
    }
  }

  /* ---------- log ---------- */
  function clockText(sec) { var h = Math.floor(sec / 3600), m = Math.floor(sec / 60) % 60, s = Math.floor(sec) % 60; return lpad(h, 2, "0") + ":" + lpad(m, 2, "0") + ":" + lpad(s, 2, "0"); }
  function logBuf(w, h) {
    var b = new Buf(w, h), wp = writeP();
    b.box(0, 0, w, h, "s"); b.put(2, 0, " LIBRARY LOG ", "d");
    var rows = h - 5, first = Math.max(0, S.step - rows + 1), y = 1;
    for (var i = first; i <= S.step && y <= rows; i++, y++) {
      var line = txt(STEPS[i].log), now = i === S.step;
      if (now) line = line.slice(0, Math.ceil(S.t * 45)) + (Math.floor(S.clock * 3) % 2 ? "_" : "");
      b.put(2, y, (now ? "> " : "  ") + line.slice(0, w - 6), now ? "w" : "s");
    }
    b.put(2, h - 4, "job   [" + bar(wp, w - 24) + "] " + lpad(Math.round(wp * 100), 3) + " %", within("write", "rewind") ? "g" : "d");
    b.put(2, h - 3, "wrap " + lpad(Math.floor(wp * 280), 3) + "/280   " + lpad((wp * 18).toFixed(2), 5) + " TB   " + (is("write") ? "300 MB/S  4.8 M/S" : "  0 MB/S  0.0 M/S"), "t");
    b.put(2, h - 2, "job clock " + clockText(wp * 60000) + "  (demo runs x2900)", "d");
    return b;
  }

  /* ---------- layout and rendering ---------- */
  var mode = "", grid = null, rows = [], cache = [], cam = 0;
  function pickMode(px) { return px >= 1040 ? "wide" : px >= 680 ? "mid" : "small"; }
  var SIZE = { wide: [170, 41], mid: [106, 53], small: [62, 45] };
  function layout() {
    var px = screen.clientWidth, m = pickMode(px);
    if (m !== mode) {
      mode = m; grid = new Buf(SIZE[m][0], SIZE[m][1]); screen.innerHTML = ""; rows = []; cache = [];
      for (var i = 0; i < grid.h; i++) { var d = document.createElement("div"); screen.appendChild(d); rows.push(d); }
    }
    var probe = document.createElement("span"); probe.textContent = new Array(101).join("M"); probe.style.cssText = "position:absolute;visibility:hidden;font-size:100px;white-space:pre";
    screen.appendChild(probe); var cw = probe.getBoundingClientRect().width / 100; screen.removeChild(probe);
    var fs = px / grid.w / (cw / 100);
    screen.style.fontSize = fs.toFixed(3) + "px"; screen.style.lineHeight = (px / grid.w * ASPECT).toFixed(3) + "px";
  }
  function compose() {
    var g = grid; g.clear();
    var inside = S.step >= IDX.thread && S.step <= IDX.unthread;
    if (mode === "wide") {
      drawFront(); drawPlan(); drawDrive();
      g.blit(front, 0, 0); g.blit(plan, 0, 12); g.blit(drv, 108, 0); g.blit(logBuf(62, 11), 108, 30);
    } else if (mode === "mid") {
      drawFront(); g.blit(front, 0, 0);
      if (inside) { drawDrive(); g.blit(drv, 22, 12); } else { drawPlan(); g.blit(plan, 0, 12); }
      g.blit(logBuf(106, 10), 0, 43);
    } else {
      var b = new Buf(62, 4); b.box(0, 0, 62, 4, "s"); b.put(2, 0, " HPE MSL2024 ", "w"); b.put(2, 1, txt(STEPS[S.step].lcd), "g"); b.put(24, 1, lcd2(), "g"); b.put(2, 2, bar(S.p, 58), "g"); g.blit(b, 0, 0);
      if (inside) { drawDrive(); g.blit(drv, 0, 5); }
      else { drawPlan(); var want = within("unlock", "close") ? 0 : clamp(robotX() - 22, 0, 44); cam += (want - cam) * (paused ? 1 : 0.16); g.blit(plan, 0, 5, Math.round(cam), 62); }
      g.blit(logBuf(62, 9), 0, 36);
    }
  }
  var ESC = { "&": "&amp;", "<": "&lt;", ">": "&gt;" };
  function paint() {
    var g = grid;
    for (var y = 0; y < g.h; y++) {
      var h = "", k = null, o = y * g.w;
      for (var x = 0; x < g.w; x++) {
        var c = g.ch[o + x], n = c === " " ? k : g.cl[o + x];
        if (n !== k) { if (k) h += "</i>"; if (n) h += '<i class="' + n + '">'; k = n; }
        h += ESC[c] || c;
      }
      if (k) h += "</i>";
      if (cache[y] !== h) { rows[y].innerHTML = h; cache[y] = h; }
    }
  }

  /* ---------- clock and controls ---------- */
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var current = -1, paused = false, visible = true, last = 0, raf = 0;
  var toggle = root.querySelector("[data-al=toggle]"), stages = [].slice.call(root.querySelectorAll("[data-al-step]"));
  function draw() {
    S.p = clamp(S.t / STEPS[S.step].s, 0, 1); compose(); paint();
    var on = 0; stages.forEach(function (b, i) { if (IDX[b.getAttribute("data-al-step")] <= S.step) on = i; });
    if (on === current) return;
    current = on;
    stages.forEach(function (b, i) { if (i === on) b.setAttribute("aria-current", "step"); else b.removeAttribute("aria-current"); });
    var bar_ = stages[on].parentNode; bar_.scrollLeft = stages[on].offsetLeft - bar_.offsetLeft - 40; // phones: keep it in view
  }
  function advance(dt) {
    S.clock += dt; S.t += dt;
    if (S.t >= STEPS[S.step].s) { S.t = 0; S.step++; if (S.step >= STEPS.length) { S.step = 0; S.cycle++; } }
  }
  function tick(now) {
    raf = 0; if (paused || !visible || document.hidden) return;
    var dt = (now - last) / 1000;
    if (dt >= 0.05) { last = now; advance(Math.min(dt, 0.1)); draw(); }
    raf = requestAnimationFrame(tick);
  }
  function wake() { if (!raf && !paused && visible && !document.hidden) { last = performance.now(); raf = requestAnimationFrame(tick); } }
  function setPaused(v) { paused = v; root.classList.toggle("is-paused", v); wake(); }
  toggle.addEventListener("click", function () { setPaused(!paused); });
  stages.forEach(function (b) { b.addEventListener("click", function () { S.step = IDX[b.getAttribute("data-al-step")]; S.t = paused ? STEPS[S.step].s * 0.5 : 0; draw(); }); });
  document.addEventListener("visibilitychange", wake);
  if ("IntersectionObserver" in window) new IntersectionObserver(function (e) { visible = e[0].isIntersecting; wake(); }).observe(root);
  var rt; window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(function () { layout(); draw(); }, 80); });

  layout();
  if (reduce) { S.step = IDX.write; S.t = STEPS[S.step].s * 0.45; setPaused(true); }
  draw(); wake();
  window.__asciiLibrary = { go: function (id, p) { S.step = IDX[id]; S.t = STEPS[S.step].s * (p || 0); cam = 0; setPaused(true); draw(); }, play: function () { setPaused(false); } };
})();
