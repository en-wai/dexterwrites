const filters = document.querySelector("[data-filters]");
if (filters) {
  const entries = [...document.querySelectorAll("[data-topic]")];
  const buttons = [...filters.querySelectorAll("button")];
  const count = document.querySelector("[data-count]");
  filters.hidden = false;
  filters.addEventListener("click", event => {
    const pressed = event.target.closest("button");
    if (!pressed || !filters.contains(pressed)) return;
    for (const button of buttons) button.setAttribute("aria-pressed", String(button === pressed));
    let visible = 0;
    for (const article of entries) {
      article.hidden = pressed.value !== "all" && article.dataset.topic !== pressed.value;
      if (!article.hidden) visible++;
    }
    count.textContent = visible === 1 ? "1 article shown." : `${visible} articles shown.`;
  });
}
