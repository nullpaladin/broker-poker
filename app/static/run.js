// The live run page: polls the run's status, paints the site list, and shows the panel for the site
// that is being watched or is waiting on the user. window.RUN_CONFIG = {run, dry, show} comes from run.html.
(function () {
  var ICON = {pending: "·", in_progress: "🔄", waiting_captcha: "⏳", completed: "✅", failed: "❌", skipped: "➖"};
  var SPECIAL_KEYS = ["Backspace", "Tab", "Enter", "Escape", "Delete", "ArrowLeft", "ArrowUp", "ArrowRight",
                      "ArrowDown", "Home", "End"];
  var runUrl = "/api/runs/" + RUN_CONFIG.run;

  var lastUpdate = "", finished = false, pollTimer = null, runState = "";
  var siteStatus = {};   // site id -> status
  var siteState = {};    // site id -> {status, selected, duplicate, name}
  var notified = {};     // "<site id>:<captcha id>" already announced
  var flashTimer = null, baseTitle = document.title;
  var rows = {};         // site id -> row element
  document.querySelectorAll(".site").forEach(function (row) { rows[row.dataset.id] = row; });

  var panel = document.getElementById("panel");
  var pauseButton = document.getElementById("pause"), pauseMessage = document.getElementById("pausemsg");
  var abandonButton = document.getElementById("abandon");
  var liveViewButton = document.getElementById("liveview"), fullPageButton = document.getElementById("fullpage");
  var skipButton = document.getElementById("skipcur");

  function element(id) { return document.getElementById(id); }

  function escapeHtml(text) {
    var holder = document.createElement("div");
    holder.textContent = text == null ? "" : text;
    return holder.innerHTML;
  }

  function csrfToken() {
    var match = document.cookie.match(/csrftoken=([^;]+)/);
    return match ? match[1] : "";
  }

  // POST JSON to an endpoint of this run.
  function postToRun(path, body) {
    return fetch(runUrl + path, {
      method: "POST", credentials: "same-origin",
      headers: {"Content-Type": "application/json", "X-CSRFToken": csrfToken()},
      body: JSON.stringify(body || {})
    });
  }

  // ---- Notifications ---------------------------------------------------------------------------------

  function notify(message) {
    try {
      if ("Notification" in window && Notification.permission === "granted") {
        new Notification("Broker Poker", {body: message});
      }
    } catch (error) {}
    if (!flashTimer) {
      var showingAlert = false;
      flashTimer = setInterval(function () {
        showingAlert = !showingAlert;
        document.title = showingAlert ? "❗ " + message : baseTitle;
      }, 1000);
    }
  }

  function clearFlash() {
    if (flashTimer) { clearInterval(flashTimer); flashTimer = null; }
    document.title = baseTitle;
  }

  window.addEventListener("focus", clearFlash);
  try {
    if ("Notification" in window && Notification.permission === "default") Notification.requestPermission();
  } catch (error) {}

  // ---- Site list -------------------------------------------------------------------------------------

  // The checkbox says whether the site is part of the run. It can only be changed while the run is paused
  // (the site must still be pending); a site that was already sent asks for confirmation first.
  function paintCheckbox(id) {
    var row = rows[id], checkbox = row && row.querySelector(".pick"), site = siteState[id];
    if (!checkbox || !site) return;
    checkbox.checked = site.status === "pending" ? site.selected : site.status !== "skipped";
    checkbox.disabled = !(runState === "paused" && site.status === "pending");
    if (checkbox.disabled) {
      checkbox.title = site.status === "pending" ? "Pause the run to change this" : "";
    } else {
      checkbox.title = site.duplicate ? "Already sent in an earlier run" : "Include in this run";
    }
  }

  function bindCheckboxes() {
    Object.keys(rows).forEach(function (id) {
      var checkbox = rows[id].querySelector(".pick");
      if (!checkbox) return;
      checkbox.addEventListener("change", function () {
        var site = siteState[id], wanted = checkbox.checked;
        if (wanted && site.duplicate &&
            !confirm(site.name + " was already sent a real request in an earlier run. Send it again?")) {
          checkbox.checked = false;
          return;
        }
        checkbox.disabled = true;
        postToRun("/sites/" + id + "/select/", {selected: wanted})
          .then(function (response) {
            if (!response.ok) throw new Error(response.status);
            poll();
          })
          .catch(function (error) {
            pauseMessage.textContent = "Couldn't change that site (" + error.message + ").";
            checkbox.checked = !wanted;
            paintCheckbox(id);
          });
      });
    });
  }

  function screenshotUrl(site, path) {
    return "/runs/" + RUN_CONFIG.run + "/shot/" + encodeURIComponent(site.slug) + "/" +
      path.split("/").map(encodeURIComponent).join("/");
  }

  function detailsHtml(site, open) {
    var thumbnails = (site.screenshots || []).map(function (path) {
      var url = screenshotUrl(site, path);
      return '<a href="' + url + '" target="_blank"><img loading="lazy" src="' + url + '" alt="screenshot"></a>';
    }).join("");
    return "<details" + (open ? " open" : "") + "><summary class='muted'>Details</summary>" +
      "<div class='muted'>Profile data available: " + escapeHtml((site.fields || []).join(", ")) +
      "<br>Rights requested: " + escapeHtml((site.rights || []).join(", ")) + "</div>" +
      (thumbnails ? "<div class='thumbs'>" + thumbnails + "</div>" : "") +
      "<pre>" + escapeHtml(site.log_tail) + "</pre></details>";
  }

  function paintRow(site) {
    var row = rows[site.id];
    if (!row) return;
    siteStatus[site.id] = site.status;
    siteState[site.id] = {status: site.status, selected: site.selected, duplicate: site.duplicate, name: site.name};
    row.className = "site " + site.status + (site.status === "pending" && !site.selected ? " off" : "");
    row.querySelector(".st").textContent =
      ICON[site.status] + (site.warnings && site.status === "completed" ? "⚠" : "");
    row.querySelector(".nt").textContent = site.note || "";
    var details = row.querySelector("details");
    var notStarted = (site.status === "pending" || site.status === "skipped") && !site.log_tail;
    row.querySelector(".detail").innerHTML = notStarted ? "" : detailsHtml(site, details && details.open);
  }

  // The first still-pending site is where the run will stop (🛑) or where it stopped (⏸️).
  function markNext(runStatus, pauseRequested) {
    var isFirst = true;
    var inPageOrder = Object.keys(rows).sort(function (left, right) {
      return rows[left].compareDocumentPosition(rows[right]) & Node.DOCUMENT_POSITION_FOLLOWING ? -1 : 1;
    });
    inPageOrder.forEach(function (id) {
      var status = siteStatus[id] || rows[id].className.split(" ")[1];
      if (status !== "pending" || (siteState[id] && !siteState[id].selected)) return;
      var icon = ICON.pending;
      if (isFirst) {
        if (runStatus === "paused") icon = "⏸️";
        else if (runStatus === "running" && pauseRequested) icon = "🛑";
      }
      rows[id].querySelector(".st").textContent = icon;
      isFirst = false;
    });
  }

  // ---- Pause / resume / abandon ----------------------------------------------------------------------

  var PAUSE_BUTTON = {
    running: {label: "⏸️ Pause after current site", path: "/pause/", body: {}},
    pausing: {label: "🛑 Pausing after current site… (click to undo)", path: "/pause/", body: {pause: false}},
    paused: {label: "▶️ Resume", path: "/resume/", body: {}}
  };
  var pauseButtonState = null;

  function paintPauseButton(status, pauseRequested, note) {
    pauseButtonState = status === "running" ? (pauseRequested ? "pausing" : "running") :
      (status === "paused" ? "paused" : null);
    pauseButton.hidden = !pauseButtonState;
    if (!pauseButtonState) return;
    pauseButton.textContent = PAUSE_BUTTON[pauseButtonState].label;
    pauseButton.disabled = false;
    pauseButton.className = pauseButtonState === "paused" ? "" : "secondary";
    if (pauseButtonState === "paused") {
      pauseMessage.textContent = note || "Paused. Nothing is running; you can close this page and resume later.";
    } else {
      pauseMessage.textContent = pauseButtonState === "pausing" ?
        "Pause requested. The run stops once the current site finishes." : "";
    }
  }

  pauseButton.onclick = function () {
    var action = PAUSE_BUTTON[pauseButtonState];
    if (!action) return;
    pauseButton.disabled = true;
    pauseButton.textContent = "Working…";
    pauseMessage.textContent = "";
    postToRun(action.path, action.body)
      .then(function (response) {
        if (!response.ok) throw new Error("the server answered " + response.status);
        poll();  // the label then reflects what the server actually did
      })
      .catch(function (error) {
        pauseMessage.textContent = "That didn't work (" + error.message + "). If you just updated the app, restart it.";
        pauseButton.disabled = false;
        pauseButton.textContent = PAUSE_BUTTON[pauseButtonState].label;
      });
  };

  abandonButton.onclick = function () {
    if (!confirm("Abandon this run? Whatever is running is stopped, the remaining sites are skipped, " +
                 "and you go back to the main screen.")) return;
    abandonButton.disabled = true;
    abandonButton.textContent = "Abandoning…";
    pauseMessage.textContent = "";
    postToRun("/abandon/")
      .then(function (response) {
        if (!response.ok) throw new Error("the server answered " + response.status);
        location.href = "/";
      })
      .catch(function (error) {
        pauseMessage.textContent =
          "Couldn't abandon the run (" + error.message + "). If you just updated the app, restart it.";
        abandonButton.disabled = false;
        abandonButton.textContent = "🗑️ Abandon run";
      });
  };

  // ---- Live view -------------------------------------------------------------------------------------
  // The app screenshots the scraper's headless browser (the CAPTCHA box, or the whole page) and replays
  // clicks/keys. It follows the site that is running (live view toggle) or waiting on you (CAPTCHA).

  var liveView = null;  // the view being refreshed, if any

  function stopLiveView() {
    if (liveView) { clearTimeout(liveView.timer); liveView = null; }
  }

  // What the status line under the picture says. It follows the state, not the first frame: while a CAPTCHA is
  // being waited on the message is about finding it; while only watching it says nothing unless one is on the page.
  function liveMessage(view, found, fullPage) {
    if (view.mode === "captcha") {
      return found || fullPage ? "" :
        "No CAPTCHA box was detected, so this is the whole page. Look for the CAPTCHA or verification step on it.";
    }
    return "Watch only: the scraper is still working. You'll be asked here when it needs you.";
  }

  function startLiveView(siteId) {
    stopLiveView();
    var canvas = element("cv"), statusLine = element("lmsg"), wholePageBox = element("fullv");
    var context = canvas.getContext("2d");
    var view = liveView = {mode: "watch", frame: null, hash: "", unchangedCount: 0, delay: 120, busy: false,
                           inputQueue: Promise.resolve()};
    var siteUrl = "/sites/" + siteId;

    function scheduleRefresh(delay) {
      clearTimeout(view.timer);
      view.timer = setTimeout(refresh, delay);
    }

    function showFrame(frame) {
      statusLine.textContent = liveMessage(view, frame.found, wholePageBox.checked);
      view.frame = frame;
      view.hash = frame.hash;
      if (frame.same) {  // quiet page: poll less
        view.unchangedCount++;
        view.delay = view.unchangedCount < 8 ? 200 : 600;
        return;
      }
      view.unchangedCount = 0;
      view.delay = 15;
      var image = new Image();
      image.onload = function () {
        if (liveView !== view) return;
        canvas.width = image.width;
        canvas.height = image.height;
        context.drawImage(image, 0, 0);
      };
      image.src = frame.image;
    }

    function showError(message) {
      var starting = /not reachable|no open page|no live view/.test(message);
      statusLine.textContent = starting ? "Waiting for the browser to start…" :
        "Can't see the browser right now: " + message;
      view.delay = 500;
    }

    function refresh() {
      if (liveView !== view || view.busy) return;
      clearTimeout(view.timer);
      view.busy = true;
      var parameters = [];
      if (wholePageBox.checked || view.mode !== "captcha") parameters.push("full=1");
      if (view.hash) parameters.push("h=" + view.hash);
      var query = parameters.length ? "?" + parameters.join("&") : "";
      fetch(runUrl + siteUrl + "/view/" + query, {credentials: "same-origin"})
        .then(function (response) {
          return response.json().then(function (data) { return {ok: response.ok, data: data}; });
        })
        .then(function (result) {
          if (liveView !== view) return;
          if (result.ok) showFrame(result.data);
          else showError(result.data.error || "unknown error");
        })
        .catch(function () { statusLine.textContent = "Can't reach the app."; view.delay = 1000; })
        .then(function () {
          view.busy = false;
          if (liveView === view) scheduleRefresh(view.delay);
        });
    }

    // Inputs are sent one after another so that they arrive in order.
    function sendInput(input) {
      if (view.mode !== "captcha") return;  // watch only: the scraper is still working
      if (!view.frame) return;
      input.vx = view.frame.vx;
      input.vy = view.frame.vy;
      view.inputQueue = view.inputQueue
        .then(function () { return postToRun(siteUrl + "/input/", input); })
        .then(function (response) {
          if (response.ok) return;
          return response.json().then(function (data) {
            statusLine.textContent = "That didn't register: " + (data.error || response.status);
          });
        })
        .catch(function () {})
        .then(function () {
          if (liveView !== view) return;
          view.unchangedCount = 0;
          view.delay = 60;
          scheduleRefresh(60);
        });
    }

    // Mouse position in the picture's own pixels (the canvas is usually displayed scaled down).
    function pointerPosition(event) {
      var bounds = canvas.getBoundingClientRect(), scale = view.frame.w / bounds.width;
      return {x: (event.clientX - bounds.left) * scale, y: (event.clientY - bounds.top) * scale};
    }

    canvas.addEventListener("click", function (event) {
      if (!view.frame) return;
      var input = pointerPosition(event);
      input.type = "click";
      sendInput(input);
      canvas.focus();
    });
    canvas.addEventListener("wheel", function (event) {
      if (!wholePageBox.checked || !view.frame) return;
      event.preventDefault();
      var input = pointerPosition(event);
      input.type = "scroll";
      input.dy = event.deltaY;
      sendInput(input);
    }, {passive: false});
    canvas.addEventListener("keydown", function (event) {
      if (event.ctrlKey || event.metaKey || event.altKey) return;  // leave Ctrl+V to the paste handler
      if (event.key.length === 1 || SPECIAL_KEYS.indexOf(event.key) >= 0) {
        event.preventDefault();
        sendInput({type: "key", key: event.key});
      }
    });
    canvas.addEventListener("paste", function (event) {
      event.preventDefault();
      sendInput({type: "text", text: event.clipboardData.getData("text")});
    });

    function applyFullPage() {
      wholePageBox.checked = fullPageOn;
      panel.classList.toggle("wide", fullPageOn);
    }
    applyFullPage();
    wholePageBox.onchange = function () { setFullPage(wholePageBox.checked); };
    view.applyFullPage = function () { applyFullPage(); view.hash = ""; refresh(); };
    refresh();
  }

  // ---- View toggles and skip -------------------------------------------------------------------------

  // The "live view" toggle: show the scraper's browser here for every site (it is the run's show_scraper flag, so it
  // takes effect from the next site that starts). A CAPTCHA always opens the panel, whatever the toggle says.
  var liveViewOn = !!RUN_CONFIG.show, lastWaiting = null, lastWatch = null, liveViewSaving = false;
  var fullPageOn = false;
  try { fullPageOn = localStorage.getItem("brokerPoker.fullPage") === "1"; } catch (error) {}

  function paintLiveViewButton() {
    liveViewButton.textContent = liveViewOn ? "👁 Live view: on" : "👁 Live view: off";
    liveViewButton.setAttribute("aria-pressed", liveViewOn ? "true" : "false");
  }

  function paintFullPageButton() {
    fullPageButton.textContent = fullPageOn ? "🗔 Full page: on" : "🗔 Full page: off";
    fullPageButton.setAttribute("aria-pressed", fullPageOn ? "true" : "false");
  }

  function setFullPage(on) {
    fullPageOn = on;
    try { localStorage.setItem("brokerPoker.fullPage", on ? "1" : "0"); } catch (error) {}
    paintFullPageButton();
    if (liveView && liveView.applyFullPage) liveView.applyFullPage();
  }

  fullPageButton.onclick = function () { setFullPage(!fullPageOn); };

  liveViewButton.onclick = function () {
    liveViewOn = RUN_CONFIG.show = !liveViewOn;
    liveViewSaving = true;
    paintLiveViewButton();
    paintPanel(lastWaiting, lastWatch);
    paintSkipButton();
    postToRun("/live/", {on: liveViewOn}).then(function () { liveViewSaving = false; });
  };

  // Debug: drop the scraper that is running now. Works whether or not the live view is showing.
  function runningSiteId() {
    return Object.keys(siteState).filter(function (id) {
      var status = siteState[id].status;
      return status === "in_progress" || status === "waiting_captcha";
    })[0];
  }

  function paintSkipButton() {
    skipButton.hidden = !RUN_CONFIG.show || !runningSiteId();
    element("skipsep").hidden = skipButton.hidden;
  }

  skipButton.onclick = function () {
    var id = runningSiteId();
    if (!id) return;
    skipButton.disabled = true;
    postToRun("/sites/" + id + "/skip/").then(function () { skipButton.disabled = false; poll(); });
  };

  // ---- Panel -----------------------------------------------------------------------------------------

  function closePanel() {
    stopLiveView();
    panel.className = "hidden";
    panel.removeAttribute("style");
  }

  // The dark red "your turn" look, also set inline so that an old cached stylesheet cannot hide it.
  function paintPanelColours(needsUser) {
    panel.classList.toggle("needs", needsUser);
    [["background", "#6b1414"], ["border-color", "#ff3b30"], ["color", "#fff"]].forEach(function (style) {
      if (needsUser) panel.style.setProperty(style[0], style[1], "important");
      else panel.style.removeProperty(style[0]);
    });
  }

  function captchaInstructions(captcha, isLive) {
    var prompt = captcha.prompt ? " (" + escapeHtml(captcha.prompt) + ")" : "";
    if (isLive) {
      return "<p><strong>Your turn.</strong> The site's CAPTCHA is shown below" + prompt + ". Click it and type " +
        "into it. If the site also needs a click on its Submit button, select &ldquo;Show the whole page&rdquo; " +
        "and scroll with your mouse wheel. Then click Continue.</p>";
    }
    return "<p><strong>Your turn.</strong> A browser window opened. Solve the CAPTCHA / complete the step there" +
      prompt + ", then click Continue here.</p>";
  }

  function paintCaptchaActions(captcha, isLive) {
    var codeInput = "";
    if (captcha.kind === "text") {
      codeInput = "<p>" + (isLive ? "If the site asks for a code, type it here" :
        "Look at the browser window, type what the site asks for here") +
        " (" + escapeHtml(captcha.prompt) + ")</p><input type='text' id='ans' autocomplete='off'>";
    }
    element("pactions").innerHTML = codeInput +
      "<div class='actions'><button id='go'>Continue</button>" +
      "<button id='giveup' class='danger'>Cannot complete</button></div><p class='err' id='perr'></p>";

    function handled(response) {
      if (!response.ok) {
        return response.json().then(function (data) { element("perr").textContent = data.error || "Failed"; });
      }
      closePanel();
      clearFlash();
    }
    element("go").onclick = function () {
      var answer = captcha.kind === "text" ? element("ans").value : "";
      postToRun("/captcha/" + captcha.id + "/answer/", {answer: answer}).then(handled);
    };
    element("giveup").onclick = function () {
      postToRun("/captcha/" + captcha.id + "/giveup/").then(handled);
    };
  }

  // waiting: the site asking for a human step (has .captcha); watch: a site running in the live view.
  // The panel is built once per site; a CAPTCHA appearing on the site being watched only switches its mode
  // (dark red, buttons) so the picture and the "whole page" choice carry on.
  function paintPanel(waiting, watch) {
    lastWaiting = waiting;
    lastWatch = watch;
    var needy = waiting && waiting.captcha ? waiting : null;
    if (!needy) clearFlash();  // nothing is waiting on you any more: stop the tab alert
    if (!needy && !(watch && liveViewOn)) {
      closePanel();
      panel.innerHTML = "";
      panel.dataset.skeleton = "";
      return;
    }
    var site = needy || watch, captcha = needy && needy.captcha, isLive = needy ? needy.live : true;
    var skeleton = site.id + ":" + (isLive ? 1 : 0) + (!isLive && captcha ? ":" + captcha.id : "");
    if (panel.dataset.skeleton !== skeleton || panel.classList.contains("hidden")) {
      panel.dataset.skeleton = skeleton;
      panel.dataset.mode = "";
      panel.className = "";
      var picture = isLive ?
        "<canvas id='cv' class='livecv' tabindex='0'></canvas><div class='muted' id='lmsg'>Loading…</div>" +
        "<label class='muted'><input type='checkbox' id='fullv'> Show the whole page</label>" : "";
      panel.innerHTML =
        "<h3 id='ptitle' style='margin-top:0'></h3><div id='pinfo'></div>" + picture + "<div id='pactions'></div>";
      if (isLive) startLiveView(site.id);
    }
    var mode = captcha ? "captcha" + captcha.id + ":" + captcha.kind : "watch";
    if (panel.dataset.mode === mode) return;
    panel.dataset.mode = mode;
    paintPanelColours(!!captcha);
    if (liveView) {
      liveView.mode = captcha ? "captcha" : "watch";
      liveView.hash = "";
      var canvas = element("cv");
      if (canvas) canvas.style.cursor = captcha ? "pointer" : "default";
    }
    element("ptitle").textContent = site.name + (captcha ? " needs you" : "");
    element("pinfo").innerHTML = captcha ? captchaInstructions(captcha, isLive) :
      "<p class='muted'>Watching the scraper live. Select &ldquo;Show the whole page&rdquo; to see all of it.</p>";
    if (!captcha) {
      element("pactions").innerHTML = "";
      return;
    }
    paintCaptchaActions(captcha, isLive);
    var notificationKey = site.id + ":" + captcha.id;
    if (!notified[notificationKey]) {
      notified[notificationKey] = true;
      notify(site.name + " needs you");
    }
  }

  // ---- Divider ---------------------------------------------------------------------------------------
  // Draggable divider between the site list and the panel. The list keeps its width-independent layout
  // (rows don't re-wrap, they are clipped behind the panel), so resizing never changes row heights.

  function bindDivider() {
    var layout = document.querySelector(".layout"), divider = element("divider");
    var panelWidth = 22 * 16, minimumWidth = 240;
    try {
      var saved = parseInt(localStorage.getItem("brokerPoker.panelWidth"), 10);
      if (saved) panelWidth = saved;
    } catch (error) {}

    function applyWidth() {
      panelWidth = Math.max(minimumWidth, Math.min(panelWidth, layout.clientWidth - 200));
      layout.style.setProperty("--panelw", panelWidth + "px");
    }
    function saveWidth() {
      try { localStorage.setItem("brokerPoker.panelWidth", String(Math.round(panelWidth))); } catch (error) {}
    }
    divider.onpointerdown = function (event) {
      event.preventDefault();
      divider.setPointerCapture(event.pointerId);
      divider.classList.add("drag");
      divider.onpointermove = function (move) {
        panelWidth = layout.getBoundingClientRect().right - 16 - move.clientX - 8;  // 16: padding, 8: divider
        applyWidth();
      };
      divider.onpointerup = function () {
        divider.classList.remove("drag");
        divider.onpointermove = divider.onpointerup = null;
        saveWidth();
      };
    };
    divider.onkeydown = function (event) {
      if (event.key === "ArrowLeft") panelWidth += 30;
      else if (event.key === "ArrowRight") panelWidth -= 30;
      else return;
      event.preventDefault();
      applyWidth();
      saveWidth();
    };
    window.addEventListener("resize", applyWidth);
    applyWidth();
  }

  // ---- Polling ---------------------------------------------------------------------------------------

  function paintCounts(counts) {
    var summary = ["total", "completed", "failed", "skipped"].map(function (name) {
      return name + ": " + counts[name];
    }).join(" · ");
    summary += " · remaining: " + (counts.pending + counts.in_progress + counts.waiting_captcha);
    if (counts.deselected) summary += " · left out: " + counts.deselected;
    element("counts").textContent = summary;
  }

  function paintStatus(data) {
    data.sites.forEach(function (site) {
      paintRow(site);
      if (site.updated_at > lastUpdate) lastUpdate = site.updated_at;
    });
    runState = data.run.status;
    if (data.run.show_scraper !== liveViewOn && !liveViewSaving) {
      liveViewOn = RUN_CONFIG.show = data.run.show_scraper;
      paintLiveViewButton();
    }
    element("livehint").textContent =
      liveViewOn && !data.watch && runningSiteId() ? "Live view starts with the next site." : "";
    paintPanel(data.waiting, data.watch);
    paintCounts(data.counts);
    Object.keys(rows).forEach(paintCheckbox);
    paintSkipButton();
    var banner = element("banner");
    banner.hidden = !RUN_CONFIG.dry;
    banner.textContent = "Practice run — forms are filled but nothing is submitted. Most CAPTCHA steps are " +
      "skipped in a practice run; they appear here in a real run.";
    abandonButton.hidden = runState === "complete" || runState === "cancelled";
    markNext(runState, data.run.pause_requested);
    paintPauseButton(runState, data.run.pause_requested, data.run.pause_note);
  }

  function poll() {
    clearTimeout(pollTimer);
    var query = lastUpdate ? "?since=" + encodeURIComponent(lastUpdate) : "";
    fetch(runUrl + "/status/" + query, {credentials: "same-origin"})
      .then(function (response) { return response.json(); })
      .then(function (data) {
        paintStatus(data);
        if (runState === "paused") return;
        if (runState === "complete" || runState === "cancelled") {
          if (!finished) {
            finished = true;
            notify("Run finished");
            if (location.search.indexOf("live=1") < 0) {
              setTimeout(function () { location.href = "/runs/" + RUN_CONFIG.run + "/done/"; }, 1500);
            }
          }
          return;
        }
        pollTimer = setTimeout(poll, 1500);
      })
      .catch(function () { pollTimer = setTimeout(poll, 3000); });
  }

  bindCheckboxes();
  paintLiveViewButton();
  paintFullPageButton();
  bindDivider();
  poll();
})();
