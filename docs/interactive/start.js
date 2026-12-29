// The parts of the page that move. Without this file the reader sees the still figures, and each note is
// under its paragraph.

import { startCases } from "./cases.js";
import { startMargin } from "./margin.js";
import { startNumbers } from "./numbers.js";
import { startThresholds } from "./thresholds.js";

// The notes go last, because the other parts change the height of the page. If one part fails, the rest still start
for (const start of [startCases, startThresholds, startNumbers, startMargin]) {
  try {
    start();
  } catch (error) {
    console.error(error);
  }
}
