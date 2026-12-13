import assert from "node:assert/strict";
import {f2, f3, f4, firstMeeting, mean, modelNames, structure, timeStatistics} from "../dist/science.mjs";

const near = (actual, expected) => assert.ok(Math.abs(actual - expected) < 1e-10,
  `Expected ${expected}, received ${actual}`);

const [a, b, c, d] = [0.1, 0.25, 0.5, 0.8];
near(f3(a, b, c), (f2(a, b) + f2(a, c) - f2(b, c)) / 2);
near(f4(a, c, b, d), f4(a, b, c, d) + f4(a, d, b, c));
near(f4(a, b, c, d), (f2(a, d) + f2(b, c) - f2(a, c) - f2(b, d)) / 2);

const inputs = {m: 0.1, alpha: 0.5, pulse: 0.005, split: 1, size: 1,
  step: 0.2, drift: 0.2, coalescence: 1};
const migration = (from, to) => Math.abs(from - to) === 1 ? inputs.m : 0;
const models = Object.fromEntries(modelNames.map((name, index) => {
  const [f2Value, f3Value, f4Value] = structure(index, inputs).stats;
  return [name, {f2: f2Value, f3: f3Value, f4: f4Value}];
}));

for (const name of ["Panmixia", "Island model", "Hierarchical island", "Serial founder"]) {
  near(models[name].f4, 0);
}
near(models.Panmixia.f2, 0);
near(models.Panmixia.f3, 0);
near(models["Island model"].f3, 1 / (2 * inputs.m));
near(models["Serial founder"].f3, 2 * inputs.step);
assert.ok(models["Hierarchical stepping stone"].f3 < 0);
assert.ok(models["Stepping stone"].f4 < 0);

const firstMeetingFour = timeStatistics(firstMeeting(4, migration), [0, 1, 2, 3]);
near(firstMeetingFour[1], 2 / (7 * inputs.m));
near(firstMeetingFour[2], -1 / (7 * inputs.m));

const firstMeetingSix = firstMeeting(6, migration);
const pooled = groups => {
  const time = (i, j) => mean(groups[i].flatMap(a => groups[j].map(b => firstMeetingSix(a, b))));
  const [, f3Value, f4Value] = timeStatistics(time, [0, 1, 2, groups.length - 1]);
  return {f3: f3Value, f4: groups.length === 4 ? f4Value : null};
};
const sixDemeText = pooled([[0, 1], [2, 3], [4], [5]]);
const sixDemeArtwork = pooled([[0, 1], [2, 3], [4, 5]]);
near(sixDemeText.f3, -17 / (90 * inputs.m));
near(sixDemeText.f4, -14 / (55 * inputs.m));
near(sixDemeArtwork.f3, -61 / (990 * inputs.m));

console.log(JSON.stringify({inputs, models,
  firstMeetingFour: {f3: firstMeetingFour[1], f4: firstMeetingFour[2]},
  sixDemeText, sixDemeArtwork}, null, 2));
