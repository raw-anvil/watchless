(() => {
  const nav = document.querySelector("nav");
  const links = [...nav.querySelectorAll("a")];
  const sections = [...document.querySelectorAll("section")];
  const search = nav.querySelector("input");
  const count = nav.querySelector("output");
  const text = sections.map(section => section.textContent.toLowerCase());
  let visible = sections;
  let current;
  function follow() {
    const active = visible.findLast(s => s.getBoundingClientRect().top <= 80) || visible[0];
    if (active === current) return;
    current = active;
    nav.querySelector("[aria-current]")?.removeAttribute("aria-current");
    if (!current) return;
    const link = links[sections.indexOf(current)];
    link.setAttribute("aria-current", "location");
    const y = link.getBoundingClientRect().top - nav.getBoundingClientRect().top;
    if (y < search.offsetHeight || y + link.offsetHeight > nav.clientHeight)
      nav.scrollTop += y - nav.clientHeight / 2;
  }
  function filter() {
    const term = search.value.trim().toLowerCase();
    visible = sections.filter((section, i) => {
      const show = !term || text[i].includes(term);
      section.hidden = links[i].hidden = !show;
      const transcript = section.querySelector("details");
      if (transcript) transcript.open = !!term && transcript.textContent.toLowerCase().includes(term);
      return show;
    });
    count.textContent = visible.length + " / " + sections.length;
    follow();
  }
  search.parentElement.hidden = false;
  search.addEventListener("input", filter);
  document.querySelector("header").addEventListener("click", e => {
    if (e.target.closest("a") && search.value) { search.value = ""; filter(); }
  });
  document.addEventListener("keydown", e => {
    if (e.ctrlKey || e.metaKey || e.altKey || e.isComposing) return;
    if (e.key === "Escape") {
      const zoom = document.querySelector("figure input:checked");
      if (zoom) zoom.checked = false;
      else { const target = current; search.value = ""; filter(); search.blur(); target?.scrollIntoView(); follow(); }
      return;
    }
    if (e.target === search) {
      if (e.key === "Enter" && visible.length) { search.blur(); location.hash = visible[0].id; }
      return;
    }
    if (e.key === "/") { e.preventDefault(); search.focus(); return; }
    if (!["j", "k"].includes(e.key)) return;
    const next = visible[visible.indexOf(current) + (e.key === "j" ? 1 : -1)];
    if (next) location.hash = next.id;
  });
  window.addEventListener("scroll", follow, {passive:true});
  window.addEventListener("load", follow);
  filter();
})();
