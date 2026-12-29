// What the parts that react have in common. Nothing here touches the page until somebody calls it, because
// pattern/test_pattern.py also reads these files, and there's no page there.

const SVG = "http://www.w3.org/2000/svg";

// The icons are from Tabler (MIT), like the ones of the figures
const ICONS = {
  approve: "M5 12l5 5l10 -10",
  ask: "M8 7a4 4 0 1 0 8 0a4 4 0 0 0 -8 0M6 21v-2a4 4 0 0 1 4 -4h1.5M15 18a3 3 0 1 0 6 0a3 3 0 1 0 -6 0M20.2 20.2l1.8 1.8",
  block: "M8 13v-7.5a1.5 1.5 0 0 1 3 0v6.5M11 5.5v-2a1.5 1.5 0 1 1 3 0v8.5M14 5.5a1.5 1.5 0 0 1 3 0v6.5M17 7.5a1.5 1.5 0 0 1 3 0v8.5a6 6 0 0 1 -6 6h-2h.208a6 6 0 0 1 -5.012 -2.7a69.74 69.74 0 0 1 -.196 -.3c-.312 -.479 -1.407 -2.388 -3.286 -5.728a1.5 1.5 0 0 1 .536 -2.022a1.867 1.867 0 0 1 2.28 .28l1.47 1.47",
  wrong: "M18 6l-12 12M6 6l12 12",
  model: "M3 7a2 2 0 1 0 4 0a2 2 0 1 0 -4 0M14 15a2 2 0 1 0 4 0a2 2 0 1 0 -4 0M15 6a3 3 0 1 0 6 0a3 3 0 1 0 -6 0M3 18a3 3 0 1 0 6 0a3 3 0 1 0 -6 0M9 17l5 -1.5M6.5 8.5l7.81 5.37M7 7l8 -1",
};

function fill(element, attributes, children) {
  for (const [name, value] of Object.entries(attributes)) element.setAttribute(name, value);
  element.append(...children);
  return element;
}

export function make(tag, attributes = {}, ...children) {
  return fill(document.createElement(tag), attributes, children);
}

export function draw(tag, attributes = {}, ...children) {
  return fill(document.createElementNS(SVG, tag), attributes, children);
}

// A disc with the icon of an action, with its center in 0, 0
export function disc(action, radius) {
  const scale = (radius * 1.16) / 24;
  return draw("g", { class: `disc ${action}` },
    draw("circle", { r: radius }),
    draw("path", { class: "icon", d: ICONS[action], transform: `scale(${scale}) translate(-12 -12)` }));
}

export const still = () => matchMedia("(prefers-reduced-motion: reduce)").matches;

// Like in the article: with a decimal, unless the number is almost round. 56.9% is 57%
export function percent(share) {
  const value = 100 * share;
  return `${value.toFixed(Math.abs(value - Math.round(value)) < 0.11 ? 0 : 1)}%`;
}

export function money(value) {
  const digits = Number.isInteger(value) ? 0 : 2;
  return `$${value.toLocaleString("en-US", { minimumFractionDigits: digits, maximumFractionDigits: 2 })}`;
}
