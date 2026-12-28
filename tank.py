import streamlit.components.v1 as components

PAGE = """
<style>body { margin: 0; }</style>
<canvas id="c" width="900" height="300" style="display:block;width:100%;height:360px;border-radius:20px"></canvas>
<script>
const g = document.getElementById("c").getContext("2d");
const stress = STRESS;

const fish = [];
for (let i = 0; i < 18; i++) {
  fish.push({x: Math.random() * 900, y: Math.random(), dir: Math.random() < 0.5 ? -1 : 1});
}

function draw() {
  g.fillStyle = stress < 0.5 ? "#08394f" : "#3a3a26";
  g.fillRect(0, 0, 900, 300);

  for (const f of fish) {
    f.x += f.dir * (2 - 1.5 * stress);          // stressed fish swim slower
    if (f.x > 860) f.dir = -1;
    if (f.x < 40) f.dir = 1;
    const y = 30 + f.y * (240 - 180 * stress);  // and stay near the surface

    g.fillStyle = "#b8cdd6";
    g.beginPath();
    g.ellipse(f.x, y, 26, 9, 0, 0, 7);          // body
    g.moveTo(f.x - f.dir * 22, y);
    g.lineTo(f.x - f.dir * 40, y - 11);         // tail
    g.lineTo(f.x - f.dir * 40, y + 11);
    g.fill();

    g.fillStyle = "#123";
    g.beginPath();
    g.arc(f.x + f.dir * 17, y - 2, 2.5, 0, 7);  // eye
    g.fill();
  }
  requestAnimationFrame(draw);
}
draw();
</script>
"""

def show_tank(oxygen):
    stress = min(1, max(0, (9.3 - oxygen) / 4))
    components.html(PAGE.replace("STRESS", str(stress)), height=420)