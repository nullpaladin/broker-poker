// "+" button for the Mobile Advertising ID rows on the optional-details step.
(function () {
  var list = document.getElementById("maid-list"), add = document.getElementById("maid-add");
  if (!list || !add) return;
  function row(value) {
    var d = document.createElement("div"); d.className = "maid-row";
    var i = document.createElement("input");
    i.type = "text"; i.name = "ADVERTISING_ID"; i.maxLength = 200; i.autocomplete = "off"; i.value = value || "";
    i.setAttribute("aria-label", "Mobile advertising ID");
    var x = document.createElement("button"); x.type = "button"; x.className = "secondary"; x.textContent = "−";
    x.setAttribute("aria-label", "Remove this ID");
    x.onclick = function () { if (list.children.length > 1) d.remove(); else i.value = ""; };
    d.appendChild(i); d.appendChild(x); return d;
  }
  Array.prototype.forEach.call(list.querySelectorAll(".maid-row"), function (r) {
    r.querySelector("button").onclick = function () {
      if (list.children.length > 1) r.remove(); else r.querySelector("input").value = "";
    };
  });
  add.onclick = function () { var r = row(""); list.appendChild(r); r.querySelector("input").focus(); };
})();
