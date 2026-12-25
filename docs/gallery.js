(() => {
  const clip = document.querySelector("#clip");
  const buttons = [...document.querySelectorAll("[data-sample]")];
  const steps = document.querySelector("#steps");
  const link = document.querySelector("#sample-link");
  const ko = document.documentElement.lang === "ko";
  const suffix = ko ? "" : ".en";
  let pending;
  let media;

  async function show(button) {
    pending?.abort();
    pending = new AbortController();
    const folder = "examples/" + button.dataset.sample + "/";
    buttons.forEach(b => b.setAttribute("aria-pressed", b === button));
    clip.pause();
    clip.ontimeupdate = null;
    clip.poster = folder + "assets/0001.webp";
    clip.removeAttribute("src");
    clip.load();
    if (media) URL.revokeObjectURL(media);
    const track = document.createElement("track");
    Object.assign(track, {kind:"captions", srclang:"en", label:"English", src:folder + "talk.vtt"});
    clip.replaceChildren(track);
    steps.replaceChildren();
    link.href = folder + "index" + suffix + ".html";
    const heading = document.querySelector("#sample-title");
    heading.textContent = "";
    try {
      // Each fixture is under 250 KB. Blob playback also supports servers without byte ranges.
      const { signal } = pending;
      const [data, video] = await Promise.all([
        fetch(folder + "chapters" + suffix + ".json", {signal}),
        fetch(folder + "talk.mp4", {signal})
      ]);
      if (!data.ok || !video.ok) throw new Error("Missing example");
      const [{ title, chapters }, file] = await Promise.all([data.json(), video.blob()]);
      if (signal.aborted) return;
      media = URL.createObjectURL(file);
      clip.src = media;
      heading.textContent = title;
      for (const chapter of chapters) {
        const step = document.createElement("button");
        const time = document.createElement("time");
        time.textContent = clock(chapter.start);
        step.append(time, chapter.points[0]);
        step.onclick = () => {
          clip.currentTime = chapter.start + 0.1;
          clip.play().catch(() => clip.focus());
        };
        steps.append(step);
      }
      clip.ontimeupdate = () => {
        const active = chapters.findLastIndex(c => c.start <= clip.currentTime);
        Array.from(steps.children).forEach((b, i) => b.setAttribute("aria-current", i === active));
      };
      clip.ontimeupdate();
    } catch (error) {
      if (error.name !== "AbortError") heading.textContent = ko ? "전체 노트를 열어 보세요." : "Open the full notes below.";
    }
  }
  buttons.forEach(button => button.onclick = () => show(button));
  show(buttons[0]);
})();
