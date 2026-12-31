/* rabisco a mao para as cenas do BVAMR (lousa.py). Usa Rough.js 4.6.6 (MIT, blocos/rough.js).
   rb(tl, svg, tipo, args, opts, t, dur, D, boil): desenha a forma com 3 sementes (boil = traco tremendo, troca a cada 0,15 s),
   o traco aparece como caneta (dashoffset) de t ate t+dur. Tudo deterministico (seed fixa). */
window.rb = function (tl, svg, tipo, args, opts, t, dur, D, boil) {
  var rc = rough.svg(svg), vs = [], n = boil ? 3 : 1;
  for (var k = 0; k < n; k++) {
    var o = Object.assign({}, opts, { seed: (opts.seed || 3) + k * 17 });
    var node = rc[tipo].apply(rc, args.concat([o]));
    node.querySelectorAll("path").forEach(function (p) {
      var cheio = p.getAttribute("fill") && p.getAttribute("fill") !== "none" && (p.getAttribute("stroke") === "none" || !p.getAttribute("stroke"));
      if (cheio) { p.style.opacity = 0; p.setAttribute("data-cheio", "1"); }
      else { p.setAttribute("pathLength", "1"); p.style.strokeDasharray = "1"; p.style.strokeDashoffset = "1"; }
    });
    if (k > 0) node.style.opacity = 0;
    svg.appendChild(node);
    vs.push(node);
  }
  var tracos = [], cheios = [];
  vs.forEach(function (v) {
    v.querySelectorAll("path").forEach(function (p) { (p.getAttribute("data-cheio") ? cheios : tracos).push(p); });
  });
  if (cheios.length) tl.to(cheios, { opacity: 1, duration: Math.min(0.25, dur), ease: "none" }, t);
  if (tracos.length) tl.to(tracos, { strokeDashoffset: 0, duration: dur, ease: "power1.inOut" }, t);
  if (boil) {
    for (var x = t + dur, j = 1; x < D - 0.05; x += 0.15, j++) {
      tl.set(vs, { opacity: 0 }, x);
      tl.set(vs[j % n], { opacity: 1 }, x);
    }
  }
  return vs;
};
