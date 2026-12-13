// The "+" and "−" buttons for the Mobile Advertising ID rows on the optional-details step.
(function () {
  var list = document.getElementById("advertising-id-list");
  var addButton = document.getElementById("advertising-id-add");
  if (!list || !addButton) return;

  // The last row is emptied rather than removed, so there is always somewhere to type.
  function bindRemoveButton(row) {
    row.querySelector("button").onclick = function () {
      if (list.children.length > 1) row.remove();
      else row.querySelector("input").value = "";
    };
  }

  function newRow() {
    var row = document.createElement("div");
    row.className = "advertising-id-row";
    var input = document.createElement("input");
    input.type = "text";
    input.name = "ADVERTISING_IDS";
    input.maxLength = 200;
    input.autocomplete = "off";
    input.setAttribute("aria-label", "Mobile advertising ID");
    var removeButton = document.createElement("button");
    removeButton.type = "button";
    removeButton.className = "secondary";
    removeButton.textContent = "−";
    removeButton.setAttribute("aria-label", "Remove this ID");
    row.appendChild(input);
    row.appendChild(removeButton);
    bindRemoveButton(row);
    return row;
  }

  list.querySelectorAll(".advertising-id-row").forEach(bindRemoveButton);
  addButton.onclick = function () {
    var row = newRow();
    list.appendChild(row);
    row.querySelector("input").focus();
  };
})();
