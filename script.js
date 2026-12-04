(function () {
  var printButton = document.getElementById("print-cv");
  if (printButton) {
    printButton.addEventListener("click", function () {
      window.print();
    });
  }

  var root = document.documentElement;
  var button = document.getElementById("theme-toggle");
  if (!button) return;

  function currentTheme() {
    return root.getAttribute("data-theme") === "dark" ? "dark" : "light";
  }

  function paint() {
    var dark = currentTheme() === "dark";
    button.setAttribute("aria-pressed", String(dark));
    button.textContent = dark ? button.dataset.labelLight : button.dataset.labelDark;
  }

  button.addEventListener("click", function () {
    var next = currentTheme() === "dark" ? "light" : "dark";
    root.setAttribute("data-theme", next);
    try {
      localStorage.setItem("theme", next);
    } catch (e) {
      // storage unavailable: the choice just won't be remembered
    }
    paint();
  });

  paint();
})();
