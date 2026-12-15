(function () {
  "use strict";
  var BASE = window.UXSENSE_ENDPOINT || "http://localhost:8000";
  var qs = new URLSearchParams(location.search);

  function keep(param, key) {
    var v = qs.get(param);
    if (v) sessionStorage.setItem(key, v);
    return sessionStorage.getItem(key);
  }
  var participant = keep("pid", "ux_pid") || "anon";
  var task = keep("task", "ux_task") || "none";
  var session = sessionStorage.getItem("ux_sid") ||
    Date.now().toString(36) + Math.random().toString(36).slice(2, 8);
  sessionStorage.setItem("ux_sid", session);

  var buffer = [];

  function selector(el) {
    if (!el || !el.tagName) return "";
    var s = el.tagName.toLowerCase();
    if (el.id) s += "#" + el.id;
    else if (el.className && typeof el.className === "string")
      s += "." + el.className.trim().split(/\s+/).slice(0, 2).join(".");
    return s;
  }

  function push(type, extra) {
    var e = {
      session_id: session, participant_id: participant, task_id: task,
      screen: location.pathname + location.hash, event_type: type,
      target: "", x: 0, y: 0,
      viewport_w: window.innerWidth, viewport_h: window.innerHeight,
      ts: Date.now()
    };
    for (var k in extra) e[k] = extra[k];
    buffer.push(e);
  }

  function flush() {
    if (!buffer.length) return;
    var body = JSON.stringify({ events: buffer.splice(0, buffer.length) });
    fetch(BASE + "/events", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: body, keepalive: true
    }).catch(function () {});
  }

  // clicks and rage clicks (3+ clicks on the same element within 1 second)
  var recent = [];
  document.addEventListener("click", function (ev) {
    var t = selector(ev.target), now = Date.now();
    push("click", { target: t, x: ev.clientX, y: ev.clientY });
    recent = recent.filter(function (r) { return now - r.ts < 1000; });
    recent.push({ t: t, ts: now });
    var same = recent.filter(function (r) { return r.t === t; }).length;
    if (same === 3) push("rage_click", { target: t, x: ev.clientX, y: ev.clientY });
  }, true);

  // mouse movement, sampled every 100 ms
  var lastMove = 0;
  document.addEventListener("mousemove", function (ev) {
    var now = Date.now();
    if (now - lastMove < 100) return;
    lastMove = now;
    push("mousemove", { x: ev.clientX, y: ev.clientY });
  });

  // scroll, sampled every 300 ms (y = scroll offset)
  var lastScroll = 0;
  window.addEventListener("scroll", function () {
    var now = Date.now();
    if (now - lastScroll < 300) return;
    lastScroll = now;
    push("scroll", { y: window.scrollY });
  }, { passive: true });

  // form validation errors (never records what the user typed)
  document.addEventListener("invalid", function (ev) {
    push("form_error", { target: selector(ev.target) });
  }, true);

  // back navigation
  window.addEventListener("popstate", function () { push("back"); });

  push("screen_view");
  setInterval(flush, 3000);
  window.addEventListener("pagehide", flush);
  document.addEventListener("visibilitychange", function () {
    if (document.visibilityState === "hidden") flush();
  });
})();