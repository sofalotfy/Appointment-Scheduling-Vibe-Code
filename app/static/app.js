const state = {
  days: [],
  selectedDate: null,
  selectedTime: null,
  pendingReschedule: null,
};

const els = {
  daysGrid: document.getElementById("days-grid"),
  daysBlock: document.getElementById("days-block"),
  slotsBlock: document.getElementById("slots-block"),
  daySummary: document.getElementById("day-summary"),
  slotsGrid: document.getElementById("slots-grid"),
  detailsBlock: document.getElementById("details-block"),
  bookForm: document.getElementById("book-form"),
  bookName: document.getElementById("book-name"),
  bookSummary: document.getElementById("book-summary"),
  bookError: document.getElementById("book-error"),
  resetFlow: document.getElementById("reset-flow"),
  steps: document.querySelectorAll(".step"),
  checkForm: document.getElementById("check-form"),
  checkName: document.getElementById("check-name"),
  checkError: document.getElementById("check-error"),
  checkResult: document.getElementById("check-result"),
  cancelForm: document.getElementById("cancel-form"),
  cancelName: document.getElementById("cancel-name"),
  cancelError: document.getElementById("cancel-error"),
  cancelResult: document.getElementById("cancel-result"),
  cancelModal: document.getElementById("cancel-modal"),
  cancelModalName: document.getElementById("cancel-modal-name"),
  cancelModalConfirm: document.getElementById("cancel-modal-confirm"),
  cancelModalCancel: document.getElementById("cancel-modal-cancel"),
  toasts: document.getElementById("toast-container"),
  modal: document.getElementById("modal"),
  modalExisting: document.getElementById("modal-existing"),
  modalNew: document.getElementById("modal-new"),
  modalConfirm: document.getElementById("modal-confirm"),
  modalCancel: document.getElementById("modal-cancel"),
};

const WEEKDAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

function parseDate(dateStr) {
  const [y, m, d] = dateStr.split("-").map(Number);
  return new Date(y, m - 1, d);
}

function formatDate(dateStr) {
  const dt = parseDate(dateStr);
  return {
    weekday: WEEKDAYS[dt.getDay()].slice(0, 3),
    day: dt.getDate(),
    month: MONTHS[dt.getMonth()],
    full: dt.toLocaleDateString(undefined, { weekday: "long", month: "long", day: "numeric", year: "numeric" }),
  };
}

async function api(url, options) {
  const res = await fetch(url, options);
  let body = null;
  try {
    body = await res.json();
  } catch (e) {
    body = null;
  }
  return { res, body };
}

function detailOf(body, fallback) {
  return body && body.detail ? body.detail : fallback;
}

function showFieldError(el, message) {
  el.textContent = message;
  el.hidden = false;
}

function clearFieldError(el) {
  el.hidden = true;
  el.textContent = "";
}

/* ---------- Toasts ---------- */

function toast(message, type = "info", timeout = 4000) {
  const el = document.createElement("div");
  el.className = `toast ${type}`;
  el.innerHTML = `<span></span>`;
  el.firstChild.textContent = message;

  const close = document.createElement("button");
  close.className = "toast-close";
  close.setAttribute("aria-label", "Dismiss");
  close.textContent = "\u00d7";
  close.addEventListener("click", () => el.remove());
  el.appendChild(close);

  els.toasts.appendChild(el);
  if (timeout > 0) setTimeout(() => el.remove(), timeout);
}

/* ---------- Steps ---------- */

function setStep(active) {
  els.steps.forEach((step) => {
    const n = Number(step.dataset.step);
    step.classList.toggle("active", n === active);
    step.classList.toggle("done", n < active);
  });
}

/* ---------- Days ---------- */

async function loadDays() {
  const { res, body } = await api("/api/days");
  if (!res.ok) {
    els.daysGrid.innerHTML = "";
    toast(detailOf(body, "Failed to load available days"), "error");
    return;
  }
  state.days = body.days;
  renderDays();
}

function renderDays() {
  els.daysGrid.innerHTML = "";
  for (const day of state.days) {
    const f = formatDate(day.date);
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "day-card";
    btn.dataset.date = day.date;
    btn.disabled = day.available_slots === 0;
    btn.setAttribute("aria-pressed", "false");

    const weekday = document.createElement("span");
    weekday.className = "weekday";
    weekday.textContent = f.weekday;

    const daynum = document.createElement("span");
    daynum.className = "daynum";
    daynum.textContent = f.day;

    const month = document.createElement("span");
    month.className = "month";
    month.textContent = f.month;

    const count = document.createElement("span");
    count.className = "count";
    count.textContent = day.available_slots === 0
      ? "Fully booked"
      : `${day.available_slots} slot${day.available_slots === 1 ? "" : "s"} left`;

    btn.append(weekday, daynum, month, count);
    btn.addEventListener("click", () => selectDay(btn));
    els.daysGrid.appendChild(btn);
  }
}

async function selectDay(card) {
  if (card.disabled || card.dataset.date === state.selectedDate) return;

  els.daysGrid.querySelectorAll(".day-card").forEach((c) => {
    c.classList.remove("selected");
    c.setAttribute("aria-pressed", "false");
  });

  state.selectedDate = card.dataset.date;
  state.selectedTime = null;
  card.classList.add("selected");
  card.setAttribute("aria-pressed", "true");

  setStep(2);
  els.detailsBlock.hidden = true;
  els.resetFlow.hidden = false;

  const f = formatDate(state.selectedDate);
  els.daySummary.textContent = `Showing free times for ${f.full}.`;

  const { res, body } = await api(`/api/days/${state.selectedDate}/slots`);
  els.slotsBlock.hidden = false;
  els.slotsGrid.innerHTML = "";
  if (!res.ok) {
    toast(detailOf(body, "Failed to load time slots"), "error");
    return;
  }
  renderSlots(body.slots);
}

function renderSlots(slots) {
  els.slotsGrid.innerHTML = "";
  for (const slot of slots) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "slot-btn";
    btn.textContent = slot;
    btn.dataset.time = slot;
    btn.setAttribute("aria-pressed", "false");
    btn.addEventListener("click", () => selectSlot(btn));
    els.slotsGrid.appendChild(btn);
  }
}

function selectSlot(btn) {
  els.slotsGrid.querySelectorAll(".slot-btn").forEach((b) => {
    b.classList.remove("selected");
    b.setAttribute("aria-pressed", "false");
  });
  state.selectedTime = btn.dataset.time;
  btn.classList.add("selected");
  btn.setAttribute("aria-pressed", "true");
  setStep(3);
  els.detailsBlock.hidden = false;
  els.bookSummary.textContent = `Booking ${formatTime(state.selectedTime)} on ${formatDate(state.selectedDate).full}.`;
  els.bookName.focus();
}

function formatTime(time) {
  const [h, m] = time.split(":").map(Number);
  const ampm = h >= 12 ? "PM" : "AM";
  const hour = h % 12 === 0 ? 12 : h % 12;
  return `${hour}:${String(m).padStart(2, "0")} ${ampm}`;
}

function resetFlow() {
  state.selectedDate = null;
  state.selectedTime = null;
  state.pendingReschedule = null;
  els.slotsBlock.hidden = true;
  els.detailsBlock.hidden = true;
  els.resetFlow.hidden = true;
  els.bookForm.reset();
  els.daysGrid.querySelectorAll(".day-card").forEach((c) => {
    c.classList.remove("selected");
    c.setAttribute("aria-pressed", "false");
  });
  els.slotsGrid.innerHTML = "";
  setStep(1);
}

/* ---------- Booking ---------- */

els.bookForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const name = els.bookName.value;
  clearFieldError(els.bookError);
  if (!name.trim()) {
    showFieldError(els.bookError, "Enter your name");
    return;
  }
  if (!state.selectedDate || !state.selectedTime) {
    showFieldError(els.bookError, "Pick a day and a time first");
    return;
  }

  const payload = { name, date: state.selectedDate, time: state.selectedTime };
  const opts = {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  };

  const btn = els.bookForm.querySelector("button[type=submit]");
  btn.disabled = true;

  const { res, body } = await api("/api/book", opts);
  btn.disabled = false;

  if (res.status === 409 && body && body.reschedule_required) {
    openRescheduleModal(body.existing);
    return;
  }

  if (res.ok) {
    toast(body.message || "Appointment booked", "success");
    await loadDays();
    resetFlow();
  } else {
    toast(detailOf(body, "Booking failed"), "error");
  }
});

/* ---------- Reschedule confirmation ---------- */

function openRescheduleModal(existing) {
  state.pendingReschedule = existing;
  els.modalExisting.textContent = `${formatDate(existing.date).full} at ${formatTime(existing.time)}`;
  els.modalNew.textContent = `${formatDate(state.selectedDate).full} at ${formatTime(state.selectedTime)}`;
  els.modal.hidden = false;
  els.modalConfirm.focus();
}

function closeRescheduleModal() {
  els.modal.hidden = true;
  state.pendingReschedule = null;
}

els.modalCancel.addEventListener("click", closeRescheduleModal);

els.modal.addEventListener("click", (e) => {
  if (e.target === els.modal) closeRescheduleModal();
});

els.modalConfirm.addEventListener("click", async () => {
  const name = els.bookName.value;
  const payload = { name, date: state.selectedDate, time: state.selectedTime };
  const opts = {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  };

  els.modalConfirm.disabled = true;
  const { res, body } = await api("/api/reschedule", opts);
  els.modalConfirm.disabled = false;
  closeRescheduleModal();

  if (res.ok) {
    toast(body.message || "Appointment rescheduled", "success");
    await loadDays();
    resetFlow();
  } else {
    toast(detailOf(body, "Reschedule failed"), "error");
  }
});

/* ---------- Check ---------- */

els.checkForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const name = els.checkName.value;
  clearFieldError(els.checkError);
  els.checkResult.innerHTML = "";
  if (!name.trim()) {
    showFieldError(els.checkError, "Enter your name");
    return;
  }

  const { res, body } = await api(`/api/appointments/${encodeURIComponent(name)}`);

  if (res.ok && body.appointment) {
    const a = body.appointment;
    const f = formatDate(a.date);
    els.checkResult.innerHTML = "";
    const card = document.createElement("div");
    card.className = "result-card success";

    const title = document.createElement("p");
    title.className = "result-title";
    title.textContent = `Appointment for ${a.name}`;

    const detail = document.createElement("div");
    detail.className = "appointment-detail";

    const dateBadge = document.createElement("span");
    dateBadge.className = "date-badge";
    dateBadge.textContent = `${f.weekday}, ${f.month} ${f.day}`;

    const timeText = document.createElement("span");
    timeText.textContent = `at ${formatTime(a.time)}`;

    detail.append(dateBadge, timeText);
    card.append(title, detail);
    els.checkResult.appendChild(card);
  } else {
    els.checkResult.innerHTML = "";
    const card = document.createElement("div");
    card.className = "result-card error";
    card.textContent = detailOf(body, "No appointment found for this name");
    els.checkResult.appendChild(card);
  }
});

/* ---------- Cancel ---------- */

els.cancelForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const name = els.cancelName.value;
  clearFieldError(els.cancelError);
  els.cancelResult.innerHTML = "";
  if (!name.trim()) {
    showFieldError(els.cancelError, "Enter your name");
    return;
  }
  openCancelModal(name);
});

function openCancelModal(name) {
  els.cancelModalName.textContent = name;
  els.cancelModal.hidden = false;
  els.cancelModalConfirm.focus();
}

function closeCancelModal() {
  els.cancelModal.hidden = true;
}

els.cancelModalCancel.addEventListener("click", closeCancelModal);

els.cancelModal.addEventListener("click", (e) => {
  if (e.target === els.cancelModal) closeCancelModal();
});

els.cancelModalConfirm.addEventListener("click", async () => {
  const name = els.cancelModalName.textContent;
  els.cancelModalConfirm.disabled = true;
  const { res, body } = await api("/api/cancel", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name }),
  });
  els.cancelModalConfirm.disabled = false;
  closeCancelModal();

  if (res.ok) {
    toast(body.message || "Appointment cancelled", "success");
    els.cancelResult.innerHTML = "";
    const card = document.createElement("div");
    card.className = "result-card success";
    card.textContent = body.message || "Appointment cancelled";
    els.cancelResult.appendChild(card);
  } else {
    toast(detailOf(body, "Cancel failed"), "error");
    els.cancelResult.innerHTML = "";
    const card = document.createElement("div");
    card.className = "result-card error";
    card.textContent = detailOf(body, "Cancel failed");
    els.cancelResult.appendChild(card);
  }
});

/* ---------- Init ---------- */

els.resetFlow.addEventListener("click", resetFlow);
setStep(1);
loadDays();

els.bookName.addEventListener("input", () => clearFieldError(els.bookError));
els.checkName.addEventListener("input", () => clearFieldError(els.checkError));
els.cancelName.addEventListener("input", () => clearFieldError(els.cancelError));