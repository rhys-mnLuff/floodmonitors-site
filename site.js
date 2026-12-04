// Re-renders the credibility band from supporters.json so edits there show up without
// touching index.html. The pre-rendered copy in index.html stays if this fails.
(function () {
  var box = document.getElementById("supporters");
  if (!box || !window.fetch) return;
  function e(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return {"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;","'":"&#39;"}[c]; }); }
  fetch("supporters.json", { cache: "no-cache" }).then(function (r) { return r.json(); }).then(function (data) {
    var shown = data.entries.filter(function (x) { return x.show; });
    var sup = shown.filter(function (x) { return x.type === "supporter"; });
    var quotes = shown.filter(function (x) { return x.type === "quote"; });
    var notes = shown.filter(function (x) { return x.type === "reviewer" || x.type === "press"; });
    var h = '<div class="band-head"><h2 class="band-label" id="supporters-h">' + e(data.label || "Supporters") + "</h2></div>";
    if (sup.length) {
      h += '<ul class="sup-row">' + sup.map(function (x) {
        var mark = x.logo ? '<img src="' + e(x.logo) + '" alt="' + e(x.name) + '" loading="lazy" decoding="async">' : '<span class="wordmark">' + e(x.name) + "</span>";
        var inner = '<span class="mark">' + mark + "</span>" + (x.line ? '<span class="line">' + e(x.line) + "</span>" : "");
        if (x.link) inner = '<a href="' + e(x.link) + '" rel="noopener">' + inner + "</a>";
        return '<li class="sup">' + inner + "</li>";
      }).join("") + "</ul>";
    }
    if (quotes.length || notes.length) {
      h += '<div class="voices">';
      quotes.slice(0, 1).forEach(function (q) {
        h += '<figure class="quote"><blockquote>&ldquo;' + e(q.line) + '&rdquo;</blockquote><figcaption><b>' + e(q.name) + "</b>" + (q.title ? ", " + e(q.title) : "") + "</figcaption></figure>";
      });
      h += '<div class="notes">' + notes.map(function (x) {
        if (x.type === "reviewer") return '<p><span class="k">Technical review</span>' + e(x.line) + "</p>";
        var name = x.link ? '<a href="' + e(x.link) + '" rel="noopener">' + e(x.name) + "</a>" : e(x.name);
        return '<p><span class="k">Featured in</span>' + name + "</p>";
      }).join("") + "</div></div>";
    }
    box.innerHTML = h;
  }).catch(function () { /* keep the pre-rendered band */ });
})();
