let token = localStorage.getItem("token") || "";
let selectedTicketId = null;
let ws = null;
let activeTicketBtn = null;

function $(id) {
  return document.getElementById(id);
}

function setMsg(id, text, type = "muted") {
  const el = $(id);
  el.className = `small mt-2 text-${type}`;
  el.textContent = text;
}

function authHeaders() {
  if (!token) return {};
  return { Authorization: `Bearer ${token}` };
}

function setLoggedInUI(isLoggedIn) {
  $("logoutBtn").classList.toggle("d-none", !isLoggedIn);
  $("createTicketBtn").disabled = !isLoggedIn;
  $("refreshTicketsBtn").disabled = !isLoggedIn;
  $("whoami").textContent = isLoggedIn ? "Logged in" : "";
}

function toast(message, variant = "primary") {
  const wrap = $("toastWrap");
  if (!wrap) return;
  const el = document.createElement("div");
  el.className = `toast align-items-center text-bg-${variant} border-0`;
  el.setAttribute("role", "alert");
  el.setAttribute("aria-live", "assertive");
  el.setAttribute("aria-atomic", "true");
  el.innerHTML = `
    <div class="d-flex">
      <div class="toast-body">${escapeHtml(message)}</div>
      <button type="button" class="btn-close btn-close-white me-2 m-auto" aria-label="Close"></button>
    </div>
  `;
  wrap.appendChild(el);
  const btn = el.querySelector("button");
  btn.addEventListener("click", () => el.remove());
  el.classList.add("show");
  setTimeout(() => {
    try {
      el.remove();
    } catch {}
  }, 3500);
}

async function api(path, options = {}) {
  const res = await fetch(path, options);
  const txt = await res.text();
  let data = null;
  try {
    data = txt ? JSON.parse(txt) : null;
  } catch {
    data = txt;
  }
  if (!res.ok) {
    const msg = (data && data.detail) || `Request failed (${res.status})`;
    throw new Error(msg);
  }
  return data;
}

function closeWs() {
  if (ws) {
    try {
      ws.close();
    } catch {}
  }
  ws = null;
}

function connectWs(ticketId) {
  closeWs();
  const proto = location.protocol === "https:" ? "wss" : "ws";
  ws = new WebSocket(`${proto}://${location.host}/ws/tickets/${ticketId}`);
  ws.onmessage = (ev) => {
    try {
      const msg = JSON.parse(ev.data);
      if (msg.event === "new_reply") {
        appendReply(msg.data);
      }
      if (msg.event === "status_changed") {
        const statusEl = document.querySelector("[data-ticket-status]");
        if (statusEl) statusEl.textContent = msg.data.status;
        refreshTickets();
      }
    } catch {}
  };
}

function ticketItemHtml(t) {
  return `
    <button class="list-group-item list-group-item-action" data-ticket-id="${t.id}">
      <div class="d-flex justify-content-between align-items-start">
        <div class="me-2">
          <div class="fw-semibold">${escapeHtml(t.title)}</div>
          <div class="ticket-meta">#${t.id} • ${escapeHtml(t.status)}</div>
        </div>
      </div>
    </button>
  `;
}

function escapeHtml(s) {
  return String(s || "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

async function refreshTickets() {
  if (!token) return;
  const list = await api("/tickets", { headers: authHeaders() });
  const wrap = $("ticketsList");
  if (!list.length) {
    wrap.innerHTML = `<div class="text-muted">No tickets yet.</div>`;
    return;
  }
  wrap.innerHTML = list.map(ticketItemHtml).join("");
  wrap.querySelectorAll("[data-ticket-id]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const id = Number(btn.getAttribute("data-ticket-id"));
      if (activeTicketBtn) activeTicketBtn.classList.remove("active");
      btn.classList.add("active");
      activeTicketBtn = btn;
      openTicket(id);
    });
  });
}

function renderTicket(ticket) {
  selectedTicketId = ticket.id;
  connectWs(ticket.id);

  const repliesHtml = (ticket.replies || [])
    .map(
      (r) => `
      <div class="reply-bubble">
        <div class="ticket-meta">user_id: ${r.user_id} • ${new Date(r.created_at).toLocaleString()}</div>
        <div>${escapeHtml(r.message)}</div>
      </div>
    `
    )
    .join("");

  $("ticketView").innerHTML = `
    <div class="d-flex justify-content-between align-items-start">
      <div>
        <div class="h6 mb-1">${escapeHtml(ticket.title)}</div>
        <div class="ticket-meta">Ticket #${ticket.id} • status: <span data-ticket-status>${escapeHtml(ticket.status)}</span></div>
      </div>
    </div>
    <div class="mt-3">
      <div class="fw-semibold mb-1">Description</div>
      <div class="border rounded p-2 bg-light">${escapeHtml(ticket.description)}</div>
    </div>

    <div class="mt-3">
      <div class="fw-semibold mb-2">Replies</div>
      <div id="repliesBox">${repliesHtml || `<div class="text-muted">No replies yet.</div>`}</div>
    </div>

    <div class="mt-3">
      <div class="fw-semibold mb-2">Agent actions</div>
      <div class="d-flex gap-2 mb-2">
        <select id="statusSelect" class="form-select form-select-sm" style="max-width: 180px;">
          <option value="open">open</option>
          <option value="in_progress">in_progress</option>
          <option value="closed">closed</option>
        </select>
        <button id="updateStatusBtn" class="btn btn-sm btn-outline-primary">Update status</button>
      </div>
      <textarea id="replyMessage" class="form-control" rows="3" placeholder="Write a reply (agent only)..."></textarea>
      <button id="sendReplyBtn" class="btn btn-sm btn-primary mt-2">Send reply</button>
      <div id="replyMsg" class="small mt-2 text-muted"></div>
    </div>
  `;

  $("updateStatusBtn").addEventListener("click", updateStatus);
  $("sendReplyBtn").addEventListener("click", sendReply);
}

function appendReply(r) {
  const box = $("repliesBox");
  if (!box) return;
  if (box.textContent.includes("No replies yet")) box.innerHTML = "";
  const div = document.createElement("div");
  div.className = "reply-bubble";
  div.innerHTML = `
    <div class="ticket-meta">user_id: ${r.user_id} • ${new Date(r.created_at).toLocaleString()}</div>
    <div>${escapeHtml(r.message)}</div>
  `;
  box.appendChild(div);
}

async function openTicket(id) {
  const t = await api(`/tickets/${id}`, { headers: authHeaders() });
  renderTicket(t);
}

async function doLogin() {
  setMsg("loginMsg", "");
  const email = $("loginEmail").value.trim();
  const password = $("loginPassword").value;
  if (!email || !password) return setMsg("loginMsg", "Email/password required", "danger");

  $("loginBtn").disabled = true;
  const form = new URLSearchParams();
  form.set("username", email);
  form.set("password", password);

  try {
    const data = await api("/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: form,
    });
    token = data.access_token;
    localStorage.setItem("token", token);
    setLoggedInUI(true);
    setMsg("loginMsg", "Logged in", "success");
    toast("Logged in", "success");
    await refreshTickets();
  } catch (e) {
    setLoggedInUI(false);
    setMsg("loginMsg", e.message, "danger");
    toast(e.message, "danger");
  } finally {
    $("loginBtn").disabled = false;
  }
}

async function doSignup() {
  setMsg("signupMsg", "");
  const email = $("signupEmail").value.trim();
  const password = $("signupPassword").value;
  const role = $("signupRole").value;
  if (!email || !password) return setMsg("signupMsg", "Email/password required", "danger");

  $("signupBtn").disabled = true;
  try {
    await api("/auth/signup", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password, role }),
    });
    setMsg("signupMsg", "Account created. Now login.", "success");
    toast("Account created", "success");
  } catch (e) {
    setMsg("signupMsg", e.message, "danger");
    toast(e.message, "danger");
  } finally {
    $("signupBtn").disabled = false;
  }
}

async function createTicket() {
  setMsg("ticketMsg", "");
  const title = $("ticketTitle").value.trim();
  const description = $("ticketDescription").value.trim();
  if (!title || !description) return setMsg("ticketMsg", "Title/description required", "danger");

  $("createTicketBtn").disabled = true;
  try {
    await api("/tickets", {
      method: "POST",
      headers: { ...authHeaders(), "Content-Type": "application/json" },
      body: JSON.stringify({ title, description }),
    });
    $("ticketTitle").value = "";
    $("ticketDescription").value = "";
    setMsg("ticketMsg", "Ticket created", "success");
    toast("Ticket created", "success");
    await refreshTickets();
  } catch (e) {
    setMsg("ticketMsg", e.message, "danger");
    toast(e.message, "danger");
  } finally {
    $("createTicketBtn").disabled = false;
  }
}

async function sendReply() {
  setMsg("replyMsg", "");
  const msg = $("replyMessage").value.trim();
  if (!selectedTicketId) return;
  if (!msg) return setMsg("replyMsg", "Write something", "danger");

  $("sendReplyBtn").disabled = true;
  try {
    const r = await api(`/tickets/${selectedTicketId}/replies`, {
      method: "POST",
      headers: { ...authHeaders(), "Content-Type": "application/json" },
      body: JSON.stringify({ message: msg }),
    });
    $("replyMessage").value = "";
    appendReply(r);
    setMsg("replyMsg", "Sent", "success");
    toast("Reply sent", "success");
  } catch (e) {
    setMsg("replyMsg", e.message, "danger");
    toast(e.message, "danger");
  } finally {
    $("sendReplyBtn").disabled = false;
  }
}

async function updateStatus() {
  setMsg("replyMsg", "");
  if (!selectedTicketId) return;
  const status = $("statusSelect").value;

  $("updateStatusBtn").disabled = true;
  try {
    await api(`/tickets/${selectedTicketId}/status`, {
      method: "PATCH",
      headers: { ...authHeaders(), "Content-Type": "application/json" },
      body: JSON.stringify({ status }),
    });
    setMsg("replyMsg", "Status updated", "success");
    toast("Status updated", "success");
    await openTicket(selectedTicketId);
  } catch (e) {
    setMsg("replyMsg", e.message, "danger");
    toast(e.message, "danger");
  } finally {
    $("updateStatusBtn").disabled = false;
  }
}

function logout() {
  token = "";
  localStorage.removeItem("token");
  closeWs();
  selectedTicketId = null;
  activeTicketBtn = null;
  $("ticketsList").innerHTML = `<div class="text-muted">Login to load tickets.</div>`;
  $("ticketView").innerHTML = `<div class="text-muted">Select a ticket.</div>`;
  setLoggedInUI(false);
  toast("Logged out", "secondary");
}

// wire up
$("loginBtn").addEventListener("click", doLogin);
$("signupBtn").addEventListener("click", doSignup);
$("createTicketBtn").addEventListener("click", createTicket);
$("refreshTicketsBtn").addEventListener("click", refreshTickets);
$("logoutBtn").addEventListener("click", logout);

// initial
setLoggedInUI(!!token);
if (token) refreshTickets();

