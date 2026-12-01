/* USSD-AI virtual feature phone.
 * mountPhone(el, {mode: "api" | "canned", onExchange, onSms})
 * "api" posts the session chain to /api/sim/ussd exactly like Africa's Talking would.
 * "canned" runs a tiny offline copy of the menu for design samples.
 */
(function () {
  const CODE = "*384*55#";
  const KEYS = [
    ["1", ""], ["2", "abc"], ["3", "def"],
    ["4", "ghi"], ["5", "jkl"], ["6", "mno"],
    ["7", "pqrs"], ["8", "tuv"], ["9", "wxyz"],
    ["*", "+"], ["0", "_"], ["#", ""],
  ];

  // ---------- canned server (design samples only) ----------
  const CANNED = {
    main: "USSD-AI: ask anything, no data needed\n1. Study help\n2. Farming\n3. Health\n4. Business & money\n5. Language",
    topics: { 1: "Study help", 2: "Farming", 3: "Health", 4: "Business & money" },
    questions: {
      1: "What is osmosis?",
      2: "Why are my cassava leaves yellow?",
      3: "My child has fever. What do I do?",
      4: "How do I keep sales records?",
    },
    answers: {
      1: "Osmosis is water moving through a thin skin from a weak to a strong solution, like dry beans swelling in water.",
      2: "Likely low nitrogen or cassava mosaic. Add NPK 15-15-15 and pull out plants with twisted, patchy leaves.",
      3: "Give water, light clothes and a lukewarm sponge bath. See a health worker if it lasts 2 days or the child is weak.",
      4: "Use a notebook: date, item, quantity, price. Add up each night. Keep credit sales on their own page.",
    },
    sms: {
      1: "USSD-AI Study: Osmosis is the movement of water through a semi-permeable membrane from a dilute solution to a concentrated one. Example: put dry beans in water and they swell. In plants, roots take in water by osmosis. WAEC tip: always mention the membrane and the direction of movement.",
      2: "USSD-AI Farming: Yellow cassava leaves usually mean low nitrogen, poor drainage or cassava mosaic disease. Apply NPK 15-15-15 near the roots after rain. Pull out and burn plants with twisted, patchy leaves so it does not spread. Next season plant clean cuttings from healthy fields.",
      3: "USSD-AI Health: For a child's fever give plenty of water or breast milk, dress them lightly and sponge with lukewarm water. Go to a clinic today if the fever lasts 2 days, the child is very weak, has a stiff neck, fits or cannot drink. For an emergency call 112.",
      4: "USSD-AI Business: Keep one notebook. Each sale: date, item, quantity, price, cash or credit. Add up every night and write the total. Put credit sales on a separate page with the buyer's name and phone. Count your stock every Saturday so you know what sells.",
    },
    options: "1. Full answer by SMS\n2. Ask more\n0. Exit",
  };

  function cannedServer(text) {
    const t = text === "" ? [] : text.split("*");
    const reply = (kind, body, extra) => Object.assign({ kind, body, reply: kind + " " + body, chars: body.length, limit: 182, ms: 40 + Math.round(Math.random() * 30), source: "canned", sms: [] }, extra || {});
    if (t.length === 0) return reply("CON", CANNED.main);
    const topic = t[0];
    if (topic === "5") return reply("CON", "Language / Ede / Harshe / Asusu\n1. English\n2. Pidgin\n3. Yoruba\n4. Hausa\n5. Igbo\n0. Back");
    if (!CANNED.topics[topic]) return reply("CON", "Invalid choice. Try again.\n" + CANNED.main);
    if (t.length === 1) return reply("CON", CANNED.topics[topic] + ": type your question\n00. Main menu");
    if (t.length === 2) return reply("CON", CANNED.answers[topic] + "\n" + CANNED.options, { source: "gemini", ms: 900 + Math.round(Math.random() * 600) });
    if (t[2] === "1") {
      const msg = CANNED.sms[topic];
      return reply("END", "Full answer sent by SMS. Thank you for using USSD-AI. Dial again anytime.", { sms: [{ message: msg, parts: splitSms(msg) }], ms: 1400 });
    }
    if (t[2] === "2") return reply("CON", "Type your next question\n00. Main menu");
    return reply("END", "Thank you for using USSD-AI. Dial again anytime.");
  }

  function splitSms(text) {
    if (text.length <= 160) return [text];
    const parts = [];
    for (let i = 0; i < text.length; i += 153) parts.push(text.slice(i, i + 153));
    return parts;
  }

  // ---------- phone ----------
  function el(tag, cls, html) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html != null) e.innerHTML = html;
    return e;
  }
  const esc = (s) => s.replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));

  function mountPhone(root, opts) {
    opts = Object.assign({ mode: "api", endpoint: "/api/sim/ussd", carrier: "MTN NG", onExchange() {}, onSms() {} }, opts || {});
    const sessionId = "sim-" + Math.random().toString(36).slice(2, 10);
    const phoneNumber = "+234000" + String(Math.floor(1e6 + Math.random() * 8e6));
    const state = { mode: "idle", input: "", chain: [], screen: "", kind: "", inbox: [], unread: 0, busy: false, textMode: false };

    root.classList.add("vphone");
    root.innerHTML = "";
    const body = el("div", "vphone-body");
    const brand = el("div", "vphone-brand", "USSD&middot;AI");
    const speaker = el("div", "vphone-speaker");
    const bezel = el("div", "vphone-bezel");
    const screen = el("div", "vphone-screen");
    bezel.append(screen);
    const soft = el("div", "vphone-soft");
    const btnLeft = el("button", "vphone-softkey", "Send");
    const nav = el("button", "vphone-nav", "<span></span>");
    const btnRight = el("button", "vphone-softkey", "Clear");
    soft.append(btnLeft, nav, btnRight);
    const calls = el("div", "vphone-calls");
    const btnCall = el("button", "vphone-call", "&#9990;");
    const btnEnd = el("button", "vphone-end", "&#9990;");
    btnCall.title = "Call / Send";
    btnEnd.title = "End";
    calls.append(btnCall, btnEnd);
    const pad = el("div", "vphone-pad");
    KEYS.forEach(([k, sub]) => {
      const b = el("button", "vphone-key", `<b>${k}</b><small>${sub}</small>`);
      b.dataset.key = k;
      pad.append(b);
    });
    body.append(speaker, brand, bezel, soft, calls, pad);
    root.append(body);

    const now = () => new Date().toTimeString().slice(0, 5);
    const status = () => `<div class="vs-status"><span>${opts.carrier} <i class="bars"><i></i><i></i><i></i><i></i></i> 2G</span><span>${now()}</span></div>`;

    function draw() {
      let html = status();
      if (state.mode === "idle") {
        html += `<div class="vs-idle"><div class="vs-logo">*AI#</div>${state.unread ? `<div class="vs-badge">&#9993; ${state.unread} new message</div>` : ""}<div class="vs-hint">${state.input ? "" : "Dial " + CODE}</div><div class="vs-dial">${esc(state.input)}</div></div>`;
        btnLeft.textContent = state.unread ? "Read" : "Call";
        btnRight.textContent = state.input ? "Clear" : "Inbox";
      } else if (state.mode === "running") {
        html += `<div class="vs-running"><div class="vs-spinner"></div>USSD code running...</div>`;
      } else if (state.mode === "session") {
        html += `<div class="vs-ussd">${esc(state.screen)}</div>`;
        if (state.kind === "CON") html += `<div class="vs-input">${esc(state.input)}<span class="caret"></span></div>`;
        btnLeft.textContent = state.kind === "CON" ? "Send" : "OK";
        btnRight.textContent = state.kind === "CON" ? (state.input ? "Clear" : "Cancel") : "";
      } else if (state.mode === "inbox") {
        const m = state.inbox[state.inbox.length - 1];
        html += m
          ? `<div class="vs-sms"><div class="vs-sms-head">From: USSD-AI &middot; ${m.parts.length} part${m.parts.length > 1 ? "s" : ""}</div>${esc(m.message)}</div>`
          : `<div class="vs-running">No messages</div>`;
        btnLeft.textContent = "Back";
        btnRight.textContent = "";
      }
      screen.innerHTML = html;
      screen.scrollTop = state.mode === "inbox" ? 0 : screen.scrollHeight;
      root.dataset.mode = state.mode;
      if (opts.onState) opts.onState({ mode: state.mode, kind: state.kind, screen: state.screen, input: state.input, unread: state.unread });
    }

    async function exchange(text) {
      state.busy = true;
      state.mode = "running";
      draw();
      const started = performance.now();
      let data;
      try {
        if (opts.mode === "canned") {
          data = cannedServer(text);
          await new Promise((r) => setTimeout(r, data.ms));
        } else {
          const res = await fetch(opts.endpoint, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ sessionId, phoneNumber, serviceCode: CODE, text }),
          });
          data = await res.json();
          if (!res.ok) data = { kind: "END", body: data.error || "Network error. Dial again.", reply: "", chars: 0, ms: 0, sms: [] };
        }
      } catch (e) {
        data = { kind: "END", body: "Connection problem. Please dial again.", reply: "", chars: 0, ms: 0, sms: [] };
      }
      data.clientMs = Math.round(performance.now() - started);
      state.busy = false;
      state.kind = data.kind;
      state.screen = data.body;
      state.mode = "session";
      state.input = "";
      draw();
      opts.onExchange({ text, data, sessionId, phoneNumber });
      (data.sms || []).forEach((m) => {
        state.inbox.push(m);
        state.unread += 1;
        opts.onSms(m);
      });
      return data;
    }

    function endSession() {
      state.mode = "idle";
      state.chain = [];
      state.input = "";
      state.kind = "";
      draw();
    }

    async function send() {
      if (state.busy) return;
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
        state.chain.push(state.input);
        return exchange(state.chain.join("*"));
      }
      if (state.mode === "inbox") return endSession();
    }

    function openInbox() {
      state.mode = "inbox";
      state.unread = 0;
      draw();
    }

    function clearKey() {
      if (state.mode === "idle" && !state.input) return openInbox();
      if (state.mode === "session" && state.kind === "CON" && !state.input) return endSession();
      if (state.mode === "session" && state.kind === "END") return;
      state.input = state.input.slice(0, -1);
      draw();
    }

    function press(k) {
      if (state.busy) return;
      if (state.mode === "inbox") return;
      if (state.mode === "session" && state.kind === "END") return;
      if (state.mode === "running") return;
      state.input += k;
      draw();
    }

    function typeText(text) {
      if (state.mode === "idle") { state.input = text; return draw(); }
      if (state.mode !== "session" || state.kind !== "CON") return;
      state.input = text;
      draw();
    }

    // Dial the code straight away (used by "Try it" buttons).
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
    btnLeft.onclick = send;
    btnEnd.onclick = endSession;
    btnRight.onclick = clearKey;
    nav.onclick = () => (screen.scrollTop += 40);

    root.tabIndex = 0;
    root.addEventListener("keydown", (e) => {
      if (state.mode === "session" && state.kind === "CON" && e.key.length === 1 && !e.ctrlKey && !e.metaKey) {
        state.input += e.key;
        draw();
        e.preventDefault();
      } else if (/^[0-9*#]$/.test(e.key)) press(e.key);
      else if (e.key === "Enter") send();
      else if (e.key === "Backspace") clearKey();
      else if (e.key === "Escape") endSession();
    });

    draw();
    setInterval(() => state.mode === "idle" && draw(), 30000);

    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const flash = (k) => {
      const b = pad.querySelector(`[data-key="${CSS.escape(k)}"]`) || (k === "send" ? btnCall : null);
      if (b) { b.classList.add("pressed"); setTimeout(() => b.classList.remove("pressed"), 180); }
    };

    // Plays a full journey with visible key presses: steps like ["1", "What is osmosis?", "1"].
    let demoRun = 0;
    async function demo(steps) {
      const run = ++demoRun;
      const live = () => run === demoRun;
      endSession();
      for (const k of CODE) { if (!live()) return; flash(k); press(k); await sleep(140); }
      flash("send"); await send(); await sleep(900);
      for (const step of steps) {
        if (!live() || state.mode !== "session" || state.kind !== "CON") return;
        if (/^[0-9]{1,2}$/.test(step)) { for (const k of step) { flash(k); press(k); await sleep(250); } }
        else { for (let i = 1; i <= step.length; i++) { if (!live()) return; typeText(step.slice(0, i)); await sleep(45); } }
        await sleep(350); if (!live()) return; flash("send"); await send(); await sleep(1800);
      }
    }

    return { send, press, typeText, dial, endSession, openInbox, demo, state, cannedQuestion: (t) => CANNED.questions[t] };
  }

  window.mountPhone = mountPhone;
})();
