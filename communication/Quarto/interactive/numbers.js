// The last column of the table with the numbers of the company. The reader writes them, and we calculate the gray
// zone without sending anything to anybody. In the PDF the column is empty, to write on the paper.

import { make, percent } from "./drawing.js";
import { band } from "./thresholds.js";

// The rows of the table, in their order. The last two are the result
const FIELDS = ["payments", "frauds", "loss", "friction", "review", "missed", "stopped", "places"];
const PERCENT = ["missed", "stopped"];

export function startNumbers() {
  const table = document.querySelector("#tbl-yours table");
  const rows = [...table.tBodies[0].rows];
  if (rows.length !== FIELDS.length + 2) throw new Error("The table of the numbers has other rows. Change FIELDS too");
  table.tHead.rows[0].cells[2].id = "yours";

  const inputs = Object.fromEntries(FIELDS.map((name, i) => {
    const [title, , cell] = rows[i].cells;
    title.id = `yours-${name}`;
    const input = make("input", { type: "number", min: 0, step: "any", inputmode: "decimal", "aria-labelledby": `yours ${title.id}` });
    if (PERCENT.includes(name)) input.max = 100;
    cell.replaceChildren(input, ...(PERCENT.includes(name) ? [make("span", { class: "unit" }, "%")] : []));
    input.addEventListener("input", calculate);
    return [name, input];
  }));
  const [low, high] = rows.slice(-2).map((row) => {
    const output = make("output");
    row.cells[2].replaceChildren(output);
    return output;
  });
  const words = make("p", { class: "yours", "aria-live": "polite" });
  table.after(words);

  function calculate() {
    // An empty input is NaN, and nobody approves a fraud on purpose, so an empty percentage counts as zero
    const read = (name) => inputs[name].valueAsNumber;
    const share = (name) => Math.min(1, Math.max(0, (read(name) || 0) / 100));
    const costs = { loss: read("loss"), friction: read("friction"), review: read("review"), missed: share("missed"), stopped: share("stopped") };
    const ready = costs.loss > 0 && costs.friction > 0 && costs.review >= 0;
    const zone = ready ? band(costs) : null;
    low.textContent = zone ? percent(zone[0]) : "";
    high.textContent = zone ? percent(zone[1]) : "";
    const text = [];
    if (zone) text.push(`With your costs, approve under ${percent(zone[0])} and block over ${percent(zone[1])}.`);
    else if (ready) text.push(`With your costs a review never pays for itself. Use only one threshold, ${percent(costs.friction / (costs.friction + costs.loss))}.`);
    else text.push("Write your costs in the last column, and we calculate the gray zone in your browser. Nobody else receives them.");
    const one = Math.round(read("payments") / read("places"));
    if (zone && one > 1 && one < Infinity) text.push(`Your team can open 1 of every ${one.toLocaleString("en-US")} payments. Count how many of last month fall in the gray zone.`);
    words.textContent = text.join(" ");
  }

  calculate();
}
