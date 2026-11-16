// Elements and data from the page
const game = document.getElementById("game");
const pool = document.getElementById("pool");
const seats = document.querySelectorAll(".seat");
const message = document.getElementById("message");
const overlay = document.getElementById("win-overlay");

let dragged = null;      // the chip currently being dragged
let wrongAttempts = 0;   // used to calculate stars

// ---------- drag and drop ----------

document.querySelectorAll(".chip").forEach((chip) => {
  chip.addEventListener("dragstart", () => {
    dragged = chip;
    chip.classList.add("dragging");
  });
  chip.addEventListener("dragend", () => {
    chip.classList.remove("dragging");
    dragged = null;
  });
});

// each seat and the pool accept drops
[...seats, pool].forEach((zone) => {
  zone.addEventListener("dragover", (e) => {
    e.preventDefault(); // required to allow dropping
    zone.classList.add("over");
  });
  zone.addEventListener("dragleave", () => zone.classList.remove("over"));
  zone.addEventListener("drop", (e) => {
    e.preventDefault();
    zone.classList.remove("over");
    if (!dragged) return;

    const source = dragged.parentElement;

    // dropping on a seat that already has a chip: swap the two chips
    if (zone.classList.contains("seat") && zone.firstElementChild && zone.firstElementChild !== dragged) {
      source.appendChild(zone.firstElementChild);
    }
    zone.appendChild(dragged);
    clearFeedback();
  });
});

// ---------- helpers ----------

function getArrangement() {
  // read the names from the seats, left to right
  return [...seats].map((seat) => (seat.firstElementChild ? seat.firstElementChild.dataset.name : null));
}

function clearFeedback() {
  message.textContent = "";
  message.className = "message";
  document.querySelectorAll(".clues li").forEach((li) => li.classList.remove("failed"));
}

// ---------- reset ----------

document.getElementById("reset-btn").addEventListener("click", () => {
  document.querySelectorAll(".chip").forEach((chip) => pool.appendChild(chip));
  clearFeedback();
});

// ---------- submit ----------

document.getElementById("submit-btn").addEventListener("click", async () => {
  const arrangement = getArrangement();

  // every seat must be filled
  if (arrangement.includes(null)) {
    message.textContent = "Please fill every seat first.";
    message.className = "message error";
    return;
  }

  const response = await fetch(game.dataset.checkUrl, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-CSRFToken": game.dataset.csrf },
    body: JSON.stringify({ arrangement }),
  });
  const result = await response.json();

  if (result.correct) {
    showWin();
  } else {
    wrongAttempts += 1;
    showWrong(result.failed_clue_ids);
  }
});

function showWrong(failedIds) {
  message.textContent = "Not quite. Check the red clues and try again.";
  message.className = "message error";

  // highlight the clues that are not satisfied
  document.querySelectorAll(".clues li").forEach((li) => {
    li.classList.toggle("failed", failedIds.includes(Number(li.dataset.clueId)));
  });

  // shake the seats
  const seatsBox = document.getElementById("seats");
  seatsBox.classList.remove("shake");
  void seatsBox.offsetWidth; // restart the animation
  seatsBox.classList.add("shake");
}

function showWin() {
  // 3 stars for a first-try win, 2 for up to 2 mistakes, otherwise 1
  const stars = wrongAttempts === 0 ? 3 : wrongAttempts <= 2 ? 2 : 1;
  document.getElementById("stars").textContent = "⭐".repeat(stars) + "☆".repeat(3 - stars);
  document.getElementById("win-text").textContent =
    wrongAttempts === 0 ? "Solved on the first try!" : `Solved after ${wrongAttempts} wrong attempt(s).`;

  const nextBtn = document.getElementById("next-btn");
  if (game.dataset.nextUrl) {
    nextBtn.onclick = () => (window.location.href = game.dataset.nextUrl);
  } else {
    nextBtn.textContent = "Back to all puzzles";
    nextBtn.onclick = () => (window.location.href = game.dataset.homeUrl);
  }
  overlay.classList.remove("hidden");
}