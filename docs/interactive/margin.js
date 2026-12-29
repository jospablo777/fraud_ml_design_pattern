// Puts each note of the margin next to the line that needs it. The style sheet takes the notes out of the text
// when there's a margin, and here we calculate their height in the page. The PDF does the same calculation in
// typst/typst-template.typ: the wide figures divide the margin in free spaces, and we share the notes between
// them in the way that moves them the least.

const SPACE = 18;

const margin = matchMedia("(min-width: 1024px)");
const main = document.querySelector("main");
const notes = [...main.querySelectorAll(".note, .number, .spot")];
const WALLS = ".wide:not(table), .part > h1, .part > .standfirst, .stage";

// A note goes to the height of its number in the text. A drawing goes to the height of its paragraph
function lineOf(note) {
  const mark = note.id && document.getElementById(note.id.replace("note-", "mark-"));
  if (mark) return mark;
  let before = note.previousElementSibling;
  while (before?.matches(".note, .number, .spot")) before = before.previousElementSibling;
  return before ?? note.parentElement;
}

// The heights of some notes in one free space, or nothing if they don't fit
function fit(group, [from, to]) {
  const tops = [];
  let free = from;
  for (const { line, height } of group) {
    tops.push(Math.max(line, free));
    free = tops.at(-1) + height + SPACE;
  }
  let limit = to;
  for (let i = group.length - 1; i >= 0; i--) {
    tops[i] = Math.min(tops[i], limit - group[i].height);
    limit = tops[i] - SPACE;
  }
  return group.length === 0 || tops[0] >= from ? tops : null;
}

// We start with the last space. For each one we save the best way to place the notes that are left
function share(items, rooms) {
  let after = items.map(() => null).concat({ cost: 0, tops: [] });
  for (const room of rooms.toReversed()) {
    const best = [...after];
    for (let i = 0; i < items.length; i++) {
      for (let j = i + 1; j <= items.length; j++) {
        const tops = fit(items.slice(i, j), room);
        if (!tops) break;
        if (!after[j]) continue;
        const cost = tops.reduce((sum, top, k) => sum + (top - items[i + k].line) ** 2, after[j].cost);
        if (!best[i] || cost < best[i].cost) best[i] = { cost, tops: [...tops, ...after[j].tops] };
      }
    }
    after = best;
  }
  return after[0].tops;
}

function place() {
  if (!margin.matches) {
    for (const note of notes) note.style.top = "";
    return;
  }
  // First we read all the sizes and then we write. If we mix them, the browser calculates the page for each note
  const start = main.getBoundingClientRect().top;
  const items = notes.map((note) => ({
    height: note.offsetHeight, line: lineOf(note).getBoundingClientRect().top - start - 6,
  }));
  const rooms = [];
  let from = 0;
  for (const wall of main.querySelectorAll(WALLS)) {
    const { top, bottom } = wall.getBoundingClientRect();
    if (top - start - SPACE > from) rooms.push([from, top - start - SPACE]);
    from = bottom - start + SPACE;
  }
  rooms.push([from, Infinity]);
  share(items, rooms).forEach((top, i) => { notes[i].style.top = `${top}px`; });
}

export function startMargin() {
  new ResizeObserver(place).observe(main);
  document.fonts.ready.then(place);
}
