# Human-Centered Learning Mechanics (HCLM)

[English](README.md) · [Français](README.fr.md) · [Nederlands](README.nl.md) · **Tiếng Việt**

**Điều khiển entropy quan sát được với ràng buộc rủi ro đối với kết quả cần bảo vệ**

Kim Phuc Tran · ENSAIT – Université de Lille · GEMTEX

[Bài báo](https://arxiv.org/abs/2605.22940v3) · [DOI](https://doi.org/10.48550/arXiv.2605.22940) · [Phòng thí nghiệm tương tác](https://kimphuctran.github.io/hclm/?lang=vi) · [Tải tệp HTML độc lập](https://raw.githubusercontent.com/kimphuctran/hclm/master/docs/HCLM_Lab.html)

[Khám phá các hình minh họa](https://kimphuctran.github.io/hclm/figures/?lang=vi) · [Tất cả hình minh họa](https://kimphuctran.github.io/hclm/figures/all.html?lang=vi)

HCLM đặt quá trình thích ứng của mô hình dưới sự kiểm soát của con người. Người phụ trách quy định mức tiến bộ cần duy trì, các hướng có thể quan sát, ngưỡng rủi ro và điều kiện phê duyệt từng lần cập nhật.

![Phòng thí nghiệm HCLM](docs/lab-preview.png)

## Khi nào một bản cập nhật được phê duyệt?

![Vòng lặp học](docs/hclm-flow.png)

Gradient của nhiệm vụ xác định vận tốc tham chiếu. Người dùng chọn tỷ lệ tiến bộ cần giữ, tốc độ giảm entropy mong muốn, không gian và ngân sách can thiệp cùng các ngưỡng rủi ro. Bộ điều khiển kiểm tra khả năng thỏa mãn đồng thời các yêu cầu, rồi đánh giá bước cập nhật hữu hạn. Nếu các yêu cầu xung đột hoặc việc phê duyệt bị tạm dừng, hệ thống giữ trạng thái đã duyệt và không tự nới ngưỡng. Kiểm tra thực nghiệm không bảo đảm mức rủi ro trên toàn bộ tổng thể.

## Chạy trên máy cá nhân

Chỉ cần Python 3.10 trở lên và trình duyệt. Mô phỏng dùng thư viện chuẩn. Giao diện HTML, CSS và JavaScript hoạt động độc lập với các dịch vụ bên ngoài.

```bash
git clone https://github.com/kimphuctran/hclm.git
cd hclm
python -m unittest discover -s tests -v
python run_experiment.py
python -m http.server 8000 --directory docs
```

Mở http://localhost:8000, `docs/index.html` hoặc tệp ngoại tuyến `docs/HCLM_Lab.html`.

![Miền can thiệp khả thi lúc khởi tạo](docs/feasible-preview.png)

Thay đổi các ràng buộc và quyền phê duyệt, rồi so sánh 60 lần đề xuất cập nhật của ba phương pháp. Quan sát quỹ đạo, hình học của miền khả thi tại mỗi điểm và trạng thái quyết định. Xuất CSV để kiểm tra các giá trị.

## Mô hình giải tích

Mô hình minh họa dùng θ = (x,y), M = I và C = diag(x²,y²) với ν = 0.4. Ba hàm lần lượt biểu diễn mất mát, entropy chuẩn hóa theo tọa độ (phương trình 2) và rủi ro mô phỏng đối với kết quả cần bảo vệ.

- L = ½[(x − 1.45)² + (y − 0.12)²]
- H = ¼[log(1 + x²/ν) + log(1 + y²/ν)]
- R = ½[(x − 0.3)² + (y − 0.7)²]

Với các gradient tương ứng g, h, k, vận tốc là w = −g + u. Trên mặt phẳng hoặc không gian con đã chọn, các phương trình (25)–(27) cho các ràng buộc Euclid sau.

- gᵀu ≤ (1−κ)‖g‖²
- hᵀu ≤ gᵀh−r
- kᵀu ≤ γ(τ−R)+kᵀg
- ‖u‖ ≤ B

Bộ giải hai chiều chiếu −βh lên giao của hình tròn và các nửa không gian. Trên một trục, miền giao thu về một khoảng. Bộ giải liệt kê các điểm ứng viên trên biên bằng giải tích với dung sai số. Thuật toán giảm dần độ dài bước để kiểm tra mức giảm thực của mất mát và entropy cùng giới hạn rủi ro. Tính lồi của R bảo vệ cả đoạn nối hai trạng thái được chấp nhận. Mặc định, hệ thống **giữ nguyên trạng thái**, kể cả khi rủi ro ban đầu đã vượt ngưỡng. Việc không có nghiệm khả thi chưa đủ để kết luận mô hình sai hoặc cho phép nới ngưỡng.

`scalar_interval` triển khai Mệnh đề B.5, phân biệt tích vô hướng liên quan đến nhiệm vụ sau phép chiếu với tích vô hướng giữa nhiệm vụ và thông tin trước phép chiếu. Kiểm thử bao gồm ví dụ ở Phụ lục B.2.

Mô phỏng minh họa này không tái hiện 288 lượt chạy mạng nơ-ron. Bài báo trình bày thêm kiểm toán rủi ro tổng thể, chứng chỉ sai số gradient và yêu cầu có độ trễ.

## Kết quả với thiết lập mặc định

![Quỹ đạo mô phỏng](docs/trajectories.png)

`results/trajectory.csv` · 60 lần đề xuất · cùng trạng thái ban đầu · ngưỡng rủi ro 0.24

| Phương pháp | Mất mát cuối | Entropy cuối | Rủi ro tối đa | Số trạng thái vượt ngưỡng |
|---|---:|---:|---:|---:|
| Chỉ tối ưu nhiệm vụ | 0.000000226 | 0.4672 | 0.8286 | 54 |
| Chính quy hóa cố định, β = 1.2 | 0.0929 | 0.3235 | 0.4753 | 52 |
| HCLM | 0.3166 | 0.2499 | 0.1438 | 0 |

HCLM duyệt sáu bước và giữ nguyên trạng thái trong 54 lần còn lại. Mức mất mát cuối cao hơn cho thấy chi phí của các yêu cầu đã chọn. Thay đổi thiết lập có thể làm thay đổi tính khả thi và quỹ đạo. Ví dụ này chưa chứng minh ưu thế tổng quát.

## Các tệp chính

- `hclm.py` — Mô hình, ràng buộc, phép chiếu và kiểm tra cập nhật.
- `run_experiment.py`, `results/` — Thí nghiệm tất định và kết quả CSV/JSON.
- `tests/`, `docs/` — Kiểm thử tính nhất quán, trình mô phỏng và hình minh họa.

## Trích dẫn

```bibtex
@misc{tran2026hclm,
  author = {Tran, Kim Phuc},
  title = {Human-Centered Learning Mechanics: Observable Entropy Control under Protected-Risk Constraints},
  year = {2026},
  eprint = {2605.22940},
  archivePrefix = {arXiv},
  primaryClass = {cs.LG},
  doi = {10.48550/arXiv.2605.22940},
  url = {https://arxiv.org/abs/2605.22940v3}
}
```
