# HCLM — CÓ THỂ TIN TƯỞNG BẢN CẬP NHẬT AI TIẾP THEO KHÔNG?

[English](README.md) · [Français](README.fr.md) · [Nederlands](README.nl.md) · **Tiếng Việt**

**HUMAN-CENTERED LEARNING MECHANICS**  
[Kim Phuc Tran](https://orcid.org/0000-0002-6005-1497) · ENSAIT, Université de Lille · GEMTEX

[Thử mô phỏng](https://kimphuctran.github.io/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/?lang=vi#lab) · [Đọc bản tiền ấn phẩm](https://arxiv.org/abs/2605.22940) · [Khám phá các hình minh họa](https://kimphuctran.github.io/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/figures/?lang=vi) · [Tải phiên bản ngoại tuyến](https://raw.githubusercontent.com/kimphuctran/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/master/docs/HCLM_Lab.html)

**Tôi phát triển Human-Centered Learning Mechanics (HCLM) với một nguyên tắc lấy con người làm trung tâm.** Chuyên gia dùng kiến thức và kinh nghiệm thực tế để định hướng cách AI học. Họ xác định điều mô hình cần cải thiện, điều phải giữ được và khi nào cần tạm dừng cập nhật.

Hãy hình dung một chiếc xe tự hành đi tới giao lộ khuất tầm nhìn. Xe nhích lên, phát hiện một người đi xe đạp rồi dừng lại. Nhật ký ghi nhận xe đã dừng kịp. Một giáo viên dạy lái xe có thể đặt ra câu hỏi mà nhật ký chưa trả lời được.

> **Chiếc xe đã phải lấn vào đường đi của người đi xe đạp bao xa mới nhìn thấy họ?**

## Tri thức chuyên môn thay đổi cách AI học như thế nào?

1. **Chuyên gia nhận ra rủi ro bị bỏ sót.** Ngay lúc nhích lên để quan sát, xe đã có thể gây nguy hiểm. Nếu chỉ đánh giá xe có dừng kịp hay không, ta sẽ bỏ qua rủi ro này.
2. **Nhóm kỹ thuật biến kinh nghiệm đó thành tiêu chí kiểm tra.** Trong mô phỏng, kỹ sư có thể đo quãng đường xe lấn vào làn đường cắt ngang trước khi quan sát được dòng xe cắt ngang. Chuyên gia an toàn lựa chọn những kiểu giao lộ cần thử và xác định giới hạn cho phép.
3. **Tiêu chí ấy định hướng từng bước cập nhật.** Khi nhóm kỹ thuật đã đưa đại lượng này vào quá trình học, HCLM có thể tìm cách cải thiện hiệu quả thực hiện nhiệm vụ trong giới hạn đã đặt. Nếu mọi bước thử đều không đạt, hệ thống giữ nguyên mô hình. Nhóm phụ trách có thể xem xét các điều kiện xung đột, thu thập thêm bằng chứng hoặc điều chỉnh thiết kế. Ngay cả khi mọi kiểm tra đều đạt, con người vẫn có quyền tạm dừng cập nhật.

Đây là ví dụ về cách thiết kế phép kiểm tra. [Mô phỏng giao lộ](https://github.com/kimphuctran/autonomy-frontier-theorem) nghiên cứu rủi ro khi xe di chuyển để mở rộng tầm nhìn. Phòng thí nghiệm HCLM dưới đây dùng một mô hình toán học đơn giản hơn để người đọc có thể theo dõi từng bước.

## Vì sao lần cập nhật thứ bảy phải dừng?

[![Ở lần thứ bảy, tốc độ giảm entropy khả thi tối đa đã thấp hơn mức yêu cầu.](docs/figures/feasibility.png)](https://kimphuctran.github.io/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/figures/?lang=vi#feasibility)

Trong mô phỏng hai tham số, sáu lần cập nhật đầu tiên làm giá trị hàm mất mát giảm từ **1,0375 xuống 0,3166**. Đến lần thứ bảy, chỉ số rủi ro vẫn ở **0,1438**, thấp hơn ngưỡng **0,24**. Vậy vì sao phải dừng?

Nhóm nghiên cứu còn yêu cầu giảm một đại lượng đo độ phân tán của các biểu diễn bên trong mô hình. Khi giữ nguyên các ràng buộc còn lại, tốc độ giảm cục bộ tối đa chỉ đạt khoảng **0,01275**. Mức yêu cầu là **0,05**. HCLM phát hiện xung đột này trước khi thay đổi mô hình.

**Tự kiểm tra trong [phòng thí nghiệm tương tác](https://kimphuctran.github.io/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/?lang=vi#lab)**

1. Chọn **Cân bằng**, sau đó bấm **Một bước** bảy lần. Ở lần thứ bảy, mô hình giữ nguyên trạng thái.
2. Chỉ đổi **Mức giảm entropy r** thành **0.01**. Mô phỏng tự khởi động lại. Bấm bảy lần như trước. Sáu trạng thái đầu giống hệt nhau, nhưng lần cập nhật thứ bảy được chấp nhận.
3. Bỏ chọn **Đã cấp quyền** và thử lại. Ngay cả một bước khả thi cũng phải chờ phê duyệt.

Ngưỡng rủi ro vẫn là **0,24** trong cả hai lần chạy. Điều thay đổi là tốc độ nén thông tin mà nhóm yêu cầu. Chuyên gia có thể xem xét liệu yêu cầu này có giúp ích cho nhiệm vụ hay không và cần bằng chứng nào để điều chỉnh nó.

## HCLM giúp kiểm soát độ tin cậy của AI như thế nào?

Sai số trung bình có thể giảm trong khi mô hình mất khả năng xử lý những trường hợp hiếm. Cấu trúc biểu diễn bên trong mô hình cũng có thể thay đổi dù kết quả dự đoán vẫn như cũ. HCLM theo dõi riêng **hiệu quả thực hiện nhiệm vụ, thông tin trong biểu diễn và những kết quả cần bảo vệ**.

Trong mô phỏng, hướng ngược với gradient của hàm mất mát cho biết nên thay đổi tham số theo hướng nào để giảm sai số cục bộ. Trong số các phương án thỏa mãn ràng buộc cục bộ, bộ điều khiển chọn phương án gần nhất với đề xuất điều chỉnh entropy ban đầu. Sau đó, nó kiểm tra kết quả thực tế của bước cập nhật. **Chuyên gia đánh giá xem thước đo rủi ro đã phản ánh đúng điều cần bảo vệ hay chưa.** Mô hình có thể vượt qua mọi phép kiểm tra mà vẫn bỏ sót mối nguy chưa từng được đo.

| Câu hỏi | Cách kiểm tra |
|---|---|
| Mức cải thiện tối thiểu là bao nhiêu? | Giữ một tỷ lệ đã định của mức cải thiện cục bộ mà hướng giảm theo gradient của nhiệm vụ có thể đem lại. |
| Mô hình được phép thay đổi đến đâu? | Chỉ điều chỉnh hướng học trong không gian con quan sát được và trong giới hạn can thiệp đã định. |
| Kết quả nào cần được bảo vệ? | Kiểm tra đồng thời yêu cầu về thông tin và giới hạn rủi ro. Dù hiệu quả tăng mạnh, mô hình vẫn phải tuân thủ ngưỡng bắt buộc. |
| Bước cập nhật thực tế có đạt yêu cầu? | Thử bước cập nhật với độ dài hữu hạn, rút ngắn nếu cần và giữ nguyên mô hình nếu mọi bước đã thử đều không đạt. |
| Ai có quyền quyết định? | Người phụ trách có thể tạm dừng cập nhật. Mô phỏng ghi lại lý do dừng và cho phép xuất dữ liệu từng bước để kiểm tra. |

[Xem vòng lặp học](docs/hclm-flow.png) · [Xem giao diện mô phỏng](docs/lab-preview.png) · [Đọc mã bộ điều khiển](hclm.py) · [Xem các kiểm thử](tests/test_hclm.py)

## Trong lĩnh vực của bạn, điều gì cần được bảo vệ?

Các nghiên cứu liên quan dưới đây xem xét từng khía cạnh của việc ra quyết định. Mỗi nghiên cứu có mô hình và giả định riêng. Phòng thí nghiệm HCLM trong kho này minh họa cơ chế cập nhật bằng mô hình hai tham số.

### Chất lượng công nghiệp, xe tự hành và điều khiển bằng AI

- **Chất lượng công nghiệp.** Hai quy trình chẩn đoán đều bỏ sót mười máy bơm bị lỗi. Nếu hai nhóm máy bị bỏ sót hoàn toàn khác nhau, việc thay quy trình có thể làm mất mười chẩn đoán đúng. [MIPST-KNOW](https://kimphuctran.github.io/MIPST-KNOW/?lang=vi) đặt câu hỏi nên đo thêm đại lượng nào để giảm bất định trong phạm vi ngân sách thử nghiệm.
- **Xe tự hành.** Tại giao lộ khuất tầm nhìn, xe có thể phải nhích lên mới quan sát được dòng xe cắt ngang. Ngay cả khi cuối cùng xe vẫn chờ, việc nhích lên đã khiến xe chịu thêm rủi ro. [Mô phỏng giao lộ](https://github.com/kimphuctran/autonomy-frontier-theorem) cho thấy lấy giá trị trung bình trên nhiều giao lộ có thể che khuất rủi ro ở một vị trí cụ thể.
- **Điều khiển bằng AI.** Bộ điều khiển có thể xác định được lệnh đánh lái đầu tiên trước khi tối ưu xong toàn bộ quỹ đạo. [Directional MPC](https://github.com/kimphuctran/directional-mpc) kiểm tra xem phần bất định còn lại có thể làm thay đổi lệnh đó hay không. Thử nghiệm ngoại tuyến này chỉ xét lệnh đầu tiên. Độ an toàn của toàn bộ quỹ đạo cần được đánh giá riêng.

### Kinh tế, tài chính và giáo dục

- **Kinh tế và đầu tư.** Một dự báo nhu cầu mới có thể khiến doanh nghiệp mua thiết bị sớm hơn dù khó thu hồi vốn nếu đổi ý. Trong [mô phỏng đầu tư](https://kimphuctran.github.io/ai-investment-confidence/?lang=vi), hãy thay đổi trọng số dành cho dự báo của AI. Thời điểm đầu tư thay đổi vì nhu cầu tốt lên hay vì nhà quản lý tin tưởng AI hơn?
- **Tài chính.** Bộ phận ngân quỹ có thể kiểm tra thêm tám giao dịch trong số 48 khoản thanh toán. Khi nhiều ước lượng rủi ro cùng sai theo một hướng, bảng xếp hạng mới có thể loại một nhà cung cấp quan trọng khỏi danh sách cần kiểm tra. [Mô phỏng thanh toán](https://kimphuctran.github.io/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/figures/erp-review.html?lang=vi) so sánh các danh sách khi còn bất định. Quyền duyệt thanh toán vẫn thuộc về con người.
- **Giáo dục.** Trợ giảng AI có thể giúp người học trả lời đúng hơn hôm nay nhưng làm giảm cơ hội tự luyện tập. Trong [mô phỏng quá trình học](https://kimphuctran.github.io/human-ai-co-adaptation/?lang=vi), nhóm được cho đáp án trực tiếp đạt kết quả tốt hơn khi luyện tập. Một tuần sau, khi không còn trợ giúp, tỷ lệ trả lời đúng là **54,10%** ở nhóm này và **76,54%** ở nhóm được hướng dẫn tự làm. Nếu cập nhật trợ giảng, ta nên ưu tiên kết quả nào?

### Khám phá tri thức khoa học với AI

**Quan sát nào có thể khiến chúng ta thay đổi kết luận?** Khi hai giả thuyết cùng giải thích được dữ liệu hiện có, hãy tìm một thí nghiệm mà chúng dự đoán kết quả khác nhau. Nhóm nghiên cứu có thể ghi trước điểm bất đồng, chi phí thu thập bằng chứng và kết quả nào sẽ khiến họ đổi hướng. [Xem ví dụ về hai giả thuyết cạnh tranh](https://kimphuctran.github.io/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/figures/?lang=vi#chatbot).

Hai hướng nghiên cứu sau minh họa cách áp dụng nguyên tắc này vào việc đánh giá mô hình.

| Lĩnh vực | Điều gì có thể sai? | Bằng chứng cần có trước khi cập nhật |
|---|---|---|
| Tìm kiếm thuốc mới | Mô hình xếp hạng tốt hơn trên các họ hợp chất quen thuộc nhưng lại quá tự tin khi gặp họ hợp chất mới. | Kiểm tra xem độ tin cậy dự báo có phù hợp với kết quả quan sát trên các họ hợp chất được giữ riêng để đánh giá hay không. Chuyển các trường hợp thiếu căn cứ cho chuyên gia thẩm định độc lập. |
| Khám phá vật liệu mới | Mô hình ưu tiên một vật liệu composite tái chế có độ bền cơ học cao hơn, nhưng mức tăng chỉ xuất hiện ở một lô sản xuất. | Đối chiếu độ bền cơ học và khả năng duy trì tính năng theo thời gian trên các lô độc lập. Giữ khuyến nghị cũ nếu lợi ích không lặp lại hoặc tuổi thọ thấp hơn ngưỡng quy định. |

Đây là các đề xuất nghiên cứu. Kho này chưa báo cáo kết quả thử nghiệm tìm thuốc hay phát triển vật liệu mới.

## Bằng chứng thực nghiệm cho thấy điều gì?

[Phiên bản 4 của bản tiền ấn phẩm](https://arxiv.org/abs/2605.22940v4) trình bày 288 lượt chạy mạng nơ-ron và các thí nghiệm tiếp theo. Khi tăng mức nén, một số mô hình dự đoán kém hơn trên dữ liệu được giữ riêng để đánh giá. Trong thí nghiệm Fashion-MNIST, phần lớn mức cải thiện khi phân phối dữ liệu thay đổi đến từ việc cân bằng mục tiêu cần bảo vệ. Vì thế, mô phỏng cho phép xem xét từng đại lượng riêng biệt.

Kết quả kiểm tra phụ thuộc vào bằng chứng và những tình huống đã xét. Dữ liệu thiếu, sai số đo và điều kiện vận hành thay đổi đều có thể ảnh hưởng đến quyết định áp dụng bản cập nhật. Khi dừng cập nhật, hệ thống giữ nguyên tham số cũ. Nếu mô hình cũ đã vượt ngưỡng rủi ro, người vận hành vẫn cần phương án dự phòng.

### Tái lập 60 lần đề xuất cập nhật

![Hàm mất mát, entropy biểu diễn và rủi ro của ba phương pháp trong mô phỏng](docs/trajectories.png)

Ba phương pháp xuất phát từ cùng một trạng thái với ngưỡng rủi ro mô phỏng **0,24**. [Kiểm tra từng bước](results/trajectory.csv) · [Xem kết quả tổng hợp](results/summary.json)

| Phương pháp | Mất mát cuối | Entropy cuối | Rủi ro tối đa | Số trạng thái vượt ngưỡng |
|---|---:|---:|---:|---:|
| Chỉ tối ưu nhiệm vụ | 0,000000226 | 0,4672 | 0,8286 | 54 |
| Chính quy hóa entropy cố định, β = 1,2 | 0,0929 | 0,3235 | 0,4753 | 52 |
| HCLM | 0,3166 | 0,2499 | 0,1438 | 0 |

HCLM chấp nhận **6 lần cập nhật**. Trong **54 lần còn lại**, cùng một yêu cầu bất khả thi được lặp lại ở cùng một trạng thái. Đổi lại việc giữ đúng các ràng buộc, giá trị hàm mất mát cuối cao hơn. Thay đổi yêu cầu có thể làm thay đổi quỹ đạo học.

## Chạy trên máy cá nhân

Mô phỏng sử dụng Python 3.10 trở lên và thư viện chuẩn. Phòng thí nghiệm trên trình duyệt chạy hoàn toàn trên thiết bị của bạn.

```bash
git clone https://github.com/kimphuctran/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE.git
cd HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE
python -m unittest discover -s tests -v
python run_experiment.py
python -m http.server 8000 --directory docs
```

Mở [localhost:8000](http://localhost:8000). Bạn cũng có thể mở [docs/index.html](docs/index.html) trong bản sao trên máy hoặc dùng [tệp HTML độc lập](docs/HCLM_Lab.html) khi ngoại tuyến.

<details>
<summary><strong>Cơ sở toán học, cách triển khai và giới hạn của mô phỏng</strong></summary>

Số thứ tự các phương trình bên dưới theo [phiên bản 3 của bản tiền ấn phẩm](https://arxiv.org/pdf/2605.22940v3), tài liệu kỹ thuật dùng để xây dựng mô phỏng này.

![Miền can thiệp khả thi lúc khởi tạo](docs/feasible-preview.png)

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

### Các tệp chính

- `hclm.py` — Mô hình, ràng buộc, phép chiếu và kiểm tra cập nhật.
- `run_experiment.py`, `results/` — Thí nghiệm tất định và kết quả CSV/JSON.
- `tests/`, `docs/` — Kiểm thử tính nhất quán, trình mô phỏng và hình minh họa.

</details>

## Trích dẫn

[Bản tiền ấn phẩm HCLM](https://arxiv.org/abs/2605.22940) · [DOI](https://doi.org/10.48550/arXiv.2605.22940) · [Tất cả hình minh họa](https://kimphuctran.github.io/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE/figures/all.html?lang=vi)

```bibtex
@misc{tran2026hclm,
  author = {Tran, Kim Phuc},
  title = {Human-Centered Learning Mechanics: Observable Entropy Control under Protected-Risk Constraints},
  year = {2026},
  eprint = {2605.22940},
  archivePrefix = {arXiv},
  primaryClass = {cs.LG},
  doi = {10.48550/arXiv.2605.22940},
  url = {https://arxiv.org/abs/2605.22940}
}
```
