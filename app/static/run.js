(function () {
  var ICON = {pending: "·", in_progress: "🔄", waiting_captcha: "⏳", completed: "✅", failed: "❌", skipped: "➖"};
  var since = "", done = false, timer = null, status = {}, notified = {}, flash = null, baseTitle = document.title;
  var rows = {}, panel = document.getElementById("panel"), siteState = {}, runState = "";
  document.querySelectorAll(".site").forEach(function (el) { rows[el.dataset.id] = el; });

  function esc(s) { var d = document.createElement("div"); d.textContent = s == null ? "" : s; return d.innerHTML; }
  function notify(msg) {
    try { if ("Notification" in window && Notification.permission === "granted") new Notification("Broker Poker", {body: msg}); } catch (e) {}
    if (!flash) { var on = false; flash = setInterval(function () { document.title = (on = !on) ? "❗ " + msg : baseTitle; }, 1000); }
  }
  function clearFlash() { if (flash) { clearInterval(flash); flash = null; } document.title = baseTitle; }
  window.addEventListener("focus", clearFlash);
  try { if ("Notification" in window && Notification.permission === "default") Notification.requestPermission(); } catch (e) {}

  // The tick box says whether the site is part of the run. It can only be changed while the run is paused
  // (the site must still be pending); a site that was already sent asks for confirmation first.
  function paintPick(id) {
    var el = rows[id], pick = el && el.querySelector(".pick"), s = siteState[id]; if (!pick || !s) return;
    pick.checked = s.status === "pending" ? s.selected : s.status !== "skipped";
    pick.disabled = !(runState === "paused" && s.status === "pending");
    pick.title = pick.disabled ? (s.status === "pending" ? "Pause the run to change this" : "") : (s.duplicate ? "Already sent in an earlier run" : "Include in this run");
  }
  function bindPicks() {
    Object.keys(rows).forEach(function (id) {
      var pick = rows[id].querySelector(".pick"); if (!pick) return;
      pick.addEventListener("change", function () {
        var s = siteState[id], want = pick.checked;
        if (want && s.duplicate && !confirm(s.name + " was already sent a real request in an earlier run. Send it again?")) { pick.checked = false; return; }
        pick.disabled = true;
        fetch("/api/runs/" + BP.run + "/sites/" + id + "/select/", {method: "POST", credentials: "same-origin",
          headers: {"Content-Type": "application/json", "X-CSRFToken": csrf()}, body: JSON.stringify({selected: want})})
          .then(function (r) { if (!r.ok) throw new Error(r.status); poll(); })
          .catch(function (e) { msg.textContent = "Couldn't change that site (" + e.message + ")."; pick.checked = !want; paintPick(id); });
      });
    });
  }
  function paintRow(s) {
    var el = rows[s.id]; if (!el) return;
    status[s.id] = s.status;
    siteState[s.id] = {status: s.status, selected: s.selected, duplicate: s.duplicate, name: s.name};
    el.classList.toggle("off", s.status === "pending" && !s.selected);
    el.className = "site " + s.status + (s.status === "pending" && !s.selected ? " off" : "");
    el.querySelector(".st").textContent = ICON[s.status] + (s.warnings && s.status === "completed" ? "⚠" : "");
    el.querySelector(".nt").textContent = s.note || "";
    var open = el.querySelector("details") && el.querySelector("details").open;
    var shots = (s.screenshots || []).map(function (p) {
      var u = "/runs/" + BP.run + "/shot/" + encodeURIComponent(s.slug) + "/" + p.split("/").map(encodeURIComponent).join("/");
      return '<a href="' + u + '" target="_blank"><img loading="lazy" src="' + u + '" alt="screenshot"></a>';
    }).join("");
    el.querySelector(".detail").innerHTML = (s.status === "pending" || s.status === "skipped") && !s.log_tail ? "" :
      "<details" + (open ? " open" : "") + "><summary class='muted'>Details</summary>" +
      "<div class='muted'>Profile data available: " + esc((s.fields || []).join(", ")) + "<br>Rights requested: " + esc((s.rights || []).join(", ")) + "</div>" +
      (shots ? "<div class='thumbs'>" + shots + "</div>" : "") + "<pre>" + esc(s.log_tail) + "</pre></details>";
  }
  // The first still-pending site is where the run will stop (🛑) or where it stopped (⏸️).
  function markNext(runStatus, pauseRequested) {
    var first = true;
    Object.keys(rows).sort(function (a, b) { return rows[a].compareDocumentPosition(rows[b]) & 4 ? -1 : 1; }).forEach(function (id) {
      if ((status[id] || rows[id].className.split(" ")[1]) !== "pending" || (siteState[id] && !siteState[id].selected)) return;
      var icon = ICON.pending;
      if (first) icon = runStatus === "paused" ? "⏸️" : (runStatus === "running" && pauseRequested ? "🛑" : icon);
      rows[id].querySelector(".st").textContent = icon; first = false;
    });
  }
  var BTN = {run: ["⏸️ Pause after current site", "pause", {}], pending: ["🛑 Pausing after current site… (click to undo)", "pause", {pause: false}],
             paused: ["▶️ Resume", "resume", {}]};
  var btn = document.getElementById("pause"), msg = document.getElementById("pausemsg"), btnState = null;
  function paintButton(st, pauseRequested, note) {
    btnState = st === "running" ? (pauseRequested ? "pending" : "run") : (st === "paused" ? "paused" : null);
    btn.hidden = !btnState; if (!btnState) return;
    btn.textContent = BTN[btnState][0]; btn.disabled = false; btn.className = btnState === "paused" ? "" : "secondary";
    msg.textContent = btnState === "paused" ? (note || "Paused. Nothing is running; you can close this page and resume later.") :
      (btnState === "pending" ? "Pause requested. The run stops once the current site finishes." : "");
  }
  // Live view: the app screenshots the scraper's headless browser (the CAPTCHA box, or the whole page) and replays
  // clicks/keys. It follows the site that is running (debug option) or waiting on you (CAPTCHA).
  var live = null;
  function stopLive() { if (live) { clearTimeout(live.timer); live = null; } }
  function startLive(siteId) {
    stopLive();
    var cv = document.getElementById("cv"), lmsg = document.getElementById("lmsg"), full = document.getElementById("fullv");
    var ctx = cv.getContext("2d"), L = live = {mode: "watch", frame: null, hash: "", same: 0, delay: 120, busy: false, chain: Promise.resolve()};
    var base = "/api/runs/" + BP.run + "/sites/" + siteId;
    function refresh() {
      if (live !== L || L.busy) return;
      clearTimeout(L.timer); L.busy = true;
      var q = (full.checked || L.mode !== "captcha" ? "&full=1" : "") + (L.hash ? "&h=" + L.hash : "");
      fetch(base + "/view/" + (q ? "?" + q.slice(1) : ""), {credentials: "same-origin"})
        .then(function (r) { return r.json().then(function (j) { return {ok: r.ok, j: j}; }); })
        .then(function (x) {
          if (live !== L) return;
          if (!x.ok) {
            var why = x.j.error || "unknown error";
            lmsg.textContent = /not reachable|no open page|no live view/.test(why) ? "Waiting for the browser to start…" : "Can't see the browser right now: " + why;
            L.delay = 500; return;
          }
          lmsg.textContent = liveMessage(L, x.j.found, full.checked);
          L.frame = x.j; L.hash = x.j.hash;
          if (x.j.same) { L.same++; L.delay = L.same < 8 ? 200 : 600; return; }  // quiet page: poll less
          L.same = 0; L.delay = 15;
          var img = new Image();
          img.onload = function () { if (live !== L) return; cv.width = img.width; cv.height = img.height; ctx.drawImage(img, 0, 0); };
          img.src = x.j.image;
        }).catch(function () { lmsg.textContent = "Can't reach the app."; L.delay = 1000; })
        .then(function () { L.busy = false; if (live === L) L.timer = setTimeout(refresh, L.delay); });
    }
    function send(ev) {
      if (L.mode !== "captcha") return;  // watch only: the scraper is still working
      if (!L.frame) return;
      ev.vx = L.frame.vx; ev.vy = L.frame.vy;
      L.chain = L.chain.then(function () {
        return fetch(base + "/input/", {method: "POST", credentials: "same-origin",
          headers: {"Content-Type": "application/json", "X-CSRFToken": csrf()}, body: JSON.stringify(ev)});
      }).then(function (r) { if (!r.ok) return r.json().then(function (j) { lmsg.textContent = "That didn't register: " + (j.error || r.status); }); })
        .catch(function () {}).then(function () { if (live === L) { L.same = 0; L.delay = 60; clearTimeout(L.timer); L.timer = setTimeout(refresh, 60); } });
    }
    function at(e) {
      var r = cv.getBoundingClientRect(), k = L.frame.w / r.width;
      return {x: (e.clientX - r.left) * k, y: (e.clientY - r.top) * k};
    }
    cv.addEventListener("click", function (e) { if (!L.frame) return; var p = at(e); p.type = "click"; send(p); cv.focus(); });
    cv.addEventListener("wheel", function (e) {
      if (!full.checked || !L.frame) return; e.preventDefault();
      var p = at(e); p.type = "scroll"; p.dy = e.deltaY; send(p);
    }, {passive: false});
    cv.addEventListener("keydown", function (e) {
      if (e.ctrlKey || e.metaKey || e.altKey) return;  // leave Ctrl+V to the paste handler
      var special = ["Backspace", "Tab", "Enter", "Escape", "Delete", "ArrowLeft", "ArrowUp", "ArrowRight", "ArrowDown", "Home", "End"];
      if (e.key.length === 1 || special.indexOf(e.key) >= 0) { e.preventDefault(); send({type: "key", key: e.key}); }
    });
    cv.addEventListener("paste", function (e) { e.preventDefault(); send({type: "text", text: e.clipboardData.getData("text")}); });
    full.checked = fullOn; panel.classList.toggle("wide", fullOn);
    full.onchange = function () { setFull(full.checked); };
    L.applyFull = function () { full.checked = fullOn; panel.classList.toggle("wide", fullOn); L.hash = ""; refresh(); };
    refresh();
  }
  // What the status line under the picture says. It follows the state, not the first frame: while a CAPTCHA is
  // being waited on the message is about finding it; while only watching it says nothing unless one is on the page.
  function liveMessage(L, found, fullPage) {
    if (L.mode === "captcha") return found || fullPage ? "" : "No CAPTCHA box was detected, so this is the whole page. Look for the CAPTCHA or verification step on it.";
    return "Watch only: the scraper is still working. You'll be asked here when it needs you.";
  }
  // The "live view" toggle: show the scraper's browser here for every site (it is the run's show_scraper flag, so it
  // takes effect from the next site that starts). A CAPTCHA always opens the panel, whatever the toggle says.
  var viewBtn = document.getElementById("liveview"), viewOn = !!BP.show, lastWaiting = null, lastWatch = null;
  function paintViewButton() {
    viewBtn.textContent = viewOn ? "👁 Live view: on" : "👁 Live view: off";
    viewBtn.setAttribute("aria-pressed", viewOn ? "true" : "false");
  }
  var viewBusy = false;
  var fullBtn = document.getElementById("fullpage"), fullOn = false;
  try { if (localStorage.getItem("bp.fullpage") === "1") fullOn = true; } catch (e) {}
  function paintFullButton() {
    fullBtn.textContent = fullOn ? "🗔 Full page: on" : "🗔 Full page: off";
    fullBtn.setAttribute("aria-pressed", fullOn ? "true" : "false");
  }
  function setFull(v) {
    fullOn = v; try { localStorage.setItem("bp.fullpage", v ? "1" : "0"); } catch (e) {}
    paintFullButton(); if (live && live.applyFull) live.applyFull();
  }
  fullBtn.onclick = function () { setFull(!fullOn); };
  // Debug: drop the scraper that is running now. Works whether or not the live view is showing.
  var skipBtn = document.getElementById("skipcur");
  function runningSite() {
    return Object.keys(siteState).filter(function (id) { var s = siteState[id].status; return s === "in_progress" || s === "waiting_captcha"; })[0];
  }
  function paintSkip() { skipBtn.hidden = !BP.show || !runningSite(); document.getElementById("skipsep").hidden = skipBtn.hidden; }
  skipBtn.onclick = function () {
    var id = runningSite(); if (!id) return;
    skipBtn.disabled = true;
    fetch("/api/runs/" + BP.run + "/sites/" + id + "/skip/", {method: "POST", credentials: "same-origin",
      headers: {"Content-Type": "application/json", "X-CSRFToken": csrf()}, body: "{}"}).then(function () { skipBtn.disabled = false; poll(); });
  };
  viewBtn.onclick = function () {
    viewOn = BP.show = !viewOn; viewBusy = true;
    paintViewButton(); paintPanel(lastWaiting, lastWatch); paintSkip();
    fetch("/api/runs/" + BP.run + "/live/", {method: "POST", credentials: "same-origin",
      headers: {"Content-Type": "application/json", "X-CSRFToken": csrf()}, body: JSON.stringify({on: viewOn})}).then(function () { viewBusy = false; });
  };
  // waiting: the site asking for a human step (has .captcha); watch: a site running in the live view (debug option).
  // The panel is built once per site; a CAPTCHA appearing on the site being watched only switches its mode
  // (dark red, buttons) so the picture and the "whole page" choice carry on.
  function paintPanel(waiting, watch) {
    lastWaiting = waiting; lastWatch = watch;
    var w = waiting && waiting.captcha ? waiting : null;
    if (!w) clearFlash();  // nothing is waiting on you any more: stop the tab alert
    if (!w && !(watch && viewOn)) { stopLive(); panel.className = "hidden"; panel.removeAttribute("style"); panel.innerHTML = ""; panel.dataset.skel = ""; return; }
    var site = w || watch, c = w && w.captcha, isLive = w ? w.live : true;
    var skel = site.id + ":" + (isLive ? 1 : 0) + (!isLive && c ? ":" + c.id : "");
    if (panel.dataset.skel !== skel || panel.classList.contains("hidden")) {
      panel.dataset.skel = skel; panel.dataset.mode = ""; panel.className = "";
      panel.innerHTML = "<h3 id='ptitle' style='margin-top:0'></h3><div id='pinfo'></div>" + (isLive ?
        "<canvas id='cv' class='livecv' tabindex='0'></canvas><div class='muted' id='lmsg'>Loading…</div>" +
        "<label class='muted'><input type='checkbox' id='fullv'> Show the whole page</label>" : "") + "<div id='pactions'></div>";
      if (isLive) startLive(site.id);
    }
    var mode = c ? "c" + c.id + ":" + c.kind : "w";
    if (panel.dataset.mode === mode) return;
    panel.dataset.mode = mode;
    panel.classList.toggle("needs", !!c);  // dark red: it is your turn
    [["background", "#6b1414"], ["border-color", "#ff3b30"], ["color", "#fff"]].forEach(function (kv) {
      if (c) panel.style.setProperty(kv[0], kv[1], "important"); else panel.style.removeProperty(kv[0]);
    });
    if (live) { live.mode = c ? "captcha" : "watch"; live.hash = ""; var cvn = document.getElementById("cv"); if (cvn) cvn.style.cursor = c ? "pointer" : "default"; }
    document.getElementById("ptitle").textContent = site.name + (c ? " needs you" : "");
    document.getElementById("pinfo").innerHTML = c ? (isLive ?
        "<p><strong>Your turn.</strong> The site's CAPTCHA is shown below" + (c.prompt ? " (" + esc(c.prompt) + ")" : "") + ". Click it and type into it. If the site also needs a click on its Submit button, tick &ldquo;Show the whole page&rdquo; and scroll with your mouse wheel. Then click Continue.</p>" :
        "<p><strong>Your turn.</strong> A browser window opened. Solve the CAPTCHA / complete the step there" + (c.prompt ? " (" + esc(c.prompt) + ")" : "") + ", then click Continue here.</p>") :
      "<p class='muted'>Watching the scraper live. Tick &ldquo;Show the whole page&rdquo; to see all of it.</p>";
    var actions = document.getElementById("pactions");
    if (!c) { actions.innerHTML = ""; return; }
    actions.innerHTML = (c.kind === "text" ? "<p>" + (isLive ? "If the site asks for a code, type it here" : "Look at the browser window, type what the site asks for here") +
        " (" + esc(c.prompt) + ")</p><input type='text' id='ans' autocomplete='off'>" : "") +
      "<div class='actions'><button id='go'>Continue</button><button id='giveup' class='danger'>Cannot complete</button></div><p class='err' id='perr'></p>";
    function answered(r) { if (!r.ok) return r.json().then(function (j) { document.getElementById("perr").textContent = j.error || "Failed"; }); stopLive(); panel.className = "hidden"; panel.removeAttribute("style"); clearFlash(); }
    document.getElementById("go").onclick = function () {
      var v = c.kind === "text" ? document.getElementById("ans").value : "";
      fetch("/api/runs/" + BP.run + "/captcha/" + c.id + "/answer/", {method: "POST", credentials: "same-origin",
        headers: {"Content-Type": "application/json", "X-CSRFToken": csrf()}, body: JSON.stringify({answer: v})}).then(answered);
    };
    document.getElementById("giveup").onclick = function () {
      fetch("/api/runs/" + BP.run + "/captcha/" + c.id + "/giveup/", {method: "POST", credentials: "same-origin",
        headers: {"Content-Type": "application/json", "X-CSRFToken": csrf()}, body: "{}"}).then(answered);
    };
    var nkey = site.id + ":" + c.id;
    if (!notified[nkey]) { notified[nkey] = 1; notify(site.name + " needs you"); }
  }
  // Draggable divider between the site list and the panel. The list keeps its width-independent layout
  // (rows don't re-wrap, they are clipped behind the panel), so resizing never changes row heights.
  function bindDivider() {
    var layout = document.querySelector(".layout"), div = document.getElementById("divider");
    var w = 22 * 16, min = 240;
    try { var saved = parseInt(localStorage.getItem("bp.panelw"), 10); if (saved) w = saved; } catch (e) {}
    function apply() {
      w = Math.max(min, Math.min(w, layout.clientWidth - 200));
      layout.style.setProperty("--panelw", w + "px");
    }
    function save() { try { localStorage.setItem("bp.panelw", String(Math.round(w))); } catch (e) {} }
    div.onpointerdown = function (e) {
      e.preventDefault(); div.setPointerCapture(e.pointerId); div.classList.add("drag");
      div.onpointermove = function (m) { w = layout.getBoundingClientRect().right - 16 - m.clientX - 8; apply(); };
      div.onpointerup = function () { div.classList.remove("drag"); div.onpointermove = div.onpointerup = null; save(); };
    };
    div.onkeydown = function (e) {
      if (e.key === "ArrowLeft") w += 30; else if (e.key === "ArrowRight") w -= 30; else return;
      e.preventDefault(); apply(); save();
    };
    window.addEventListener("resize", apply); apply();
  }
  function csrf() { var m = document.cookie.match(/csrftoken=([^;]+)/); return m ? m[1] : ""; }

  function poll() {
    clearTimeout(timer);
    fetch("/api/runs/" + BP.run + "/status/" + (since ? "?since=" + encodeURIComponent(since) : ""), {credentials: "same-origin"})
      .then(function (r) { return r.json(); }).then(function (d) {
        d.sites.forEach(function (s) { paintRow(s); if (s.updated_at > since) since = s.updated_at; });
        runState = d.run.status;
        if (d.run.show_scraper !== viewOn && !viewBusy) { viewOn = BP.show = d.run.show_scraper; paintViewButton(); }
        document.getElementById("livehint").textContent = viewOn && !d.watch && runningSite() ? "Live view starts with the next site." : "";
        paintPanel(d.waiting, d.watch);
        var c = d.counts;
        document.getElementById("counts").innerHTML = ["total", "completed", "failed", "skipped"].map(function (k) { return k + ": " + c[k]; }).join(" · ") +
          " · remaining: " + (c.pending + c.in_progress + c.waiting_captcha) + (c.deselected ? " · left out: " + c.deselected : "");
        Object.keys(rows).forEach(paintPick); paintSkip();
        var b = document.getElementById("banner");
        b.hidden = !BP.dry; b.textContent = "Practice run — forms are filled but nothing is submitted. Most CAPTCHA steps are skipped in a practice run; they appear here in a real run.";
        var st = d.run.status;
        abandon.hidden = st === "complete" || st === "cancelled";
        markNext(st, d.run.pause_requested); paintButton(st, d.run.pause_requested, d.run.pause_note);
        if (st === "paused") return;
        if (d.run.status === "complete" || d.run.status === "cancelled") {
          if (!done) { done = true; notify("Run finished"); if (location.search.indexOf("live=1") < 0) setTimeout(function () { location.href = "/runs/" + BP.run + "/done/"; }, 1500); }
          return;
        }
        timer = setTimeout(poll, 1500);
      }).catch(function () { timer = setTimeout(poll, 3000); });
  }
  var abandon = document.getElementById("abandon");
  abandon.onclick = function () {
    if (!confirm("Abandon this run? Whatever is running is stopped, the remaining sites are skipped, and you go back to the main screen.")) return;
    abandon.disabled = true; abandon.textContent = "Abandoning…"; msg.textContent = "";
    fetch("/api/runs/" + BP.run + "/abandon/", {method: "POST", credentials: "same-origin",
      headers: {"Content-Type": "application/json", "X-CSRFToken": csrf()}, body: "{}"})
      .then(function (r) {
        if (!r.ok) throw new Error("the server answered " + r.status);
        location.href = "/";
      }).catch(function (e) {
        msg.textContent = "Couldn't abandon the run (" + e.message + "). If you just updated the app, restart it.";
        abandon.disabled = false; abandon.textContent = "🗑️ Abandon run";
      });
  };
  btn.onclick = function () {
    var cfg = BTN[btnState]; if (!cfg) return;
    btn.disabled = true; btn.textContent = "Working…"; msg.textContent = "";
    fetch("/api/runs/" + BP.run + "/" + cfg[1] + "/", {method: "POST", credentials: "same-origin",
      headers: {"Content-Type": "application/json", "X-CSRFToken": csrf()}, body: JSON.stringify(cfg[2])})
      .then(function (r) {
        if (!r.ok) throw new Error("the server answered " + r.status);
        poll();  // the label then reflects what the server actually did
      }).catch(function (e) {
        msg.textContent = "That didn't work (" + e.message + "). If you just updated the app, restart it.";
        btn.disabled = false; btn.textContent = BTN[btnState][0];
      });
  };
  bindPicks();
  paintViewButton(); paintFullButton(); bindDivider();
  poll();
})();
