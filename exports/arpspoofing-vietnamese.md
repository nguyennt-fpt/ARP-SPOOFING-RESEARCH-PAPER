# Học Máy Hành Vi cho Phát Hiện ARP Spoofing Học Được "Biểu Hiện" của Cuộc Tấn Công: Khả Năng Tổng Quát Hóa Xuyên Công Cụ và Xuyên Ngữ Cảnh Có Thể Dự Đoán Được Từ Tính Ổn Định Của Đặc Trưng

*(Bản dịch tiếng Việt của: "Behavioral ML for ARP-Spoofing Detection Learns the Attack's Manifestation: Cross-Tool and Cross-Context Generalization Is Predictable from Feature Stability")*

**NGUYEN Thanh Nguyen**
Khoa Công nghệ Thông tin, Trường Đại học FPT, Thành phố Hồ Chí Minh, Việt Nam

---

## Tóm tắt (Abstract)

Giả mạo ARP (Address Resolution Protocol spoofing) vẫn là một cơ chế nền tảng ở tầng 2 (layer-2) tạo điều kiện cho các cuộc tấn công trung gian (man-in-the-middle, MITM), và một khối lượng lớn tài liệu nghiên cứu báo cáo các bộ phát hiện dựa trên học máy (machine learning, ML) đạt độ chính xác 94–100% từ các đặc trưng hành vi (behavioral features) của lưu lượng mạng. Chúng tôi chỉ ra rằng những con số này thực chất là sản phẩm phụ (artifact) của quy trình đánh giá, và các đặc trưng hành vi bên dưới thực ra mã hóa *biểu hiện* (manifestation) của cuộc tấn công — một hàm phụ thuộc đồng thời vào công cụ tấn công (attack tool) và bối cảnh triển khai (deployment context) — chứ không phải một bất biến (invariant) của bản thân ARP spoofing. Sử dụng một testbed VMware có kiểm soát, trong đó mạng được giữ cố định trong khi công cụ tấn công và bối cảnh triển khai được thay đổi độc lập với nhau, chúng tôi nhận thấy việc chia tập train/test ngẫu nhiên làm "thổi phồng" độ chính xác của Random Forest lên tới 0.999 trên chính bộ dữ liệu của mình, trong khi một cách đánh giá có cấu trúc, không rò rỉ dữ liệu (leakage-free) lại cho thấy khả năng tổng quát hóa rất mong manh. Điều quan trọng là, sự mong manh này không phải ngẫu nhiên như tung đồng xu: nó có thể dự đoán được thông qua phân tích tính ổn định của đặc trưng (feature-stability analysis). Một bộ phát hiện hành vi chỉ tổng quát hóa được qua một sự dịch chuyển phân phối (distribution shift) đúng khi đặc trưng phân biệt (discriminative feature) của công cụ đó ổn định qua sự dịch chuyển ấy — tổng quát hóa tốt với một số công cụ (scapy đạt recall 1.00, bettercap 0.99) nhưng không tốt với công cụ khác (low-and-slow chỉ 0.01); và khi giữ cố định công cụ, mô hình có thể "dễ vỡ theo ngữ cảnh" (context-fragile) (arpspoof: 1.00 khi kiểm thử trong cùng phân phối huấn luyện [in-sample], nhưng chỉ còn 0.025 khi huấn luyện trên mạng cô lập rồi kiểm thử trên mạng bận rộn) hoặc "bền vững theo ngữ cảnh" (context-robust) (bettercap: 1.00/1.00), tùy theo đặc trưng chủ đạo của nó có phản ứng theo mạng (*reactive*) hay là nội tại của công cụ (*intrinsic*). Chúng tôi cũng chỉ ra thêm rằng tín hiệu quan hệ (relational) dựa trên xung đột ràng buộc ARP quan sát được (observed-ARP binding-conflict) cũng phụ thuộc vào ngữ cảnh — nó đòi hỏi host hợp pháp phải phát ra một yêu sách (claim) cạnh tranh — do đó không mô hình nào bất biến theo ngữ cảnh cả; điều duy nhất thoát khỏi sự phụ thuộc này là một nguồn ràng buộc có thẩm quyền (*authoritative* binding source), và đây chính xác là lý do vì sao các phương pháp phát hiện neo theo DHCP (DHCP-anchored, ví dụ ARProof) tổng quát hóa tốt. Chúng tôi trình bày các kết quả này như một giả thuyết với bằng chứng hỗ trợ ban đầu, giới hạn trong phạm vi bốn công cụ và một testbed duy nhất đã nghiên cứu, đồng thời xác định rằng ARP spoofing tốc độ thấp (low-rate) đánh bại mọi bộ phát hiện mà chúng tôi đã thử nghiệm.

**Từ khóa (Index Terms):** ARP spoofing, phát hiện xâm nhập (intrusion detection), học máy (machine learning), khả năng tổng quát hóa (generalization), rò rỉ dữ liệu (data leakage), phương pháp đánh giá (evaluation methodology), tấn công trung gian (man-in-the-middle).

---

## I. Giới thiệu (Introduction)

ARP là một giao thức không trạng thái (stateless) và không xác thực (unauthenticated), do đó một host có thể đầu độc bảng ARP cache của nạn nhân bằng cách phát ra các gói reply giả mạo, gán địa chỉ MAC của kẻ tấn công vào một địa chỉ IP hợp pháp, từ đó cho phép chặn bắt lưu lượng theo kiểu tấn công trung gian (MITM) [1], [2]. Mối đe dọa này đã được hiểu rõ, nhưng việc phát hiện vẫn đáng để xem xét lại vì các bộ phát hiện dựa trên ML gần đây báo cáo độ chính xác gần như hoàn hảo dựa trên các đặc trưng hành vi như tỉ lệ request/reply của ARP, tỉ lệ reply không được yêu cầu (unsolicited-reply), và các bất nhất quán trong ràng buộc MAC–IP [1], [3]–[6].

Một loạt nghiên cứu trước đây đã cảnh báo rằng những con số như vậy có thể bị thổi phồng bởi phương pháp đánh giá. Sommer và Paxson lập luận rằng ML áp dụng cho phát hiện xâm nhập mạng là đặc biệt khó — vì khoảng cách ngữ nghĩa (semantic gap), ngụy biện tỉ lệ nền (base-rate fallacy), và sự khó khăn trong việc đánh giá đúng đắn [7]. Arp và cộng sự liệt kê hiện tượng "rình mò dữ liệu" (data snooping, P3) và "tương quan giả" (spurious correlations, P4) là những cạm bẫy phổ biến, trong đó mô hình học được một artifact của tập dữ liệu thay vì học được bản chất hiện tượng thực sự [8]; đây là một biểu hiện cụ thể của cuộc khủng hoảng tái lập (reproducibility crisis) do rò rỉ dữ liệu gây ra trên diện rộng trong khoa học dựa trên ML [9]. Các nghiên cứu đánh giá chéo (cross-evaluation) cho thấy các bộ phát hiện xâm nhập mạng sụt giảm từ ∼95% (trong cùng một bộ dữ liệu, within-dataset) xuống còn ∼30% (khi đánh giá chéo giữa các bộ dữ liệu, across datasets) [10], [11]. Riêng đối với ARP, ARProof chứng minh rằng các bộ phát hiện ML huấn luyện trên một bộ dữ liệu smart-home không tổng quát hóa được sang bộ dữ liệu khác, và đề xuất một cơ chế kiểm tra ràng buộc xuyên giao thức (cross-protocol, ARP+DHCP) đạt tỉ lệ phát hiện 100% trên bốn bộ dữ liệu và hai testbed [2].

Những kết quả này đã xác lập được *rằng* ML hành vi tổng quát hóa kém xuyên qua các **bộ dữ liệu/mạng**. Chúng để lại hai câu hỏi còn bỏ ngỏ. Thứ nhất, sự thất bại này bị chi phối bởi *mạng* (thiết bị, cấu trúc liên kết, cách thiết lập thu thập dữ liệu) hay bởi *công cụ tấn công*? Các thí nghiệm cross-dataset gây nhầm lẫn giữa hai yếu tố này, vì thay đổi bộ dữ liệu đồng nghĩa với việc thay đổi cả hai. Thứ hai, *tại sao* — ở mức đặc trưng (feature level) — nó lại thất bại, sự thất bại này có đồng nhất không, và có dự đoán được không? Bài báo này cô lập công cụ tấn công như một biến số bằng cách giữ cố định mạng, đồng thời cô lập thêm *bối cảnh triển khai* (network busyness — độ bận rộn của mạng) đối với một công cụ cố định. Các đóng góp của chúng tôi:

1. **Một đánh giá xuyên công cụ (cross-tool) không rò rỉ dữ liệu, trên mạng cố định.** Độ chính xác khi chia ngẫu nhiên (random-split) trên testbed của chúng tôi đạt 0.999; theo phương pháp leave-one-tool-out, recall dao động từ 1.00 đến 0.01 tùy công cụ bị giữ lại để kiểm thử (Mục V-B).
2. **Một thí nghiệm xuyên ngữ cảnh (cross-context) có kiểm soát, trên cùng một công cụ.** Khi chạy *cùng một* lệnh tấn công trong mạng cô lập so với mạng bận rộn, việc phát hiện trở nên dễ vỡ theo ngữ cảnh (arpspoof) hoặc bền vững theo ngữ cảnh (bettercap) (Mục V-C).
3. **Một cơ chế dự đoán.** Chúng tôi chỉ ra rằng khả năng tổng quát hóa được chi phối bởi việc đặc trưng phân biệt của một công cụ có phản ứng theo mạng (*reactive*) hay là nội tại của công cụ (*intrinsic*), khiến tính bền vững xuyên ngữ cảnh có thể dự đoán trước được từ phân tích tính ổn định của đặc trưng, thay vì chỉ dựa vào tên/nhãn của công cụ (Mục V-D).
4. **Một sự tinh chỉnh về lý do tại sao phát hiện quan hệ (relational) lại hữu ích.** Một tín hiệu xung đột dựa trên ARP quan sát được cũng tự nó phụ thuộc vào ngữ cảnh; chỉ một nguồn ràng buộc có thẩm quyền mới loại bỏ được sự phụ thuộc này, làm rõ thêm động lực cho các phương pháp neo theo DHCP (Mục V-E, Mục VI).

Chúng tôi chủ động giới hạn phạm vi nghiên cứu này như một nghiên cứu đo lường và phương pháp luận (measurement and methodology study) trên một testbed có kiểm soát duy nhất, và trình bày cơ chế này như một giả thuyết với bằng chứng hỗ trợ ban đầu, không phải một quy luật tổng quát. Chúng tôi không đề xuất một bộ phát hiện mới.

---

## II. Bối cảnh và Công trình liên quan (Background and Related Work)

**Học máy hành vi cho ARP spoofing.** Cách tiếp cận phổ biến hiện nay là trích xuất các đặc trưng thống kê theo từng host từ lưu lượng ARP rồi huấn luyện một bộ phân loại có giám sát. Bảng I tóm tắt quy trình đánh giá của các công trình tiêu biểu gần đây. Mô hình chung là đồng nhất: một nguồn tấn công duy nhất và một cách chia tập dữ liệu ngẫu nhiên hoặc phân tầng (stratified), cho ra độ chính xác 94–100%. **Không công trình nào đánh giá theo kiểu huấn luyện-trên-công-cụ-A / kiểm-thử-trên-công-cụ-B trong khi giữ cố định mạng** — đây chính là khoảng trống mà bài báo này giải quyết.

**Các cạm bẫy trong đánh giá và khả năng tổng quát hóa.** Phê bình của Sommer và Paxson [7] cùng bảng phân loại cạm bẫy của Arp và cộng sự [8] đặt nền móng cho vấn đề; Bouke và Abdullah [12] cùng Apicella và cộng sự [13] chứng minh việc rò rỉ dữ liệu trong khâu tiền xử lý/lấy mẫu làm thổi phồng độ chính xác của IDS, một biểu hiện cụ thể của cuộc khủng hoảng tái lập do rò rỉ dữ liệu gây ra trên diện rộng trong khoa học dựa trên ML [9]. Apruzzese và cộng sự cùng Cantone và cộng sự định lượng khoảng cách giữa đánh giá trong-cùng-bộ-dữ-liệu và đánh giá chéo-bộ-dữ-liệu đối với NIDS [10], [11]; Wang và cộng sự nghiên cứu việc giảm thiểu sự dịch chuyển phân phối đặc trưng (feature distribution shift) [14]. Công trình của chúng tôi cụ thể hóa mảng tài liệu này vào riêng ARP và vào hai trục *công cụ* và *ngữ cảnh*, đồng thời cung cấp một cơ chế dự đoán ở mức đặc trưng, thay vì chỉ dừng lại ở việc chỉ ra mức sụt giảm độ chính xác tổng thể.

**Phát hiện dựa trên luật (rule-based) và quan hệ (relational).** Một hướng nghiên cứu lâu đời khác xác thực các ràng buộc IP–MAC thay vì học hành vi: các thiết kế secure-ARP xác thực ràng buộc bằng mật mã học [15], arpwatch/Dynamic ARP Inspection, các cơ chế kiểm tra tính nhất quán dựa trên SDN [16], và các bộ phát hiện dựa trên OpenWrt. ASD của Jeong và cộng sự ghi nhận rằng lưu lượng hợp pháp từ các máy ảo (VM) khách gây ra cảnh báo giả (false positive) cho các bộ phát hiện kiểu ràng buộc, và giải quyết vấn đề này bằng cách dùng các bảng association/ARP/DHCP [17]. ARProof đối chiếu ARP với DHCP để duy trì một ràng buộc có thẩm quyền và báo cáo tỉ lệ phát hiện 100%, đồng thời liệt kê hiện tượng "giả mạo kép" (dual-forge — giả mạo đồng thời cả IP lẫn MAC) như một hạn chế còn bỏ ngỏ [2]. Mục VI sẽ làm rõ thêm *tại sao* mỏ neo có thẩm quyền (DHCP) lại quan trọng đến vậy.

---

## III. Phương pháp luận (Methodology)

**Testbed.** Một mạng Host-Only trên VMware Workstation Pro 17 (VMnet1, 192.168.3.0/24) cô lập thí nghiệm khỏi lưu lượng bên ngoài. Các host (vai trò được cố định trong `config/testbed.json`): một host Windows đóng vai trò gateway (192.168.3.1), một host Ubuntu vừa là nạn nhân vừa là nơi thu thập dữ liệu (.100), một host hợp pháp bổ sung (.103), hai VM khách hợp pháp (.101, .104), và một máy tấn công Kali (.102). Việc thu thập gói tin diễn ra tại máy nạn nhân bằng tshark.

**Đặc trưng (Features).** Với mỗi địa chỉ MAC nguồn trong mỗi cửa sổ thời gian (window), chúng tôi tính toán mười đặc trưng F1–F10 được chuẩn hóa theo tỉ lệ/tần suất hoặc dạng nhị phân, tránh dùng các giá trị đếm tuyệt đối: tỉ lệ reply/request (F1), tỉ lệ reply không được yêu cầu — unsolicited-reply rate (F2), tỉ lệ ARP tự phát — gratuitous-ARP rate (F3), số lần thay đổi ràng buộc MAC–IP trong cửa sổ (F4), độ đa dạng của IP đích (F5), cờ đánh dấu OUI thuộc VM đã biết (F6), tính ổn định của IP nguồn (F7), tỉ lệ reply khớp đúng với request đã gửi (F8), mức độ dồn dập của ARP ở đầu cửa sổ — burst-at-window-start (F9), cờ một-MAC-một-IP/không xung đột (F10). Các cửa sổ có độ dài 30 giây với bước trượt (step) 10 giây (chồng lấn 2/3), tối thiểu 3 gói tin. Chúng tôi sẽ xem xét lại hành vi của F4 đối với các kẻ tấn công đa mục tiêu, tốc độ cao trong Mục V-D.

**Hai trục biến số (mạng được giữ cố định).** Mười một kịch bản cô lập hai trục độc lập. *Công cụ tấn công*: arpspoof/dsniff (S5 một chiều, S6 hai chiều), bettercap (S3), Scapy với OUI Dell bị giả mạo (S4), và một kẻ tấn công tốc độ thấp-và-chậm (low-and-slow) tùy chỉnh ở mức ∼8 gói/phút (S10). *Bối cảnh triển khai* (cùng công cụ, thay đổi mức độ bận rộn): arpspoof trên mạng cô lập (S5/S6) so với mạng bận rộn (S9); bettercap trên mạng bận rộn (S3) so với mạng cô lập (S11). S11 dùng đúng caplet bettercap giống hệt S3; chỉ khác nhau ở số lượng host đang hoạt động khác trong mạng. *Lành tính (Benign)*: lưu lượng bình thường (S1), vòng đời khởi động/nhàn rỗi/khởi động lại của VM (S2, S7, S8).

**Bộ phân loại và quy trình.** Random Forest nhị phân ATTACK-vs-benign (200 cây, trọng số lớp cân bằng — balanced class weights). Chúng tôi so sánh (i) cách chia ngẫu nhiên 80/20 với (ii) leave-one-tool-out (LOTO) và một phép kiểm thử xuyên ngữ cảnh trên cùng một công cụ (same-tool cross-context). Chúng tôi báo cáo thêm một phân rã theo lớp đặc trưng (feature-class decomposition) — đặc trưng theo tốc độ/tần suất (rate: F1, F2, F3, F5, F8, F9) so với đặc trưng quan hệ (relational: F4, F10) — và một luật xung đột ràng buộc đơn giản ở mức cửa sổ (một cửa sổ bị gắn cờ nếu bất kỳ MAC nào trong đó có F10=0).

---

## IV. Thiết lập thực nghiệm (Experimental Setup)

Việc trích xuất đặc trưng được điều khiển qua file cấu hình (`full_study_extract.py`); việc đánh giá nằm trong `loto_cross_tool.py`. Chúng tôi báo cáo giá trị trung bình ± độ lệch chuẩn qua năm seed (42–46). Các khoảng dựa trên seed này chỉ định lượng được sự biến thiên của *mô hình*; nguồn bất định chủ đạo ở đây là việc chỉ có một testbed duy nhất và bốn công cụ, điều mà loại khoảng tin cậy này không nắm bắt được — do đó chúng tôi coi mọi kết luận là các giả thuyết, giới hạn trong phạm vi cấu hình đã nghiên cứu. Vì các cửa sổ chồng lấn nhau 2/3, 2.578 cửa sổ tương ứng với một cỡ mẫu hiệu dụng (effective sample size) n<sub>eff</sub> ≈ n/3 ≈ 859; chúng tôi trích xuất lại với bước trượt 30 giây không chồng lấn (869 cửa sổ, bao gồm cả S11) và xác nhận mọi kết luận vẫn đứng vững (Mục V-G). Tỉ lệ cảnh báo giả trên dữ liệu lành tính (benign false-alarm rate) được đo trên các cửa sổ lành tính được giữ lại riêng để kiểm thử (held-out).

---

## V. Kết quả và Phân tích (Results and Analysis)

### A. Ảo giác trong-cùng-phân-phối (The within-distribution illusion)

Với cách chia ngẫu nhiên 80/20 trên testbed của chúng tôi, Random Forest đạt độ chính xác 0.999 ± 0.002 và bộ phân loại 5-NN đạt 0.998, khớp với các con số ≥ 0.94 trong tài liệu hiện có [1]. Vì các cửa sổ chồng lấn nhau 2/3, các cửa sổ gần-trùng-lặp từ cùng một đợt tấn công rơi vào cả hai phía của việc chia tập dữ liệu — đây là một dạng rò rỉ kiểu rình mò dữ liệu (data-snooping leak) [8]. Các mục tiếp theo sẽ cho thấy con số này không đứng vững khi ta chia tập dữ liệu theo cách tách biệt đúng *cái mà* mô hình thực sự cần phải tổng quát hóa được.

### B. Khả năng tổng quát hóa xuyên công cụ không đồng đều (leave-one-tool-out)

Khả năng tổng quát hóa không đồng nhất kém, cũng không đồng nhất tốt. **Ghi chú về arpspoof:** recall của nó khi giữ lại để kiểm thử không chỉ đơn thuần là nhiễu, mà thực chất mang tính lưỡng cực (bimodal) qua các seed — với cách chia 70/30 trên tập lành tính, 4 trong 5 seed cho recall ≈ 0 (seed 42: 0.00) và một seed (44) cho recall ≈ 0.50, tạo ra kết quả báo cáo là 0.099 ± 0.198; khi huấn luyện trên toàn bộ tập lành tính thay vì chia 70/30, con số này chuyển thành 0.297 ± 0.243 (3 trong 5 seed ≈ 0.50). Do đó chúng tôi không coi đây là một kết quả chủ đạo (headline result) mà chỉ báo cáo như một quan sát về độ nhạy (sensitivity observation): recall chuyển đổi giữa hai điểm hút (attractor) — gần 0 và gần 0.5 — thay vì biến thiên trơn tru. Cảnh báo giả trên dữ liệu lành tính luôn bằng 0 trong mọi trường hợp, nên sự biến thiên này nằm ở recall của tấn công, không phải ở việc cảnh báo quá mức.

**Bảng II — Leave-one-tool-out: recall trên công cụ bị giữ lại để kiểm thử.**

| Công cụ bị giữ lại | Recall (trung bình ± std) | Cảnh báo giả (FA) trên dữ liệu lành tính |
|---|---|---|
| scapy (giả mạo OUI) | 1.000 ± 0.000 | 0.000 |
| bettercap | 0.993 ± 0.014 | 0.000 |
| arpspoof | 0.099 ± 0.198 (không ổn định) | 0.000 |
| low-and-slow | 0.012 ± 0.000 | 0.000 |

### C. Cùng công cụ, khác ngữ cảnh: dễ vỡ so với bền vững (fragile vs. robust)

**Bảng III — Recall xuyên ngữ cảnh trên cùng một công cụ, kèm khoảng tin cậy Wilson 95% (seed 42) trên số lượng phát hiện được khi giữ lại kiểm thử.**

| Công cụ | cô lập → bận rộn | bận rộn → cô lập | in-sample (cùng phân phối) |
|---|---|---|---|
| arpspoof | 0.025 [0.009, 0.072] | 0.004 [0.001, 0.024] | 1.000 |
| bettercap | 1.000 [0.967, 1.000] | 1.000 [0.932, 1.000] | 1.000 |

Cùng một lệnh tấn công arpspoof, khi được học trên mạng cô lập, gần như không thể phát hiện được trên mạng bận rộn (và ngược lại), trong khi bettercap hoàn toàn bền vững theo ngữ cảnh. Độ biến thiên giữa các seed gần bằng 0 ở mọi ô; số lượng mẫu nhỏ ở một số ô (S11 = 53, S9 = 118 cửa sổ tấn công) được phản ánh trực tiếp trong các khoảng Wilson ở trên — ngay cả ở ô bị giới hạn bởi S11 với n = 53, cận dưới vẫn ở mức 0.932, nên cỡ mẫu nhỏ tự nó không giải thích được kết quả bền vững này. Đây là kết quả kiểm soát sắc bén nhất của bài báo: *cùng một cuộc tấn công đánh bại một mô hình được huấn luyện trên chính lệnh tấn công đó, chỉ đơn thuần vì mạng xung quanh đã thay đổi* — nhưng hiệu ứng này lại đặc thù theo từng công cụ, điều mà Mục V-D sẽ giải thích và làm cho nó trở nên dự đoán được.

### D. Cơ chế: tính ổn định của đặc trưng dự đoán được khả năng tổng quát hóa

Giá trị trung bình các đặc trưng trong cửa sổ tấn công cho thấy *đặc trưng nào* mang tín hiệu của mỗi công cụ và liệu nó có ổn định qua sự dịch chuyển hay không (Bảng IV). Đặc trưng phân biệt của arpspoof là F2 (tỉ lệ reply không được yêu cầu), vốn *đảo ngược* theo ngữ cảnh (0.95 → 0.00): một nạn nhân trong mạng bận rộn phát ra các request thật, "mời gọi" (solicit) các reply của kẻ tấn công, do đó một mô hình huấn luyện trên arpspoof-cô-lập sẽ thất bại trên arpspoof-bận-rộn. Ngược lại, bettercap bị bắt bởi các đặc trưng quan hệ, có nội dung phân biệt ổn định xuyên ngữ cảnh.

**Bảng IV — Giá trị trung bình của các đặc trưng trong cửa sổ tấn công, theo công cụ và ngữ cảnh.**

| Nhóm | F2 (không được yêu cầu) | F8 (khớp đúng cặp) | F10 (không xung đột) |
|---|---|---|---|
| arpspoof cô lập (S5/S6) | 0.95 | 0.00 | 0.99 |
| arpspoof bận rộn (S9) | 0.00 | 0.70 | 0.00 |
| bettercap bận rộn (S3) | 0.01 | 0.67 | 0.00 |
| bettercap cô lập (S11) | 0.01 | 0.87 | 0.98 |
| scapy (S4) | 0.95 | 0.00 | 1.00 |

Việc phân rã theo lớp đặc trưng xác nhận rằng không có lớp đặc trưng nào là bất biến trong số các công cụ đã nghiên cứu (Bảng V).

**Bảng V — Recall theo LOTO, phân theo lớp đặc trưng.**

| Công cụ bị giữ lại | Chỉ dùng RATE (tốc độ) | Chỉ dùng RELATIONAL (quan hệ) | Dùng cả hai (ALL) |
|---|---|---|---|
| scapy | 0.984 | 0.000 | 1.000 |
| bettercap | 0.000 | 1.000 | 0.993 |
| arpspoof | 0.099 | 0.509 | 0.099 |
| low-and-slow | 0.000 | 0.012 | 0.012 |

**Tại sao bettercap bền vững theo ngữ cảnh — và một cách đọc trung thực về F4.** bettercap bị bắt thông qua các đặc trưng quan hệ, trong đó F10 thực tế đổi ngược hoàn toàn giữa hai ngữ cảnh (0.00 → 0.98); yếu tố mang tín hiệu ổn định là F4. Khi kiểm tra bản ghi gói tin thô, kẻ tấn công dùng bettercap phát ra 378.059 gói ARP trong 1.136 giây (∼333 gói/giây), tự nhận (claim) 255 địa chỉ IP nguồn khác nhau — gần như toàn bộ dải /24 (`arp.spoof.internal`, giả mạo toàn bộ subnet). F4, được định nghĩa là số lần thay đổi IP nguồn liên tiếp, thể hiện ra ở mức ≈ 0.72× số lượng gói tin (≈ 7.200 mỗi cửa sổ). Vì vậy, ở đây F4 hoạt động một phần như một chỉ số đại diện cho *khối lượng × độ phủ* (volume × coverage), chứ không thuần túy là một thước đo về sự bất ổn của ràng buộc (binding-instability). Chúng tôi công khai điều này: giá trị đo được là thật (không phải lỗi trích xuất), nhưng độ lớn của nó phản ánh việc tràn ngập (flooding) toàn subnet ở tốc độ cao. Điều này dẫn đến cơ chế dự đoán sau: chữ ký (signature) của bettercap là **nội tại** đối với công cụ — nó tràn ngập một cách "mù quáng" bất kể phản ứng của mạng, do đó đặc trưng này ổn định theo ngữ cảnh — trong khi chữ ký của arpspoof lại **phản ứng** theo sự "mời gọi" của nạn nhân, do đó nó biến động theo ngữ cảnh. Tính bền vững xuyên ngữ cảnh vì vậy có thể dự đoán trước được từ việc đặc trưng phân biệt của một công cụ có mang tính phản ứng hay nội tại, chứ không phải từ tên/nhãn của công cụ đó.

### E. Tín hiệu xung đột quan hệ cũng phụ thuộc vào ngữ cảnh

Một luật xung đột ràng buộc đơn giản ở mức cửa sổ (gắn cờ nếu ≥ 2 địa chỉ MAC cùng nhận là chủ của một IP) cho ra kết quả trong Bảng VI. Cảnh báo giả của luật xung đột này bằng 0.000 trên mọi kịch bản không có tấn công (S1/S2/S7/S8), kể cả vòng đời của VM. Nhưng luật xung đột này bắt được mọi kịch bản *bận rộn* và bỏ sót mọi kịch bản *cô lập*, vì nó đòi hỏi chủ sở hữu hợp pháp phải phát ra một yêu sách cạnh tranh trong cùng cửa sổ thời gian — điều không xảy ra khi nạn nhân im lặng. Vậy nên tín hiệu quan hệ này *cũng* phụ thuộc vào ngữ cảnh, nhưng theo một cơ chế khác với ML hành vi. Mô hình lai (behavioral ∨ conflict — kết hợp cả hai) bao phủ được năm trong bảy kịch bản, nhưng **cả hai thành phần đều thất bại trên arpspoof-cô-lập** (S5/S6), và tốc độ thấp chỉ bị bắt được vì S10 tình cờ diễn ra trong bối cảnh bận rộn. Hai lưu ý: (1) luật xung đột hoạt động ở mức cửa sổ — nó chỉ báo hiệu *rằng* có xung đột tồn tại, không chỉ ra *MAC nào* là kẻ tấn công; (2) đây là một luật đơn giản hóa, không phải là bản triển khai lại phương pháp neo-DHCP của ARProof.

**Bảng VI — Random Forest hành vi so với luật xung đột so với mô hình lai, theo từng kịch bản.**

| Kịch bản | Ngữ cảnh | RF | Xung đột | Lai (Hybrid) |
|---|---|---|---|---|
| S3 bettercap | bận rộn | 1.00 | 1.00 | 1.00 |
| S4 scapy giả mạo OUI | cô lập | 1.00 | 0.00 | 1.00 |
| S9 arpspoof | bận rộn | 0.03 | 1.00 | 1.00 |
| S10 low-and-slow | bận rộn | 0.01 | 1.00 | 1.00 |
| S11 bettercap | cô lập | 1.00 | 0.02 | 1.00 |
| S5/S6 arpspoof | cô lập | 0.00 | 0.01 | 0.01 |

*(Recall của RF theo từng kịch bản được lấy từ đúng quy trình giữ kịch bản đó lại để kiểm thử: leave-one-tool-out cho S4 và S10 [Bảng II]; xuyên-ngữ-cảnh-cùng-công-cụ cho S3, S9, S11, và S5/S6 [Bảng III].)*

### F. Lưu lượng VM là nguồn gây cảnh báo giả cho các luật, nhưng không phải cho ML

Một giả định phổ biến là lưu lượng VM gây ra cảnh báo giả cho các bộ phát hiện ARP. Trên testbed của chúng tôi, điều này đúng với các phương pháp *dựa trên luật* nhưng không đúng với ML (Bảng VII). Chúng tôi báo cáo điều này như một ghi chú đính chính, nhất quán với Jeong và cộng sự [17], chứ không phải như một đóng góp mới.

**Bảng VII — Số cửa sổ VM bị gắn nhãn ATTACK, theo từng loại bộ phát hiện.**

| Bộ phát hiện | Số cửa sổ VM → ATTACK |
|---|---|
| Luật dựa trên ràng buộc kiểu DAI (B2) | 113/455 = 24.8% |
| Random Forest hai lớp, không biết VM (B4) | 0/455 = 0.0% |

### G. Tính bền vững (Robustness)

Việc trích xuất lại với bước trượt 30 giây không chồng lấn (869 cửa sổ, bao gồm cả S11) tái lập được mọi kết luận, lần này bao gồm cả các kết quả xuyên-ngữ-cảnh phụ thuộc vào S11: vì không có chồng lấn, n<sub>eff</sub> = n = 869 (hiệu chỉnh n<sub>eff</sub> ≈ n/3 chỉ áp dụng cho cách trích xuất bước-10-giây có chồng lấn 2/3, không áp dụng ở đây). Độ chính xác khi chia ngẫu nhiên vẫn giữ ở mức 0.997 ± 0.003, "sàn" (floor) của low-and-slow vẫn duy trì (recall LOTO 0.034), sự đảo ngược đặc trưng không đổi (F2: 0.939 khi cô lập → 0.000 khi bận rộn), tính dễ vỡ theo ngữ cảnh của arpspoof vẫn duy trì (0.025 / 0.000), và tính bền vững theo ngữ cảnh của bettercap cũng vẫn duy trì (1.000 / 1.000, khoảng tin cậy Wilson thấp nhất là [0.832, 1.000] ở mẫu kiểm thử S11 nhỏ hơn tại bước-30, n = 19).

Chúng tôi kiểm tra thêm tính bền vững đối với chính độ dài cửa sổ (WINDOW), trích xuất lại với WINDOW ∈ {15, 60} giây, bước trượt được điều chỉnh theo tỉ lệ để giữ nguyên mức chồng lấn 2/3 (lần lượt là 5 và 20 giây). Sự đảo ngược ngữ cảnh của F2 ở arpspoof vẫn duy trì ở cả hai thiết lập (WINDOW=15 giây: 0.905 → 0.127; WINDOW=60 giây: 0.967 → 0.000; so với 0.95 → 0.00 ở WINDOW=30 giây), xác nhận cơ chế trung tâm ở Mục V-D không phải là artifact của riêng độ dài cửa sổ đã chọn. "Sàn" của low-and-slow cũng được xác nhận tại WINDOW=60 giây (recall LOTO 0.009 ± 0.005, n=87, gần với giá trị 0.012 tại WINDOW=30 giây). Tuy nhiên tại WINDOW=15 giây, kẻ tấn công tốc độ ~8 gói/phút hiếm khi vượt được ngưỡng MIN_PKTS=3 trong khoảng 15 giây, chỉ còn sót lại n=2 cửa sổ tấn công — quá ít để rút ra bất kỳ kết luận nào, và đây chính là bằng chứng trực tiếp giải thích vì sao WINDOW=30 giây được chọn: nó gần với độ dài cửa sổ tối thiểu mà kẻ tấn công chậm nhất được nghiên cứu vẫn còn quan sát được.

---

## VI. Thảo luận và Hạn chế (Discussion and Limitations)

**Diễn giải (Interpretation).** Các đặc trưng hành vi theo từng địa chỉ MAC mã hóa *biểu hiện* của cuộc tấn công — một hàm phụ thuộc đồng thời vào công cụ và bối cảnh triển khai — chứ không phải một bất biến. Điều quan trọng là, khả năng tổng quát hóa kết quả này lại *có thể dự đoán được*: sự chuyển giao (transfer) qua một sự dịch chuyển chỉ đứng vững khi đặc trưng phân biệt của công cụ ổn định qua sự dịch chuyển đó, và bản thân tính ổn định này lại được giải thích bởi việc đặc trưng đó là nội tại của công cụ (như việc bettercap tràn ngập một cách mù quáng) hay phản ứng theo mạng (như tỉ lệ phụ thuộc vào sự mời gọi của arpspoof). Đây là một phát biểu chính xác hơn nhiều so với việc chỉ nói "ML không tổng quát hóa được" [2], [10], và nó hàm ý rằng việc thêm nhiều công cụ vào tập huấn luyện không phải là cách khắc phục đáng tin cậy — sàn tốc-độ-thấp không được nâng lên nhờ đa dạng hóa công cụ, và tính dễ vỡ theo ngữ cảnh là hoàn toàn độc lập (orthogonal) với độ phủ của công cụ.

**Tại sao ràng buộc có thẩm quyền, chứ không phải "đặc trưng quan hệ", mới là câu trả lời.** Mục V-E cho thấy một tín hiệu xung đột dựa trên ARP quan sát được cũng tự nó phụ thuộc vào ngữ cảnh: nó cần nạn nhân phát ra một yêu sách cạnh tranh. Cả hai mô hình vì vậy đều thất bại ở những vùng khác nhau trong không gian công-cụ×ngữ-cảnh, và việc kết hợp cả hai vẫn để lại một khoảng trống (arpspoof-cô-lập). Điều loại bỏ được sự phụ thuộc vào ngữ cảnh không phải là "quan hệ so với tốc độ", mà là một nguồn ràng buộc *có thẩm quyền*: mỏ neo DHCP của ARProof hoạt động hiệu quả chính xác vì nó không cần nạn nhân phải phát ra gói ARP [2]. Đóng góp của chúng tôi làm rõ thêm động lực cho phương pháp phát hiện neo-DHCP bằng cách chỉ ra điểm thất bại chung mà cả ML hành vi lẫn xung đột-ARP-quan-sát-được đều gặp phải. Điều này liên hệ tới việc học đặc trưng bất biến/nhân quả (causal/invariant-feature learning), nơi tính bền vững đến từ những đặc trưng có mối quan hệ với nhãn ổn định qua các môi trường khác nhau, thay vì đến từ khả năng dự đoán tốt trong-cùng-một-phân-phối.

**Hạn chế (Limitations).** (1) Chỉ một testbed duy nhất, một hypervisor duy nhất, bốn công cụ; trục xuyên-ngữ-cảnh chỉ dựa trên hai công cụ (một dễ vỡ, một bền vững). Do đó chúng tôi trình bày cơ chế tính ổn định của đặc trưng như một giả thuyết với bằng chứng ban đầu, giới hạn trong phạm vi cấu hình đã nghiên cứu, không phải một quy luật tổng quát. (2) Recall của arpspoof theo từng công cụ không ổn định tùy cấu hình và chỉ được báo cáo như bằng chứng hỗ trợ, không phải kết quả chính. (3) Các khoảng theo seed chỉ nắm bắt được sự biến thiên của mô hình, không phải của testbed; số lượng mẫu ở một số ô còn nhỏ (S11 = 53, tốc độ thấp = 85). (4) Bộ phát hiện xung đột là một luật đơn giản hóa ở mức cửa sổ, không phải một bản triển khai lại của ARProof; chúng tôi dùng nó để mô tả tính bổ trợ và sự phụ thuộc ngữ cảnh chung, không phải để khẳng định đây là một bộ phát hiện hoàn chỉnh. (5) ARP spoofing tốc độ thấp đánh bại mọi bộ phát hiện mà chúng tôi đã thử nghiệm và vẫn còn là vấn đề bỏ ngỏ. (6) Việc gán nhãn dựa theo vai trò của MAC; một kiểm tra độ nhạy cho thấy không có sự nhiễm nhãn lành tính (benign-label contamination) trên lưu lượng không có tấn công (FA = 0.000). (7) Một kiểm tra bền vững về độ dài cửa sổ xác nhận cơ chế trung tâm (đảo ngược ngữ cảnh của F2, Mục V-D) và sàn tốc độ thấp vẫn duy trì tại WINDOW ∈ {15, 60} giây, nhưng độ nhạy chi tiết của việc lớp đặc trưng nào chiếm ưu thế (RATE so với RELATIONAL) đối với độ dài cửa sổ chưa được mô tả đầy đủ, để dành cho nghiên cứu tiếp theo.

---

## VII. Kết luận (Conclusion)

Học máy hành vi cho việc phát hiện ARP spoofing không học được một bất biến của cuộc tấn công; nó học được *biểu hiện* của cuộc tấn công, một sản phẩm phụ thuộc đồng thời vào công cụ tấn công và bối cảnh triển khai. Khả năng tổng quát hóa của nó tuy mong manh nhưng **có thể dự đoán được**: nó chỉ đứng vững đúng khi đặc trưng phân biệt của công cụ ổn định qua sự dịch chuyển, và điều này lại được chi phối bởi việc đặc trưng đó là nội tại của công cụ hay phản ứng theo mạng. Một tín hiệu xung đột quan hệ tính từ ARP quan sát được cũng chia sẻ sự phụ thuộc ngữ cảnh này; chỉ một ràng buộc có thẩm quyền (DHCP) mới thoát khỏi được nó, điều này giải thích vì sao phát hiện xuyên giao thức (cross-protocol) tổng quát hóa được ở nơi mà ML hành vi thì không. Một quy trình không rò rỉ dữ liệu, thay đổi độc lập cả công cụ lẫn ngữ cảnh, là cần thiết để có thể nhìn thấy được bất kỳ điều gì trong số này. Chúng tôi trình bày cơ chế này như một giả thuyết với bằng chứng hỗ trợ ban đầu trên một testbed duy nhất và bốn công cụ; việc xác lập tính tổng quát của nó — trên nhiều công cụ hơn, nhiều họ tấn công hơn, nhiều hypervisor hơn, và các mạng LAN thực tế — cùng với việc xử lý các đối thủ tấn công tốc độ thấp, là những hướng nghiên cứu chính cho tương lai.

---

## Tài liệu tham khảo (References)

*(Danh mục tài liệu tham khảo được giữ nguyên bằng tiếng Anh theo quy ước học thuật quốc tế — trích dẫn không được dịch để đảm bảo có thể tra cứu/đối chiếu chính xác với nguồn gốc.)*

[1] S. G. Sumanasekara and D. V. D. S. Abeysinghe, "Machine learning-based detection of ARP spoofing attacks using behavioral analysis," in *Proc. Int. Research Conf. on Smart Computing and Systems Engineering (SCSE)*. IEEE, 2025.

[2] M. M. Rahman, F. Bouhafs, S. A. Hoseini, and F. den Hartog, "ARProof: A cross-protocol approach to detect and mitigate ARP-spoofing attacks in smart home networks," *Journal of Network and Computer Applications*, vol. 246, p. 104396, 2026.

[3] S. Majumder, M. K. Deb Barma, and A. Saha, "ARP spoofing detection using machine learning classifiers: an experimental study," *Knowledge and Information Systems*, vol. 67, pp. 727–766, 2025.

[4] A. Alsaaidah, O. Almomani, A. A. Abu-Shareha, M. M. Abualhaj, and A. Achuthan, "ARP spoofing attack detection model in IoT networks using machine learning: Complexity vs. accuracy," *Journal of Applied Data Sciences*, vol. 5, no. 4, pp. 1850–1860, 2024.

[5] M. M. Alani, A. I. Awad, and E. Barka, "ARP-PROBE: An ARP spoofing detector for internet of things networks using explainable deep learning," *Internet of Things*, vol. 23, p. 100861, 2023.

[6] A. Ali, M. Husain, and P. Hans, "Intelligent ARP spoofing detection using multi-layered machine learning techniques for IoT networks," *arXiv preprint arXiv:2507.21087*, 2025.

[7] R. Sommer and V. Paxson, "Outside the closed world: On using machine learning for network intrusion detection," in *Proc. IEEE Symposium on Security and Privacy*, 2010, pp. 305–316.

[8] D. Arp, E. Quiring, F. Pendlebury, A. Warnecke, F. Pierazzi, C. Wressnegger, L. Cavallaro, and K. Rieck, "Dos and Don'ts of machine learning in computer security," in *Proc. USENIX Security Symposium*, 2022, pp. 3971–3988.

[9] S. Kapoor and A. Narayanan, "Leakage and the reproducibility crisis in machine-learning-based science," *Patterns*, vol. 4, no. 9, p. 100804, 2023.

[10] G. Apruzzese, L. Pajola, and M. Conti, "The cross-evaluation of machine learning-based network intrusion detection systems," *IEEE Transactions on Network and Service Management*, vol. 19, no. 4, pp. 5152–5169, 2022.

[11] M. Cantone, C. Marrocco, and A. Bria, "Machine learning in network intrusion detection: A cross-dataset generalization study," *IEEE Access*, vol. 12, pp. 144489–144508, 2024.

[12] M. A. Bouke and A. Abdullah, "An empirical study of pattern leakage impact during data preprocessing on machine learning-based intrusion detection models reliability," *Expert Systems with Applications*, vol. 230, p. 120715, 2023.

[13] A. Apicella, F. Isgrò, and R. Prevete, "Don't push the button! exploring data leakage risks in machine learning and transfer learning," *Artificial Intelligence Review*, 2025.

[14] W. Wang, H. Yang, C. Meinel, H. Y. Özkan, C. Bermudez Serna, and C. Mas-Machuca, "Feature distribution shift mitigation with contrastive pretraining for intrusion detection," in *Proc. IEEE Int. Conf. Machine Learning for Communication and Networking (ICMLCN)*, Stockholm, Sweden, 2024.

[15] D. Bruschi, A. Ornaghi, and E. Rosti, "S-ARP: a secure address resolution protocol," in *Proc. Annual Computer Security Applications Conf. (ACSAC)*, 2003, pp. 66–74.

[16] T. Girdler and V. G. Vassilakis, "Implementing an intrusion detection and prevention system using software-defined networking: Defending against ARP spoofing attacks and blacklisted MAC addresses," *Computers and Electrical Engineering*, vol. 90, p. 106990, 2021.

[17] Y. Jeong, H. Kim, and H. J. Jo, "ASD: ARP spoofing detector using OpenWrt," *Security and Communication Networks*, vol. 2022, p. 2196998, 2022.
