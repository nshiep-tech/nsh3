"""Chạy thử mô phỏng Swarm Autobots và xuất ảnh động có chú thích tiếng Việt.

NGUYỄN SỸ HIỆP - Trường Đại học Công nghệ Thông tin và Truyền thông (ICTU), Đại học Thái Nguyên
Thuật toán và bộ mô phỏng: Maaz Ahmad Qureshi và cộng sự (giấy phép MIT), nằm trong swarm_autobots/.

  python3 chay_mo_phong.py                          # đội hình chữ Y, mất 20% tin
  python3 chay_mo_phong.py --mat-tin 0.6            # mất 60% tin
  python3 chay_mo_phong.py --hong-truong-nhom 12    # xe trưởng nhóm hỏng ở giây 12
  python3 chay_mo_phong.py --doi-doi-hinh 12        # đổi tam giác sang chữ Y ở giây 12
  python3 chay_mo_phong.py --bang                   # bảng số liệu theo mức mất tin
"""
import argparse
import os
import sys

import numpy as np

GOC = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(GOC, "swarm_autobots", "sim"))
from runner import run  # noqa: E402

MAU = ["#222222", "#1f5fa8", "#c96f00", "#2f7d32"]
DAU_TRANG = "NGUYỄN SỸ HIỆP - ICTU, Đại học Thái Nguyên  |  mô phỏng: Swarm Autobots (Qureshi và cộng sự, MIT)"


def ve(rec, sim, e, tieu_de, su_kien, tep, buoc=8, fps=10):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.animation import PillowWriter
    from matplotlib.patches import Circle, Polygon

    lay = lambda k: np.array([r[k][e] for r in rec])
    t, pos, th, truong, song, xong = map(lay, ("t", "pos", "th", "is_leader", "alive", "done"))
    cuoi = int(np.argmax(xong)) if xong.any() else len(rec)
    la = sim.unknown_list[e]
    fig, ax = plt.subplots(figsize=(8, 8 * sim.H / sim.W + 1.2), dpi=80)
    fig.subplots_adjust(0.02, 0.09, 0.98, 0.87)
    fig.text(0.02, 0.965, DAU_TRANG, fontsize=8.5, color="#444")
    fig.text(0.02, 0.92, tieu_de, fontsize=13, weight="bold")
    chu = fig.text(0.02, 0.03, "", fontsize=11)
    ghi = PillowWriter(fps=fps)
    with ghi.saving(fig, tep, dpi=80):
        for k in range(0, cuoi, buoc):
            ax.clear()
            ax.set(xlim=(0, sim.W), ylim=(0, sim.H), aspect="equal", xticks=[], yticks=[])
            ax.plot(*sim.paths[e][:, :2].T, ":", color="#888", lw=1)
            for o in sim.obs_list[e]:
                ax.add_patch(Circle(o[:2], o[2], color="#b5543a" if o in la else "#999"))
            for i in np.flatnonzero(song[k]):
                ax.plot(*pos[max(0, k - 400):k + 1, i].T, color=MAU[i], lw=1, alpha=0.5)
                c, s = np.cos(th[k, i]), np.sin(th[k, i])
                goc = np.array([[.1, .1], [-.1, .1], [-.1, -.1], [.1, -.1]]) @ np.array([[c, s], [-s, c]])
                ax.add_patch(Polygon(pos[k, i] + goc, color=MAU[i]))
                ax.plot([pos[k, i, 0], pos[k, i, 0] + .16 * c], [pos[k, i, 1], pos[k, i, 1] + .16 * s], "w", lw=2)
                if truong[k, i]:
                    ax.add_patch(Circle(pos[k, i], 0.24, fill=False, ec=MAU[i], lw=1.5))
                ax.text(pos[k, i, 0], pos[k, i, 1] + (-0.42 if truong[k, i] else 0.2), f"Xe {i + 1}" + (" (trưởng nhóm)" if truong[k, i] else ""),
                        ha="center", fontsize=9, color=MAU[i], weight="bold")
            tin = [m for ts, m in su_kien if t[k] >= ts]
            chu.set_text(f"t = {t[k]:.1f} giây    " + (tin[-1] if tin else "Xám: vật cản đã biết. Đỏ: vật cản chưa biết."))
            ghi.grab_frame()
    plt.close(fig)


def main():
    p = argparse.ArgumentParser(description="Chạy thử mô phỏng bầy xe Swarm Autobots")
    p.add_argument("--mat-tin", type=float, default=0.2, help="tỉ lệ tin bị mất, từ 0 đến 0.9")
    p.add_argument("--doi-hinh", choices=["Y", "triangle"], default="Y")
    p.add_argument("--vat-can-la", type=int, default=0, help="số vật cản xe không biết trước")
    p.add_argument("--hong-truong-nhom", type=float, metavar="GIAY")
    p.add_argument("--doi-doi-hinh", type=float, metavar="GIAY", help="bắt đầu tam giác, đổi sang chữ Y")
    p.add_argument("--so-lan", type=int, default=8, help="số lượt chạy")
    p.add_argument("--hat-giong", type=int, default=31)
    p.add_argument("--ra", default="ket_qua.gif")
    p.add_argument("--bang", action="store_true", help="in bảng số liệu, không vẽ")
    a = p.parse_args()
    if not 0 <= a.mat_tin <= 0.9:
        p.error("--mat-tin phải từ 0 đến 0.9")
    if a.hong_truong_nhom is not None and a.doi_doi_hinh is not None:
        p.error("chỉ chọn một trong hai: hỏng trưởng nhóm hoặc đổi đội hình")

    if a.bang:
        n = max(a.so_lan, 40)
        print(f"Đội hình {a.doi_hinh}, 4 xe, {n} lượt mỗi mức, mất tin theo cụm")
        print("mất tin | tới đích | lệch đội hình thật (m) | hồi phục khi mất trưởng nhóm (giây)")
        for q in (0.0, 0.2, 0.4, 0.6):
            o, _, _ = run("lpsi_pred", E=n, form=a.doi_hinh, p_loss=q, burst=4.0, seed=a.hat_giong, n_unknown=0)
            f, _, _ = run("lpsi_pred", E=n, form=a.doi_hinh, p_loss=q, burst=4.0, seed=a.hat_giong, n_unknown=0,
                          fail_time=12.0, max_time=90.0)
            r = f["recover_t"]
            print(f"{q:6.0%}  | {o['reached'].mean():7.0%}  | {np.median(o['rmse_gt']):21.3f}  | "
                  f"{np.nanmedian(r):.2f} ({np.isfinite(r).mean():.0%} số lượt hồi phục)")
        return

    kw, su_kien, hinh = {}, [], a.doi_hinh
    ten = {"Y": "chữ Y", "triangle": "tam giác"}[hinh]
    tieu_de = f"Bốn xe giữ đội hình {ten}, mất {a.mat_tin:.0%} tin"
    if a.hong_truong_nhom is not None:
        kw = dict(fail_time=a.hong_truong_nhom, max_time=90.0)
        tieu_de = f"Trưởng nhóm hỏng ở giây {a.hong_truong_nhom:g}, mất {a.mat_tin:.0%} tin"
    if a.doi_doi_hinh is not None:
        kw, hinh = dict(switch_time=a.doi_doi_hinh, switch_to="Y"), "triangle"
        tieu_de = f"Đổi tam giác sang chữ Y ở giây {a.doi_doi_hinh:g}, mất {a.mat_tin:.0%} tin"
    o, sim, rec = run("lpsi_pred", E=a.so_lan, form=hinh, p_loss=a.mat_tin, burst=4.0, seed=a.hat_giong,
                      n_unknown=a.vat_can_la, record=True, **kw)
    khoa = "recover_t" if a.hong_truong_nhom is not None else "switch_lat" if a.doi_doi_hinh is not None else None
    dat = (o["success"] > 0) & (np.isfinite(o[khoa]) if khoa else True)
    e = int(np.argmax(dat))
    if khoa:
        t0 = a.hong_truong_nhom if a.hong_truong_nhom is not None else a.doi_doi_hinh
        su_kien.append((t0, "Trưởng nhóm đã hỏng, các xe đang bầu lại" if khoa == "recover_t" else "Đã phát lệnh đổi sang chữ Y"))
        if np.isfinite(o[khoa][e]):
            su_kien.append((t0 + o[khoa][e], ("Đã có trưởng nhóm mới" if khoa == "recover_t" else "Đã vào đội hình mới") + f" sau {o[khoa][e]:.2f} giây"))
    print(f"{int(dat.sum())}/{a.so_lan} lượt đạt; vẽ lượt số {e + 1}" + ("" if dat.any() else " (lượt này KHÔNG đạt)"))
    ve(rec, sim, e, tieu_de, su_kien, a.ra)
    print("Đã lưu", a.ra)


if __name__ == "__main__":
    main()
