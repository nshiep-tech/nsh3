# NSH3 - Swarm Autobots

**NGUYỄN SỸ HIỆP** - Trường Đại học Công nghệ Thông tin và Truyền thông (ICTU), Đại học Thái Nguyên

Kho này để chạy thử và tham khảo mô phỏng bầy xe [Swarm Autobots](https://github.com/Maaz-qureshi98/Swarm-Autobots) của Maaz Ahmad Qureshi, Sehrish Gul, Hammad Liaqat và Saleem Aslam. Thuật toán, bộ mô phỏng và phần mềm ESP32 là của họ. Phần thêm vào ở đây chỉ là cách chạy và chú thích tiếng Việt.

Bốn xe giữ đội hình, chỉ nói chuyện bằng ESP-NOW phát quảng bá nên tin có thể mất. Trưởng nhóm được bầu qua nhịp tim: xe trưởng nhóm im lặng thì xe khác lên thay.

![Trưởng nhóm hỏng, xe khác lên thay](hinh/hong_truong_nhom.gif)

## Chạy trên điện thoại hoặc trình duyệt

[Mở trong Google Colab](https://colab.research.google.com/github/nshiep-tech/nsh3-swarm-autobots/blob/main/colab/swarm_autobots.ipynb), rồi bấm chạy từng ô. Không cần cài gì, không cần GPU.

## Chạy trên máy tính

```bash
git clone https://github.com/nshiep-tech/nsh3-swarm-autobots.git
cd nsh3-swarm-autobots
pip install -r requirements.txt
python3 chay_mo_phong.py --hong-truong-nhom 12
```

| Muốn xem | Thêm vào sau `python3 chay_mo_phong.py` |
|---|---|
| Mất 60% tin, có 2 vật cản lạ | `--mat-tin 0.6 --vat-can-la 2` |
| Trưởng nhóm hỏng ở giây 12 | `--hong-truong-nhom 12` |
| Đổi tam giác sang chữ Y ở giây 12 | `--doi-doi-hinh 12` |
| Bảng số liệu theo mức mất tin | `--bang` |

Kết quả là ảnh động `ket_qua.gif`.

## Kết quả chạy thử (24/12/2026)

Đội hình chữ Y, 4 xe, 40 lượt mỗi mức, lệnh `--bang`:

| Mất tin | Tới đích | Lệch đội hình thật | Hồi phục khi mất trưởng nhóm |
|---|---|---|---|
| 0% | 100% | 0,187 m | 1,65 giây |
| 20% | 100% | 0,188 m | 1,65 giây |
| 40% | 100% | 0,190 m | 1,75 giây |
| 60% | 100% | 0,190 m | 1,95 giây |

- Hồi phục được trong 98% số lượt (39 trên 40).
- Tính chặt hơn, tức là lúc dừng mọi xe lệch dưới 0,5 m và không va chạm, thì đạt 88-89% (100 lượt mỗi mức). Các lượt trượt đều do xe lệch vị trí, không do va chạm.
- Đây là mô phỏng. Theo tác giả, phần bầu trưởng nhóm, đổi đội hình và dự đoán chưa chạy trên xe thật.

## Trong kho có gì

- `chay_mo_phong.py`, `colab/`, `hinh/`: phần thêm vào để chạy thử.
- `swarm_autobots/`: mã gốc, bản [5475d55](https://github.com/Maaz-qureshi98/Swarm-Autobots/tree/5475d55563025899f3d8e421d5c9ffd1e3474ab7) ngày 15/12/2026.
  - `sim/`: bộ mô phỏng. Kênh ESP-NOW có mất tin nằm trong `sim/core.py`, hàm `comm_step`.
  - `firmware/`: phần mềm ESP32 và bài đo mất tin `espnow_loss_test`.
  - `ros2_ws/`: gói ROS 2 Jazzy.

Khác với bản gốc: ảnh chụp và ảnh CAD không được chép sang, vì tác giả giữ bản quyền. README gốc trỏ ảnh về kho của họ. Vì vậy lệnh `make figs` của bản gốc sẽ thiếu ảnh nếu chạy ở đây.

## Giấy phép

Mã gốc theo [giấy phép MIT](LICENSE), © 2021-2026 Maaz Ahmad Qureshi, Sehrish Gul, Hammad Liaqat, Saleem Aslam. Bài báo của họ đang chuẩn bị, nên khi dùng hãy dẫn về kho gốc.
