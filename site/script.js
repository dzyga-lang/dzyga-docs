const root = document.body.dataset.root;
const menu = document.getElementById("menu");
const menuButton = document.getElementById("menu-button");
const input = document.getElementById("search");
const results = document.getElementById("results");

document.getElementById("theme-button").onclick = () => {
  const theme = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  document.documentElement.dataset.theme = theme;
  localStorage.setItem("theme", theme);
};

function openMenu(open) {
  menu.classList.toggle("open", open);
  menuButton.setAttribute("aria-expanded", open);
}
menuButton.onclick = () => openMenu(!menu.classList.contains("open"));
menu.addEventListener("click", (event) => event.target.closest("a") && openMenu(false));

document.querySelectorAll(".copy").forEach((button) => {
  button.onclick = async () => {
    await navigator.clipboard.writeText(button.parentElement.querySelector("code").textContent);
    button.textContent = "Copied";
    setTimeout(() => (button.textContent = "Copy"), 1500);
  };
});

// Search: an exact name first, then the start of a name, then the middle. `Array#map` looks for a method of the type.
let active = 0;
function find(query) {
  const score = (row) => {
    const name = row.name.toLowerCase();
    const full = `${row.where}#${row.name}`.toLowerCase();
    if (name === query || full === query || name.split(", ").includes(query)) return 0;
    if (name.startsWith(query) || (query.includes("#") && full.startsWith(query))) return 1;
    return name.includes(query) ? 2 : 9;
  };
  return window.SEARCH.map((row) => [score(row), row])
    .filter(([rank]) => rank < 9)
    .sort(([a, x], [b, y]) => a - b || x.kind - y.kind)
    .slice(0, 20)
    .map(([, row]) => row);
}
function mark(index) {
  const links = [...results.querySelectorAll("a")];
  if (!links.length) return;
  active = (index + links.length) % links.length;
  links.forEach((link, i) => link.classList.toggle("active", i === active));
  links[active].scrollIntoView({ block: "nearest" });
}
function show() {
  const query = input.value.trim().toLowerCase();
  results.hidden = !query;
  results.replaceChildren();
  if (!query) return;
  for (const row of find(query)) {
    const link = document.createElement("a");
    link.href = root + row.url;
    link.textContent = row.kind === 0 ? `${row.where}#${row.name}` : row.name;
    const note = document.createElement("small");
    note.textContent = row.text || row.where;
    link.append(note);
    const item = document.createElement("li");
    item.append(link);
    results.append(item);
  }
  if (!results.children.length) {
    const item = document.createElement("li");
    item.className = "empty";
    item.textContent = "Nothing found";
    results.append(item);
  }
  mark(0);
}
function close() {
  input.value = "";
  show();
  input.blur();
}
input.oninput = show;
input.onkeydown = (event) => {
  if (event.key === "ArrowDown" || event.key === "ArrowUp") {
    event.preventDefault();
    mark(active + (event.key === "ArrowDown" ? 1 : -1));
  } else if (event.key === "Enter") {
    results.querySelector("a.active")?.click();
  } else if (event.key === "Escape") {
    close();
  }
};
results.addEventListener("click", (event) => event.target.closest("a") && close());
document.addEventListener("click", (event) => {
  if (!event.target.closest(".search")) results.hidden = true;
});
document.addEventListener("keydown", (event) => {
  if (event.key === "/" && document.activeElement !== input) {
    event.preventDefault();
    input.focus();
  }
});

// Marks on the right the section the reader has scrolled to.
const links = [...document.querySelectorAll("aside a")];
const titles = links.map((link) => document.getElementById(decodeURIComponent(link.hash.slice(1))));
function spy() {
  let current = 0;
  titles.forEach((title, i) => {
    if (title.getBoundingClientRect().top < 110) current = i;
  });
  links.forEach((link, i) => link.classList.toggle("active", i === current));
}
addEventListener("scroll", spy, { passive: true });
spy();
