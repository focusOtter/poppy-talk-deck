const stage = document.querySelector(".deck-stage");
const slides = Array.from(document.querySelectorAll(".slide"));
const dialog = document.querySelector("#speaker-notes");
const previous = document.querySelector("#prev");
const next = document.querySelector("#next");
const counter = document.querySelector("#counter");
let active = 0;

function fitStage() {
  const scale = Math.min(innerWidth / 1920, innerHeight / 1080);
  stage.style.transform = `translate(${(innerWidth - 1920 * scale) / 2}px, ${(innerHeight - 1080 * scale) / 2}px) scale(${scale})`;
}

function updateNotes() {
  const slide = slides[active];
  const notes = slide.querySelector(".notes");
  document.querySelector("#notes-title").textContent = slide.dataset.label;
  document.querySelector("#notes-time").textContent = notes.dataset.time;
  document.querySelector("#notes-copy").textContent = notes.content.textContent.trim();
}

function showSlide(index) {
  active = Math.max(0, Math.min(index, slides.length - 1));
  for (const [position, slide] of slides.entries()) {
    slide.classList.toggle("active", position === active);
    slide.inert = position !== active;
    slide.setAttribute("aria-hidden", String(position !== active));
  }
  counter.textContent = `${String(active + 1).padStart(2, "0")} / ${String(slides.length).padStart(2, "0")}`;
  previous.disabled = active === 0;
  next.disabled = active === slides.length - 1;
  if (dialog.open) updateNotes();
}

function syncHash() {
  const index = slides.findIndex((slide) => `#${slide.id}` === location.hash);
  showSlide(index === -1 ? 0 : index);
}

function goTo(index) {
  const slide = slides[index];
  if (!slide) return;
  history.pushState(null, "", `#${slide.id}`);
  showSlide(index);
}

function toggleNotes() {
  if (dialog.open) dialog.close();
  else {
    updateNotes();
    dialog.showModal();
  }
}

function renderClaims(element, claims) {
  const lines = Object.entries(claims);
  element.append("{\n");
  for (const [index, [key, value]] of lines.entries()) {
    const label = document.createElement("span");
    label.textContent = JSON.stringify(key);
    const data = document.createElement("span");
    data.className = "claim-value";
    data.textContent = Array.isArray(value)
      ? `[\n    ${value.map((part) => JSON.stringify(part)).join(",\n    ")}\n  ]`
      : JSON.stringify(value);
    element.append("  ", label, ": ", data, index < lines.length - 1 ? ",\n" : "\n");
  }
  element.append("}");
}

const { before, after, proof } = window.poppyClaimExcerpts;
renderClaims(document.querySelector("#before-claims"), before);
renderClaims(document.querySelector("#after-claims"), after);
document.querySelector("#proof-claims").textContent =
  `Poppy-Session · ${proof.alg} · ${proof.htm} ${new URL(proof.htu).pathname} · ath: ${proof.ath}`;

fitStage();
syncHash();
addEventListener("resize", fitStage);
addEventListener("hashchange", syncHash);
previous.addEventListener("click", () => goTo(active - 1));
next.addEventListener("click", () => goTo(active + 1));
document.querySelector("#close-notes").addEventListener("click", toggleNotes);

document.addEventListener("keydown", (event) => {
  if (event.metaKey || event.ctrlKey || event.altKey) return;
  const interactive = event.target.closest?.("a, button");
  if (["ArrowRight", "PageDown"].includes(event.key) || (event.key === " " && !interactive && !dialog.open)) {
    event.preventDefault();
    goTo(active + 1);
  } else if (["ArrowLeft", "PageUp"].includes(event.key)) {
    event.preventDefault();
    goTo(active - 1);
  } else if (event.key === "Home" || event.key === "End") {
    event.preventDefault();
    goTo(event.key === "Home" ? 0 : slides.length - 1);
  } else if (event.key.toLowerCase() === "n") {
    event.preventDefault();
    toggleNotes();
  } else if (event.key.toLowerCase() === "f" && !dialog.open) {
    event.preventDefault();
    const fullscreen = document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen();
    fullscreen.catch(() => {});
  }
});
