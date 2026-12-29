// The figure of the thresholds, with the costs in the hands of the reader. Without scripts, and in the PDF, the
// reader has the still figure with the numbers of our company.

import { disc, draw, make, money, percent, still } from "./drawing.js";

// The names and the formulas are the ones of pattern/policy.py, and pattern/test_pattern.py compares the results
export function band({ loss, friction, review, missed, stopped }) {
  const errors = stopped * friction;
  const saved = friction * (1 - stopped);
  const low = (review + errors) / (loss * (1 - missed) + errors);
  const high = (saved - review) / (saved + missed * loss);
  return low < high ? [low, high] : null;
}

const cost = {
  approve: (p, { loss }) => p * loss,
  ask: (p, { loss, friction, review, missed, stopped }) => review + p * missed * loss + (1 - p) * stopped * friction,
  block: (p, { friction }) => (1 - p) * friction,
};
const ACTIONS = ["approve", "ask", "block"];
const cutOf = ({ loss, friction }) => friction / (friction + loss);
const alone = (p, costs) => Math.min(cost.approve(p, costs), cost.block(p, costs));

const OURS = { loss: 200, friction: 40, review: 5, missed: 0.1, stopped: 0.05 };
const EXAMPLES = [
  ["Our company", OURS],
  ["Analysts who never fail", { ...OURS, missed: 0, stopped: 0 }],
  ["The analysts of the experiment", { ...OURS, missed: 1 - 0.3587, stopped: 0.1574 }],
  ["A payment of $1,000", { ...OURS, loss: 1000 }],
  ["A payment of $20", { ...OURS, loss: 20 }],
  ["The day of the sale", { ...OURS, review: 10.32 }],
];

const HUNDREDTHS = Array.from({ length: 101 }, (_, i) => i / 100);
const SLIDERS = [
  ["loss", "L", "Approving a fraud costs", [5, 10, 15, 20, 30, 40, 50, 60, 80, 100, 125, 150, 200, 250, 300, 400, 500, 600, 800, 1000, 1500, 2000, 3000, 5000], money],
  ["friction", "F", "Blocking a good customer costs", [5, 10, 15, 20, 25, 30, 35, 40, 50, 60, 80, 100, 125, 150, 200, 250, 300, 400, 500], money],
  ["review", "R", "A review costs", [0.5, 1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 15, 20, 25, 30, 40, 50], money],
  ["missed", "m", "Frauds that the analyst approves", HUNDREDTHS, percent],
  ["stopped", "f", "Good customers that she blocks", HUNDREDTHS, percent],
];

// The top of the chart goes in jumps (10, 20, 50, 100...). If it followed F, the line of blocking would never
// move, and the reader would only see other numbers at the side
function topFor(friction) {
  const least = friction * 1.1;
  const power = 10 ** Math.floor(Math.log10(least));
  return power * [1, 2, 5, 10].find((times) => times * power >= least);
}

const THUMB = 28; // The size of the payment that the reader moves. common.scss has the same one
const TRACK = 18; // The height of the colors under it

class Thresholds {
  constructor(figure) {
    this.costs = OURS;
    this.p = 0.4; // The payment of the hotel in Lima
    this.view = { ...OURS, top: topFor(OURS.friction), p: this.p };
    this.build(figure);
    this.change(0);
  }

  build(figure) {
    const lines = ACTIONS.map((action) => [action, {
      line: draw("path", { class: `line ${action}` }),
      best: draw("path", { class: `line best ${action}` }),
      disc: draw("g", {}, disc(action, 13), draw("path", { class: "up", d: "M-5 -18l5 -5l5 5" })),
      zone: draw("rect", { class: action, height: TRACK }),
      icon: disc(action, 10),
      name: draw("text", { class: "zone-name" }),
    }]);
    this.lines = Object.fromEntries(lines);
    const each = (part) => ACTIONS.map((action) => this.lines[action][part]);
    this.lines.approve.name.textContent = "approve";
    this.lines.ask.name.textContent = "ask an analyst";
    this.lines.block.name.textContent = "block";

    this.grid = draw("g", { class: "grid" });
    this.area = draw("path", { class: "area" });
    this.saves = draw("text", { class: "saves" }, draw("tspan", {}), draw("tspan", {}));
    this.saves.firstChild.textContent = "What the";
    this.saves.lastChild.textContent = "review saves";
    this.edges = [0, 1].map(() => ({
      line: draw("line", { class: "edge" }), dot: draw("circle", { class: "dot", r: 5 }), text: draw("text", { class: "edge-text" }),
    }));
    this.clip = draw("rect", {});
    this.track = draw("rect", {});
    this.payment = draw("line", { class: "payment" });
    this.svg = draw("svg", { "aria-hidden": "true" },
      draw("clipPath", { id: "thresholds-plot" }, this.clip),
      draw("clipPath", { id: "thresholds-track" }, this.track),
      this.grid,
      draw("g", { "clip-path": "url(#thresholds-plot)" }, this.area, ...each("line"), ...each("best")),
      ...this.edges.map(({ line }) => line), this.payment, this.saves,
      ...this.edges.map(({ dot }) => dot), ...each("disc"),
      draw("g", { "clip-path": "url(#thresholds-track)" }, ...each("zone")),
      ...each("icon"), ...each("name"), ...this.edges.map(({ text }) => text));

    this.slider = make("input", { type: "range", min: 0, max: 100, step: 0.5, value: 100 * this.p, "aria-label": "Probability of fraud of one payment" });
    this.slider.addEventListener("input", () => { this.p = this.slider.value / 100; this.change(0); });
    // The reader can also touch the chart
    const point = (event) => {
      if (!event.buttons) return;
      const { left } = this.svg.getBoundingClientRect();
      const p = (event.clientX - left - this.x0) / (this.x1 - this.x0);
      this.p = Math.round(200 * Math.min(1, Math.max(0, p))) / 200;
      this.change(0);
    };
    this.svg.addEventListener("pointerdown", (event) => { this.svg.setPointerCapture(event.pointerId); point(event); });
    this.svg.addEventListener("pointermove", point);

    const cards = ACTIONS.map((action) => {
      const icon = draw("svg", { viewBox: "-13 -13 26 26", "aria-hidden": "true" }, disc(action, 13));
      const name = { approve: "Approve", ask: "Ask an analyst", block: "Block" }[action];
      const value = make("dd");
      const card = make("div", { class: action }, make("dt", {}, icon, name), value);
      return [action, { card, value }];
    });
    this.cards = Object.fromEntries(cards);
    this.sentence = make("p", { class: "sentence" });
    this.said = make("p", { class: "visually-hidden", "aria-live": "polite" });

    this.examples = EXAMPLES.map(([name, costs]) => {
      const button = make("button", { type: "button" }, name);
      button.addEventListener("click", () => { this.costs = costs; this.change(600); });
      return button;
    });
    this.sliders = SLIDERS.map(([name, symbol, text, values, show]) => {
      const id = `cost-${name}`;
      const input = make("input", { type: "range", id, min: 0, max: values.length - 1 });
      const output = make("output", { for: id });
      input.addEventListener("input", () => {
        this.costs = { ...this.costs, [name]: values[input.value] };
        this.change(200);
      });
      const label = make("label", { for: id }, `${text} (`, make("i", {}, symbol), ")");
      return { name, values, show, input, output, row: make("div", { class: "cost" }, label, output, input) };
    });

    this.root = make("div", { class: "thresholds" },
      make("div", { class: "view" },
        make("p", { class: "axis" }, "Average cost of a payment"),
        make("div", { class: "chart" }, this.svg, this.slider),
        make("p", { class: "under" }, make("span", {}, "Move the payment"), make("span", {}, "Probability of fraud"))),
      make("div", { class: "readout" }, make("dl", {}, ...cards.map(([, { card }]) => card)), this.sentence, this.said),
      make("div", { class: "controls" },
        make("div", { class: "examples", role: "group", "aria-label": "Examples of costs" }, ...this.examples),
        ...this.sliders.map(({ row }) => row),
        make("p", { class: "invented" }, "Invented numbers, except the errors of the analysts of the experiment")));
    const images = figure.querySelector("img").parentElement;
    images.after(this.root);
    images.classList.add("replaced");
    new ResizeObserver(() => this.paint()).observe(this.svg.parentElement);
  }

  // Takes the lines to the new costs in some milliseconds, so the eye can follow them
  change(time) {
    this.write();
    const from = this.view;
    const to = { ...this.costs, top: topFor(this.costs.friction), p: this.p };
    const start = performance.now();
    cancelAnimationFrame(this.frame);
    const step = (now) => {
      const part = time && !still() ? Math.min(1, (now - start) / time) : 1;
      const eased = 1 - (1 - part) ** 3;
      this.view = part < 1 ? Object.fromEntries(Object.keys(to).map((key) => [key, from[key] + (to[key] - from[key]) * eased])) : to;
      this.paint();
      if (part < 1) this.frame = requestAnimationFrame(step);
    };
    step(start);
  }

  write() {
    const { costs, p } = this;
    const zone = band(costs);
    const action = zone ? (p < zone[0] ? "approve" : p > zone[1] ? "block" : "ask") : p < cutOf(costs) ? "approve" : "block";
    for (const name of ACTIONS) {
      const value = cost[name](p, costs);
      this.cards[name].value.textContent = money(Math.round(100 * value) / 100);
      this.cards[name].card.classList.toggle("cheapest", name === action);
    }
    const saving = alone(p, costs) - cost.ask(p, costs);
    const amount = `$${Math.abs(saving).toFixed(2)}`;
    const who = p === 0.4 ? "The payment of the hotel in Lima" : "This payment";
    const does = { approve: "we approve it", ask: "we ask an analyst", block: "we block it" }[action];
    const limits = zone
      ? `With these costs we approve under ${percent(zone[0])} and block over ${percent(zone[1])}.`
      : `With these costs a review never pays for itself. There’s only one threshold, ${percent(cutOf(costs))}.`;
    const why = action === "ask" ? `The review saves ${amount} on average.` : `A review would cost ${amount} more than it saves.`;
    this.sentence.textContent = `${limits} ${who} has ${percent(p)}, so ${does}. ${why}`;
    // A screen reader would read every step of a slider, so it waits until the reader stops
    clearTimeout(this.timer);
    this.timer = setTimeout(() => { this.said.textContent = this.sentence.textContent; }, 600);

    this.slider.value = 100 * p;
    this.slider.setAttribute("aria-valuetext", `${percent(p)}, ${does}`);
    for (const { name, values, show, input, output } of this.sliders) {
      const value = costs[name];
      const near = values.reduce((best, other, i) => (Math.abs(other - value) < Math.abs(values[best] - value) ? i : best), 0);
      input.value = near;
      input.setAttribute("aria-valuetext", show(value));
      input.style.setProperty("--part", near / (values.length - 1));
      output.textContent = show(value);
    }
    this.examples.forEach((button, i) => {
      const same = Object.keys(OURS).every((key) => EXAMPLES[i][1][key] === costs[key]);
      button.setAttribute("aria-pressed", same);
    });
  }

  paint() {
    const width = this.svg.parentElement.clientWidth;
    if (!width) return;
    const narrow = width < 460;
    const height = Math.round(Math.min(360, Math.max(210, width * 0.58)));
    const { view } = this;
    const { top, p } = view;
    const goal = topFor(this.costs.friction);
    const [x0, x1, y0, y1] = [(narrow ? 36 : 44) + (goal < 1000 ? 0 : 12), width - 1, height + 14, 14];
    [this.x0, this.x1] = [x0, x1];
    const x = (share) => x0 + (x1 - x0) * share;
    const y = (value) => y0 + ((y1 - y0) * value) / top;
    const set = (element, attributes) => { for (const [name, value] of Object.entries(attributes)) element.setAttribute(name, value); };
    const track = y0 + 24;
    const total = track + TRACK + 34;
    set(this.svg, { width, height: total, viewBox: `0 0 ${width} ${total}` });
    set(this.clip, { x: x0, y: y1 - 4, width: x1 - x0, height: y0 - y1 + 8 });
    set(this.track, { x: x0, y: track, width: x1 - x0, height: TRACK, rx: TRACK / 2 });

    // While the top of the chart moves, the lines of the grid move with it
    const parts = String(goal)[0] === "2" ? 4 : 5;
    this.grid.replaceChildren(...Array.from({ length: parts + 1 }, (_, i) => (goal / parts) * i).filter((value) => value <= top * 1.001).flatMap((value) => {
      const text = draw("text", { x: x0 - 8, y: y(value) + 5, "text-anchor": "end" });
      text.textContent = money(value);
      return [draw("line", { x1: x0, x2: x1, y1: y(value), y2: y(value) }), text];
    }));

    // Every line is straight, so two points are enough
    const segment = (action, from, to) => `M${x(from)} ${y(cost[action](from, view))}L${x(to)} ${y(cost[action](to, view))}`;
    const zone = band(view);
    const cut = cutOf(view);
    const limits = zone ?? [cut, cut];
    const spans = { approve: [0, limits[0]], ask: limits, block: [limits[1], 1] };
    const corner = (share, value) => `${x(share)} ${y(value)}`;
    this.area.setAttribute("d", zone
      ? `M${corner(limits[0], alone(limits[0], view))}L${corner(cut, alone(cut, view))}L${corner(limits[1], alone(limits[1], view))}Z`
      : "");
    // Under the colors, first the two percentages, and then the names of the actions in the space that is left
    const row = track + TRACK + 26;
    const taken = this.edges.map(({ line, dot, text }, i) => {
      const share = limits[i];
      const value = zone ? cost.ask(share, view) : alone(share, view);
      for (const element of [line, dot, text]) element.style.display = !zone && i === 1 ? "none" : "";
      set(line, { x1: x(share), x2: x(share), y1: y(value), y2: track + TRACK });
      set(dot, { cx: x(share), cy: y(value) });
      text.textContent = percent(share);
      const size = text.getComputedTextLength();
      let left = x(share) - size / 2;
      if (zone && x(limits[1]) - x(limits[0]) < size + 12) left = i ? x(share) + 3 : x(share) - size - 3;
      left = Math.min(x1 - size, Math.max(x0, left));
      set(text, { x: left, y: row });
      return [left - 10, left + size + 10];
    });
    if (!zone) taken[1] = taken[0];
    const rooms = { approve: [x0, taken[0][0]], ask: [taken[0][1], taken[1][0]], block: [taken[1][1], x1] };
    for (const action of ACTIONS) {
      const { line, best, zone: rect, icon, name, disc: mark } = this.lines[action];
      const [from, to] = spans[action];
      line.setAttribute("d", segment(action, 0, 1));
      best.setAttribute("d", from < to ? segment(action, from, to) : "");
      const [left, right] = [x(from) + (from > 0 ? 1.5 : 0), x(to) - (to < 1 ? 1.5 : 0)];
      set(rect, { x: left, y: track, width: Math.max(0, right - left) });
      const [start, end] = rooms[action];
      const words = { approve: 54, ask: 98, block: 38 }[action];
      const named = end - start > words + 26;
      icon.style.display = end - start > 20 ? "" : "none";
      name.style.display = named ? "" : "none";
      const middle = (start + end) / 2 - (named ? words / 2 + 2 : 0);
      set(icon, { transform: `translate(${middle} ${row - 5})` });
      set(name, { x: middle + 15, y: row });
      const value = y(cost[action](p, view));
      mark.classList.toggle("over", value < y1 + 13);
      set(mark, { transform: `translate(${x(p)} ${Math.max(value, y1 + 13)})` });
    }
    // The disc of the cheapest action goes over the other two
    const order = ACTIONS.toSorted((a, b) => cost[b](p, view) - cost[a](p, view));
    const anchor = this.lines.approve.zone.parentElement;
    if (order.at(-1) !== this.front) {
      this.front = order.at(-1);
      for (const action of order) anchor.before(this.lines[action].disc);
    }

    // The words go inside of the area, and the line of the payment can't cross them
    const shareOf = (place) => (place - x0) / (x1 - x0);
    const room = (place) => [y(alone(shareOf(place), view)), y(cost.ask(shareOf(place), view))];
    const half = 46;
    const places = [x(cut + 0.16 * (limits[1] - cut)), x(p) - half - 8, x(p) + half + 8];
    const place = zone && places.find((center) => Math.abs(center - x(p)) > half + 4
      && [center - half, center + half].every((side) => { const [roof, floor] = room(side); return floor - roof > 46; }));
    this.saves.style.display = place ? "" : "none";
    if (place) {
      const [roof, floor] = [Math.max(room(place - half)[0], room(place + half)[0]), Math.min(room(place - half)[1], room(place + half)[1])];
      set(this.saves.firstChild, { x: place, y: (roof + floor) / 2 - 4 });
      set(this.saves.lastChild, { x: place, y: (roof + floor) / 2 + 14 });
    }

    set(this.payment, { x1: x(p), x2: x(p), y1: y1 - 6, y2: track });
    // The center of the thumb goes from half of its size to the other side, so we make the slider a bit longer
    Object.assign(this.slider.style, { left: `${x0 - THUMB / 2}px`, width: `${x1 - x0 + THUMB}px`, top: `${track + TRACK / 2 - THUMB / 2}px`, height: `${THUMB}px` });
  }
}

export function startThresholds() {
  const figure = document.getElementById("fig-thresholds");
  if (figure) new Thresholds(figure);
}
