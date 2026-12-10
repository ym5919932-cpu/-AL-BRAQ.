(() => {
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const c = document.getElementById("sky"), x = c.getContext("2d");
  const size = () => { c.width = innerWidth; c.height = innerHeight; };
  size(); addEventListener("resize", size);
  let bolts = [];
  function bolt(px, py, len, w) {
    const pts = [[px, py]];
    for (let y = py; y < py + len; ) {
      y += 12 + Math.random() * 22; px += (Math.random() - .5) * 46; pts.push([px, y]);
      if (w > 2 && Math.random() < .12) bolt(px, y, len * .3, 1);
    }
    bolts.push({ pts, w, life: 1 });
  }
  (function strike() {
    if (!document.hidden) bolt(Math.random() * c.width, 0, c.height * (.4 + Math.random() * .5), 3);
    setTimeout(strike, 1400 + Math.random() * 2600);
  })();
  (function draw() {
    x.clearRect(0, 0, c.width, c.height);
    bolts.forEach(b => {
      x.globalAlpha = Math.max(b.life, 0) * .75;
      x.strokeStyle = "#fff3b0"; x.shadowColor = "#8f7bff"; x.shadowBlur = 22; x.lineWidth = b.w;
      x.beginPath(); b.pts.forEach(p => x.lineTo(...p)); x.stroke();
      b.life -= .035;
    });
    bolts = bolts.filter(b => b.life > 0);
    requestAnimationFrame(draw);
  })();
})();
