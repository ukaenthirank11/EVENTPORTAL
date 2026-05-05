const portalData = window.portalData;

function ready(callback) {
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", callback);
    return;
  }

  callback();
}

ready(() => {
  initRoleSwitch();
  initCalendar();
});

function initRoleSwitch() {
  const roleInput = document.getElementById("roleInput");
  const switches = document.querySelectorAll("[data-role-switch]");

  if (!roleInput || switches.length === 0) {
    return;
  }

  switches.forEach((button) => {
    button.addEventListener("click", () => {
      const role = button.getAttribute("data-role-switch") || "student";
      roleInput.value = role;
      switches.forEach((item) => {
        item.classList.toggle("is-active", item === button);
      });
    });
  });
}

function initCalendar() {
  const dates = document.getElementById("calendar-dates");
  const monthYear = document.getElementById("month-year");
  const previousButton = document.getElementById("prevMonthBtn");
  const nextButton = document.getElementById("nextMonthBtn");
  const modal = document.getElementById("event-modal");
  const modalTitle = document.getElementById("modal-title");
  const modalBody = document.getElementById("modal-body");

  if (!portalData || !dates || !monthYear || !modal || !modalTitle || !modalBody) {
    return;
  }

  const today = new Date(`${portalData.today}T00:00:00`);
  const current = new Date(today);
  const events = portalData.events || [];

  previousButton?.addEventListener("click", () => {
    current.setMonth(current.getMonth() - 1);
    loadCalendar();
  });

  nextButton?.addEventListener("click", () => {
    current.setMonth(current.getMonth() + 1);
    loadCalendar();
  });

  document.querySelectorAll("[data-modal-close]").forEach((button) => {
    button.addEventListener("click", closeModal);
  });

  loadCalendar();

  function loadCalendar() {
    dates.innerHTML = "";
    monthYear.textContent = current.toLocaleString("default", {
      month: "long",
      year: "numeric",
    });

    const firstDayIndex = new Date(current.getFullYear(), current.getMonth(), 1).getDay();
    const daysInMonth = new Date(current.getFullYear(), current.getMonth() + 1, 0).getDate();

    for (let index = 0; index < firstDayIndex; index += 1) {
      const emptyCell = document.createElement("div");
      emptyCell.className = "calendar-day is-empty";
      dates.appendChild(emptyCell);
    }

    for (let day = 1; day <= daysInMonth; day += 1) {
      const dateValue = formatDate(current.getFullYear(), current.getMonth() + 1, day);
      const dayEvents = events.filter((event) => event.date === dateValue);
      const cell = document.createElement("button");
      cell.type = "button";
      cell.className = "calendar-day";
      cell.setAttribute("aria-label", `${day} ${monthYear.textContent}`);

      if (dateValue === portalData.today) {
        cell.classList.add("is-today");
      }

      if (dayEvents.length > 0) {
        cell.classList.add("event-day");
        cell.addEventListener("click", () => showEvents(dateValue, dayEvents));
      }

      const dayNumber = document.createElement("span");
      dayNumber.className = "day-number";
      dayNumber.textContent = day;
      cell.appendChild(dayNumber);

      if (dayEvents.length > 0) {
        const count = document.createElement("span");
        count.className = "event-count";
        count.textContent = dayEvents.length;
        cell.appendChild(count);
      }

      dates.appendChild(cell);
    }
  }

  function showEvents(dateValue, dayEvents) {
    const label = new Date(`${dateValue}T00:00:00`).toLocaleDateString("en-US", {
      weekday: "long",
      month: "long",
      day: "numeric",
      year: "numeric",
    });

    modalTitle.textContent = label;
    modalBody.innerHTML = dayEvents.map(renderEvent).join("");
    modal.hidden = false;
    document.body.classList.add("modal-open");
  }

  function closeModal() {
    modal.hidden = true;
    document.body.classList.remove("modal-open");
  }
}

function renderEvent(event) {
  const details = [
    formatEventTime(event.time),
    event.location,
    event.organizer,
  ].filter(Boolean);

  return `
    <article class="event-item">
      <h3>${escapeHtml(event.title)}</h3>
      ${details.length ? `<p>${details.map(escapeHtml).join(" | ")}</p>` : ""}
      ${event.description ? `<p>${escapeHtml(event.description)}</p>` : ""}
      ${event.registrationLink ? `<p><a href="${escapeAttribute(event.registrationLink)}" target="_blank" rel="noreferrer">Open link</a></p>` : ""}
    </article>
  `;
}

function formatDate(year, month, day) {
  return `${year}-${String(month).padStart(2, "0")}-${String(day).padStart(2, "0")}`;
}

function formatEventTime(value) {
  if (!value || !String(value).includes(":")) {
    return "";
  }

  const [hourText, minuteText] = String(value).split(":");
  let hour = Number(hourText);
  const minute = Number(minuteText);

  if (Number.isNaN(hour) || Number.isNaN(minute)) {
    return "";
  }

  const period = hour >= 12 ? "PM" : "AM";
  hour = hour % 12 || 12;
  return `${String(hour).padStart(2, "0")}:${String(minute).padStart(2, "0")} ${period}`;
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function escapeAttribute(value) {
  return escapeHtml(value);
}
