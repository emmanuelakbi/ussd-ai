/* USSD-AI landing page: wires the virtual phone to the live API and the "Behind the screen" panels. */
(function () {
  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  const SOURCE = {
    gemini: "answered by Gemini",
    cache: "answered from cache",
    demo: "demo mode: no AI key set",
    safety: "safety rule: no AI used",
    static: "menu screen: no AI used",
    error: "AI was slow: retry offered",
  };

  const TOPIC_WORDS = {
    study: ["Study help", "Book & school", "Eko", "Karatu", "Agumakwukwo"],
    farm: ["Farming", "Farm work", "Ise agbe", "Noma", "Oru ugbo"],
    health: ["Health", "Ilera", "Lafiya", "Ahuike"],
    money: ["Business", "Owo ati", "Kasuwanci", "Azumahia"],
  };
  const SUGGEST = {
    study: ["What is osmosis?", "Explain photosynthesis simply", "How do I solve 2x + 5 = 11?"],
    farm: ["Why are my cassava leaves yellow?", "When should I plant maize in Kaduna?", "How do I store tomatoes longer?"],
    health: ["My child has fever. What do I do?", "How do I prevent malaria?", "Is ORS good for diarrhoea?"],
    money: ["How do I keep sales records?", "How do I price my goods?", "How can I save money daily?"],
    follow: ["Explain more simply", "Give me an example", "What should I do next?"],
  };

  const JOURNEYS = {
    study: ["1", "What is osmosis?", "1"],
    farm: ["5", "2", "2", "Why my cassava leaves dey yellow?", "1"],
    health: ["5", "3", "3", "Omo mi ni iba. Kini ki n se?"],
    money: ["5", "4", "4", "Yaya zan ajiye kudi a kasuwanci?"],
    sos: ["3", "My father is not breathing"],
  };

  const input = $("typebar-input");
  const sendBtn = $("typebar-send");
  const suggest = $("suggest");
  let lastSuggestKey = "";

  function topicOf(screen) {
    const first = (screen || "").split("\n")[0];
    for (const [k, words] of Object.entries(TOPIC_WORDS)) if (words.some((w) => first.startsWith(w))) return k;
    return "follow";
  }

  function onState(s) {
    const typing = s.mode === "session" && s.kind === "CON";
    input.disabled = !typing;
    input.placeholder = s.mode === "idle" ? "Press Dial to start" : typing ? "Type here, then Send" : s.mode === "running" ? "Waiting for the network..." : "Session ended";
    sendBtn.textContent = s.mode === "idle" ? "Dial" : s.mode === "session" && s.kind === "END" ? "OK" : "Send";
    if (document.activeElement !== input && input.value !== s.input) input.value = s.input || "";
    const lines = (s.screen || "").split("\n");
    const asking = typing && /^00\./.test(lines[lines.length - 1] || "");
    const key = asking ? topicOf(s.screen) : "";
    if (key !== lastSuggestKey) {
      lastSuggestKey = key;
      suggest.hidden = !key;
      suggest.innerHTML = key ? SUGGEST[key].map((q) => `<button type="button">${esc(q)}</button>`).join("") : "";
    }
  }

  function onExchange({ text, data, sessionId, phoneNumber }) {
    $("req").textContent =
      "POST /ussd  (application/x-www-form-urlencoded)\n" +
      `sessionId   = ${sessionId}\nserviceCode = *384*55#\nphoneNumber = ${phoneNumber}\nnetworkCode = 62130\ntext        = ${text === "" ? '""  (first request)' : text}`;
    $("res").textContent = data.reply || data.body;
    const pct = Math.min(100, ((data.chars || 0) / 182) * 100);
    $("meter").style.width = pct + "%";
    $("meta").textContent = `${data.chars}/182 characters · ${data.ms} ms on the server · ${SOURCE[data.source] || data.source || ""} · ${data.kind === "CON" ? "session stays open" : "session ends"}`;
    $("last-reply").textContent = (data.reply || "").slice(0, 70);
  }

  function onSms(m) {
    $("sms-parts").innerHTML = m.parts
      .map((p, i) => `<div class="sms-part"><small>Part ${i + 1} of ${m.parts.length} · ${p.length} chars</small>${esc(p)}</div>`)
      .join("");
    $("sms-toast-text").textContent = `Full answer · ${m.parts.length} part${m.parts.length > 1 ? "s" : ""} · press Read`;
    const t = $("sms-toast");
    t.classList.remove("ping");
    void t.offsetWidth;
    t.classList.add("ping");
  }

  const phone = mountPhone($("phone"), { mode: "api", onState, onExchange, onSms });

  $("typebar").addEventListener("submit", (e) => {
    e.preventDefault();
    if (phone.state.mode === "idle") return phone.dial();
    phone.typeText(input.value);
    input.value = "";
    phone.send();
  });
  input.addEventListener("input", () => phone.typeText(input.value));
  suggest.addEventListener("click", (e) => {
    const b = e.target.closest("button");
    if (!b) return;
    phone.typeText(b.textContent);
    phone.send();
  });

  $("dial-now").onclick = () => { phone.dial(); input.focus({ preventScroll: true }); };
  $("play-demo").onclick = () => runJourney("study");
  document.querySelectorAll("[data-journey]").forEach((b) => (b.onclick = () => runJourney(b.dataset.journey)));

  function runJourney(name) {
    document.querySelectorAll("[data-journey]").forEach((b) => b.classList.toggle("on", b.dataset.journey === name));
    const top = $("try").getBoundingClientRect().top;
    if (top < -200 || top > 200) $("try").scrollIntoView({ behavior: "smooth" });
    phone.demo(JOURNEYS[name]);
  }

  // Reveal on scroll.
  const io = new IntersectionObserver((es) => es.forEach((e) => e.isIntersecting && (e.target.classList.add("in"), io.unobserve(e.target))), { threshold: 0.1 });
  document.querySelectorAll(".reveal").forEach((el) => io.observe(el));

  // Still images for people who prefer less motion.
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) document.querySelectorAll("video").forEach((v) => { v.removeAttribute("autoplay"); v.pause(); });
})();
