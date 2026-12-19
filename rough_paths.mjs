// gera caminhos SVG "feitos a mao" (Rough.js) no build: entrada JSON [{forma, args, opts}] no stdin, saida [[{d, stroke, fill}]]
import rough from "roughjs";
const gen = rough.generator();
let txt = "";
process.stdin.on("data", (c) => (txt += c));
process.stdin.on("end", () => {
  const out = JSON.parse(txt).map(({ forma, args, opts }) => gen.toPaths(gen[forma](...args, opts)));
  process.stdout.write(JSON.stringify(out));
});
