/* @ai_biseo_kr 가이드 페이지 동작 스크립트 (외부 라이브러리 없음) */
(function () {
  "use strict";

  var EN = document.documentElement.lang && document.documentElement.lang.toLowerCase().indexOf("en") === 0;
  var T = {
    copyFail: EN ? "Couldn't copy. Long-press to copy manually." : "복사가 안 됐어요. 길게 눌러 직접 복사해 주세요",
    copied: EN ? "Copied!" : "복사됨!",
    copiedOk: EN ? "Copied. Just paste it." : "복사됐어요. 붙여넣기만 하세요",
    linkCopied: EN ? "Link copied" : "링크를 복사했어요",
    linkIs: EN ? "Link: " : "링크: ",
    clearConfirm: EN ? "Clear all checked items?" : "체크한 항목을 모두 지울까요?",
    cleared: EN ? "Checklist cleared" : "체크리스트를 비웠어요",
    copyAll: EN ? "All prompts copied at once" : "프롬프트를 한 번에 복사했어요"
  };

  var ICON_CHECK =
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6L9 17l-5-5"/></svg>';

  /* ---------- 토스트 ---------- */
  var toastEl = null;
  var toastTimer = null;

  function ensureToast() {
    if (toastEl) return toastEl;
    toastEl = document.createElement("div");
    toastEl.className = "toast";
    toastEl.setAttribute("role", "status");
    toastEl.setAttribute("aria-live", "polite");
    document.body.appendChild(toastEl);
    return toastEl;
  }

  function toast(msg) {
    var el = ensureToast();
    el.innerHTML = ICON_CHECK + "<span></span>";
    el.querySelector("span").textContent = msg;
    el.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () {
      el.classList.remove("show");
    }, 1800);
  }

  /* ---------- 클립보드 ---------- */
  function legacyCopy(text) {
    var ta = document.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.style.position = "fixed";
    ta.style.top = "-9999px";
    ta.style.fontSize = "16px";
    document.body.appendChild(ta);
    ta.select();
    ta.setSelectionRange(0, ta.value.length);
    var ok = false;
    try {
      ok = document.execCommand("copy");
    } catch (e) {
      ok = false;
    }
    document.body.removeChild(ta);
    return ok;
  }

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).then(
        function () {
          return true;
        },
        function () {
          return legacyCopy(text);
        }
      );
    }
    return Promise.resolve(legacyCopy(text));
  }

  function flash(btn, ok) {
    if (!btn) return;
    var label = btn.querySelector(".copy-label");
    var original = btn.getAttribute("data-original-label") || (label ? label.textContent : "복사하기");
    btn.setAttribute("data-original-label", original);
    if (!ok) {
      toast(T.copyFail);
      return;
    }
    btn.classList.add("done");
    if (label) label.textContent = T.copied;
    toast(T.copiedOk);
    setTimeout(function () {
      btn.classList.remove("done");
      if (label) label.textContent = original;
    }, 1600);
  }

  function textOf(el) {
    if (!el) return "";
    // 화면에 보이는 그대로의 텍스트만 복사 (강조 표시는 텍스트에 영향 없음)
    return el.innerText.replace(/\u00a0/g, " ").trim();
  }

  document.addEventListener("click", function (e) {
    var btn = e.target.closest("[data-copy-target]");
    if (!btn) return;
    e.preventDefault();
    var sel = btn.getAttribute("data-copy-target");
    var src = sel === "self" ? btn : document.querySelector(sel);
    var text = btn.getAttribute("data-copy-text") || textOf(src);
    if (!text) return;
    copyText(text).then(function (ok) {
      flash(btn, ok);
    });
  });

  /* ---------- 공유 ---------- */
  document.addEventListener("click", function (e) {
    var sh = e.target.closest("[data-share]");
    if (!sh) return;
    e.preventDefault();
    var url = sh.getAttribute("data-share") || window.location.href;
    var title = document.title;
    if (navigator.share) {
      navigator.share({ title: title, text: "@ai_biseo_kr · " + title, url: url }).catch(function () {});
      return;
    }
    copyText(url).then(function (ok) {
      toast(ok ? T.linkCopied : T.linkIs + url);
    });
  });

  /* ---------- 체크리스트 (localStorage 저장) ---------- */
  var items = Array.prototype.slice.call(document.querySelectorAll(".checkitem"));
  if (items.length) {
    var KEY = document.body.getAttribute("data-storage-key") || "aibiseo:checklist";
    var state = {};

    try {
      state = JSON.parse(localStorage.getItem(KEY) || "{}") || {};
    } catch (err) {
      state = {};
    }

    function save() {
      try {
        localStorage.setItem(KEY, JSON.stringify(state));
      } catch (err) {
        /* 저장 공간이 막힌 브라우저는 조용히 넘어감 */
      }
    }

    function paint() {
      var done = 0;
      items.forEach(function (item) {
        var id = item.getAttribute("data-id");
        var on = !!state[id];
        item.setAttribute("aria-checked", on ? "true" : "false");
        if (on) done += 1;
      });

      var total = items.length;
      var pct = total ? Math.round((done / total) * 100) : 0;
      var fill = document.querySelector("[data-progress-fill]");
      var num = document.querySelector("[data-progress-count]");
      var pctEl = document.querySelector("[data-progress-pct]");
      if (fill) fill.style.width = pct + "%";
      if (num) num.textContent = done + " / " + total;
      if (pctEl) pctEl.textContent = pct + "%";

      document.querySelectorAll("[data-group]").forEach(function (grp) {
        var gid = grp.getAttribute("data-group");
        var gItems = items.filter(function (it) {
          return it.getAttribute("data-group") === gid;
        });
        var gDone = gItems.filter(function (it) {
          return !!state[it.getAttribute("data-id")];
        }).length;
        var cEl = grp.querySelector("[data-group-count]");
        if (cEl) {
          cEl.textContent = gDone + "/" + gItems.length;
          cEl.classList.toggle("full", gDone === gItems.length && gItems.length > 0);
        }
      });
    }

    items.forEach(function (item) {
      item.addEventListener("click", function () {
        var id = item.getAttribute("data-id");
        state[id] = !state[id];
        if (!state[id]) delete state[id];
        save();
        paint();
      });
    });

    var reset = document.querySelector("[data-reset]");
    if (reset) {
      reset.addEventListener("click", function () {
        if (!Object.keys(state).length) return;
        if (window.confirm(T.clearConfirm)) {
          state = {};
          save();
          paint();
          toast(T.cleared);
        }
      });
    }

    paint();
  }

  /* ---------- 카테고리 탭 ---------- */
  var tabs = Array.prototype.slice.call(document.querySelectorAll(".tab"));
  if (tabs.length) {
    var cards = Array.prototype.slice.call(document.querySelectorAll("[data-cat]"));
    var labels = Array.prototype.slice.call(document.querySelectorAll("[data-cat-label]"));

    function apply(cat) {
      tabs.forEach(function (t) {
        t.setAttribute("aria-selected", t.getAttribute("data-cat-filter") === cat ? "true" : "false");
      });
      cards.forEach(function (c) {
        var show = cat === "all" || c.getAttribute("data-cat") === cat;
        c.classList.toggle("hide", !show);
      });
      labels.forEach(function (l) {
        var show = cat === "all" || l.getAttribute("data-cat-label") === cat;
        l.style.display = show ? "" : "none";
      });
    }

    tabs.forEach(function (t) {
      t.addEventListener("click", function () {
        apply(t.getAttribute("data-cat-filter"));
        var bar = t.parentElement;
        if (bar && bar.scrollTo) {
          bar.scrollTo({ left: Math.max(0, t.offsetLeft - 70), behavior: "smooth" });
        }
      });
    });

    var initial = "all";
    if (window.location.hash && /^#[a-z]+$/.test(window.location.hash)) {
      var h = window.location.hash.slice(1);
      if (tabs.some(function (t) { return t.getAttribute("data-cat-filter") === h; })) initial = h;
    }
    apply(initial);
  }

  /* ---------- 카테고리 전체 복사 ---------- */
  document.addEventListener("click", function (e) {
    var btn = e.target.closest("[data-copy-cat]");
    if (!btn) return;
    e.preventDefault();
    var cat = btn.getAttribute("data-copy-cat");
    var list = Array.prototype.slice
      .call(document.querySelectorAll("[data-cat]"))
      .filter(function (c) {
        return cat === "all" || c.getAttribute("data-cat") === cat;
      })
      .map(function (c) {
        var t = c.querySelector(".ptitle h3");
        var b = c.querySelector(".pbody");
        return "[" + (t ? t.innerText : "") + "]\n" + (b ? textOf(b) : "");
      })
      .join("\n\n");
    if (!list) return;
    copyText(list).then(function (ok) {
      flash(btn, ok);
      if (ok) toast(T.copyAll);
    });
  });
})();
