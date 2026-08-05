# Script trình bày + Câu hỏi dự kiến (giảng viên) & trả lời

Bài: "Behavioral ML for ARP-Spoofing Detection Learns the Attack's Manifestation: Cross-Tool and Cross-Context Generalization Is Predictable from Feature Stability"

Thời lượng ước tính script phần 1: ~10–12 phút nói (điều chỉnh theo thời gian được cấp).

---

# PHẦN 1 — SCRIPT TRÌNH BÀY

## 1. Mở đầu (≈1 phút)

"Kính chào thầy/cô và các bạn. Em xin trình bày đề tài phát hiện tấn công ARP Spoofing trong mạng LAN bằng Machine Learning.

ARP Spoofing là một kỹ thuật tấn công lớp 2 rất cơ bản nhưng nguy hiểm — vì ARP không có xác thực, kẻ tấn công chỉ cần gửi các gói ARP giả để đầu độc bảng ARP của nạn nhân, từ đó thực hiện Man-in-the-Middle. Trong vài năm gần đây, rất nhiều nghiên cứu báo cáo các detector dùng Machine Learning trên đặc trưng hành vi (behavioral features) đạt độ chính xác 94–100%. Nhưng nhóm em đặt câu hỏi: **những con số đẹp đó có thực sự phản ánh khả năng phát hiện tấn công, hay chỉ là ảo giác từ cách đánh giá?**"

## 2. Khoảng trống nghiên cứu & câu hỏi nghiên cứu (≈1.5 phút)

"Các nghiên cứu trước (Apruzzese 2022, Cantone 2024) đã chỉ ra rằng detector NIDS nói chung sụp từ ~95% trong-dataset xuống ~30% khi test chéo dataset. Với riêng ARP, ARProof (JNCA 2026) cho thấy ML train trên một smart-home dataset không transfer sang dataset khác, và đề xuất một cơ chế kiểm tra chéo-giao-thức ARP+DHCP.

Nhưng các nghiên cứu cross-dataset này để lại một khoảng trống: khi đổi dataset, ta đổi *cả* mạng lẫn *cả* công cụ tấn công cùng lúc — nên không biết cái nào thực sự gây ra thất bại. Nhóm em đặt hai câu hỏi:

- **Câu hỏi 1:** Sự thất bại là do bản thân *mạng* (thiết bị, topology) hay do *công cụ tấn công*?
- **Câu hỏi 2:** *Tại sao* nó thất bại ở mức đặc trưng, và quan trọng hơn — **có dự đoán được không**?"

## 3. Đóng góp (≈1 phút)

"Nhóm em xây dựng một testbed có kiểm soát, giữ nguyên mạng, chỉ đổi độc lập hai trục: (1) công cụ tấn công, và (2) mức độ bận rộn của mạng khi tấn công diễn ra. Bốn đóng góp chính:

1. Đánh giá cross-tool không rò rỉ dữ liệu trên một mạng cố định.
2. Thí nghiệm cross-context cùng một tool — chạy đúng một lệnh tấn công trong hai bối cảnh mạng khác nhau.
3. Một cơ chế dự đoán: khả năng generalize phụ thuộc việc đặc trưng phân biệt của tool có ổn định qua sự thay đổi hay không.
4. Làm rõ vì sao cách tiếp cận dựa trên xung đột binding (rule-based) cũng không thoát khỏi vấn đề tương tự."

## 4. Phương pháp (≈2.5 phút)

"Testbed dùng VMware Workstation Pro, mạng Host-Only cô lập khỏi Internet, gồm: gateway, một máy nạn nhân kiêm máy capture bằng tshark, một host hợp lệ khác, hai VM guest hợp lệ, và một máy Kali làm attacker.

Nhóm trích xuất 10 đặc trưng hành vi theo cửa sổ trượt 30 giây, bước trượt 10 giây — tức chồng lấn 2/3 — cho mỗi MAC nguồn: tỷ lệ reply/request, tỷ lệ reply-không-ai-hỏi, tỷ lệ gratuitous ARP, số lần đổi IP-MAC binding, độ đa dạng IP mục tiêu, cờ OUI hypervisor, độ ổn định IP nguồn, tỷ lệ reply khớp request, burst đầu cửa sổ, và cờ không-xung-đột IP.

11 kịch bản capture chia thành hai trục độc lập: trục *công cụ* gồm arpspoof/dsniff, bettercap, Scapy giả OUI, và một attacker tốc độ thấp ~8 gói/phút; trục *bối cảnh* — cùng một tool nhưng chạy khi mạng cô lập hoặc khi mạng bận rộn.

Bộ phân loại là Random Forest nhị phân ATTACK-vs-benign, 200 cây, class weight cân bằng. Nhóm so sánh ba giao thức đánh giá: random split (baseline thường dùng trong literature), leave-one-tool-out, và same-tool cross-context. Mọi kết quả được lặp lại với 5 seed (42–46) để tách biệt biến thiên do huấn luyện khỏi tín hiệu thật."

## 5. Kết quả (≈4–5 phút)

"**Thứ nhất, ảo giác trong-phân-phối.** Với random 80/20 split, RF đạt accuracy 0.999 — khớp với các con số 94–100% trong literature. Nhưng vì cửa sổ chồng lấn 2/3, các cửa sổ gần như trùng lặp từ cùng một attack episode rơi vào cả train lẫn test — đây là rò rỉ dữ liệu kinh điển.

**Thứ hai, leave-one-tool-out.** Giữ mạng cố định, chỉ đổi tool bị giữ lại để test: recall dao động từ 1.000 (scapy) xuống chỉ 0.012 (tấn công tốc độ thấp) — với arpspoof cho kết quả bất ổn định lưỡng cực giữa các seed. Benign false-alarm luôn bằng 0 ở mọi trường hợp — nghĩa là sai số hoàn toàn nằm ở việc bỏ sót tấn công, không phải báo động nhầm.

**Thứ ba, cross-context — kết quả sắc nhất của bài.** Cùng một lệnh arpspoof, học trên mạng cô lập rồi test trên mạng bận: recall rớt từ 1.000 (in-sample) xuống chỉ 0.025, và ngược lại chỉ 0.004. Trong khi đó bettercap giữ nguyên 1.000/1.000 ở cả hai chiều — cùng một tool, chỉ đổi bối cảnh mạng đã đủ đánh bại mô hình, nhưng chỉ với một số tool nhất định.

**Thứ tư, cơ chế giải thích.** Đặc trưng phân biệt của arpspoof — tỷ lệ reply-không-ai-hỏi — đảo chiều hoàn toàn 0.95 xuống 0.00 khi mạng bận, vì nạn nhân thật tự phát request khiến reply giả không còn "không ai hỏi" nữa. Ngược lại, đặc trưng của bettercap ổn định vì nó flood một cách mù quáng, không phụ thuộc phản ứng của mạng. Từ đây nhóm rút ra quy tắc: khả năng transfer **dự đoán được** từ việc đặc trưng đó có phản ứng với mạng (reactive) hay nội tại của tool (intrinsic).

**Thứ năm, một bộ dò dựa trên xung đột binding quan sát được** cũng được thử nghiệm — nó bắt được mọi kịch bản mạng bận nhưng bỏ lỡ mọi kịch bản mạng cô lập, vì cần nạn nhân thật lên tiếng cạnh tranh. Kết hợp cả hai vẫn còn một điểm mù chung.

**Cuối cùng,** nhóm kiểm tra bền vững hai lần độc lập — đổi bước trượt và đổi độ dài cửa sổ — mọi kết luận đều tái hiện."

## 6. Ý nghĩa & thảo luận (≈1 phút)

"Kết luận cốt lõi: đặc trưng hành vi mã hoá *sự biểu hiện* của cuộc tấn công — một hàm phụ thuộc đồng thời vào công cụ và bối cảnh triển khai — chứ không phải một bất biến của bản thân ARP spoofing. Nhưng quan trọng hơn, sự brittle đó không ngẫu nhiên mà dự đoán được. Điều này giải thích vì sao chỉ có nguồn xác thực như DHCP-anchor (ARProof) mới thoát được sự phụ thuộc ngữ cảnh mà cả hai paradigm — ML hành vi và rule-based quan sát — đều mắc phải."

## 7. Giới hạn & hướng phát triển (≈1 phút)

"Nhóm em công khai giới hạn: một testbed, một hypervisor, bốn tool; trục cross-context chỉ dựa trên hai tool. Vì vậy nhóm trình bày cơ chế này như một giả thuyết có bằng chứng đầu tiên, không phải một định luật tổng quát. Tấn công tốc độ thấp đánh bại mọi detector nhóm thử nghiệm và vẫn là bài toán mở. Hướng phát triển: mở rộng số lượng tool, hypervisor, và kiểm chứng trên mạng thật."

## 8. Kết luận (≈30 giây)

"Tóm lại, ML hành vi cho ARP spoofing không học được một bất biến của tấn công — nó học sự biểu hiện của tấn công, và sự generalize của nó tuy mong manh nhưng dự đoán được từ độ ổn định của đặc trưng. Em xin cảm ơn thầy/cô và các bạn đã lắng nghe, em sẵn sàng trả lời câu hỏi."

---

# PHẦN 2 — CÂU HỎI DỰ KIẾN CỦA GIẢNG VIÊN & TRẢ LỜI

## A. Về động lực, đóng góp, tính mới

**Q1. Đóng góp mới của bài so với ARProof là gì? Không phải ARProof cũng nói ML không generalize rồi sao?**
A: ARProof chứng minh ML không generalize qua **dataset** (đổi cả mạng lẫn tool cùng lúc). Bài em tách riêng hai biến đó: giữ mạng cố định, chỉ đổi tool (trục 1), rồi giữ cả mạng lẫn tool cố định, chỉ đổi bối cảnh bận/rảnh (trục 2). Đóng góp mới là: (1) chỉ ra chính bối cảnh triển khai — không chỉ tool — cũng là nguyên nhân độc lập; (2) đưa ra được **cơ chế dự đoán trước** (feature ổn định hay phản ứng) thay vì chỉ mô tả hiện tượng "ML kém".

**Q2. Bài không đề xuất detector mới, vậy giá trị khoa học nằm ở đâu?**
A: Đây là một nghiên cứu về phương pháp đánh giá (evaluation methodology), không phải một detector paper. Giá trị nằm ở việc phơi bày một protocol đánh giá đúng (leakage-free, tách trục tool/context) và một cơ chế giải thích được — điều mà nhiều bài báo cáo accuracy cao trước đây chưa làm được. Bài cũng gợi ý trực tiếp hướng đi đúng (DHCP-anchored/authoritative binding) thay vì chỉ dừng ở phê bình.

## B. Về phương pháp luận

**Q3. Tại sao lại có kịch bản mạng "cô lập" khi thực tế mạng luôn bận?**
A: (đã có câu trả lời chi tiết ở phần trước trong buổi làm việc — tóm gọn) Isolated không nhằm mô phỏng tính phổ biến trong thực tế, mà là biến đối chứng bắt buộc để tách được liệu context có gây ảnh hưởng hay không. Hơn nữa, chiều `isolated→busy` mô phỏng đúng rủi ro thực tế phổ biến nhất: detector train trên testbed lab sạch (giống điều kiện thu thập của phần lớn literature) rồi triển khai vào mạng production bận rộn.

**Q4. Tại sao chọn cửa sổ 30 giây, bước trượt 10 giây?**
A: Nhóm đã kiểm tra thực nghiệm với WINDOW=15s và 60s. Ở 15s, kẻ tấn công tốc độ thấp (~8 gói/phút) hiếm khi đạt ngưỡng tối thiểu 3 gói trong 15 giây, chỉ còn 2 window sống sót — không đủ để kết luận. Đây là bằng chứng trực tiếp: 30 giây gần với ngưỡng tối thiểu để vẫn quan sát được kẻ tấn công chậm nhất trong nghiên cứu.

**Q5. Tại sao chạy 5 seed (42–46)? Nó chứng minh được gì?**
A: 5 seed tách biệt hai loại bất định: bất định do chính thuật toán train (model variance) và tín hiệu thật. Với scapy và low-and-slow, std=0.000 qua cả 5 lần train độc lập — chứng minh đây là kết quả cấu trúc, không phải may rủi của một lần chạy. Với arpspoof, std lớn (0.198) lại là một phát hiện quan trọng: 4/5 seed cho recall≈0, 1 seed cho ≈0.50 — một hiện tượng lưỡng cực, khiến nhóm phải hạ kết quả này xuống mức "bằng chứng bổ trợ", không phải kết quả chính.

**Q6. Tại sao dùng Random Forest mà không phải mô hình sâu hơn (LSTM, CNN, Autoencoder)?**
A: Bài không tập trung vào việc tìm classifier tối ưu — trọng tâm là protocol đánh giá. RF được chọn vì đây là classifier phổ biến nhất trong các nghiên cứu ARP-spoofing được so sánh (Alsaaidah ~0.997, Majumder ~0.99), giúp so sánh công bằng với literature. Vấn đề rò rỉ dữ liệu và context-dependence là vấn đề ở **protocol và đặc trưng**, không phải ở kiến trúc mô hình — nên nhiều khả năng một mô hình sâu hơn cũng gặp vấn đề tương tự, dù bài không kiểm chứng trực tiếp điều này (đây là một hướng mở).

**Q7. Chỉ có 4 tool tấn công và 1 testbed thì có đủ để kết luận không?**
A: Không đủ để khẳng định một định luật tổng quát — nhóm nói rõ điều này ở phần giới hạn. Cơ chế "feature ổn định → transfer được" là một giả thuyết với bằng chứng đầu tiên, cần kiểm chứng thêm trên nhiều tool/testbed khác. Tuy nhiên cơ chế giải thích (reactive vs intrinsic feature) mang tính khái quát về mặt logic, không phụ thuộc số lượng tool — nó là một khung tư duy có thể áp dụng và kiểm chứng thêm, không phải một con số cụ thể cần ngoại suy.

## C. Về kết quả cụ thể

**Q8. Tại sao đo bằng recall mà không phải accuracy/F1/precision?**
A: Trong LOTO và cross-context, tập test cho recall chỉ gồm toàn window ATTACK (không trộn benign) — vì câu hỏi là "nếu tấn công này xuất hiện, mô hình có bắt được không", nên precision/F1 không tính được ý nghĩa trên đúng tập đó. False-alarm trên mẫu benign được đo riêng (luôn bằng 0) — hai con số tách biệt cho bức tranh đầy đủ hơn một chỉ số gộp, và tránh dùng accuracy — chính là thứ bài đang phê phán ở phần đầu (ảo giác từ random split).

**Q9. F2 và F4 quan trọng nhất, còn các đặc trưng khác có vai trò gì?**
A: RF dùng cả 10 đặc trưng cùng lúc cho mọi con số recall báo cáo. F2/F4 chỉ được nêu tên riêng vì có công thức cụ thể giải thích được cơ chế đảo chiều/ổn định. Các đặc trưng còn lại được kiểm chứng theo nhóm (rate: F1,F2,F3,F5,F8,F9; relational: F4,F10) qua bảng ablation — chứng minh không nhóm nào là bất biến hoàn toàn. F10 còn có vai trò riêng: là nền tảng cho bộ dò xung đột binding độc lập.

**Q10. Nếu low-rate attack đánh bại mọi detector, vậy nghiên cứu này có giá trị thực tiễn không?**
A: Đây chính xác là điểm giá trị — bài không giấu giới hạn này mà công khai nó như một câu hỏi mở, giúp định hướng nghiên cứu tiếp theo tập trung đúng vào bài toán khó nhất chưa ai giải quyết được, thay vì tiếp tục báo cáo accuracy cao trên bài toán dễ.

## D. Câu hỏi "gài", phản biện sâu

**Q11. Kết quả VM không gây false alarm cho ML (0%) — có phải vì mô hình được "biết trước" đó là VM (nhờ đặc trưng F6 cờ OUI) không? Vậy có công bằng không?**
A: F6 (cờ OUI hypervisor) là một đặc trưng hợp lệ trích xuất từ chính gói tin quan sát được (địa chỉ MAC), không phải nhãn ngoài luồng — đây là thông tin mà một detector thực tế hoàn toàn có thể truy cập được (MAC vendor lookup là kỹ thuật tiêu chuẩn). Nhóm không gán nhãn "đây là VM" thủ công cho mô hình — mô hình tự học pattern hành vi + OUI cùng lúc như mọi feature khác. B4 (RF) được gọi là "VM-naive" đúng nghĩa: nó không có logic đặc biệt xử lý VM, chỉ train bình thường trên toàn bộ 10 đặc trưng.

**Q12. Nếu chỉ đổi 1 tham số (window/step) mà kết quả thay đổi mạnh — liệu toàn bộ phát hiện có phải chỉ là artifact của cách chọn tham số?**
A: Đây đúng là lo ngại chính đáng, và là lý do nhóm chủ động chạy hai kiểm tra bền vững độc lập (đổi step, đổi window). Kết quả: hiện tượng cốt lõi (F2 đảo chiều, low-rate floor) tái hiện ở mọi cấu hình thử — chỉ riêng WINDOW=15s làm low-rate attacker "biến mất" khỏi dữ liệu (do ngưỡng tối thiểu 3 gói), và đây được giải thích bằng cơ chế cụ thể (tốc độ gói/giây), không phải một hiện tượng bí ẩn không giải thích được.

**Q13. Wilson CI trong bảng cross-context dùng để làm gì, tại sao cần?**
A: Vì một số ô có cỡ mẫu nhỏ (n=53 cho S11), người phản biện có thể nghi ngờ recall gần như hoàn hảo (1.000) chỉ là may mắn do mẫu nhỏ. Wilson CI tính khoảng tin cậy nhị thức 95% quanh con số đó — ví dụ ngay cả ở n=53, cận dưới vẫn là 0.932, chứng minh kết quả không thể giải thích chỉ bằng cỡ mẫu nhỏ.

**Q14. Sự khác biệt giữa std (qua 5 seed) và Wilson CI là gì, tại sao cần cả hai?**
A: std đo bất định do **huấn luyện lại mô hình** (model variance) — cùng một dữ liệu, train 5 lần. Wilson CI đo bất định do **cỡ mẫu hữu hạn** của tập test — trên một seed cố định, nếu lấy một tập test khác cỡ tương tự thì kết quả dao động trong khoảng nào. Hai loại bất định độc lập nhau; báo cáo cả hai giúp loại trừ đồng thời hai lời phản biện khác nhau ("có thể train lại sẽ khác" và "có thể mẫu nhỏ nên không đáng tin").

**Q15. Bài dùng chữ "hypothesis" (giả thuyết) khá nhiều — vậy đây có phải một kết luận khoa học chắc chắn không, hay chỉ là suy đoán?**
A: Đây là một lựa chọn có chủ đích để trình bày trung thực mức độ bằng chứng: cơ chế (feature ổn định → transfer được) được suy ra từ dữ liệu thực nghiệm cụ thể (không suy đoán ngoài dữ liệu), nhưng phạm vi kiểm chứng giới hạn ở 4 tool/1 testbed nên chưa đủ để gọi là định luật tổng quát. Đây là thực hành khoa học chuẩn: phân biệt rõ "điều gì đã được chứng minh trong phạm vi nghiên cứu" và "điều gì cần thêm bằng chứng để tổng quát hoá" — tránh overclaim.

---

*Ghi chú: script này tổng hợp lại các điểm đã được thảo luận sâu trong quá trình làm việc trước đó (window/step, seed, recall, F1–F10, isolated/busy). Nên đọc lại 1 lượt vào đêm trước, không cần học thuộc — hiểu logic của từng câu trả lời quan trọng hơn thuộc số liệu.*
