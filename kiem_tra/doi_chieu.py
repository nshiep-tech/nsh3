"""Đối chiếu mo_phong.js với bản Python gốc: cùng bản đồ, cùng chuỗi nhiễu, so từng bước.

  python3 kiem_tra/doi_chieu.py     (cần Node.js)
"""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np

DAY = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DAY, "..", "swarm_autobots", "sim"))
from core import SwarmSim, control_step  # noqa: E402


class Ghi:
    """Bọc bộ sinh ngẫu nhiên để ghi lại mọi số đã rút."""
    def __init__(self, seed):
        self.g, self.bang = np.random.default_rng(seed), []

    def _ghi(self, a):
        self.bang += np.ravel(a).tolist()
        return a

    def random(self, k): return self._ghi(self.g.random(k))
    def standard_normal(self, k): return self._ghi(self.g.standard_normal(k))
    def normal(self, m, s, k): return m + s * self._ghi(self.g.standard_normal(k))


def mot_lan(seed, form, p, unknown, method, fail, switch):
    sim = SwarmSim(1, 4, form=form, p_loss=p, burst=4.0, seed=seed, n_unknown=unknown, switch_to="Y")
    vao = dict(form=form, loss=p, predict=method == "lpsi_pred", fail=fail, sw=switch, W=sim.W, H=sim.H,
               map=dict(start=sim.pos[0, 0].tolist(), goal=sim.goal[0].tolist(), path=np.array(sim.paths[0]).tolist(),
                        obs=[list(map(float, o)) for o in sim.obs_list[0] if o not in sim.unknown_list[0]],
                        unk=[list(map(float, o)) for o in sim.unknown_list[0]],
                        sv=sim.slipv[0].tolist(), sw=sim.slipw[0].tolist(), bias=sim.cbias[0].tolist()))
    sim.rng = Ghi(seed + 1000)
    vet = []
    for step in range(1000):
        if step % 2 == 0:
            sim.comm_step()
        sim.election_step()
        sim.ranges = sim.sense()
        cmd, _ = control_step(sim, method)
        if step == fail:
            sim.alive[0, 0] = sim.is_leader[0, 0] = False
            sim.pos[0, 0] = -50.0
        if step == switch:
            sim.form_cmd[0] = 1
            sim.form_rx[0, sim.is_leader[0] & sim.alive[0]] = 1
        sim.physics(cmd)
        vet.append([[*sim.pos[0, i], sim.th[0, i], *sim.est[0, i], float(sim.is_leader[0, i]), float(sim.bel_leader[0, i])]
                    if sim.alive[0, i] else None for i in range(4)])
    vao.update(noise=sim.rng.bang, trace=vet, collisions=int(sim.collisions[0]))
    return vao


JS = r"""
const {Swarm,astar,C}=require(process.argv[2]);const fs=require('fs');let xau=0,duong=0,buoc=0;
for(const c of JSON.parse(fs.readFileSync(process.argv[3]))){
  let k=0;const f=()=>c.noise[k++];
  const s=new Swarm({form:c.form,loss:c.loss,burst:4,predict:c.predict,rng:{u:f,n:f},init:c.map});
  if(Math.abs(s.W-c.W)+Math.abs(s.H-c.H)>1e-9)throw Error('khac kich thuoc san');
  const p=astar(s.W,s.H,c.map.obs,c.map.start,c.map.goal,C.R+.1+.5)||astar(s.W,s.H,c.map.obs,c.map.start,c.map.goal,C.R+.15);
  if(p.length!==c.map.path.length)throw Error('khac duong di');
  p.forEach((q,i)=>q.forEach((x,j)=>duong=Math.max(duong,Math.abs(x-c.map.path[i][j]))));
  c.trace.forEach((T,i)=>{s.tick(()=>{if(i===c.fail)s.kill(0);if(i===c.sw)s.setForm('Y')});buoc++;
    T.forEach((q,j)=>{const r=s.robots[j];if(!q!==!r.alive)throw Error('khac xe song');if(q)[r.x,r.y,r.th,r.ex,r.ey,r.eth,+r.lead,r.bel].forEach((v,m)=>{let d=Math.abs(v-q[m]);if(m===2||m===5)d=Math.min(d,Math.abs(d-2*Math.PI));xau=Math.max(xau,d)})})});
  if(k!==c.noise.length||s.collisions!==c.collisions)throw Error('khac so va cham hoac so lan rut nhieu');
}
console.log(JSON.stringify({buoc,duong,xau}));
"""


def main():
    ca = []
    for seed in range(12):
        for p in (0.0, 0.2, 0.6):
            ca.append(mot_lan(seed, "Y" if seed % 2 else "triangle", p, seed % 4, "lpsi_pred" if seed % 3 else "lpsi_zoh",
                              240 if seed % 4 < 2 else None, 200 if seed % 4 == 2 else None))
    with tempfile.TemporaryDirectory() as d:
        json.dump(ca, open(os.path.join(d, "ca.json"), "w"))
        open(os.path.join(d, "so.js"), "w").write(JS)
        kq = json.loads(subprocess.check_output(["node", os.path.join(d, "so.js"), os.path.join(DAY, "..", "mo_phong.js"), os.path.join(d, "ca.json")]))
    print(f"{len(ca)} lượt, {kq['buoc']} bước; lệch lớn nhất: đường đi {kq['duong']:.1e} m, trạng thái xe {kq['xau']:.1e}")
    sys.exit(0 if max(kq["duong"], kq["xau"]) < 1e-6 else 1)


if __name__ == "__main__":
    main()
