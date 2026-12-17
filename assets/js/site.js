/* NIKARA Advisory — site behaviour (no dependencies) */
(function () {
  "use strict";
  var CFG = window.NIKARA_CONFIG || {};
  var doc = document.documentElement;
  var body = document.body;

  /* ---------- header shadow on scroll */
  var header = document.querySelector(".site-header");
  function onScroll() { if (header) header.classList.toggle("scrolled", window.scrollY > 8); }
  window.addEventListener("scroll", onScroll, { passive: true }); onScroll();

  /* ---------- mobile menu */
  var toggle = document.querySelector(".menu-toggle");
  function setMenu(open) {
    body.classList.toggle("menu-open", open);
    if (toggle) toggle.setAttribute("aria-expanded", open ? "true" : "false");
  }
  if (toggle) toggle.addEventListener("click", function () { setMenu(!body.classList.contains("menu-open")); });
  window.addEventListener("resize", function () { if (window.innerWidth > 1200) setMenu(false); });

  /* ---------- dropdowns */
  var dds = Array.prototype.slice.call(document.querySelectorAll(".has-dd"));
  function closeAll(except) {
    dds.forEach(function (li) {
      if (li !== except) { li.classList.remove("open"); li.querySelector(".dd-toggle").setAttribute("aria-expanded", "false"); }
    });
  }
  dds.forEach(function (li) {
    var btn = li.querySelector(".dd-toggle");
    btn.addEventListener("click", function (ev) {
      ev.stopPropagation();
      var open = !li.classList.contains("open");
      closeAll(li);
      li.classList.toggle("open", open);
      btn.setAttribute("aria-expanded", open ? "true" : "false");
    });
  });
  document.addEventListener("click", function (ev) {
    if (!ev.target.closest(".has-dd")) closeAll();
  });
  document.addEventListener("keydown", function (ev) {
    if (ev.key === "Escape") { closeAll(); setMenu(false); }
  });
  document.querySelectorAll(".site-nav a").forEach(function (a) {
    a.addEventListener("click", function () { setMenu(false); closeAll(); });
  });

  /* ---------- reveal on scroll */
  var reveals = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); } });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.06 });
    reveals.forEach(function (el) { io.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add("in"); });
  }

  /* ---------- division tabs (homepage) */
  document.querySelectorAll("[data-tabs]").forEach(function (box) {
    var tabs = Array.prototype.slice.call(box.querySelectorAll('[role="tab"]'));
    var panels = tabs.map(function (t) { return document.getElementById(t.getAttribute("aria-controls")); });
    function select(i, focus) {
      tabs.forEach(function (t, k) {
        var on = k === i;
        t.setAttribute("aria-selected", on ? "true" : "false");
        t.tabIndex = on ? 0 : -1;
        panels[k].hidden = !on;
        panels[k].classList.toggle("show", on);
      });
      if (focus) tabs[i].focus();
    }
    tabs.forEach(function (t, i) {
      t.addEventListener("click", function () { select(i); });
      t.addEventListener("keydown", function (ev) {
        var k = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[ev.key];
        if (k) { ev.preventDefault(); select((i + k + tabs.length) % tabs.length, true); }
      });
    });
    box.classList.add("tabs-on");
    select(0);
  });

  /* ---------- analytics-ready: forward [data-track] clicks to a dataLayer if one is installed */
  document.addEventListener("click", function (ev) {
    var el = ev.target.closest("[data-track]");
    if (el && Array.isArray(window.dataLayer)) {
      window.dataLayer.push({ event: "cta_click", cta: el.getAttribute("data-track"), page: location.pathname });
    }
  });

  /* ---------- WeChat: try the app, fall back to wechat.com */
  document.querySelectorAll(".js-wechat").forEach(function (a) {
    a.addEventListener("click", function (ev) {
      if (!/Android|iPhone|iPad|iPod/i.test(navigator.userAgent)) return;
      ev.preventDefault();
      window.location.href = "weixin://dl/chat";
      setTimeout(function () { window.open("https://www.wechat.com/", "_blank", "noopener"); }, 900);
    });
  });

  /* ---------- contact page: preselect inquiry type from ?type= */
  var params = new URLSearchParams(location.search);
  var typeSel = document.getElementById("bf-type");
  if (typeSel && params.get("type")) {
    var t = params.get("type");
    if (Array.prototype.some.call(typeSel.options, function (o) { return o.value === t; })) typeSel.value = t;
    var modelSel = document.getElementById("bf-model");
    var map = { partnership: 0, transformation: 1, project: 2, speaking: 3 };
    if (modelSel && map[t] !== undefined) modelSel.selectedIndex = map[t] + 1;
  }

  /* ---------- insights category filter */
  document.querySelectorAll(".chips.filter .chip").forEach(function (chip, _, all) {
    chip.addEventListener("click", function () {
      all.forEach(function (c) { c.classList.toggle("is-on", c === chip); });
      var f = chip.getAttribute("data-filter");
      document.querySelectorAll(".insight-card[data-cat]").forEach(function (card) {
        card.hidden = f !== "all" && card.getAttribute("data-cat") !== f;
      });
    });
  });

  /* ---------- forms */
  function labelFor(form, el) {
    var l = form.querySelector('label[for="' + el.id + '"]');
    return l ? l.childNodes[0].textContent.trim() : el.name;
  }
  function valueText(el) {
    if (el.tagName === "SELECT") return el.value ? el.options[el.selectedIndex].text : "";
    return el.value.trim();
  }
  document.querySelectorAll(".inquiry-form").forEach(function (form) {
    var status = form.querySelector(".form-status");
    function show(msg, cls, html) {
      status.className = "form-status full " + (cls || "");
      if (html) status.innerHTML = msg; else status.textContent = msg;
    }
    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      if (form.company_fax && form.company_fax.value) return; // honeypot
      var ok = true, first = null;
      form.querySelectorAll("[required]").forEach(function (el) {
        var valid = el.type === "checkbox" ? el.checked : el.checkValidity() && el.value.trim() !== "";
        el.closest(".field").classList.toggle("invalid", !valid);
        el.setAttribute("aria-invalid", valid ? "false" : "true");
        if (!valid) { ok = false; first = first || el; }
      });
      if (!ok) { show(form.dataset.msgInvalid, "err"); first.focus(); return; }

      var fields = [], data = {};
      form.querySelectorAll("input, select, textarea").forEach(function (el) {
        if (el.type === "checkbox" || el.name === "company_fax") return;
        var v = valueText(el);
        data[el.name] = v;
        if (v) fields.push(labelFor(form, el) + ": " + v);
      });
      data.consent = true; data.page = location.href; data.form = form.dataset.form;
      var subject = form.dataset.subject + " — " + (data.company || data.organization || data.name || "");
      var btn = form.querySelector('button[type="submit"]');

      if (CFG.formEndpoint) {
        btn.disabled = true; show(form.dataset.msgSending);
        fetch(CFG.formEndpoint, { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" },
          body: JSON.stringify(Object.assign({ _subject: subject }, data)) })
          .then(function (r) { if (!r.ok) throw new Error(r.status); form.reset(); show(form.dataset.msgSuccessApi, "ok"); })
          .catch(function () { mailFallback(); })
          .finally(function () { btn.disabled = false; });
        return;
      }
      mailFallback();

      function mailFallback() {
        if (!CFG.email) { show(form.dataset.msgError + " —", "err"); return; }
        var href = "mailto:" + CFG.email + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(fields.join("\n\n"));
        window.location.href = href;
        show(form.dataset.msgSuccess, "ok");
        if (Array.isArray(window.dataLayer)) window.dataLayer.push({ event: "form_submit", form: form.dataset.form });
      }
    });
    form.addEventListener("input", function (ev) {
      var f = ev.target.closest(".field");
      if (f && f.classList.contains("invalid")) f.classList.remove("invalid");
    });
  });
})();
