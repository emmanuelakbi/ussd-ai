/* USSD-AI website: connects the virtual phone to the live API, the step-by-step guide and the "Behind the screen" panels. */
(function () {
  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  const SOURCE = {
    gemini: "answered by Gemini",
    cache: "answered from the cache",
    demo: "demo answer (no AI key set)",
    safety: "emergency rule, no AI used",
    static: "menu screen, no AI used",
    error: "the AI was slow, retry offered",
  };

  const SAMPLES = {
    1: ["What is osmosis?", "Explain photosynthesis simply", "How do I solve 2x + 5 = 11?"],
    2: ["Why are my cassava leaves yellow?", "When should I plant maize?", "How do I store beans safely?"],
    3: ["My child has fever. What do I do?", "How do I prevent malaria?", "Is ORS good for diarrhoea?"],
    4: ["How do I keep sales records?", "How do I price my goods?", "How can I save money every day?"],
  };
  const FOLLOW_UPS = ["Explain it more simply", "Give me an example", "What should I do next?"];

  const JOURNEYS = {
    study: ["1", "What is osmosis?", "1"],
    farm: ["5", "2", "2", "Why my cassava leaves dey yellow?", "1"],
    health: ["5", "3", "3", "Omo mi ni iba. Kini ki n se?"],
    money: ["5", "4", "4", "Yaya zan ajiye kudi a kasuwanci?"],
    sos: ["3", "My father is not breathing"],
  };

  const guide = {
    root: document.querySelector(".guide"),
    step: $("guide-step"),
    title: $("guide-title"),
    text: $("guide-text"),
    actions: $("guide-actions"),
    form: $("ask-form"),
    input: $("ask-input"),
    samples: $("ask-samples"),
    tip: $("guide-tip"),
  };

  let phone;
  let lastSignature = "";
  let lastTopic = null;

  function options(body) {
    return (body || "")
      .split("\n")
      .map((l) => l.match(/^(\d{1,2})\.\s+(.+)$/))
      .filter(Boolean)
      .map((m) => ({ key: m[1], label: m[2] }));
  }

  function optButton(key, label, onClick, primary) {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "opt" + (primary ? " primary-opt" : "");
    b.innerHTML = (key ? `<span class="k">${esc(key)}</span>` : "") + `<span>${esc(label)}</span>`;
    b.onclick = onClick;
    return b;
  }

  function setGuide(g) {
    guide.step.textContent = g.step || "";
    guide.step.hidden = !g.step;
    guide.title.textContent = g.title;
    guide.text.innerHTML = g.text || "";
    guide.root.classList.toggle("is-alarm", !!g.alarm);
    guide.actions.replaceChildren(...(g.actions || []));
    guide.form.hidden = !g.ask;
    if (g.ask) {
      guide.samples.replaceChildren(
        ...(g.samples || []).map((q) => {
          const b = document.createElement("button");
          b.type = "button";
          b.textContent = q;
          b.onclick = () => phone.reply(q);
          return b;
        })
      );
    }
    guide.tip.hidden = g.tip === false;
  }

  const send = (key) => () => phone.reply(key);

  function renderGuide(s) {
    const d = s.last;
    const sig = [s.mode, s.kind, s.unread, d && d.body].join("|");
    if (s.mode === "running") {
      guide.title.textContent = "Waiting for the network…";
      guide.text.textContent = "Our server is working out the next screen. Answers usually take one or two seconds.";
      guide.actions.querySelectorAll("button").forEach((b) => (b.disabled = true));
      guide.form.querySelectorAll("button,input").forEach((b) => (b.disabled = true));
      lastSignature = "running";
      return;
    }
    guide.form.querySelectorAll("button,input").forEach((b) => (b.disabled = false));
    if (sig === lastSignature) {
      if (document.activeElement !== guide.input && !guide.form.hidden) guide.input.value = s.input || "";
      return;
    }
    lastSignature = sig;

    if (s.mode === "idle") {
      if (s.unread) {
        return setGuide({
          step: "",
          title: "A new SMS has arrived.",
          text: "The full answer came as an ordinary text message, the kind any phone can read.",
          actions: [optButton("", "Read the SMS", () => phone.openInbox(), true), optButton("", "Dial again", () => phone.dial())],
        });
      }
      return setGuide({
        step: "Step 1 of 4",
        title: "Press the green key to dial.",
        text: "This sends <span translate=\"no\">*384*24#</span> to the network, the same as dialling on a real phone.",
        actions: [optButton("", "Dial *384*24#", () => phone.dial(), true)],
      });
    }

    if (s.mode === "inbox") {
      return setGuide({
        step: "",
        title: "This is the SMS.",
        text: "Long answers are split into parts of 153 characters, the way the network sends them. The phone joins them back together.",
        actions: [optButton("", "Dial again", () => phone.dial(), true), optButton("", "Back", () => phone.endSession())],
        tip: false,
      });
    }

    const screen = d ? d.screen : "";
    const opts = options(s.screen);

    if (s.kind === "END") {
      if (d && d.source === "safety") {
        return setGuide({
          step: "",
          alarm: true,
          title: "Emergency words skip the AI.",
          text: "When a question says something like “not breathing” or “snake bite”, in any of the five languages, the phone shows the emergency number 112 and tells the person to go to the nearest hospital, straight away.",
          actions: [optButton("", "Dial again", () => phone.dial(), true)],
          tip: false,
        });
      }
      if (screen === "SMS_SENT") {
        return setGuide({
          step: "Step 4 of 4",
          title: "The full answer is on its way.",
          text: "Press OK, or the green key. The phone then shows a new message. It also appears below, under “Behind the screen”.",
          actions: [optButton("", "OK", () => phone.send(), true)],
          tip: false,
        });
      }
      return setGuide({
        step: "",
        title: "The session has ended.",
        text: screen === "ERROR" ? esc(s.screen) : "On a real network the menu closes here. Dial again to ask something else.",
        actions: [optButton("", "Dial again", () => phone.dial(), true)],
        tip: false,
      });
    }

    if (screen === "MAIN") {
      return setGuide({
        step: "Step 2 of 4",
        title: "Pick a topic.",
        text: "Press a number on the phone, or choose here.",
        actions: opts.map((o) => optButton(o.key, o.label, send(o.key))),
      });
    }
    if (screen === "LANG") {
      return setGuide({
        step: "Step 2 of 4",
        title: "Choose a language.",
        text: "The menus switch straight away, and the AI answers in the same language.",
        actions: opts.map((o) => optButton(o.key, o.label, send(o.key))),
      });
    }
    if (screen === "ASK") {
      lastTopic = d.topic || lastTopic;
      const followUp = (d.questions || 0) > 0;
      setGuide({
        step: "Step 3 of 4",
        title: followUp ? "Ask a follow-up question." : "Type your question.",
        text: "Write it in any of the five languages. On a button phone you would tap the keys for each letter.",
        ask: true,
        samples: followUp ? FOLLOW_UPS : SAMPLES[lastTopic] || SAMPLES[1],
        actions: [optButton("00", "Back to the main menu", send("00"))],
      });
      guide.input.value = s.input || "";
      return;
    }
    if (screen === "ANSWER") {
      if (d.source === "error") {
        return setGuide({
          step: "Step 4 of 4",
          title: "The network was slow.",
          text: "This is what a user sees when the AI takes too long: a way to try again instead of a dead session.",
          actions: opts.map((o, i) => optButton(o.key, o.label, send(o.key), i === 0)),
        });
      }
      return setGuide({
        step: "Step 4 of 4",
        title: "Here is the answer.",
        text: "It is cut to fit a small screen. Press 1 to get the full answer by SMS.",
        actions: opts.map((o, i) => optButton(o.key, o.label, send(o.key), i === 0)),
      });
    }
    return setGuide({
      step: "",
      title: "Choose an option.",
      text: "",
      actions: opts.map((o) => optButton(o.key, o.label, send(o.key))),
    });
  }

  function onExchange({ text, data, sessionId, phoneNumber }) {
    $("req").textContent =
      "POST /ussd  (form data)\n" +
      `sessionId   = ${sessionId}\nserviceCode = *384*24#\nphoneNumber = ${phoneNumber}\nnetworkCode = 62130\ntext        = ${text === "" ? '""  (first request)' : text}`;
    $("res").textContent = data.reply || data.body;
    const meter = $("meter");
    meter.style.width = Math.min(100, ((data.chars || 0) / 182) * 100) + "%";
    meter.classList.toggle("full", (data.chars || 0) > 170);
    const ms = new Intl.NumberFormat("en").format(data.ms || 0);
    $("meta").textContent = `${data.chars || 0} of 182 characters. ${ms} ms on the server, ${SOURCE[data.source] || "no AI used"}. ${data.kind === "CON" ? "The session stays open." : "The session ends."}`;
  }

  function onSms(m) {
    $("sms-parts").innerHTML = m.parts
      .map((p, i) => `<div class="sms-part"><small>Part ${i + 1} of ${m.parts.length}, ${p.length} characters</small><p>${esc(p)}</p></div>`)
      .join("");
  }

  phone = mountPhone($("phone"), { mode: "api", onState: renderGuide, onExchange, onSms });

  // Question box next to the phone.
  guide.form.addEventListener("submit", (e) => {
    e.preventDefault();
    phone.reply(guide.input.value);
    guide.input.value = "";
  });
  guide.input.addEventListener("input", () => phone.typeText(guide.input.value));

  // Bring the phone into view on small screens, where it sits below the text.
  function showPhone() {
    const r = $("try").getBoundingClientRect();
    if (r.top < 60 || r.top > window.innerHeight * 0.5) $("try").scrollIntoView({ behavior: "smooth", block: "start" });
  }

  $("dial-now").onclick = () => {
    showPhone();
    phone.dial();
  };

  function runJourney(name, steps) {
    document.querySelectorAll("[data-journey]").forEach((b) => b.setAttribute("aria-current", String(b.dataset.journey === name)));
    showPhone();
    phone.demo(steps || JOURNEYS[name]);
  }
  document.querySelectorAll("[data-journey]").forEach((b) => (b.onclick = () => runJourney(b.dataset.journey)));

  // Topics: the photo follows the topic you point at; "Ask" runs it on the phone.
  const photo = $("topic-photo");
  const caption = $("topic-caption");
  document.querySelectorAll(".topic-list li").forEach((li) => {
    const show = () => {
      if (photo.getAttribute("src") === li.dataset.photo) return;
      photo.src = li.dataset.photo;
      photo.alt = li.dataset.alt;
      caption.textContent = li.dataset.caption;
    };
    li.addEventListener("mouseenter", show);
    li.addEventListener("focusin", show);
  });
  document.querySelectorAll(".ask-this").forEach((b) => (b.onclick = () => runJourney("", [b.dataset.topic, b.dataset.question])));

  // Languages: tabs show the real main menu from the server.
  const tabs = [...document.querySelectorAll('[role="tab"]')];
  const langScreen = $("lang-screen");
  const langUse = $("lang-use");
  const menuCache = {};
  let langKey = "1";
  async function selectTab(tab, focus) {
    tabs.forEach((t) => {
      const on = t === tab;
      t.setAttribute("aria-selected", String(on));
      t.tabIndex = on ? 0 : -1;
    });
    if (focus) tab.focus();
    $("lang-panel").setAttribute("aria-labelledby", tab.id);
    langKey = tab.dataset.key;
    langUse.textContent = `Use ${tab.textContent} on the phone`;
    if (!menuCache[langKey]) {
      langScreen.textContent = "Loading…";
      try {
        const res = await fetch("/api/sim/ussd", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ text: "5*" + langKey }),
        });
        menuCache[langKey] = (await res.json()).body;
      } catch (e) {
        menuCache[langKey] = "Could not load this menu. Check your connection and try again.";
      }
    }
    if (langKey === tab.dataset.key) langScreen.textContent = menuCache[langKey];
  }
  tabs.forEach((t, i) => {
    t.onclick = () => selectTab(t);
    t.onkeydown = (e) => {
      const n = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
      if (n) {
        e.preventDefault();
        selectTab(tabs[(i + n + tabs.length) % tabs.length], true);
      }
    };
  });
  langUse.onclick = () => runJourney("", ["5", langKey]);

  // Background video: plays only when visible, can be paused, and stays still for reduced motion.
  const video = $("band-video");
  const toggle = $("video-toggle");
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let userPaused = reduce;
  const setToggle = () => {
    toggle.setAttribute("aria-pressed", String(userPaused));
    toggle.querySelector("span").textContent = userPaused ? "Play video" : "Pause video";
    toggle.querySelector("svg").innerHTML = userPaused
      ? '<polygon points="6 3 20 12 6 21 6 3"/>'
      : '<rect x="6" y="5" width="4" height="14" rx="1"/><rect x="14" y="5" width="4" height="14" rx="1"/>';
  };
  toggle.onclick = () => {
    userPaused = !userPaused;
    setToggle();
    if (userPaused) video.pause();
    else video.play().catch(() => {});
  };
  setToggle();
  new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      if (e.isIntersecting && !userPaused) video.play().catch(() => {});
      else video.pause();
    });
  }, { threshold: 0.2 }).observe(video);
})();
