/* Render client-side math with the vendored KaTeX bundle.
   Loaded only for pages that declare `math: true` in front matter. */
(function () {
  "use strict";

  function render() {
    if (typeof window.renderMathInElement !== "function") return;
    var root = document.querySelector(".post-content");
    if (!root) return;

    window.renderMathInElement(root, {
      delimiters: [
        { left: "$$", right: "$$", display: true },
        { left: "\\[", right: "\\]", display: true },
        { left: "$", right: "$", display: false },
        { left: "\\(", right: "\\)", display: false }
      ],
      ignoredTags: ["script", "noscript", "style", "textarea", "pre", "code", "option", "svg"],
      ignoredClasses: ["no-math"],
      throwOnError: false,
      strict: "ignore",
      errorColor: "#BF4A32"
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", render);
  } else {
    render();
  }
})();
