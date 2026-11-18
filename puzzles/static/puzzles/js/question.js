// Elements and data from the page
const quiz = document.getElementById("quiz");
const options = document.querySelectorAll(".option");
const message = document.getElementById("message");
const explanation = document.getElementById("explanation");
const submitBtn = document.getElementById("submit-btn");
const nextBtn = document.getElementById("next-btn");

let selected = null; // index of the option the player picked

// ---------- choosing an option ----------

options.forEach((option) => {
  option.addEventListener("click", () => {
    if (option.disabled) return;
    options.forEach((o) => o.classList.remove("selected"));
    option.classList.add("selected");
    selected = Number(option.dataset.index);
    message.textContent = "";
  });
});

// ---------- submit ----------

submitBtn.addEventListener("click", async () => {
  if (selected === null) {
    message.textContent = "Please choose an option first.";
    message.className = "message error";
    return;
  }

  const response = await fetch(quiz.dataset.checkUrl, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-CSRFToken": quiz.dataset.csrf },
    body: JSON.stringify({ selected }),
  });
  const result = await response.json();
  const chosen = options[selected];

  if (result.correct) {
    chosen.classList.remove("selected");
    chosen.classList.add("correct");
    options.forEach((o) => (o.disabled = true));
    submitBtn.classList.add("hidden");

    message.textContent = "Correct! " + "⭐".repeat(result.stars);
    message.className = "message success";
    explanation.textContent = result.explanation;
    explanation.classList.remove("hidden");

    // next question, or back to the category after the last one
    if (!quiz.dataset.nextUrl) nextBtn.textContent = "Back to the category";
    nextBtn.classList.remove("hidden");
    nextBtn.onclick = () => (window.location.href = quiz.dataset.nextUrl || quiz.dataset.backUrl);
  } else {
    // mark the wrong option and let the player try another one
    chosen.classList.remove("selected");
    chosen.classList.add("wrong");
    chosen.disabled = true;
    selected = null;
    message.textContent = "Not quite. Try another option.";
    message.className = "message error";
  }
});