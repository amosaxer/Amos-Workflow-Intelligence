document.addEventListener("DOMContentLoaded", () => {
  const root = document.documentElement;
  const toggle = document.getElementById("themeToggle");
  const storedTheme = localStorage.getItem("amos-theme");
  if (storedTheme === "light") root.dataset.theme = "light";
  if (toggle) {
    toggle.textContent = root.dataset.theme === "light" ? "☾" : "☼";
    toggle.addEventListener("click", () => {
      root.dataset.theme = root.dataset.theme === "light" ? "dark" : "light";
      localStorage.setItem("amos-theme", root.dataset.theme);
      toggle.textContent = root.dataset.theme === "light" ? "☾" : "☼";
      window.dispatchEvent(new Event("amos-theme-change"));
    });
  }
  const menuToggle = document.getElementById("menuToggle");
  const sidebar = document.getElementById("sidebar");
  if (menuToggle && sidebar) menuToggle.addEventListener("click", () => sidebar.classList.toggle("open"));

  document.querySelectorAll("form[data-confirm]").forEach((form) => {
    form.addEventListener("submit", (event) => {
      if (!window.confirm(form.dataset.confirm)) event.preventDefault();
    });
  });

  const search = document.getElementById("taskSearch");
  const category = document.getElementById("categoryFilter");
  const rows = [...document.querySelectorAll("#taskTable tbody tr")];
  const noResults = document.getElementById("noResults");
  const count = document.getElementById("taskCount");
  const filterTasks = () => {
    const term = search?.value.trim().toLowerCase() || "";
    const categoryValue = category?.value || "";
    let visible = 0;
    rows.forEach((row) => {
      const match = row.dataset.search.includes(term) && (!categoryValue || row.dataset.category === categoryValue);
      row.hidden = !match;
      if (match) visible += 1;
    });
    if (noResults) noResults.hidden = visible !== 0;
    if (count) count.textContent = `${visible} ${visible === 1 ? "task" : "tasks"}`;
  };
  search?.addEventListener("input", filterTasks);
  category?.addEventListener("change", filterTasks);
});
