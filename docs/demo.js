const korean = new URLSearchParams(location.search).get("lang") === "ko";
const video = document.querySelector("video:not(#clip)");
const folder = video ? "examples/queue" : "examples/d2-go";
const suffix = korean ? "" : ".en";
const list = document.querySelector("#chapters");
const notes = document.querySelector("#notes");
const share = document.querySelector("#share");
const clock = seconds => new Date(seconds * 1000).toISOString().slice(14, 19);

notes.href = document.querySelector("#download").href = folder + "/index" + suffix + ".html";
if (korean) {
  document.documentElement.lang = "ko";
  for (const link of document.querySelectorAll("[data-ko-href]")) link.href = link.dataset.koHref;
  document.title = video ? "Watchless · 영상으로 보는 요약 노트" : "Watchless · Codex와 Claude Code로 만드는 영상 노트";
  for (const item of document.querySelectorAll("[data-ko]")) item.textContent = item.dataset.ko;
  document.querySelector("#install").href = "https://github.com/raw-anvil/watchless/blob/main/README.ko.md#설치";
  if (!video) document.querySelector("#short").href = "queue.html?lang=ko";
}
const language = document.querySelector("#language");
if (korean) Object.assign(language, { textContent: "English", lang: "en", href: location.pathname });

function mark(index) {
  Array.from(list.children).forEach((button, i) => button.setAttribute("aria-current", i === index));
}

function showTalk(chapters, meta) {
  const source = new URL(meta.source);
  const screen = document.querySelector("#screen");
  const picker = document.querySelector("#picker");
  document.querySelector("#count").textContent = chapters.length + (korean ? "개 주제" : " chapters");
  const initial = Math.max(0, chapters.findIndex(chapter => chapter.insight && chapter.highlight));
  function select() {
    const requested = Number(location.hash.slice(2)) - 1;
    const index = chapters[requested] ? requested : initial;
    const chapter = chapters[index];
    const analysis = document.querySelector("#analysis");
    analysis.hidden = !chapter.insight;
    analysis.querySelector("p").textContent = chapter.insight || "";
    const frame = meta.frames.find(item => item.id === chapter.frame);
    mark(index);
    picker.selectedIndex = index;
    document.querySelector("#current").textContent = chapter.title;
    const active = list.children[index];
    const top = active.getBoundingClientRect().top - list.getBoundingClientRect().top;
    if (top < 0 || top + active.offsetHeight > list.clientHeight) {
      list.scrollTop += top - list.clientHeight / 2 + active.offsetHeight / 2;
    }
    language.href = (korean ? "./" : "?lang=ko") + location.hash;
    document.querySelector("#chapter").href = notes.href + "#c" + (index + 1);
    source.searchParams.set("t", chapter.start + "s");
    document.querySelector("#original").href = source.href;
    document.querySelector("#points").replaceChildren(...chapter.points.map(text => {
      const li = document.createElement("li");
      li.textContent = text;
      return li;
    }));
    const poster = document.createElement("button");
    const picture = document.createElement("img");
    picture.src = folder + "/" + frame.file;
    picture.alt = chapter.caption;
    const play = document.createElement("span");
    play.textContent = "▶ " + clock(chapter.start) + (korean ? "부터 재생" : " · Play talk");
    poster.append(picture, play);
    poster.onclick = () => {
      const player = document.createElement("iframe");
      player.title = chapter.title;
      player.allow = "autoplay; fullscreen; picture-in-picture";
      player.referrerPolicy = "strict-origin-when-cross-origin";
      player.src = "https://www.youtube-nocookie.com/embed/" + source.searchParams.get("v") +
        "?autoplay=1&start=" + chapter.start;
      screen.replaceChildren(player);
    };
    screen.replaceChildren(poster);
  }
  Array.from(list.children).forEach((button, i) => {
    picker.add(new Option(clock(chapters[i].start) + " · " + chapters[i].title, i));
    button.onclick = () => {
      history.replaceState(null, "", "#c" + (i + 1));
      select();
      share.textContent = korean ? "데모 링크 복사" : "Copy demo link";
    };
  });
  picker.onchange = () => list.children[picker.selectedIndex].click();
  window.addEventListener("hashchange", () => { if (location.hash.startsWith("#c") && location.hash !== "#compare") select(); });
  select();
  if (/^#c[0-9]+$/.test(location.hash)) {
    document.querySelector("#demo").scrollIntoView();
  }
}

async function read(name) {
  const response = await fetch(folder + "/" + name + ".json");
  if (!response.ok) throw new Error(response.statusText);
  return response.json();
}

async function loadChapters() {
  const { chapters } = await read("chapters" + suffix);
  for (const chapter of chapters) {
    const button = document.createElement("button");
    const time = document.createElement("time");
    time.textContent = clock(chapter.start);
    const title = document.createElement("b");
    title.textContent = chapter.title;
    button.append(time, title);
    if (video) {
      const detail = document.createElement("span");
      detail.textContent = chapter.highlight || chapter.points.at(-1);
      button.append(detail);
      button.onclick = () => {
        video.currentTime = chapter.start;
        video.play().catch(() => video.focus());
      };
    }
    list.append(button);
  }
  if (!video) return showTalk(chapters, await read("evidence"));
  function sync() {
    mark(chapters.findLastIndex(chapter => chapter.start <= video.currentTime));
  }
  video.addEventListener("timeupdate", sync);
  sync();
}

loadChapters().catch(() => {
  list.textContent = korean ? "아래에서 전체 HTML을 열어 보세요." : "Open the full HTML below.";
});
async function copyText(button, text) {
  try {
    await navigator.clipboard.writeText(text);
    button.textContent = korean ? "복사 완료" : "Copied";
  } catch {
    window.prompt(button.textContent, text);
  }
}
share.onclick = () => copyText(share, location.href);
if (!video) {
  const copy = document.querySelector("#copy");
  copy.onclick = () => copyText(copy, document.querySelector("#command").textContent);
}
