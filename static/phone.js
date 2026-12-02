/* USSD-AI virtual feature phone.
 * mountPhone(el, {mode: "api" | "canned", onExchange, onSms, onState})
 * "api" posts the session chain to /api/sim/ussd exactly like Africa's Talking would.
 * Keys type letters like a real button phone: press 2 once for A, twice for B. # switches abc/123.
 */
(function () {
  const CODE = "*384*55#";
  const KEYS = [
    ["1", ".,?"], ["2", "abc"], ["3", "def"],
    ["4", "ghi"], ["5", "jkl"], ["6", "mno"],
    ["7", "pqrs"], ["8", "tuv"], ["9", "wxyz"],
    ["*", ""], ["0", "space"], ["#", "abc 123"],
  ];
  const LETTERS = { 1: ".,?!'-1", 2: "abc2", 3: "def3", 4: "ghi4", 5: "jkl5", 6: "mno6", 7: "pqrs7", 8: "tuv8", 9: "wxyz9", 0: " 0" };
  const TAP_MS = 900;
  const MAX_INPUT = 160;

  const svg = (paths) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${paths}</svg>`;
  const ICON = {
    phone: svg('<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/>'),
    end: svg('<path d="M10.68 13.31a16 16 0 0 0 3.41 2.6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7 2 2 0 0 1 1.72 2v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.42 19.42 0 0 1-3.33-2.67m-2.67-3.34a19.79 19.79 0 0 1-3.07-8.63A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91"/><line x1="22" x2="2" y1="2" y2="22"/>'),
    circle: svg('<circle cx="12" cy="12" r="9"/>'),
  };

  // ---------- canned server (offline design samples only) ----------
  function cannedServer(text) {
    const main = "USSD-AI: ask anything, no data needed\n1. Study help\n2. Farming\n3. Health\n4. Business & money\n5. Language";
    const t = text === "" ? [] : text.split("*");
    const r = (kind, body, extra) => Object.assign({ kind, body, reply: kind + " " + body, chars: body.length, limit: 182, ms: 60, source: "static", screen: "MAIN", sms: [] }, extra || {});
    if (t.length === 0) return r("CON", main);
    if (t.length === 1) return r("CON", "Study help: type your question\n00. Main menu", { screen: "ASK" });
    if (t.length === 2) return r("CON", "Osmosis is water moving through a thin skin from a weak to a strong solution.\n1. Full answer by SMS\n2. Ask more\n0. Exit", { screen: "ANSWER", source: "demo" });
    return r("END", "Thank you for using USSD-AI. Dial again anytime.", { screen: "EXIT" });
  }

  function el(tag, cls, html) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html != null) e.innerHTML = html;
    return e;
  }
  const esc = (s) => String(s).replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));
  const isAskScreen = (body) => {
    const lines = (body || "").trim().split("\n");
    return /^00\./.test(lines[lines.length - 1] || "");
  };

  function mountPhone(root, opts) {
    opts = Object.assign({ mode: "api", endpoint: "/api/sim/ussd", carrier: "MTN NG", onExchange() {}, onSms() {}, onState: null }, opts || {});
    const sessionId = "sim-" + Math.random().toString(36).slice(2, 10);
    const phoneNumber = "+234000" + String(Math.floor(1e6 + Math.random() * 8e6));
    const state = { mode: "idle", input: "", chain: [], screen: "", kind: "", inbox: [], unread: 0, busy: false, textMode: "123", pending: null, last: null };
    let pendingTimer = null;

    root.classList.add("vphone");
    root.innerHTML = "";
    const body = el("div", "vphone-body");
    const speaker = el("div", "vphone-speaker");
    const brand = el("div", "vphone-brand", "USSD-AI");
    const bezel = el("div", "vphone-bezel");
    const screen = el("div", "vphone-screen");
    screen.setAttribute("role", "status");
    screen.setAttribute("aria-live", "polite");
    bezel.append(screen);
    // Real button-phone layout: two blank soft keys (their labels show at the bottom of the
    // screen), a round navigation key in the middle, and the green and red keys below them.
    const soft = el("div", "vphone-soft");
    const btnLeft = el("button", "vphone-softkey left", "<span></span>");
    const nav = el("button", "vphone-nav", "<span></span>");
    nav.setAttribute("aria-label", "Scroll the screen");
    const btnRight = el("button", "vphone-softkey right", "<span></span>");
    const btnCall = el("button", "vphone-call", ICON.phone);
    const btnEnd = el("button", "vphone-end", ICON.end);
    btnCall.setAttribute("aria-label", "Green key: call or send");
    btnEnd.setAttribute("aria-label", "Red key: end the session");
    soft.append(btnLeft, nav, btnRight, btnCall, btnEnd);
    const pad = el("div", "vphone-pad");
    KEYS.forEach(([k, sub]) => {
      const b = el("button", "vphone-key", `<b>${k}</b><small>${sub}</small>`);
      b.dataset.key = k;
      b.setAttribute("aria-label", sub ? `${k}, ${sub}` : k);
      pad.append(b);
    });
    [btnLeft, nav, btnRight, btnCall, btnEnd].forEach((b) => (b.type = "button"));
    const labels = { left: "", right: "" };
    const setSoft = (left, right) => {
      labels.left = left;
      labels.right = right;
      btnLeft.setAttribute("aria-label", left ? `Left soft key: ${left}` : "Left soft key");
      btnRight.setAttribute("aria-label", right ? `Right soft key: ${right}` : "Right soft key");
    };
    pad.querySelectorAll("button").forEach((b) => (b.type = "button"));
    body.append(speaker, brand, bezel, soft, pad);
    root.append(body);

    const now = () => new Date().toTimeString().slice(0, 5);
    const status = () => `<div class="vs-status"><span>${opts.carrier} <i class="bars"><i></i><i></i><i></i><i></i></i> 2G</span><span>${now()}</span></div>`;

    function shouldCap() {
      return state.textMode === "abc" && (state.input === "" || /[.?!]\s$/.test(state.input));
    }
    function pendingChar() {
      if (!state.pending) return "";
      const set = LETTERS[state.pending.key];
      const c = set[state.pending.idx % set.length];
      return shouldCap() ? c.toUpperCase() : c;
    }
    function commitPending() {
      clearTimeout(pendingTimer);
      if (state.pending) {
        state.input = (state.input + pendingChar()).slice(0, MAX_INPUT);
        state.pending = null;
      }
    }
    const fullInput = () => state.input + pendingChar();

    function emit() {
      if (opts.onState) opts.onState({ mode: state.mode, kind: state.kind, screen: state.screen, input: fullInput(), textMode: state.textMode, unread: state.unread, busy: state.busy, last: state.last });
    }

    function draw() {
      let html = status();
      if (state.mode === "idle") {
        html += `<div class="vs-idle">${state.unread ? `<div class="vs-badge">1 new message</div>` : ""}<div class="vs-hint">${state.input ? "" : "Dial " + CODE}</div><div class="vs-dial">${esc(state.input)}</div></div>`;
        setSoft(state.unread && !state.input ? "Read" : "", state.input ? "Clear" : "Inbox");
      } else if (state.mode === "running") {
        html += `<div class="vs-running"><div class="vs-spinner"></div>USSD code running…</div>`;
        setSoft("", "");
      } else if (state.mode === "session") {
        html += `<div class="vs-ussd">${esc(state.screen)}</div>`;
        if (state.kind === "CON") {
          const mode = state.textMode === "abc" ? (shouldCap() ? "Abc" : "abc") : "123";
          html += `<div class="vs-input"><span class="vs-mode">${mode}</span>${esc(state.input)}<span class="pending">${esc(pendingChar())}</span><span class="caret"></span></div>`;
        }
        setSoft(state.kind === "CON" ? "Send" : "OK", state.kind === "CON" ? (fullInput() ? "Clear" : "Cancel") : "");
      } else if (state.mode === "inbox") {
        const m = state.inbox[state.inbox.length - 1];
        html += m
          ? `<div class="vs-sms"><div class="vs-sms-head">From: USSD-AI, ${m.parts.length} part${m.parts.length > 1 ? "s" : ""}</div>${esc(m.message)}</div>`
          : `<div class="vs-running">No messages</div>`;
        setSoft("Back", "");
      }
      html += `<div class="vs-soft"><span>${esc(labels.left)}</span><span>${esc(labels.right)}</span></div>`;
      screen.innerHTML = html;
      screen.scrollTop = state.mode === "inbox" ? 0 : screen.scrollHeight;
      root.dataset.mode = state.mode;
      emit();
    }

    async function exchange(text) {
      state.busy = true;
      state.mode = "running";
      draw();
      let data;
      try {
        if (opts.mode === "canned") {
          data = cannedServer(text);
          await new Promise((r) => setTimeout(r, 400));
        } else {
          const res = await fetch(opts.endpoint, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ sessionId, phoneNumber, serviceCode: CODE, text }),
          });
          data = await res.json();
          if (!res.ok) data = { kind: "END", body: data.error || "Network error. Dial again.", reply: "", chars: 0, ms: 0, sms: [], screen: "ERROR", source: "error" };
        }
      } catch (e) {
        data = { kind: "END", body: "Connection problem. Please dial again.", reply: "", chars: 0, ms: 0, sms: [], screen: "ERROR", source: "error" };
      }
      state.busy = false;
      state.kind = data.kind;
      state.screen = data.body;
      state.mode = "session";
      state.input = "";
      state.pending = null;
      state.textMode = isAskScreen(data.body) ? "abc" : "123";
      state.last = data;
      (data.sms || []).forEach((m) => {
        state.inbox.push(m);
        state.unread += 1;
      });
      draw();
      opts.onExchange({ text, data, sessionId, phoneNumber });
      (data.sms || []).forEach((m) => opts.onSms(m));
      return data;
    }

    function endSession() {
      commitPending();
      state.mode = "idle";
      state.chain = [];
      state.input = "";
      state.kind = "";
      state.last = null;
      draw();
    }

    function openInbox() {
      state.mode = "inbox";
      state.unread = 0;
      draw();
    }

    async function send() {
      if (state.busy) return;
      commitPending();
      if (state.mode === "idle") {
        if (state.unread && !state.input) return openInbox();
        if (state.input.replace(/\s/g, "") === CODE) {
          state.chain = [];
          state.input = "";
          return exchange("");
        }
        state.input = "";
        draw();
        return;
      }
      if (state.mode === "session") {
        if (state.kind === "END") return endSession();
        state.chain.push(state.input.replace(/\*/g, " ").trim());
        return exchange(state.chain.join("*"));
      }
      if (state.mode === "inbox") return endSession();
    }

    function clearKey() {
      if (state.mode === "idle" && !state.input) return openInbox();
      if (state.mode === "session" && state.kind === "END") return;
      if (state.mode === "session" && state.kind === "CON" && !fullInput()) return endSession();
      if (state.pending) {
        clearTimeout(pendingTimer);
        state.pending = null;
      } else {
        state.input = state.input.slice(0, -1);
      }
      draw();
    }

    function insertRaw(text) {
      commitPending();
      state.input = (state.input + text).slice(0, MAX_INPUT);
      draw();
    }

    function press(k) {
      if (state.busy || state.mode === "inbox" || state.mode === "running") return;
      if (state.mode === "session" && state.kind === "END") return;
      if (state.mode === "idle") return insertRaw(k);
      // In a session, * would split the answer into two inputs on the network, so it types nothing.
      if (k === "*") return;
      if (k === "#") {
        commitPending();
        state.textMode = state.textMode === "abc" ? "123" : "abc";
        return draw();
      }
      if (state.textMode === "123") return insertRaw(k);
      if (state.pending && state.pending.key === k) state.pending.idx += 1;
      else {
        commitPending();
        state.pending = { key: k, idx: 0 };
      }
      clearTimeout(pendingTimer);
      pendingTimer = setTimeout(() => {
        commitPending();
        draw();
      }, TAP_MS);
      draw();
    }

    // Replace the current input (used by the page's text box) without sending.
    function typeText(text) {
      if (state.mode === "idle" || (state.mode === "session" && state.kind === "CON")) {
        clearTimeout(pendingTimer);
        state.pending = null;
        state.input = String(text).slice(0, MAX_INPUT);
        draw();
      }
    }

    // Answer the current screen in one go (a menu number or a question).
    function reply(text) {
      if (state.busy || state.mode !== "session" || state.kind !== "CON") return;
      typeText(text);
      return send();
    }

    async function dial() {
      if (state.busy) return;
      endSession();
      state.input = CODE;
      draw();
      return send();
    }

    pad.addEventListener("click", (e) => {
      const b = e.target.closest("button");
      if (b) press(b.dataset.key);
    });
    btnCall.onclick = send;
    btnLeft.onclick = () => labels.left && send();
    btnEnd.onclick = endSession;
    btnRight.onclick = () => labels.right && clearKey();
    nav.onclick = () => (screen.scrollTop += 40);

    root.tabIndex = 0;
    root.setAttribute("role", "group");
    root.addEventListener("keydown", (e) => {
      if (e.ctrlKey || e.metaKey || e.altKey) return;
      if (state.mode === "session" && state.kind === "CON" && e.key.length === 1 && e.key !== "*") {
        insertRaw(e.key);
        e.preventDefault();
      } else if (state.mode === "idle" && /^[0-9*#]$/.test(e.key)) {
        press(e.key);
        e.preventDefault();
      } else if (e.key === "Enter") {
        send();
        e.preventDefault();
      } else if (e.key === "Backspace") {
        clearKey();
        e.preventDefault();
      } else if (e.key === "Escape") endSession();
    });

    draw();
    setInterval(() => state.mode === "idle" && draw(), 30000);

    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const flash = (k) => {
      const b = k === "send" ? btnCall : pad.querySelector(`[data-key="${CSS.escape(k)}"]`);
      if (b) {
        b.classList.add("pressed");
        setTimeout(() => b.classList.remove("pressed"), 160);
      }
    };

    // Plays a full session with visible key presses: steps like ["1", "What is osmosis?", "1"].
    let demoRun = 0;
    async function demo(steps) {
      const run = ++demoRun;
      const live = () => run === demoRun;
      endSession();
      for (const k of CODE) {
        if (!live()) return;
        flash(k);
        insertRaw(k);
        await sleep(110);
      }
      flash("send");
      await send();
      await sleep(900);
      for (const step of steps) {
        if (!live() || state.mode !== "session" || state.kind !== "CON") return;
        if (/^[0-9]{1,2}$/.test(step)) {
          for (const k of step) {
            flash(k);
            insertRaw(k);
            await sleep(260);
          }
        } else {
          for (let i = 1; i <= step.length; i++) {
            if (!live()) return;
            typeText(step.slice(0, i));
            await sleep(40);
          }
        }
        await sleep(350);
        if (!live()) return;
        flash("send");
        await send();
        await sleep(1800);
      }
    }
    const stopDemo = () => demoRun++;

    return { send, press, typeText, reply, dial, endSession, openInbox, demo, stopDemo, state, focus: () => root.focus({ preventScroll: true }) };
  }

  window.mountPhone = mountPhone;
})();
