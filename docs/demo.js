const korean = new URLSearchParams(location.search).get("lang") === "ko";
const video = document.querySelector("video");
const list = document.querySelector("#chapters");
const notes = document.querySelector("#notes");
const share = document.querySelector("#share");

if (korean) {
  document.documentElement.lang = "ko";
  document.title = "Watchless · 영상으로 보는 요약 노트";
  for (const item of document.querySelectorAll("[data-ko]")) item.textContent = item.dataset.ko;
  Object.assign(document.querySelector("#language"), { textContent: "English", href: "./", lang: "en" });
  notes.href = document.querySelector("#download").href = "examples/queue/index.html";
  document.querySelector("#install").href = "https://github.com/raw-anvil/watchless/blob/main/README.ko.md#설치";
}

async function loadChapters() {
  const response = await fetch(korean ? "examples/queue/chapters.json" : "examples/queue/chapters.en.json");
  if (!response.ok) throw new Error(response.statusText);
  const { chapters } = await response.json();
  for (const chapter of chapters) {
    const button = document.createElement("button");
    const time = document.createElement("time");
    time.textContent = new Date(chapter.start * 1000).toISOString().slice(14, 19);
    const title = document.createElement("b");
    title.textContent = chapter.title;
    const detail = document.createElement("span");
    detail.textContent = chapter.highlight || chapter.summary || chapter.points.at(-1);
    button.append(time, title, detail);
    button.onclick = () => {
      video.currentTime = chapter.start;
      sync();
      video.play().catch(() => video.focus());
    };
    list.append(button);
  }
  function sync() {
    const active = chapters.findLastIndex(chapter => chapter.start <= video.currentTime);
    Array.from(list.children).forEach((button, i) => button.setAttribute("aria-current", i === active));
  }
  video.addEventListener("timeupdate", sync);
  sync();
}

loadChapters().catch(() => list.textContent = korean ? "아래에서 전체 HTML을 열어 보세요." : "Open the full HTML below.");
share.onclick = async () => {
  try {
    await navigator.clipboard.writeText(location.href);
    share.textContent = korean ? "복사 완료" : "Link copied";
  } catch {
    window.prompt(korean ? "데모 링크" : "Demo link", location.href);
  }
};
