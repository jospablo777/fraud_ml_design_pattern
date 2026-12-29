// The twenty cases of the introduction. In a wide screen they are in the margin, and they move when the reader
// arrives to the next paragraph. They repeat what the text and the next figure say, so a screen reader skips them,
// and a phone doesn't show them.

import { disc, draw, make } from "./drawing.js";

const SCENES = [
  ["Monday morning", "Twenty cases wait for the three analysts"],
  ["By hand", "18 closed at the end of the day, and 2 wait until Tuesday"],
  ["The model alone", "15 clear answers, and 5 that nobody trusts"],
  ["The pattern", "15 cases in less than a minute, and 5 hours of work"],
];

// Where a case waits: the tray has two rows of ten
const inTray = (i) => [18.5 + 23 * (i % 10), 18.5 + 23 * Math.floor(i / 10)];
// The day of the analysts: each one has six hours. The first three cases go to the first hour of each one
const inDay = (i) => [92 + 27 * Math.floor(i / 3), 118 + 72 * (i % 3)];

// What happens to each case in the four scenes: its look and its place
function lookOf(i, scene) {
  if (scene === 0) return ["waiting", inTray(i)];
  if (scene === 1) return i < 18 ? ["hour", inDay(i)] : ["waiting", inTray(i)];
  if (i < 15) return [i < 10 ? "approve" : "block", inTray(i)];
  return scene === 2 ? ["doubt", inTray(i)] : ["hour", inDay(i - 15)];
}

const margin = matchMedia("(min-width: 1024px)");

// Somebody can turn a tablet around, or make the window wider, after the page opens
export function startCases() {
  if (margin.matches) build();
  else margin.addEventListener("change", build, { once: true });
}

function build() {
  const first = document.querySelector("#introduction .first-letter");
  const paragraphs = [first];
  while (paragraphs.length < SCENES.length) paragraphs.push(paragraphs.at(-1).nextElementSibling);

  const cases = Array.from({ length: 20 }, (_, i) => {
    const doubt = draw("text", { y: 5 });
    doubt.textContent = "?";
    const element = draw("g", { class: "case" },
      draw("circle", { class: "back", r: 9 }), draw("circle", { class: "hole", r: 3 }),
      disc("approve", 9).lastChild, disc("wrong", 9).lastChild, doubt);
    element.style.transitionDelay = `${18 * i}ms`;
    return element;
  });
  const tray = draw("rect", { class: "tray", x: 1.5, y: 1.5, width: 241, height: 57, rx: 20 });
  const days = [0, 1, 2].flatMap((row) => [
    draw("image", { href: `figures/person-${row + 1}.svg`, x: 0, y: 84 + 72 * row, width: 66, height: 66 }),
    draw("rect", { class: "day", x: 74, y: 101 + 72 * row, width: 168.5, height: 34, rx: 17 }),
  ]);
  const holes = [...Array(20).keys()].map(inTray).concat([...Array(18).keys()].map(inDay));
  const title = make("p", { class: "title" });
  const words = make("p");
  const stage = make("div", { class: "stage", "aria-hidden": "true" }, make("div", {}, title, words,
    draw("svg", { viewBox: "0 0 244 296" }, tray, ...days,
      ...holes.map(([cx, cy]) => draw("circle", { class: "empty", cx, cy, r: 3 })), ...cases)));

  // With the paragraphs and the drawing in one box, the drawing leaves the screen with the last paragraph
  const story = make("div", { class: "story" });
  first.before(story);
  story.append(...paragraphs, stage);

  function show(scene) {
    [title.textContent, words.textContent] = SCENES[scene];
    stage.dataset.scene = scene;
    cases.forEach((element, i) => {
      const [look, [x, y]] = lookOf(i, scene);
      element.setAttribute("class", `case ${look}`);
      element.style.transform = `translate(${x}px, ${y}px)`;
    });
  }

  show(0);
  // The paragraph that crosses the middle of the screen
  const observer = new IntersectionObserver((entries) => {
    for (const { isIntersecting, target } of entries) if (isIntersecting) show(paragraphs.indexOf(target));
  }, { rootMargin: "-50% 0px -50% 0px" });
  for (const paragraph of paragraphs) observer.observe(paragraph);
}
