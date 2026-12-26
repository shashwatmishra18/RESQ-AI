import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { URL } from "node:url";
import { JSDOM } from "jsdom";

const source = readFileSync(new URL("../../preview/index.html", import.meta.url), "utf8");
const { window } = new JSDOM(source, { runScripts: "dangerously" });
const byId = (id) => window.document.getElementById(id);
const checkSelection = (step) => {
  const pressed = window.document.querySelectorAll("[data-step][aria-pressed=true]");
  assert.equal(pressed.length, 1);
  assert.equal(pressed[0].dataset.step, String(step));
};
const metrics = () => Array.from(
  window.document.querySelectorAll("#stats .metric:not([hidden])"),
  (element) => [element.querySelector("small").textContent, element.querySelector("b").textContent],
);

checkSelection(0);
assert.equal(byId("metric").textContent, "29 sec");
assert.match(byId("details").textContent, /91\.7 m of its 606\.0 m route/);
assert.equal(byId("constraints").hidden, true);
byId("next").click();
checkSelection(1);
assert.equal(byId("metric").textContent, "1,053.6 m");
assert.match(byId("decision").textContent, /approval/);
assert.equal(metrics().length, 2);
byId("next").click();
checkSelection(2);
assert.deepEqual(metrics(), [
  ["Assignments", "0"], ["Buildings affected", "10"],
  ["Unreachable destinations", "12"], ["Mission records", "0"],
]);
assert.match(byId("details").textContent, /Recorded synthetic.*Educational use only/);
assert.equal(byId("constraints").hidden, false);
byId("constraints").querySelector("summary").click();
assert.equal(byId("constraints").open, true);
assert.match(byId("constraints").textContent, /10 buildings.*2 more.*12 destinations/);
assert.match(byId("constraints").textContent, /closures.*flooding.*bridge.*depth limit/);
byId("next").click();
checkSelection(0);
assert.equal(metrics().length, 2);
assert.equal(byId("constraints").hidden, true);
assert.equal(byId("constraints").open, false);
window.close();
