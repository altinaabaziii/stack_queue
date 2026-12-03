// Faqja e Queue-së: operacionet interaktive dhe planifikimi Round-Robin.
// Përgjegjëse: Blenda Abazi
//
// Asnjë logjikë e Queue-së nuk është këtu: çdo veprim i dërgohet serverit
// Python (web/queue_api.py), dhe ky skedar vetëm e vizaton rezultatin.

/* =====================================================================
   1. OPERACIONET E QUEUE-SË
   ===================================================================== */

// Kodi i vërtetë nga structures/queue.py, që shfaqet pas çdo thirrjeje.
const CODE = {
  push: {
    code: `def push(self, value):
    node = Node(value)
    if self._tail is None:
        self._head = node
    else:
        self._tail.next = node
    self._tail = node
    self._size += 1`,
    note: "Nyja e re lidhet pas _tail dhe bëhet tail e re. Falë treguesit _tail nuk e kalojmë listën: O(1). Nëse Queue-ja ishte bosh, nyja e re është edhe head.",
  },
  pop: {
    code: `def pop(self):
    if self.is_empty():
        raise EmptyQueueError("pop nga Queue e zbrazët")
    node = self._head
    self._head = node.next
    if self._head is None:
        self._tail = None
    self._size -= 1
    return node.value`,
    note: "Head e re bëhet nyja e radhës (node.next) dhe kthehet vlera e head-it të vjetër: O(1). Nëse Queue-ja zbrazet, edhe _tail bëhet None. Nëse ishte bosh, ngrihet EmptyQueueError.",
  },
  peek: {
    code: `def peek(self):
    if self.is_empty():
        raise EmptyQueueError("peek në Queue të zbrazët")
    return self._head.value`,
    note: "Vetëm lexon vlerën te head (elementin që do të dilte i pari); Queue-ja nuk ndryshon. O(1).",
  },
  is_empty: {
    code: `def is_empty(self):
    return self._head is None`,
    note: "Queue-ja është bosh kur nuk ka nyje te head. O(1).",
  },
  clear: {
    code: `q = Queue()   # Queue e re, bosh`,
    note: "Krijojmë një Queue të re; nyjet e vjetra i fshin automatikisht garbage collector-i i Python-it.",
  },
};

const queueRow = document.getElementById("queue-row");
const linked = document.getElementById("linked");
const logList = document.getElementById("log");
const logEmpty = document.getElementById("log-empty");
const pushForm = document.getElementById("push-form");
const pushInput = document.getElementById("push-value");
const pushError = document.getElementById("push-error");

let busy = false;

// Vizaton qeliza horizontale: e para është head (majtas), e fundit tail (djathtas).
function renderQueueCells(container, items, options = {}) {
  container.replaceChildren();
  if (items.length === 0) {
    container.append(el("div", "empty-msg", "Queue-ja është bosh"));
    return;
  }
  items.forEach((item, i) => {
    const cell = el("div", "q-cell" + (options.className ? " " + options.className(item, i) : ""));
    cell.append(el("span", "v", options.label ? options.label(item) : item));
    if (i === 0) {
      cell.classList.add("head");
      cell.append(el("span", "q-tag head-tag", "head"));
    }
    if (i === items.length - 1) {
      cell.classList.add("tail");
      cell.append(el("span", "q-tag tail-tag", "tail"));
    }
    container.append(cell);
  });
}

function renderQueue(items, effect) {
  renderQueueCells(queueRow, items);
  if (effect === "push") queueRow.lastChild.classList.add("q-enter");
  if (effect === "peek") queueRow.firstChild.classList.add("flash");
  document.getElementById("stat-size").textContent = items.length;
  document.getElementById("stat-empty").textContent = items.length === 0 ? "True" : "False";
  renderLinked(items);
}

// _head → [A|next] → [B|next] → None, me _tail që tregon nyjen e fundit
function renderLinked(items) {
  linked.replaceChildren(el("span", "ptr", "_head"), el("span", "arrow", "→"));
  items.forEach((value, i) => {
    const node = el("span", "node");
    node.append(el("span", "v", value), el("span", "n", "next"));
    if (i === items.length - 1) {
      const wrap = el("span", "q-node-wrap");
      wrap.append(node, el("span", "q-tail-ptr", "↑ _tail"));
      linked.append(wrap, el("span", "arrow", "→"));
    } else {
      linked.append(node, el("span", "arrow", "→"));
    }
  });
  linked.append(el("span", "none", "None"));
  if (items.length === 0) {
    linked.append(el("span", "q-gap"), el("span", "ptr", "_tail"), el("span", "arrow", "→"), el("span", "none", "None"));
  }
}

function showCode(op) {
  document.getElementById("code-title").textContent = `Kodi i metodës: ${op === "clear" ? "Queue()" : op + "()"}`;
  document.getElementById("code").textContent = CODE[op].code;
  document.getElementById("code-note").textContent = CODE[op].note;
}

function addLog(call, result, isError) {
  logEmpty.hidden = true;
  const li = el("li", "new" + (isError ? " err" : ""));
  li.append(el("span", "", call), el("span", "res", result));
  logList.prepend(li);
  while (logList.children.length > 40) logList.lastChild.remove();
}

// Animacioni i pop: head del nga e majta, pastaj rivizatohet Queue-ja.
function animatePop() {
  const head = queueRow.querySelector(".q-cell.head");
  if (!head) return Promise.resolve();
  head.classList.add("q-leave");
  return new Promise((resolve) => setTimeout(resolve, 280));
}

async function runOp(op, body) {
  if (busy) return;
  busy = true;
  try {
    const data = await api("POST", `/api/queue/${op}`, body);
    const call = op === "push" ? `q.push(${pyRepr(body.value)})` : op === "clear" ? "q = Queue()" : `q.${op}()`;
    if (!data.ok) {
      addLog(call, `${data.error_type}: ${data.error}`, true);
    } else if (op === "clear") {
      addLog(call, "Queue e re");
    } else {
      addLog(call, `→ ${pyRepr(data.result)}`);
    }
    if (op === "pop" && data.ok) await animatePop();
    renderQueue(data.items, data.ok ? op : null);
    showCode(op);
    pushError.textContent = "";
  } catch (e) {
    pushError.textContent = e.message;
  } finally {
    busy = false;
  }
}

pushForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const value = pushInput.value.trim();
  if (!value) {
    pushError.textContent = "Shkruaj një vlerë për push.";
    return;
  }
  await runOp("push", { value });
  pushInput.value = "";
  pushInput.focus();
});

document.querySelectorAll("[data-op]").forEach((btn) => {
  btn.addEventListener("click", () => runOp(btn.dataset.op, {}));
});

document.getElementById("btn-clear").addEventListener("click", () => runOp("clear", {}));

document.getElementById("btn-fill").addEventListener("click", async () => {
  for (const value of ["A", "B", "C"]) {
    await runOp("push", { value });
    await new Promise((r) => setTimeout(r, 350));
  }
});

/* =====================================================================
   2. PLANIFIKIMI ROUND-ROBIN
   ===================================================================== */

const EXAMPLES = [
  { tasks: "A 5, B 3, C 1, D 4", quantum: 2 },
  { tasks: "P1 6, P2 2, P3 4", quantum: 3 },
  { tasks: "A 3, B 3, C 3", quantum: 1 },
  { tasks: "X 3, Y 1, Z 2", quantum: 10 },
];

const rrForm = document.getElementById("rr-form");
const rrTasks = document.getElementById("rr-tasks");
const rrQuantum = document.getElementById("rr-quantum");
const rrError = document.getElementById("rr-error");
const rrResult = document.getElementById("rr-result");
const rrCpu = document.getElementById("rr-cpu");
const rrClock = document.getElementById("rr-clock");
const rrQueue = document.getElementById("rr-queue");
const rrExplain = document.getElementById("rr-explain");
const rrProgress = document.getElementById("rr-progress");
const rrGantt = document.getElementById("rr-gantt");
const rrRows = document.getElementById("rr-rows");
const rrAvg = document.getElementById("rr-avg");
const rrPlay = document.getElementById("rr-play");
const rrSpeed = document.getElementById("rr-speed");

let res = null;        // përgjigjja e serverit
let colorOf = {};      // emri i detyrës -> indeksi i ngjyrës
let timeline = [];
let current = 0;
let timer = null;

// "A 5, B 3" -> [["A", 5], ["B", 3]]. Vetëm leximi i fushës; kontrollet e tjera i bën serveri.
function parseTasks(textValue) {
  const tasks = [];
  for (const part of textValue.split(",")) {
    const words = part.trim().split(/\s+/);
    if (words.length !== 2 || !/^\d+$/.test(words[1])) {
      throw new Error(`Format i gabuar te '${part.trim()}'. Shembull: A 5, B 3, C 1`);
    }
    tasks.push([words[0], Number(words[1])]);
  }
  return tasks;
}

// Nga hapat e serverit ndërtojmë një "film": fillimi, çdo quantum, fundi.
function buildTimeline() {
  const steps = [{ kind: "start", clock: 0, queue: res.tasks.map(([n, b]) => [n, b]) }];
  res.steps.forEach((s, i) => steps.push({ kind: "run", clock: s.end, queue: s.queue, step: s, stepIndex: i }));
  const total = res.steps.length ? res.steps[res.steps.length - 1].end : 0;
  steps.push({ kind: "end", clock: total, queue: [] });
  return steps;
}

function describe(frame) {
  switch (frame.kind) {
    case "start": {
      const names = res.tasks.map(([n]) => n).join(", ");
      return `Koha 0: të gjitha detyrat futen në Queue me push, sipas rendit të ardhjes: ${names}. Quantum = ${res.quantum}.`;
    }
    case "run": {
      const s = frame.step;
      const run = s.end - s.start;
      const shorter = run < res.quantum ? ` (më pak se quantum, sepse i mbetej vetëm ${run})` : "";
      const head = `Koha ${s.start} → ${s.end}: pop() kthen ${s.task} nga head. ${s.task} punon ${run}${shorter}.`;
      return s.done
        ? `${head} I mbeten 0, pra ${s.task} MBAROI në kohën ${s.end} dhe nuk kthehet më në Queue ✔`
        : `${head} I mbeten ${s.remaining}, prandaj push(${s.task}) e kthen në fund, te tail.`;
    }
    case "end":
      return `Queue-ja është bosh, pra të gjitha detyrat mbaruan në kohën ${frame.clock}. ` +
        `Pritja mesatare: ${formatAvg(res.average_waiting)}.`;
  }
}

function formatAvg(value) {
  return Number.isInteger(value) ? String(value) : value.toFixed(2);
}

function renderStep() {
  const frame = timeline[current];

  // CPU: detyra që sapo punoi në këtë hap
  rrCpu.replaceChildren();
  if (frame.kind === "run") {
    const s = frame.step;
    const task = el("div", `q-cell t-${colorOf[s.task]}` + (s.done ? " done" : ""));
    task.append(el("span", "v", s.task), el("span", "q-rem", s.done ? "mbaroi ✔" : `mbeten ${s.remaining}`));
    rrCpu.append(task);
  } else {
    rrCpu.append(el("span", "empty-msg", frame.kind === "start" ? "pret…" : "e lirë"));
  }
  rrClock.textContent = frame.clock;

  // Queue-ja pas këtij hapi (nga serveri)
  renderQueueCells(rrQueue, frame.queue, {
    label: ([name, remaining]) => `${name} (${remaining})`,
    className: ([name]) => `t-${colorOf[name]}`,
  });
  if (frame.kind === "run" && !frame.step.done && rrQueue.lastChild) {
    rrQueue.lastChild.classList.add("q-enter");
  }

  rrExplain.textContent = describe(frame);
  rrExplain.className = "explain" + (frame.kind === "end" ? " ok" : "");
  rrProgress.textContent = `Hapi ${current} nga ${timeline.length - 1}`;

  renderGantt(frame);
  renderTable(frame);

  document.getElementById("rr-first").disabled = document.getElementById("rr-prev").disabled = current === 0;
  document.getElementById("rr-next").disabled = document.getElementById("rr-last").disabled = current === timeline.length - 1;
}

// Një rresht për çdo detyrë; çdo quantum është një shirit nga start në end.
function renderGantt(frame) {
  const total = timeline[timeline.length - 1].clock || 1;
  const shownUpTo = frame.kind === "start" ? -1 : frame.kind === "end" ? res.steps.length - 1 : frame.stepIndex;

  rrGantt.replaceChildren();
  for (const [name] of res.tasks) {
    const row = el("div", "g-row");
    row.append(el("span", "g-name", name));
    const track = el("div", "g-track");
    res.steps.forEach((s, i) => {
      if (s.task !== name) return;
      const bar = el("div", `g-bar t-${colorOf[name]}`, s.end - s.start > 0 ? `${s.start}–${s.end}` : "");
      bar.style.left = `${(s.start / total) * 100}%`;
      bar.style.width = `${((s.end - s.start) / total) * 100}%`;
      bar.title = `${name}: ${s.start} → ${s.end}`;
      if (i > shownUpTo) bar.classList.add("future");
      if (i === shownUpTo && frame.kind === "run") bar.classList.add("current");
      track.append(bar);
    });
    row.append(track);
    rrGantt.append(row);
  }

  // boshti i kohës: shenja në çdo "every" njësi, që të mos mbushet
  const axis = el("div", "g-row g-axis");
  axis.append(el("span", "g-name", ""));
  const track = el("div", "g-track");
  const every = Math.max(1, Math.ceil(total / 16));
  for (let t = 0; t <= total; t += every) {
    const tick = el("span", "g-tick", t);
    tick.style.left = `${(t / total) * 100}%`;
    track.append(tick);
  }
  if (total % every !== 0) {
    const tick = el("span", "g-tick", total);
    tick.style.left = "100%";
    track.append(tick);
  }
  if (frame.kind !== "start") {
    const now = el("span", "g-now");
    now.style.left = `${(frame.clock / total) * 100}%`;
    track.append(now);
  }
  axis.append(track);
  rrGantt.append(axis);
}

// Rreshtat shfaqen sapo detyra mbaron; mesatarja vetëm në fund.
function renderTable(frame) {
  rrRows.replaceChildren();
  for (const r of res.finished) {
    if (frame.kind !== "end" && (frame.kind === "start" || r.finish > frame.clock)) continue;
    const tr = el("tr");
    const nameCell = el("td");
    nameCell.append(el("span", `g-dot t-${colorOf[r.name]}`), document.createTextNode(r.name));
    tr.append(nameCell, el("td", "", r.burst), el("td", "", r.finish), el("td", "", r.waiting));
    rrRows.append(tr);
  }
  if (!rrRows.children.length) {
    const tr = el("tr");
    tr.append(Object.assign(el("td", "hint", "Ende asnjë detyrë nuk ka mbaruar."), { colSpan: 4 }));
    rrRows.append(tr);
  }
  rrAvg.textContent = frame.kind === "end"
    ? `(${res.finished.map((r) => r.waiting).join(" + ")}) / ${res.finished.length} = ${formatAvg(res.average_waiting)}`
    : "…";
}

function goTo(index) {
  current = Math.max(0, Math.min(index, timeline.length - 1));
  renderStep();
  if (current === timeline.length - 1) stopPlay();
}

function stopPlay() {
  clearInterval(timer);
  timer = null;
  rrPlay.textContent = "▶ Luaj";
}

function startPlay() {
  if (current === timeline.length - 1) goTo(0);
  rrPlay.textContent = "⏸ Pauzë";
  timer = setInterval(() => goTo(current + 1), Number(rrSpeed.value));
}

rrPlay.addEventListener("click", () => (timer ? stopPlay() : startPlay()));
rrSpeed.addEventListener("change", () => { if (timer) { stopPlay(); startPlay(); } });
document.getElementById("rr-first").addEventListener("click", () => { stopPlay(); goTo(0); });
document.getElementById("rr-prev").addEventListener("click", () => { stopPlay(); goTo(current - 1); });
document.getElementById("rr-next").addEventListener("click", () => { stopPlay(); goTo(current + 1); });
document.getElementById("rr-last").addEventListener("click", () => { stopPlay(); goTo(timeline.length - 1); });

async function schedule(tasksText, quantumText) {
  stopPlay();
  rrError.textContent = "";
  try {
    const tasks = parseTasks(tasksText);
    const quantum = Number(quantumText);
    res = await api("POST", "/api/scheduler", { tasks, quantum });
    colorOf = {};
    res.tasks.forEach(([name], i) => { colorOf[name] = i % 6; });
    timeline = buildTimeline();
    rrResult.hidden = false;
    goTo(0);
    startPlay();
  } catch (e) {
    rrError.textContent = e.message;
  }
}

rrForm.addEventListener("submit", (event) => {
  event.preventDefault();
  if (!rrTasks.value.trim()) {
    rrError.textContent = "Shkruaj detyrat, p.sh. A 5, B 3, C 1";
    return;
  }
  schedule(rrTasks.value, rrQuantum.value);
});

const examplesBox = document.getElementById("rr-examples");
EXAMPLES.forEach((example) => {
  const chip = el("button", "chip", `${example.tasks} · q=${example.quantum}`);
  chip.type = "button";
  chip.addEventListener("click", () => {
    rrTasks.value = example.tasks;
    rrQuantum.value = example.quantum;
    schedule(example.tasks, example.quantum);
  });
  examplesBox.append(chip);
});

/* ===================================================================== */

setupTabs();
showCode("push");
api("GET", "/api/queue")
  .then((data) => renderQueue(data.items))
  .catch((e) => { pushError.textContent = e.message; renderQueue([]); });
