// Funksione ndihmëse të përbashkëta (Altina & Blenda).

// Dërgon kërkesë te serveri Python dhe kthen përgjigjen JSON.
async function api(method, path, body) {
  const options = { method, headers: {} };
  if (body !== undefined) {
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(body);
  }
  let res;
  try {
    res = await fetch(path, options);
  } catch {
    throw new Error("Serveri nuk përgjigjet. A është ndezur me 'python -m web.server'?");
  }
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || `Gabim ${res.status}`);
  return data;
}

// Krijon një element HTML; teksti vendoset me textContent (pa rrezik HTML injection).
function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

// Shfaq një vlerë si në Python: stringjet me thonjëza, True/False, None.
function pyRepr(value) {
  if (value === null || value === undefined) return "None";
  if (value === true) return "True";
  if (value === false) return "False";
  if (typeof value === "string") return `'${value}'`;
  if (Array.isArray(value)) return `(${value.map(pyRepr).join(", ")})`;
  return String(value);
}

// Tabs: butonat .tab[data-tab] shfaqin panelin me id përkatëse.
function setupTabs() {
  const tabs = document.querySelectorAll(".tab");
  tabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      tabs.forEach((t) => {
        const active = t === tab;
        t.classList.toggle("active", active);
        t.setAttribute("aria-selected", active);
        document.getElementById(t.dataset.tab).hidden = !active;
      });
    });
  });
}
