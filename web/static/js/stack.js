// Faqja e Stack-ut: operacionet interaktive dhe kontrolli i kllapave.
// Përgjegjëse: Altina Abazi
//
// Asnjë logjikë e Stack-ut nuk është këtu: çdo veprim i dërgohet serverit
// Python (web/stack_api.py), dhe ky skedar vetëm e vizaton rezultatin.

/* =====================================================================
   1. OPERACIONET E STACK-UT
   ===================================================================== */

// Kodi i vërtetë nga structures/stack.py, që shfaqet pas çdo thirrjeje.
const CODE = {
  push: {
    code: `def push(self, value):
    self._top = Node(value, self._top)
    self._size += 1`,
    note: "Krijohet nyje e re që tregon te maja e vjetër, dhe bëhet maja e re. Asnjë element tjetër nuk lëviz: O(1).",
  },
  pop: {
    code: `def pop(self):
    if self.is_empty():
        raise EmptyStackError("pop nga Stack i zbrazët")
    node = self._top
    self._top = node.next
    self._size -= 1
    return node.value`,
    note: "Maja e re bëhet nyja e radhës (node.next), dhe kthehet vlera e majës së vjetër. Nëse Stack-u është bosh, ngrihet EmptyStackError.",
  },
  peek: {
    code: `def peek(self):
    if self.is_empty():
        raise EmptyStackError("peek në Stack të zbrazët")
    return self._top.value`,
    note: "Vetëm lexon vlerën në majë; Stack-u nuk ndryshon.",
  },
  is_empty: {
    code: `def is_empty(self):
    return self._top is None`,
    note: "Stack-u është bosh kur nuk ka nyje në majë.",
  },
  clear: {
    code: `s = Stack()   # Stack i ri, bosh`,
    note: "Krijojmë një Stack të ri; nyjet e vjetra i fshin automatikisht garbage collector-i i Python-it.",
  },
};

const stackCol = document.getElementById("stack-col");
const linked = document.getElementById("linked");
const logList = document.getElementById("log");
const logEmpty = document.getElementById("log-empty");
const pushForm = document.getElementById("push-form");
const pushInput = document.getElementById("push-value");
const pushError = document.getElementById("push-error");

let busy = false;

function renderStack(items, effect) {
  stackCol.replaceChildren();
  if (items.length === 0) {
    stackCol.append(el("div", "empty-msg", "Stack-u është bosh"));
  }
  items.forEach((value, i) => {
    const cell = el("div", "cell" + (i === 0 ? " top" : ""), value);
    if (i === 0) {
      cell.append(el("span", "top-label", "top →"));
      if (effect === "push") cell.classList.add("entering");
      if (effect === "peek") cell.classList.add("flash");
    }
    stackCol.append(cell);
  });
  document.getElementById("stat-size").textContent = items.length;
  document.getElementById("stat-empty").textContent = items.length === 0 ? "True" : "False";
  renderLinked(items);
}

// top → [C|•] → [B|•] → [A|•] → None
function renderLinked(items) {
  linked.replaceChildren(el("span", "ptr", "_top"), el("span", "arrow", "→"));
  items.forEach((value) => {
    const node = el("span", "node");
    node.append(el("span", "v", value), el("span", "n", "next"));
    linked.append(node, el("span", "arrow", "→"));
  });
  linked.append(el("span", "none", "None"));
}

function showCode(op) {
  document.getElementById("code-title").textContent = `Kodi i metodës: ${op === "clear" ? "Stack()" : op + "()"}`;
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

// Animacioni i pop: maja fluturon jashtë, pastaj rivizatohet Stack-u.
function animatePop() {
  const top = stackCol.querySelector(".cell.top");
  if (!top) return Promise.resolve();
  top.classList.add("leaving");
  return new Promise((resolve) => setTimeout(resolve, 280));
}

async function runOp(op, body) {
  if (busy) return;
  busy = true;
  try {
    const data = await api("POST", `/api/stack/${op}`, body);
    const call = op === "push" ? `s.push(${pyRepr(body.value)})` : op === "clear" ? "s = Stack()" : `s.${op}()`;
    if (!data.ok) {
      addLog(call, `${data.error_type}: ${data.error}`, true);
    } else if (op === "clear") {
      addLog(call, "Stack i ri");
    } else {
      addLog(call, `→ ${pyRepr(data.result)}`);
    }
    if (op === "pop" && data.ok) await animatePop();
    renderStack(data.items, data.ok ? op : null);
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
   2. KONTROLLI I KLLAPAVE
   ===================================================================== */

const OPENING = "([{";
const CLOSING = ")]}";
const EXAMPLES = ["{[()]}", "([)]", "(()", "a)", "f(x[0], {y: (1+2)})", "if (x > 0 { print(x) }"];

const brForm = document.getElementById("br-form");
const brText = document.getElementById("br-text");
const brError = document.getElementById("br-error");
const brResult = document.getElementById("br-result");
const brChars = document.getElementById("br-chars");
const brStack = document.getElementById("br-stack");
const brExplain = document.getElementById("br-explain");
const brProgress = document.getElementById("br-progress");
const brPlay = document.getElementById("br-play");
const brSpeed = document.getElementById("br-speed");

let text = "";
let timeline = [];
let current = 0;
let timer = null;

// Nga hapat e serverit ndërtojmë një "film": fillimi, çdo push/pop, fundi.
function buildTimeline(res) {
  const steps = [{ kind: "start", index: -1, stack: [] }];
  let prevStack = [];
  for (const s of res.steps) {
    const step = { kind: s.action, index: s.index, char: s.char, stack: s.stack };
    if (s.action === "pop") {
      step.popped = prevStack[0]; // maja para pop-it: [kllapa, pozicioni]
      step.expected = CLOSING[OPENING.indexOf(step.popped[0])];
      step.match = s.char === step.expected;
    }
    steps.push(step);
    prevStack = s.stack;
  }
  steps.push({
    kind: "end",
    index: res.position,
    stack: prevStack,
    balanced: res.balanced,
    message: res.message,
  });
  return steps;
}

function describe(step) {
  switch (step.kind) {
    case "start":
      return "Fillojmë me Stack bosh dhe e lexojmë tekstin karakter për karakter. Karakteret që nuk janë kllapa i anashkalojmë.";
    case "push":
      return `Pozicioni ${step.index}: '${step.char}' është kllapë hapëse, prandaj bëjmë push(('${step.char}', ${step.index})).`;
    case "pop": {
      const [p, pp] = step.popped;
      const head = `Pozicioni ${step.index}: '${step.char}' është kllapë mbyllëse, prandaj bëjmë pop(), që kthen ('${p}', ${pp}).`;
      return step.match
        ? `${head} '${p}' mbyllet me '${step.expected}', pra përputhen ✔`
        : `${head} Për '${p}' pritej '${step.expected}', por erdhi '${step.char}' ✘`;
    }
    case "end":
      return step.balanced
        ? "Teksti mbaroi dhe Stack-u është bosh, pra kllapat janë të balancuara ✔"
        : `✘ ${step.message}`;
  }
}

function renderStep() {
  const step = timeline[current];
  const readUpTo = step.kind === "end" ? text.length : step.index;

  // Çiftet e mbyllura saktë deri në këtë hap marrin të njëjtën ngjyrë.
  const pairOf = {};
  let pairCount = 0;
  for (let k = 1; k <= current; k++) {
    const s = timeline[k];
    if (s.kind === "pop" && s.match) {
      pairOf[s.popped[1]] = pairOf[s.index] = pairCount++ % 4;
    }
  }

  brChars.replaceChildren();
  [...text].forEach((ch, i) => {
    const isBracket = OPENING.includes(ch) || CLOSING.includes(ch);
    const cell = el("div", "ch " + (isBracket ? "bracket" : "other"));
    cell.append(el("span", "c", ch === " " ? " " : ch), el("span", "i", i));
    if (i < readUpTo) cell.classList.add("read");
    if (i in pairOf) cell.classList.add(`pair-${pairOf[i]}`);
    if (step.kind !== "end" && i === step.index) cell.classList.add("current");
    if (step.kind === "end" && !step.balanced && i === step.index) cell.classList.add("error");
    if (step.kind === "pop" && !step.match && i === step.index) cell.classList.add("error");
    brChars.append(cell);
  });

  brStack.replaceChildren();
  if (step.stack.length === 0) brStack.append(el("div", "empty-msg", "Stack-u është bosh"));
  step.stack.forEach(([ch, pos], i) => {
    const cell = el("div", "cell" + (i === 0 ? " top" : ""), `'${ch}'`);
    cell.append(el("span", "pos", `  @${pos}`));
    if (i === 0) {
      cell.append(el("span", "top-label", "top →"));
      if (step.kind === "push") cell.classList.add("entering");
    }
    brStack.append(cell);
  });

  brExplain.textContent = describe(step);
  const failed = (step.kind === "end" && !step.balanced) || (step.kind === "pop" && !step.match);
  brExplain.className = "explain" + (step.kind === "end" && step.balanced ? " ok" : failed ? " err" : "");
  brProgress.textContent = `Hapi ${current} nga ${timeline.length - 1}`;

  document.getElementById("br-first").disabled = document.getElementById("br-prev").disabled = current === 0;
  document.getElementById("br-next").disabled = document.getElementById("br-last").disabled = current === timeline.length - 1;
}

function goTo(index) {
  current = Math.max(0, Math.min(index, timeline.length - 1));
  renderStep();
  if (current === timeline.length - 1) stopPlay();
}

function stopPlay() {
  clearInterval(timer);
  timer = null;
  brPlay.textContent = "▶ Luaj";
}

function startPlay() {
  if (current === timeline.length - 1) goTo(0);
  brPlay.textContent = "⏸ Pauzë";
  timer = setInterval(() => goTo(current + 1), Number(brSpeed.value));
}

brPlay.addEventListener("click", () => (timer ? stopPlay() : startPlay()));
brSpeed.addEventListener("change", () => { if (timer) { stopPlay(); startPlay(); } });
document.getElementById("br-first").addEventListener("click", () => { stopPlay(); goTo(0); });
document.getElementById("br-prev").addEventListener("click", () => { stopPlay(); goTo(current - 1); });
document.getElementById("br-next").addEventListener("click", () => { stopPlay(); goTo(current + 1); });
document.getElementById("br-last").addEventListener("click", () => { stopPlay(); goTo(timeline.length - 1); });

async function checkText(value) {
  stopPlay();
  brError.textContent = "";
  try {
    const res = await api("POST", "/api/brackets", { text: value });
    text = value;
    timeline = buildTimeline(res);
    brResult.hidden = false;
    goTo(0);
    startPlay();
  } catch (e) {
    brError.textContent = e.message;
  }
}

brForm.addEventListener("submit", (event) => {
  event.preventDefault();
  if (!brText.value) {
    brError.textContent = "Shkruaj një tekst me kllapa.";
    return;
  }
  checkText(brText.value);
});

const examplesBox = document.getElementById("br-examples");
EXAMPLES.forEach((example) => {
  const chip = el("button", "chip", example);
  chip.type = "button";
  chip.addEventListener("click", () => {
    brText.value = example;
    checkText(example);
  });
  examplesBox.append(chip);
});

/* ===================================================================== */

setupTabs();
showCode("push");
api("GET", "/api/stack")
  .then((data) => renderStack(data.items))
  .catch((e) => { pushError.textContent = e.message; renderStack([]); });
