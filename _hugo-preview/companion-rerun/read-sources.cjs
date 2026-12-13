const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

// These are checked-in, local data scripts. The sandbox exposes only a browser-style global.
const site = process.argv[2];
const context = vm.createContext({});
context.window = context;
for (const file of ["assets/content.js", "annotated-paper/original.js", "study-content.js", "background-data.js"]) {
  const source = path.join(site, file);
  if (fs.existsSync(source)) vm.runInContext(fs.readFileSync(source, "utf8"), context, {filename: source});
}
const {originalPaper, ATLAS, PAPER_BACKGROUND} = context;
process.stdout.write(JSON.stringify({originalPaper, figures: ATLAS, references: PAPER_BACKGROUND?.references ?? []}));
