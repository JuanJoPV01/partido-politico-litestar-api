/* ============================================================
   Panel de gestión · PartidoPolítico API
   Cliente vanilla JS que consume el backend Litestar con JWT.
   ============================================================ */

const state = {
  token: sessionStorage.getItem("pp_token") || null,
  user: null,
  section: "partidos",
  partidos: [],
  partidosTotal: 0,
  partidosPage: 0,
  partidosLimit: 8,
  partidosSearch: "",
  usuarios: [],
  usuariosTotal: 0,
  usuariosPage: 0,
  usuariosLimit: 8,
  usuariosSearch: "",
  confirmAction: null,
};

const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));

class ApiError extends Error {
  constructor(status, detail, payload) {
    super(detail || `Error HTTP ${status}`);
    this.status = status;
    this.detail = detail;
    this.payload = payload;
  }
}

/* ------------------------- Utilidades ------------------------- */

function escapeHtml(value) {
  const div = document.createElement("div");
  div.textContent = value == null ? "" : String(value);
  return div.innerHTML;
}

function formatNumber(value) {
  return new Intl.NumberFormat("es-CO").format(Number(value) || 0);
}

function formatDate(value) {
  if (!value) return "—";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "—";
  return date.toLocaleDateString("es-CO", {
    year: "numeric",
    month: "short",
    day: "2-digit",
  });
}

function initials(name) {
  const parts = String(name || "?").trim().split(/\s+/).filter(Boolean);
  if (!parts.length) return "?";
  if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
  return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
}

function errorMessage(error) {
  if (!error) return "Ocurrió un error inesperado";
  if (Array.isArray(error.detail)) {
    return error.detail.map((item) => item.message || String(item)).join(" · ");
  }
  if (error.detail) return String(error.detail);
  if (error.message) return String(error.message);
  return "Ocurrió un error inesperado";
}

function toast(message, type = "info", timeout = 4500) {
  const stack = $("#toast-stack");
  if (!stack) return;
  const node = document.createElement("div");
  node.className = `toast toast--${type}`;
  node.textContent = message;
  stack.appendChild(node);
  while (stack.children.length > 3) stack.firstElementChild.remove();
  window.setTimeout(() => node.remove(), timeout);
}

function setFormError(id, message) {
  const node = $(`#${id}`);
  if (!node) return;
  node.textContent = message || "";
  node.hidden = !message;
}

function setBusy(button, busy, busyText = "Guardando…") {
  if (!button) return;
  if (busy) {
    button.dataset.originalText = button.textContent;
    button.textContent = busyText;
    button.disabled = true;
  } else {
    if (button.dataset.originalText) button.textContent = button.dataset.originalText;
    button.disabled = false;
  }
}

function debounce(fn, delay = 350) {
  let timer;
  return (...args) => {
    window.clearTimeout(timer);
    timer = window.setTimeout(() => fn(...args), delay);
  };
}

/* ------------------------- HTTP ------------------------- */

async function api(path, { method = "GET", body, auth = true } = {}) {
  const headers = { Accept: "application/json" };
  if (body !== undefined) headers["Content-Type"] = "application/json";
  if (auth && state.token) headers.Authorization = `Bearer ${state.token}`;

  const response = await fetch(path, {
    method,
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  const text = await response.text();
  let data = null;
  try {
    data = text ? JSON.parse(text) : null;
  } catch {
    data = text;
  }

  if (!response.ok) {
    throw new ApiError(
      response.status,
      data && typeof data === "object" ? data.detail : data,
      data,
    );
  }
  return data;
}

async function rawRequest(path, { method = "GET", body } = {}) {
  const headers = { Accept: "application/json" };
  if (body !== undefined) headers["Content-Type"] = "application/json";
  if (state.token) headers.Authorization = `Bearer ${state.token}`;

  const response = await fetch(path, {
    method,
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });
  const text = await response.text();
  let data = null;
  try {
    data = text ? JSON.parse(text) : null;
  } catch {
    data = text;
  }
  return { status: response.status, ok: response.ok, data };
}

function handleUnauthorized() {
  clearSession();
  showLogin("Tu sesión expiró. Vuelve a iniciar sesión.");
  toast("La sesión expiró. Inicia sesión de nuevo.", "error");
}

/* ------------------------- Sesión ------------------------- */

function saveSession(token, user) {
  state.token = token;
  state.user = user;
  sessionStorage.setItem("pp_token", token);
}

function clearSession() {
  state.token = null;
  state.user = null;
  sessionStorage.removeItem("pp_token");
}

function isAdmin() {
  return state.user && state.user.rol === "admin";
}

function renderUser() {
  if (!state.user) return;
  $("#user-name").textContent = state.user.nombre;
  $("#user-role").textContent = isAdmin() ? "Administrador" : "Usuario";
  $("#user-avatar").textContent = initials(state.user.nombre);

  const pill = $("#role-pill");
  pill.textContent = isAdmin() ? "Rol: administrador" : "Rol: usuario (solo lectura)";
  pill.classList.toggle("role-pill--user", !isAdmin());

  $$(".admin-only").forEach((node) => {
    node.hidden = !isAdmin();
  });

  if (!isAdmin() && state.section === "usuarios") {
    navigate("partidos");
  }
  updatePermissionCard();
}

function showLogin(message = "") {
  $("#app-view").hidden = true;
  $("#login-view").hidden = false;
  $("#login-password").value = "";
  setFormError("login-error", message);
  window.setTimeout(() => $("#login-email").focus(), 50);
}

function showApp() {
  $("#login-view").hidden = true;
  $("#app-view").hidden = false;
  renderUser();
  loadStats();
  navigate("partidos");
}

async function bootstrap() {
  bindEvents();
  if (!state.token) {
    showLogin();
    return;
  }
  try {
    const user = await api("/api/v1/auth/me");
    state.user = user;
    showApp();
  } catch {
    clearSession();
    showLogin();
  }
}

/* ------------------------- Navegación ------------------------- */

function navigate(section) {
  if (section === "usuarios" && !isAdmin()) return;
  state.section = section;

  $$(".nav-item[data-section]").forEach((button) => {
    button.classList.toggle("is-active", button.dataset.section === section);
  });
  $("#section-partidos").hidden = section !== "partidos";
  $("#section-usuarios").hidden = section !== "usuarios";

  if (section === "partidos") {
    $("#page-title").textContent = "Partidos políticos";
    $("#page-subtitle").textContent =
      "Consulta, crea y actualiza los partidos registrados.";
    loadPartidos();
  } else {
    $("#page-title").textContent = "Gestión de usuarios";
    $("#page-subtitle").textContent =
      "Administra roles, estado y credenciales de acceso.";
    loadUsuarios();
  }
  document.title = `${section === "partidos" ? "Partidos" : "Usuarios"} · PartidoPolítico API`;
  window.scrollTo({ top: 0, behavior: "smooth" });
}

/* ------------------------- Estadísticas ------------------------- */

async function loadStats() {
  try {
    const data = await api("/api/v1/partidos/estadisticas");
    $("#stat-partidos").textContent = formatNumber(data.totalPartidos);
    $("#stat-congresistas").textContent = formatNumber(data.totalCongresistas);
    $("#stat-alcaldes").textContent = formatNumber(data.totalAlcaldes);
    $("#stat-gobernadores").textContent = formatNumber(data.totalGobernadores);
  } catch (error) {
    if (error.status === 401) handleUnauthorized();
  }
}

/* ------------------------- Partidos ------------------------- */

async function loadPartidos() {
  const body = $("#partidos-body");
  body.innerHTML = `<tr><td colspan="7" class="empty-row">Cargando partidos…</td></tr>`;
  try {
    const params = new URLSearchParams({
      limit: String(state.partidosLimit),
      offset: String(state.partidosPage * state.partidosLimit),
    });
    if (state.partidosSearch) params.set("buscar", state.partidosSearch);

    const data = await api(`/api/v1/partidos/?${params.toString()}`);
    state.partidos = data.items;
    state.partidosTotal = data.total;
    renderPartidos();
  } catch (error) {
    body.innerHTML = `<tr><td colspan="7" class="empty-row">No se pudieron cargar los partidos.</td></tr>`;
    if (error.status === 401) handleUnauthorized();
    else toast(errorMessage(error), "error");
  }
}

function renderPartidos() {
  const body = $("#partidos-body");
  const total = state.partidosTotal;
  const pages = Math.max(1, Math.ceil(total / state.partidosLimit));
  const page = Math.min(state.partidosPage + 1, pages);

  $("#partidos-meta").textContent =
    total === 1 ? "1 partido" : `${formatNumber(total)} partidos`;
  $("#partidos-page").textContent = `Página ${page} de ${pages}`;
  $("#partidos-prev").disabled = state.partidosPage <= 0;
  $("#partidos-next").disabled = state.partidosPage + 1 >= pages;

  if (!state.partidos.length) {
    body.innerHTML = `<tr><td colspan="7" class="empty-row">${
      state.partidosSearch
        ? "No hay partidos que coincidan con la búsqueda."
        : "Todavía no hay partidos registrados."
    }</td></tr>`;
    return;
  }

  body.innerHTML = state.partidos
    .map((partido) => {
      const actions = isAdmin()
        ? `<div class="row-actions">
             <button class="mini-button" data-edit-party="${partido.id}" type="button">Editar</button>
             <button class="mini-button mini-button--danger" data-delete-party="${partido.id}" type="button">Eliminar</button>
           </div>`
        : `<span class="muted">Solo lectura</span>`;
      return `<tr>
        <td>
          <div class="party-cell">
            <strong>${escapeHtml(partido.nombre)}</strong>
            <span title="${escapeHtml(partido.eslogan || "Sin eslogan")}">${escapeHtml(partido.eslogan || "Sin eslogan")}</span>
          </div>
        </td>
        <td>${escapeHtml(partido.pais)}</td>
        <td>${escapeHtml(partido.presidente)}</td>
        <td class="num">${formatNumber(partido.numCongresistas)}</td>
        <td class="num">${formatNumber(partido.numAlcaldes)}</td>
        <td class="num"><strong>${formatNumber(partido.totalCargos)}</strong></td>
        <td class="actions-col">${actions}</td>
      </tr>`;
    })
    .join("");
}

/* ------------------------- Usuarios ------------------------- */

async function loadUsuarios() {
  if (!isAdmin()) return;
  const body = $("#usuarios-body");
  body.innerHTML = `<tr><td colspan="5" class="empty-row">Cargando usuarios…</td></tr>`;
  try {
    const params = new URLSearchParams({
      limit: String(state.usuariosLimit),
      offset: String(state.usuariosPage * state.usuariosLimit),
    });
    if (state.usuariosSearch) params.set("buscar", state.usuariosSearch);

    const data = await api(`/api/v1/users/?${params.toString()}`);
    state.usuarios = data.items;
    state.usuariosTotal = data.total;
    renderUsuarios();
  } catch (error) {
    body.innerHTML = `<tr><td colspan="5" class="empty-row">No se pudieron cargar los usuarios.</td></tr>`;
    if (error.status === 401) handleUnauthorized();
    else toast(errorMessage(error), "error");
  }
}

function renderUsuarios() {
  const body = $("#usuarios-body");
  const total = state.usuariosTotal;
  const pages = Math.max(1, Math.ceil(total / state.usuariosLimit));
  const page = Math.min(state.usuariosPage + 1, pages);

  $("#usuarios-meta").textContent =
    total === 1 ? "1 usuario" : `${formatNumber(total)} usuarios`;
  $("#usuarios-page").textContent = `Página ${page} de ${pages}`;
  $("#usuarios-prev").disabled = state.usuariosPage <= 0;
  $("#usuarios-next").disabled = state.usuariosPage + 1 >= pages;

  if (!state.usuarios.length) {
    body.innerHTML = `<tr><td colspan="5" class="empty-row">${
      state.usuariosSearch
        ? "No hay usuarios que coincidan con la búsqueda."
        : "Todavía no hay usuarios registrados."
    }</td></tr>`;
    return;
  }

  body.innerHTML = state.usuarios
    .map((usuario) => {
      const roleBadge =
        usuario.rol === "admin"
          ? `<span class="badge badge--admin">Administrador</span>`
          : `<span class="badge badge--user">Usuario</span>`;
      const statusBadge = usuario.activo
        ? `<span class="badge badge--active">Activo</span>`
        : `<span class="badge badge--inactive">Inactivo</span>`;
      return `<tr>
        <td>
          <div class="party-cell">
            <strong>${escapeHtml(usuario.nombre)}</strong>
            <span>${escapeHtml(usuario.email)}</span>
          </div>
        </td>
        <td>${roleBadge}</td>
        <td>${statusBadge}</td>
        <td>${formatDate(usuario.createdAt)}</td>
        <td class="actions-col">
          <div class="row-actions">
            <button class="mini-button" data-edit-user="${usuario.id}" type="button">Editar</button>
            <button class="mini-button mini-button--danger" data-delete-user="${usuario.id}" type="button">Eliminar</button>
          </div>
        </td>
      </tr>`;
    })
    .join("");
}

/* ------------------------- Modales ------------------------- */

function openModal(id) {
  const modal = $(`#${id}`);
  if (!modal) return;
  modal.hidden = false;
  document.body.style.overflow = "hidden";
  const focusable = modal.querySelector("input:not([type=hidden]), select, textarea, button");
  if (focusable) window.setTimeout(() => focusable.focus(), 30);
}

function closeModal(id) {
  const modal = $(`#${id}`);
  if (!modal) return;
  modal.hidden = true;
  if (!$$(".modal:not([hidden])").length) document.body.style.overflow = "";
}

function closeAllModals() {
  $$(".modal").forEach((modal) => {
    modal.hidden = true;
  });
  document.body.style.overflow = "";
}

/* ------------------------- Partido form ------------------------- */

function openPartidoModal(partido = null) {
  const form = $("#partido-form");
  form.reset();
  setFormError("partido-error", "");
  $("#partido-id").value = partido ? partido.id : "";
  $("#partido-modal-title").textContent = partido ? "Editar partido" : "Nuevo partido";
  $("#partido-submit").textContent = partido ? "Guardar cambios" : "Guardar partido";

  if (partido) {
    $("#p-nombre").value = partido.nombre || "";
    $("#p-eslogan").value = partido.eslogan || "";
    $("#p-pais").value = partido.pais || "";
    $("#p-presidente").value = partido.presidente || "";
    $("#p-secretario").value = partido.secretario || "";
    $("#p-tesorero").value = partido.tesorero || "";
    $("#p-presidentes").value = partido.numPresidentes ?? 1;
    $("#p-gobernadores").value = partido.numGobernadores ?? 0;
    $("#p-alcaldes").value = partido.numAlcaldes ?? 0;
    $("#p-concejales").value = partido.numConcejales ?? 0;
    $("#p-congresistas").value = partido.numCongresistas ?? 0;
  }
  openModal("partido-modal");
}

async function submitPartido(event) {
  event.preventDefault();
  setFormError("partido-error", "");

  const id = $("#partido-id").value;
  const payload = {
    nombre: $("#p-nombre").value.trim(),
    eslogan: $("#p-eslogan").value.trim(),
    pais: $("#p-pais").value.trim(),
    presidente: $("#p-presidente").value.trim(),
    secretario: $("#p-secretario").value.trim(),
    tesorero: $("#p-tesorero").value.trim(),
    numPresidentes: Number($("#p-presidentes").value || 1),
    numGobernadores: Number($("#p-gobernadores").value || 0),
    numAlcaldes: Number($("#p-alcaldes").value || 0),
    numConcejales: Number($("#p-concejales").value || 0),
    numCongresistas: Number($("#p-congresistas").value || 0),
  };

  const required = ["nombre", "pais", "presidente", "secretario", "tesorero"];
  if (required.some((key) => !payload[key])) {
    setFormError("partido-error", "Completa todos los campos obligatorios.");
    return;
  }
  if (payload.nombre.length < 3) {
    setFormError("partido-error", "El nombre del partido debe tener al menos 3 caracteres.");
    return;
  }
  if (payload.numPresidentes < 1) {
    setFormError("partido-error", "Debe registrar al menos un presidente.");
    return;
  }
  const officials = [payload.presidente, payload.secretario, payload.tesorero].map((n) =>
    n.toLocaleLowerCase("es"),
  );
  if (new Set(officials).size !== officials.length) {
    setFormError(
      "partido-error",
      "El presidente, el secretario y el tesorero deben ser personas distintas.",
    );
    return;
  }

  const button = $("#partido-submit");
  setBusy(button, true);
  try {
    if (id) {
      await api(`/api/v1/partidos/${id}`, { method: "PUT", body: payload });
      toast("Partido actualizado correctamente.", "success");
    } else {
      await api("/api/v1/partidos/", { method: "POST", body: payload });
      toast("Partido creado correctamente.", "success");
    }
    closeModal("partido-modal");
    state.partidosPage = 0;
    await Promise.all([loadPartidos(), loadStats()]);
  } catch (error) {
    if (error.status === 401) handleUnauthorized();
    setFormError("partido-error", errorMessage(error));
  } finally {
    setBusy(button, false);
  }
}

/* ------------------------- Usuario form ------------------------- */

function openUsuarioModal(usuario = null) {
  const form = $("#usuario-form");
  form.reset();
  setFormError("usuario-error", "");
  $("#usuario-id").value = usuario ? usuario.id : "";
  $("#usuario-modal-title").textContent = usuario ? "Editar usuario" : "Nuevo usuario";
  $("#usuario-submit").textContent = usuario ? "Guardar cambios" : "Guardar usuario";
  $("#u-activo-wrap").hidden = !usuario;
  $("#u-password").required = !usuario;
  $("#u-password-hint").textContent = usuario
    ? "(dejar vacío para conservar la actual)"
    : "(mín. 8 caracteres, una letra y un número)";

  if (usuario) {
    $("#u-nombre").value = usuario.nombre || "";
    $("#u-email").value = usuario.email || "";
    $("#u-rol").value = usuario.rol || "usuario";
    $("#u-activo").checked = Boolean(usuario.activo);
  }
  openModal("usuario-modal");
}

async function submitUsuario(event) {
  event.preventDefault();
  setFormError("usuario-error", "");

  const id = $("#usuario-id").value;
  const password = $("#u-password").value;
  const payload = {
    nombre: $("#u-nombre").value.trim(),
    email: $("#u-email").value.trim(),
    rol: $("#u-rol").value,
  };
  if (password) payload.password = password;
  if (id) payload.activo = $("#u-activo").checked;

  if (!payload.nombre || !payload.email) {
    setFormError("usuario-error", "Nombre y correo son obligatorios.");
    return;
  }
  if (!id && !password) {
    setFormError("usuario-error", "La contraseña es obligatoria para crear un usuario.");
    return;
  }
  if (password && password.length < 8) {
    setFormError("usuario-error", "La contraseña debe tener al menos 8 caracteres.");
    return;
  }

  const button = $("#usuario-submit");
  setBusy(button, true);
  try {
    const saved = id
      ? await api(`/api/v1/users/${id}`, { method: "PATCH", body: payload })
      : await api("/api/v1/users/", { method: "POST", body: payload });
    toast(id ? "Usuario actualizado correctamente." : "Usuario creado correctamente.", "success");
    closeModal("usuario-modal");

    if (state.user && saved.id === state.user.id) {
      state.user = saved;
      renderUser();
    }
    await loadUsuarios();
  } catch (error) {
    if (error.status === 401) handleUnauthorized();
    setFormError("usuario-error", errorMessage(error));
  } finally {
    setBusy(button, false);
  }
}

/* ------------------------- Eliminar ------------------------- */

function askDelete(kind, id, label) {
  state.confirmAction = { kind, id };
  $("#confirm-title").textContent =
    kind === "partido" ? "¿Eliminar partido?" : "¿Eliminar usuario?";
  $("#confirm-text").textContent =
    kind === "partido"
      ? `Se eliminará "${label}". Esta acción no se puede deshacer.`
      : `Se eliminará la cuenta de "${label}". Esta acción no se puede deshacer.`;
  openModal("confirm-modal");
}

async function confirmDelete() {
  if (!state.confirmAction) return;
  const { kind, id } = state.confirmAction;
  const button = $("#confirm-accept");
  setBusy(button, true, "Eliminando…");
  try {
    if (kind === "partido") {
      await api(`/api/v1/partidos/${id}`, { method: "DELETE" });
      toast("Partido eliminado.", "success");
      const maxPage = Math.max(0, Math.ceil((state.partidosTotal - 1) / state.partidosLimit) - 1);
      state.partidosPage = Math.min(state.partidosPage, maxPage);
      closeModal("confirm-modal");
      await Promise.all([loadPartidos(), loadStats()]);
    } else {
      await api(`/api/v1/users/${id}`, { method: "DELETE" });
      toast("Usuario eliminado.", "success");
      const maxPage = Math.max(0, Math.ceil((state.usuariosTotal - 1) / state.usuariosLimit) - 1);
      state.usuariosPage = Math.min(state.usuariosPage, maxPage);
      closeModal("confirm-modal");
      await loadUsuarios();
    }
  } catch (error) {
    closeModal("confirm-modal");
    if (error.status === 401) handleUnauthorized();
    else toast(errorMessage(error), "error");
  } finally {
    state.confirmAction = null;
    setBusy(button, false);
  }
}

/* ------------------------- Prueba de permisos ------------------------- */

function updatePermissionCard() {
  if (!state.user) return;
  const title = $("#permission-title");
  const text = $("#permission-text");
  const button = $("#permission-test");
  const result = $("#permission-result");
  result.hidden = true;
  result.textContent = "";

  if (isAdmin()) {
    title.textContent = "Tu rol permite gestionar usuarios y partidos";
    text.textContent =
      "Como administrador puedes ejecutar GET /api/v1/users. La prueba debe responder 200.";
    button.textContent = "Probar GET /users";
  } else {
    title.textContent = "Tu rol es de solo lectura";
    text.textContent =
      "Como usuario puedes consultar partidos, pero POST /api/v1/partidos debe responder 403.";
    button.textContent = "Probar POST /partidos (debe dar 403)";
  }
}

async function runPermissionTest() {
  const result = $("#permission-result");
  const button = $("#permission-test");
  result.hidden = false;
  result.textContent = "Ejecutando petición…";
  button.disabled = true;

  try {
    let response;
    if (isAdmin()) {
      response = await rawRequest("/api/v1/users/?limit=1");
    } else {
      response = await rawRequest("/api/v1/partidos/", {
        method: "POST",
        body: {
          nombre: `Prueba de permisos ${Date.now()}`,
          eslogan: "Petición de demostración",
          presidente: "Persona Uno",
          secretario: "Persona Dos",
          tesorero: "Persona Tres",
          pais: "Colombia",
          numPresidentes: 1,
          numGobernadores: 0,
          numAlcaldes: 0,
          numConcejales: 0,
          numCongresistas: 0,
        },
      });
    }

    const expected = isAdmin() ? 200 : 403;
    const ok = response.status === expected;
    const payload = JSON.stringify(response.data, null, 2);
    result.innerHTML = `<span class="${ok ? "ok" : "denied"}">HTTP ${response.status} ${
      ok ? "· comportamiento esperado" : "· resultado inesperado"
    }</span>\n${escapeHtml(payload)}`;
    if (response.status === 401) handleUnauthorized();
  } catch (error) {
    result.innerHTML = `<span class="denied">Error de red: ${escapeHtml(errorMessage(error))}</span>`;
  } finally {
    button.disabled = false;
  }
}

/* ------------------------- JWT ------------------------- */

function decodeBase64Url(value) {
  let input = value.replace(/-/g, "+").replace(/_/g, "/");
  while (input.length % 4) input += "=";
  const binary = atob(input);
  const bytes = Uint8Array.from(binary, (char) => char.charCodeAt(0));
  return new TextDecoder().decode(bytes);
}

function openJwtModal() {
  if (!state.token) {
    toast("No hay un token activo.", "info");
    return;
  }
  const [headerPart, payloadPart] = state.token.split(".");
  let header = {};
  let payload = {};
  try {
    header = JSON.parse(decodeBase64Url(headerPart));
    payload = JSON.parse(decodeBase64Url(payloadPart));
  } catch {
    toast("No se pudo decodificar el token.", "error");
    return;
  }

  const expires = payload.exp
    ? new Date(payload.exp * 1000).toLocaleString("es-CO")
    : "—";
  $("#jwt-meta").innerHTML = `
    <div><span>Rol</span><strong>${escapeHtml(payload.rol || "—")}</strong></div>
    <div><span>Usuario</span><strong>${escapeHtml(payload.email || "—")}</strong></div>
    <div><span>Expira</span><strong>${escapeHtml(expires)}</strong></div>
  `;
  $("#jwt-token").value = state.token;
  $("#jwt-payload").textContent =
    `HEADER\n${JSON.stringify(header, null, 2)}\n\nPAYLOAD\n${JSON.stringify(payload, null, 2)}`;
  openModal("jwt-modal");
}

async function copyJwt() {
  const token = $("#jwt-token").value;
  try {
    await navigator.clipboard.writeText(token);
    toast("Token copiado al portapapeles.", "success");
  } catch {
    $("#jwt-token").select();
    document.execCommand("copy");
    toast("Token copiado.", "success");
  }
}

/* ------------------------- Login / logout ------------------------- */

async function submitLogin(event) {
  event.preventDefault();
  setFormError("login-error", "");
  const email = $("#login-email").value.trim();
  const password = $("#login-password").value;
  if (!email || !password) {
    setFormError("login-error", "Escribe tu correo y contraseña.");
    return;
  }

  const button = $("#login-submit");
  button.classList.add("is-loading");
  button.disabled = true;
  try {
    const data = await api("/api/v1/auth/login", {
      method: "POST",
      auth: false,
      body: { email, password },
    });
    saveSession(data.accessToken, data.usuario);
    toast(`Bienvenido, ${data.usuario.nombre}.`, "success");
    showApp();
  } catch (error) {
    setFormError("login-error", errorMessage(error));
  } finally {
    button.classList.remove("is-loading");
    button.disabled = false;
  }
}

function logout() {
  clearSession();
  closeAllModals();
  showLogin();
  toast("Sesión cerrada.", "info");
}

/* ------------------------- Eventos ------------------------- */

function bindEvents() {
  $("#login-form").addEventListener("submit", submitLogin);
  $("#toggle-password").addEventListener("click", () => {
    const input = $("#login-password");
    const show = input.type === "password";
    input.type = show ? "text" : "password";
    $("#toggle-password").textContent = show ? "Ocultar" : "Ver";
  });

  $$(".nav-item[data-section]").forEach((button) => {
    button.addEventListener("click", () => navigate(button.dataset.section));
  });

  $("#logout-button").addEventListener("click", logout);
  $("#jwt-button").addEventListener("click", openJwtModal);
  $("#sidebar-jwt").addEventListener("click", openJwtModal);
  $("#copy-jwt").addEventListener("click", copyJwt);

  $("#new-partido").addEventListener("click", () => openPartidoModal());
  $("#new-usuario").addEventListener("click", () => openUsuarioModal());
  $("#partido-form").addEventListener("submit", submitPartido);
  $("#usuario-form").addEventListener("submit", submitUsuario);
  $("#confirm-accept").addEventListener("click", confirmDelete);
  $("#permission-test").addEventListener("click", runPermissionTest);

  $("#search-partidos").addEventListener(
    "input",
    debounce((event) => {
      state.partidosSearch = event.target.value.trim();
      state.partidosPage = 0;
      loadPartidos();
    }),
  );
  $("#search-usuarios").addEventListener(
    "input",
    debounce((event) => {
      state.usuariosSearch = event.target.value.trim();
      state.usuariosPage = 0;
      loadUsuarios();
    }),
  );

  $("#partidos-prev").addEventListener("click", () => {
    if (state.partidosPage > 0) {
      state.partidosPage -= 1;
      loadPartidos();
    }
  });
  $("#partidos-next").addEventListener("click", () => {
    const pages = Math.ceil(state.partidosTotal / state.partidosLimit);
    if (state.partidosPage + 1 < pages) {
      state.partidosPage += 1;
      loadPartidos();
    }
  });
  $("#usuarios-prev").addEventListener("click", () => {
    if (state.usuariosPage > 0) {
      state.usuariosPage -= 1;
      loadUsuarios();
    }
  });
  $("#usuarios-next").addEventListener("click", () => {
    const pages = Math.ceil(state.usuariosTotal / state.usuariosLimit);
    if (state.usuariosPage + 1 < pages) {
      state.usuariosPage += 1;
      loadUsuarios();
    }
  });

  $("#partidos-body").addEventListener("click", (event) => {
    const edit = event.target.closest("[data-edit-party]");
    if (edit) {
      const partido = state.partidos.find((item) => item.id === Number(edit.dataset.editParty));
      if (partido) openPartidoModal(partido);
      return;
    }
    const remove = event.target.closest("[data-delete-party]");
    if (remove) {
      const partido = state.partidos.find((item) => item.id === Number(remove.dataset.deleteParty));
      if (partido) askDelete("partido", partido.id, partido.nombre);
    }
  });

  $("#usuarios-body").addEventListener("click", (event) => {
    const edit = event.target.closest("[data-edit-user]");
    if (edit) {
      const usuario = state.usuarios.find((item) => item.id === Number(edit.dataset.editUser));
      if (usuario) openUsuarioModal(usuario);
      return;
    }
    const remove = event.target.closest("[data-delete-user]");
    if (remove) {
      const usuario = state.usuarios.find((item) => item.id === Number(remove.dataset.deleteUser));
      if (usuario) askDelete("usuario", usuario.id, usuario.nombre);
    }
  });

  $$("[data-close]").forEach((node) => {
    node.addEventListener("click", () => closeModal(node.dataset.close));
  });

  document.addEventListener("keydown", (event) => {
    if (event.key !== "Escape") return;
    const open = $$(".modal:not([hidden])").pop();
    if (open) closeModal(open.id);
  });
}

bootstrap();
