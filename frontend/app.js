// Si abrís el HTML desde file://, las peticiones van a 127.0.0.1:5000 (tené el servidor corriendo).
const API_BASE =
  window.location.protocol === "file:"
    ? "http://127.0.0.1:5000/api"
    : window.location.origin + "/api";

function showMessage(elId, text, type = "") {
  const el = document.getElementById(elId);
  if (!el) return;
  el.textContent = text;
  el.className = "message" + (type ? " " + type : "");
}

async function api(path, options = {}) {
  const url = API_BASE + path;
  const headers = { "Content-Type": "application/json", ...options.headers };
  let res;
  try {
    res = await fetch(url, { headers, ...options });
  } catch (err) {
    throw new Error(
      "No se pudo conectar con el servidor. ¿Está corriendo? Ejecutá: python api_server.py y abrí http://127.0.0.1:5000"
    );
  }
  let data;
  try {
    const text = await res.text();
    data = text ? JSON.parse(text) : {};
  } catch {
    data = {};
  }
  if (!res.ok) {
    const msg = data.error || res.statusText || "Error " + res.status;
    throw new Error(msg);
  }
  return data;
}

function getFilterStatus() {
  const sel = document.getElementById("filter-status");
  return sel && sel.value ? sel.value : null;
}

function renderTicket(t) {
  const statusLabels = {
    OPEN: "Abierto",
    IN_PROGRESS: "En progreso",
    RESOLVED: "Resuelto",
    CLOSED: "Cerrado",
  };
  const card = document.createElement("div");
  card.className = "ticket-card";
  card.innerHTML = `
    <h3>#${t.id} ${escapeHtml(t.title)}</h3>
    <div class="ticket-meta">
      <span class="badge badge-${t.status}">${statusLabels[t.status] || t.status}</span>
      · ${escapeHtml(t.requester)} · ${formatDate(t.created_at)}
    </div>
    ${t.description ? `<div class="ticket-desc">${escapeHtml(t.description)}</div>` : ""}
    <div class="ticket-actions"></div>
  `;
  const actions = card.querySelector(".ticket-actions");
  if (t.status !== "CLOSED") {
    const statuses = ["OPEN", "IN_PROGRESS", "RESOLVED"];
    statuses.filter((s) => s !== t.status).forEach((s) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "btn btn-sm btn-ghost";
      btn.textContent = "→ " + (statusLabels[s] || s);
      btn.addEventListener("click", () => updateStatus(t.id, s, actions, card));
      actions.appendChild(btn);
    });
    const closeBtn = document.createElement("button");
    closeBtn.type = "button";
    closeBtn.className = "btn btn-sm btn-success";
    closeBtn.textContent = "Cerrar";
    closeBtn.addEventListener("click", () => closeTicket(t.id, card));
    actions.appendChild(closeBtn);
  }
  return card;
}

function escapeHtml(s) {
  const div = document.createElement("div");
  div.textContent = s;
  return div.innerHTML;
}

function formatDate(iso) {
  try {
    const d = new Date(iso);
    return d.toLocaleString("es", { dateStyle: "short", timeStyle: "short" });
  } catch {
    return iso;
  }
}

async function updateStatus(id, newStatus, actionsEl, card) {
  try {
    const t = await api(`/tickets/${id}`, {
      method: "PATCH",
      body: JSON.stringify({ status: newStatus }),
    });
    const newCard = renderTicket(t);
    card.replaceWith(newCard);
    showMessage("list-message", "Estado actualizado.", "success");
    setTimeout(() => showMessage("list-message", ""), 2000);
  } catch (e) {
    showMessage("list-message", e.message || "Error al actualizar", "error");
  }
}

async function closeTicket(id, card) {
  try {
    const t = await api(`/tickets/${id}/close`, { method: "POST" });
    const newCard = renderTicket(t);
    card.replaceWith(newCard);
    showMessage("list-message", "Ticket cerrado.", "success");
    setTimeout(() => showMessage("list-message", ""), 2000);
  } catch (e) {
    showMessage("list-message", e.message || "Error al cerrar", "error");
  }
}

async function loadTickets() {
  const list = document.getElementById("ticket-list");
  const status = getFilterStatus();
  list.innerHTML = "";
  showMessage("list-message", "");
  try {
    const path = status ? `/tickets?status=${encodeURIComponent(status)}` : "/tickets";
    const tickets = await api(path);
    if (tickets.length === 0) {
      list.innerHTML = '<p class="empty">No hay tickets con ese filtro.</p>';
    } else {
      tickets.forEach((t) => list.appendChild(renderTicket(t)));
    }
  } catch (e) {
    showMessage("list-message", e.message || "Error al cargar tickets", "error");
    list.innerHTML = '<p class="empty">No se pudieron cargar los tickets.</p>';
  }
}

document.getElementById("form-ticket").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = e.target;
  const title = form.title.value.trim();
  const requester = form.requester.value.trim();
  const description = (form.description.value || "").trim();
  showMessage("create-message", "");
  try {
    await api("/tickets", {
      method: "POST",
      body: JSON.stringify({ title, requester, description }),
    });
    showMessage("create-message", "Ticket creado correctamente.", "success");
    form.reset();
    loadTickets();
    setTimeout(() => showMessage("create-message", ""), 3000);
  } catch (err) {
    showMessage("create-message", err.message || "Error al crear", "error");
  }
});

document.getElementById("filter-status").addEventListener("change", loadTickets);
document.getElementById("btn-refresh").addEventListener("click", loadTickets);

if (window.location.protocol === "file:") {
  document.getElementById("file-warning").style.display = "block";
}

loadTickets();
