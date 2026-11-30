# PHÂN TÍCH DỰ ÁN, DANH MỤC TÀI NGUYÊN & KẾ HOẠCH 4 NGƯỜI LÀM SONG SONG — MTH10605 (NHÓM 23)

Tài liệu này tổng hợp đầy đủ kế hoạch theo **Phương án A (Phân tầng khử nhiễu `FWCI`: Mác tạp chí vs Hợp tác quốc tế)** dựa trên 3 nguồn đã đối chiếu trực tiếp:
1. Đề bài chính thức **MTH10605 — Python cho Khoa học Dữ liệu** (GV: Hà Minh Tuấn, ĐH KHTN – ĐHQG-HCM).
2. Toàn bộ lịch sử trao đổi chốt đề tài và đối chiếu chuẩn duyệt lớp `25KDL1`.
3. Kiểm tra trực tiếp kho mã và 16 tệp dữ liệu thật tại [D:\do_an](file:///D:/do_an) (`https://github.com/harlequinalts/mth10605-do-an`).

---

## PHẦN 1 — PHÂN TÍCH TỔNG THỂ DỰ ÁN

### 1.1. Mục tiêu môn học & Luật bắt buộc phải tuân thủ

- **Nhóm 23 (4 thành viên):** `25280115` Lê Văn Nhân, `25280099` Vũ Long Đức, `25280094` Phạm Thế Anh, `25280126` Trần Nguyễn Tuệ Vương.
- **Bản chất đồ án:** Chọn **đúng 1 câu hỏi phân tích** trả lời được bằng số liệu, ghép **ít nhất 2 nguồn dữ liệu thật** (bỏ 1 trong 2 nguồn thì không trả lời được), viết chương trình Python **tổ chức bằng lớp (OOP)** chạy trọn gói từ dữ liệu thô ra bảng số liệu và biểu đồ, người khác tải về chạy lại bằng 1 lệnh ra đúng kết quả.
- **Thang điểm (chiếm 60% điểm cuối kỳ = 30% học phần):**
  1. Thiết kế lớp và tổ chức mã: **25%**
  2. Tính đúng đắn và kiểm thử tự động (`pytest`): **20%**
  3. Xử lý và làm sạch dữ liệu nhiều nguồn: **15%**
  4. Trình bày báo cáo, slide và biểu đồ: **15%**
  5. Tính tái lập, Git và bàn giao: **10%**
  6. Vấn đáp cá nhân *(chấm riêng từng người, có quyền phủ quyết — không giải thích hoặc không sửa được lỗi nhỏ trên mã mình đứng tên thì không tính đóng góp)*: **15%**
- **Những thứ KHÔNG làm (ngoài phạm vi, không tính điểm):** Không huấn luyện mô hình học máy (dự báo, phân loại, gom cụm), không làm kiểm định giả thuyết thống kê (`p-value`, khoảng tin cậy), không làm web/dashboard/Docker. Chỉ dùng tính toán vector hóa NumPy, biến đổi bảng pandas và thống kê mô tả (tổng, trung bình, trung vị, `IQR`, phân tầng có trọng số, tương quan, tỷ lệ `%`).

---

### 1.2. Câu hỏi phân tích chính thức (Phương án A) & 6 kết quả cốt lõi

**Câu hỏi phân tích (đúng 1 câu hoàn chỉnh để nộp duyệt và đặt lên Slide 2):**

> **Trong giai đoạn 2018–2025, chỉ số trích dẫn chuẩn hóa theo chủ đề–năm (FWCI) của bài báo AI hợp tác quốc tế ($k \ge 2$) cao hơn bài nội địa ($k = 1$) bao nhiêu phần trăm, và mức vượt trội đó còn lại bao nhiêu phần trăm sau khi khử ảnh hưởng của uy tín tạp chí (so sánh trong cùng phân hạng Q1–Q4 và cùng phân vị điểm SJR) trên ba nhánh chủ đề AI và các quốc gia dẫn đầu?**

- **Ý nghĩa thực tiễn:** Nhiều trường đại học và quỹ tài trợ thưởng công bố dựa trên *mác `Q1`* và khuyến khích *hợp tác quốc tế*. Đồ án kiểm chứng định lượng xem lợi thế trích dẫn của bài hợp tác quốc tế đến từ **chất lượng cộng hưởng thực sự** hay chỉ là **hiệu ứng "mác tạp chí Q1"**.
- **Vì sao bắt buộc cả 2 nguồn:** OpenAlex cung cấp lượt trích dẫn thật của từng bài (`cited_by_count`), chủ đề (`primary_topic`), năm (`publication_year`) và quốc gia tác giả (`authorships`); SCImagoJR cung cấp phân hạng tạp chí (`Q1–Q4`), điểm uy tín (`SJR`) và mức trích dẫn trung bình tạp chí (`Citations / Doc. (2years)`). Bỏ 1 trong 2 nguồn thì **không tính được bất kỳ kết quả chính nào**.

**6 kết quả cốt lõi chương trình phải tính ra:**

1. **Chỉ số trích dẫn chuẩn hóa `FWCI` (Field-Weighted Citation Impact):** Chuẩn hóa theo từng cặp `(primary_topic_id, year)` để khử thiên lệch tuổi bài (`2018` tích lũy nhiều trích dẫn hơn `2025`) và khác biệt nhánh AI:
   $$\text{FWCI}_i = \frac{\text{cited\_by\_count}_i}{\overline{\text{cited\_by\_count}}_{\text{topic},\,\text{year}}}$$
2. **Chỉ số vượt chuẩn tạp chí (`JCR_Ratio`):** Đối chiếu trích dẫn thật của từng bài AI (OpenAlex) với mức trích dẫn trung bình 2 năm của chính tạp chí đó trên SCImago: `cited_by_count / citations_per_doc_2y`.
3. **Phân rã khử nhiễu (Stratified Decomposition):**
   - Tính chênh lệch `FWCI` **thô** (cả trung bình và trung vị + `IQR`) giữa bài hợp tác quốc tế (`k >= 2`) và bài nội địa (`k = 1`).
   - Chia điểm `SJR` thành **4 phân vị (`Q25/Q50/Q75`) theo năm**, rồi tính lại chênh lệch `FWCI` có trọng số **bên trong từng tầng `(Quartile × Nhóm phân vị SJR × Topic)`** để tách rạch ròi: *bao nhiêu `%` đến từ "mác tạp chí"* và *bao nhiêu `%` là "lợi thế thật của hợp tác quốc tế"*.
4. **Phân hóa trên ma trận 2 chiều *(4 hạng `Q1–Q4` $\times$ 3 nhánh AI)*:** Kiểm tra liệu lợi thế hợp tác quốc tế có đồng nhất hay trái chiều giữa `AI Ethics` (`T10883`), `NLP` (`T10181`) và `Neural Networks` (`T10320`), kèm so sánh 2 kỳ `2018–2021` vs `2022–2025`.
5. **Phân hóa theo quốc gia dẫn đầu (trọng số `1/k`, sàn mặc định `>= 50` bài quy đổi trong `cau_hinh.yaml`):** Tỷ lệ hợp tác quốc tế, tỷ trọng 7 nhóm kênh (tổng `100%`), `Median_SJR` + `IQR`, và mức tăng `FWCI` sau khi khử nhiễu `SJR` của từng nước.
6. **Kiểm toán độ phủ mẫu & độ nhạy năm `2025`:** Ghi rõ số bài có đủ cả quốc gia và `Q1–Q4/SJR` tham gia tầng khử nhiễu vào `ket_qua/nhat_ky.log`, kèm chạy đối chứng có/không tính năm `2025` (vì bài năm `2025` chưa kịp tích lũy trích dẫn) để trình bày minh bạch ở **Slide 11 (Giới hạn kết quả)**.

---

### 1.3. Hiện trạng kho mã & Dữ liệu thật (đã kiểm chứng trực tiếp)

#### Hiện trạng thư mục [D:\do_an](file:///D:/do_an)
- **Đã có:** Kho Git sạch trên `main` (`0582b44`), [.gitignore](file:///D:/do_an/.gitignore) đúng chuẩn (đã loại `data/`, `ket_qua/`, `.venv/`, `__pycache__/`), môi trường ảo `.venv` cục bộ (`Python 3.15.0`) + [requirements.txt](file:///D:/do_an/requirements.txt) đã đẩy lên `main`, khung thư mục (`data/{raw,external,interim,processed}`, `src/phan_tich_ai`, `tests/du_lieu_mau`, `notebooks`, `ket_qua/{hinh,bang}`, `tai_lieu`) và đầy đủ **16 tệp dữ liệu thô** trong [data/raw](file:///D:/do_an/data/raw).
- **Chưa có gì (trống 0 byte hoặc chưa tạo):** `README.md`, `PHAN_CONG.md`, `cau_hinh.yaml`, `chay.py`, toàn bộ code trong `src/phan_tich_ai/`, toàn bộ bài kiểm thử trong `tests/`, notebook và các tài liệu trong `tai_lieu/`.

#### Hai nguồn dữ liệu thật đang nằm trong `data/raw/` (tổng `109,40 MB` < `200 MB`)

| Thuộc tính | Nguồn 1: OpenAlex (`openalex_ai_works_2018..2025.json`) | Nguồn 2: SCImagoJR (`scimagojr_2018..2025.csv`) |
| --- | --- | --- |
| **Quy mô** | 8 tệp JSON (`21,19 MB`), **50.835 bài báo AI**, 11 trường | 8 tệp CSV phân cách `;` (`88,21 MB`), **268.135 dòng**, 26 cột |
| **Giai đoạn** | `2018–2021`: `19.312` bài; `2022–2025`: `31.523` bài | Mỗi năm 1 tệp từ `2018` đến `2025` (từ `31.950` đến `37.452` ấn phẩm/năm) |
| **Biến phân tích chính** | `cited_by_count`, `authorships` (`countries`, `k`, `1/k`), `primary_topic_id/name` (3 nhánh: `T10883` `26.492`, `T10181` `14.111`, `T10320` `10.232`), `source_type` | `SJR Best Quartile` (`Q1–Q4`), `SJR`, `Citations / Doc. (2years)`, `H index`, `Open Access`, `Open Access Diamond` |
| **Khóa ghép 2 nguồn** | `issn_l` (bỏ dấu `-`) + dự phòng mảng `issn`, kết hợp `publication_year` | Cột `Issn` (tách chuỗi nhiều mã) kết hợp `year` trích từ tên tệp |

#### 4 khuyết tật thật trong dữ liệu (đạt 4/4 yêu cầu Mục 3.11)
1. **Giá trị thiếu:** OpenAlex có `18.333` bài không có mã quốc gia (`743` bài rỗng `authorships`, `17.590` bài có `countries: []`) và `10.297` bài thiếu `issn_l`; SCImago có `45.946` dòng có `SJR Best Quartile == "-"` (chưa xếp hạng), `28.457` dòng thiếu điểm `SJR`, và `14.225` dòng thiếu `Issn`.
2. **Bản ghi & cột trùng:** Trên OpenAlex, nhiều đồng tác giả cùng một nước trong cùng 1 bài tạo ra `48.288` cặp trùng quốc gia (khử trùng xong còn **`41.034` dòng bài–quốc gia**, đạt điều kiện $\ge 20.000$ dòng). Trên SCImago, header CSV bị **lặp cột `Publisher` 2 lần** (cột số 6 và cột số 23 giống hệt nhau) và sau khi tách chuỗi nhiều `Issn` phát sinh `6` cặp `(issn_key, year)` bị trùng.
3. **Sai kiểu dữ liệu:** Các cột số thập phân của SCImago (`SJR`, `Citations / Doc. (2years)`, `Ref. / Doc.`, `%Female`) ghi theo kiểu châu Âu dùng **dấu phẩy `,`** (ví dụ `"104,065"`) nên đọc lên bị thành chuỗi chữ; `publication_date` bên OpenAlex đang ở dạng chuỗi.
4. **Danh mục & tên cột chưa chuẩn hóa:** Mã ISSN bên OpenAlex có gạch ngang (`"0891-2017"`), bên SCImago không gạch ngang và gộp nhiều mã trong 1 ô (`"15309312, 08912017"`); cột `Total Docs. (2018)` ... `Total Docs. (2025)` bị đổi tên ở mỗi tệp năm.

#### 2 điểm kỹ thuật sống còn (làm sai là lệch toàn bộ kết quả)
1. **Phải xuất ra 2 bảng sạch ở 2 cấp độ khác nhau sau bước làm sạch:**
   - **Bảng cấp bài báo (`works_sach.parquet` — `50.835` dòng):** Mỗi dòng là 1 bài báo duy nhất (`work_id`). Dùng để tính **trung bình trích dẫn chuẩn hóa `FWCI` theo `(topic, year)`**, **chênh lệch `FWCI` toàn cục**, **khử nhiễu tầng `(Quartile × Phân vị SJR × Topic)`**, và **cơ cấu 7 nhóm theo năm** (không bị nhân bản 1 bài nhiều lần theo số quốc gia).
   - **Bảng cấp bài báo–quốc gia (`work_country_sach.parquet` — `41.034` dòng):** Mỗi dòng là 1 cặp `(work_id, country_code)` duy nhất sau khi loại `18.333` bài thiếu quốc gia, kèm trọng số `weight = 1/k`. Dùng cho toàn bộ phép tính **theo quốc gia**.
2. **Phân đúng 7 nhóm kênh xuất bản (xét từ trên xuống, không chồng lấn, tổng luôn = 100%):**
   - `Q1`, `Q2`, `Q3`, `Q4`: khớp được với SCImago SJR và có phân hạng tương ứng *(nhóm chính tham gia phân tầng khử nhiễu `Quartile × SJR`)*.
   - `Tap_chi_chua_xep_hang_SJR`: không có hạng Q1–Q4 nhưng `source_type == "journal"` hoặc khớp SJR ở mức `"-"`.
   - `Kho_luu_tru_va_khac`: đăng độc lập trên kho lưu trữ (`repository` như arXiv/SSRN), kỷ yếu (`conference`), `book series`, `other`.
   - `Khong_ro_nguon`: OpenAlex không ghi nơi xuất bản (`source_type` bị thiếu/`None`).

---

### 1.4. Luồng chạy của toàn bộ chương trình

```mermaid
flowchart LR
    RAW["data/raw/<br/>8 JSON OpenAlex<br/>8 CSV SCImagoJR<br/>(CHỈ ĐỌC)"]
    S1["Bước 1: Nạp dữ liệu<br/>nap.py"]
    INT["data/interim/<br/>openalex_tho.parquet<br/>sjr_tho.parquet"]
    S2["Bước 2: Làm sạch & Ghép<br/>lam_sach.py"]
    PRO["data/processed/<br/>works_sach.parquet<br/>work_country_sach.parquet"]
    S3["Bước 3: Tính FWCI & Khử nhiễu<br/>phan_tich.py"]
    TAB["ket_qua/bang/<br/>b1..b4 (.csv)<br/>tom_tat.json"]
    S4["Bước 4: Vẽ biểu đồ<br/>bieu_do.py"]
    FIG["ket_qua/hinh/<br/>h1..h4 (.png)"]

    RAW --> S1 --> INT --> S2 --> PRO --> S3 --> TAB --> S4 --> FIG
```

---

## PHẦN 2 — DANH SÁCH TOÀN BỘ FILE & TÀI NGUYÊN CẦN TẠO RA

Mọi tệp dưới đây đều đúng tên, đúng thư mục theo Mục 4 của đề bài (tên gói nguồn của nhóm là `phan_tich_ai`).

### Nhóm A — Các tệp cấu hình, môi trường và điểm chạy ở thư mục gốc (`D:\do_an\`)

| Tệp | Nó là gì & Bên trong chứa gì | Vì sao bắt buộc có |
| --- | --- | --- |
| `.gitignore` *(đã hoàn thành)* | Danh sách các thư mục và tệp Git bỏ qua: đã có đủ `data/`, `ket_qua/`, `.venv/`, `__pycache__/`, `*.log`, `.ipynb_checkpoints/`. | Giữ kho GitHub `< 50 MB` theo đúng Mục 4.1 và Phụ lục A. |
| `requirements.txt` *(đã hoàn thành)* | Danh sách các thư viện Python dự án thật sự dùng (`pandas`, `numpy`, `pyyaml`, `matplotlib`, `pyarrow`, `pytest`), đã ghim phiên bản bằng `==` (`0582b44`). | Để thầy dựng lại đúng môi trường bằng `pip install -r requirements.txt`. |
| `cau_hinh.yaml` | Tệp văn bản lưu toàn bộ cài đặt: đường dẫn tương đối (`data/raw`, `data/interim`, `data/processed`, `ket_qua`), mốc chia 2 giai đoạn (`2018–2021` và `2022–2025`), sàn lọc quốc gia (`so_bai_toi_thieu: 50`), `top_n: 15`, số phân vị SJR (`so_phan_vi_sjr: 4`), cờ đối chứng năm 2025 (`loai_nam_2025_khi_kiem_chung: true`), tên 7 nhóm kênh, `seed: 20262`, độ phân giải ảnh `dpi: 150`. | Đề bài cấm viết cứng ngưỡng/đường dẫn trong file `.py`; muốn đổi sàn 50 bài hoặc số phân vị SJR chỉ sửa 1 dòng trong tệp này. |
| `chay.py` | Tệp chạy duy nhất của chương trình qua dòng lệnh (`argparse`). Hỗ trợ 5 chế độ `--giai-doan`: `nap`, `lam-sach`, `phan-tich`, `bieu-do`, `tat-ca` và `--cau-hinh cau_hinh.yaml`. Tự ghi log vào `ket_qua/nhat_ky.log`, in đúng 1 dòng `[xong] <tên giai đoạn>` ra màn hình, tạo `ket_qua/tom_tat.json`, và bắt lỗi rõ ràng (thoát mã khác 0, không xả traceback). | Điểm vào duy nhất theo Mục 5.3; dùng để demo chạy 1 lệnh lúc bảo vệ (`< 5` phút, không cần mạng). |

### Nhóm B — Mã nguồn Python tổ chức theo lớp OOP (`src/phan_tich_ai/`)

| Tệp | Các lớp & hàm bên trong | Vai trò cụ thể |
| --- | --- | --- |
| `src/phan_tich_ai/cau_hinh.py` | Lớp `CauHinh` *(có `@classmethod tu_tep(...)` và `@property` kiểm tra hợp lệ)* | Đọc tệp `cau_hinh.yaml`, kiểm tra đủ các mục cài đặt và chuyển đường dẫn thành đối tượng `Path` tương đối từ gốc kho. |
| `src/phan_tich_ai/lop_co_so.py` | Hệ ngoại lệ tự định nghĩa (`LoiDuLieu`, `ThieuCotError`, `LoiKhopKhoaError`, `CauHinhKhongHopLeError` kế thừa `Exception`) + Lớp trừu tượng `BoNapDuLieu(ABC)` *(có `@abstractmethod nap()` và hàm kiểm tra cột bắt buộc)* | Tạo khung lỗi thống nhất và khuôn mẫu bắt buộc cho mọi lớp đọc dữ liệu (đáp ứng trực tiếp yêu cầu `abc.ABC` và ngoại lệ riêng ở Mục 5.1). |
| `src/phan_tich_ai/nap.py` | Lớp `NapOpenAlex(BoNapDuLieu)` *(có `@staticmethod` chuẩn hóa bản ghi)*, lớp `NapSjr(BoNapDuLieu)`, và hàm vỏ mỏng `nap_du_lieu(duong_dan)` | `NapOpenAlex` đọc 8 tệp JSON OpenAlex; `NapSjr` đọc 8 tệp CSV SCImago (bỏ cột `Publisher` bị lặp, gộp tên cột `Total Docs. (<năm>)` thành `total_docs_year`, gắn thêm cột `year`). Hàm `nap_du_lieu` chỉ tạo đối tượng tương ứng rồi gọi `.nap()`. |
| `src/phan_tich_ai/lam_sach.py` | Lớp `BoLamSach` *(có `@property thong_ke`, `__repr__`)* và 2 hàm vỏ mỏng `lam_sach(df)`, `thong_ke_lam_sach(truoc, sau)` | Làm sạch toàn bộ 4 khuyết tật (đổi dấu `,` $\to$ `.` ở `SJR` và `Citations / Doc. (2years)`, ép ngày, tách đa ISSN và khử 6 khóa trùng, tách `authorships` theo quốc gia + tính `k`, `is_intl_collab`, `weight = 1/k`), ghép 2 nguồn 2 vòng (`issn_l` + dự phòng mảng `issn`), gắn nhãn 7 nhóm kênh, xuất 2 bảng sạch (`works_sach` và `work_country_sach`) mà **không sửa `df` gốc đầu vào**, đồng thời đếm đúng 4 khóa thống kê làm sạch (`gia_tri_thieu`, `ban_ghi_trung`, `kieu_sai`, `danh_muc_chuan_hoa`). |
| `src/phan_tich_ai/phan_tich.py` | Lớp `BoPhanTich` *(nhận đối tượng `CauHinh` qua `__init__` — quan hệ chứa; cài `__len__`, `__repr__`)* và 2 hàm vỏ mỏng `tong_hop(df, theo)`, `tra_loi_cau_hoi(df)` | Tính vector hóa bằng NumPy/pandas: `FWCI` theo `(topic, year)`, `JCR_Ratio`, phân chia 4 phân vị `SJR`, **phân rã khử nhiễu** chênh lệch `FWCI` trước và sau khi khóa tầng `(Quartile × Phân vị SJR × Topic)`, đối chứng có/không năm `2025`, ma trận *(Quartile $\times$ Topic)*, tổng hợp theo quốc gia (`1/k`, sàn lọc từ `cau_hinh.yaml`, tỷ lệ hợp tác, `Median_SJR` + `IQR`, mức tăng `FWCI` sau khử nhiễu), và cơ cấu 7 nhóm theo năm. Trả về 4 bảng CSV và từ điển `"ket_qua"` cho `tom_tat.json`. |
| `src/phan_tich_ai/bieu_do.py` | Lớp `BoVeBieuDo` *(nhận `CauHinh` qua `__init__` — quan hệ chứa; có `@staticmethod` định dạng trục/lưu ảnh)* và hàm vỏ mỏng `ve_bieu_do(df, thu_muc_ra)` | Vẽ 3 biểu đồ chính (khớp Slide 7–9) + 1 biểu đồ bổ trợ bằng `matplotlib` lưu thành `.png` (`>= 150 dpi`, đủ tiêu đề, nhãn trục, đơn vị, chú giải, không cắt trục gây hiểu nhầm, không dùng `plt.show()`). |
| `src/phan_tich_ai/__init__.py` | Tái xuất đúng 6 hàm công khai (`__all__`): `nap_du_lieu`, `lam_sach`, `thong_ke_lam_sach`, `tong_hop`, `tra_loi_cau_hoi`, `ve_bieu_do` | Đúng 100% tên, thứ tự tham số và kiểu trả về theo yêu cầu Mục 5.2 để bộ chấm tự động của giảng viên gọi trực tiếp được. |

*(Kiểm tra yêu cầu OOP Mục 5.1: có **7 lớp nghiệp vụ + 4 lớp ngoại lệ** (`>= 4`), có **1 lớp trừu tượng `BoNapDuLieu(ABC)` + 2 lớp con**, có **quan hệ chứa** ở `BoPhanTich` và `BoVeBieuDo`, có **2 phương thức đặc biệt** `__repr__` & `__len__`, có **`@property`**, **`@staticmethod`**, **`@classmethod`**, mọi hàm công khai đều có chú thích kiểu và docstring đúng khuôn 4 mục `Tham so / Tra ve / Ngoai le`.)*

### Nhóm C — Bộ dữ liệu mẫu nhỏ & Kiểm thử tự động (`tests/`)

| Tệp | Nó là gì & Bên trong chứa gì | Vì sao bắt buộc có |
| --- | --- | --- |
| `tests/du_lieu_mau/mau_oa_tho.json`<br>`tests/du_lieu_mau/mau_sjr_tho.csv` | **Bộ mẫu thô giả lập (`< 100 KB`)**: khoảng 15–20 bài OpenAlex + 25–30 dòng SCImago gài đủ cả 4 khuyết tật thật (thiếu quốc gia, trùng đồng tác giả, dấu `,` thập phân ở `SJR` & `Citations / Doc. (2years)`, lặp cột `Publisher`, nhiều ISSN trong 1 ô, đủ cả 7 nhóm kênh) và đã tính tay sẵn đáp số đúng. | Vừa giúp TV2 tự code & test làm sạch mà không chờ TV1, vừa dùng cho kiểm thử bất biến (tính tay đối chiếu `thong_ke_lam_sach`). |
| `tests/du_lieu_mau/mau_works_sach.csv`<br>`tests/du_lieu_mau/mau_work_country_sach.csv` | **Bộ mẫu đã làm sạch giả lập (`< 100 KB`)**: khoảng 30 dòng bảng bài báo và 45 dòng bảng bài–quốc gia có đủ `cited_by_count`, `citations_per_doc_2y`, `sjr_score`, `quartile`, 2 giai đoạn `2018–2021` & `2022–2025`, đủ 7 nhóm, 3 topic và bài nội địa vs hợp tác quốc tế. | Giúp TV3 tự code & test `phan_tich.py` từ Ngày 1 mà không phải chờ TV1 hay TV2 xong. |
| `tests/du_lieu_mau/mau_b1_khu_nhieu_fwci.csv`<br>`tests/du_lieu_mau/mau_b2_quartile_topic.csv`<br>`tests/du_lieu_mau/mau_b3_quoc_gia.csv`<br>`tests/du_lieu_mau/mau_b4_xu_huong.csv` | **Bộ mẫu bảng kết quả giả lập (`< 100 KB`)**: 4 tệp CSV nhỏ mô phỏng y hệt cột đầu ra của bước phân tích. | Giúp TV4 tự code & test `bieu_do.py` vẽ đủ 4 hình ngay từ Ngày 1 mà không chờ TV3 có số liệu thật. |
| `tests/test_nap.py` | $\ge 3$ hàm test (`test_nap_du_lieu_...`): đọc JSON OpenAlex mẫu, đọc CSV SJR mẫu (kiểm tra tự bỏ `Publisher.1`), ca biên thiếu cột / tệp rỗng ném `ThieuCotError` / `LoiDuLieu`. | Kiểm chứng khâu nạp chạy ngoại tuyến, không cần `data/`. |
| `tests/test_lam_sach.py` | $\ge 5$ hàm test (`test_lam_sach_...`, `test_thong_ke_lam_sach_...`): ca thường, **đủ 3 ca biên bắt buộc** (*bảng rỗng*, *thiếu cột bắt buộc*, *cột toàn giá trị thiếu* dùng `pytest.raises`), **kiểm thử bất biến** (so `thong_ke_lam_sach` với đáp số tính tay trên mẫu nhỏ), và kiểm tra `lam_sach(df)` gọi 2 lần ra giống nhau + không làm thay đổi `df` gốc. | Phủ trọn bộ yêu cầu kiểm thử nặng điểm nhất ở Mục 5.5. |
| `tests/test_phan_tich.py` | $\ge 4$ hàm test (`test_tong_hop_...`, `test_tra_loi_cau_hoi_...`): ca thường, ca biên thiếu cột nhóm (`ThieuCotError`), ca biên bảng rỗng, và kiểm thử bất biến (**trung bình `FWCI` trong mỗi nhóm `(topic, year)` bằng `1.0`**, **tổng `%` của 7 nhóm bằng `100.0`**, **tổng trọng số `1/k` bằng đúng số bài hợp lệ**). | Bảo đảm mọi công thức toán học và khử nhiễu đều chính xác tuyệt đối. |
| `tests/test_bieu_do.py` | $\ge 2$ hàm test (`test_ve_bieu_do_...`): chạy trên mẫu nhỏ sinh đủ 4 file `.png` kích thước `> 0` byte trong thư mục tạm `tmp_path`, và ca biên bảng rỗng ném ngoại lệ đúng loại. | Bảo đảm khâu vẽ hình chạy sạch trên mọi máy không mở cửa sổ đồ họa. |

*(Tổng cộng `>= 14` hàm kiểm thử, vượt yêu cầu tối thiểu `12` hàm; `pytest -q` chạy ngoại tuyến hoàn toàn không cần `data/`.)*

### Nhóm D — Tệp trung gian & Kết quả sinh tự động từ mã *(không đẩy lên GitHub)*

Mọi tệp trong nhóm này đều được tạo ra tự động khi chạy `python chay.py --giai-doan tat-ca`. Xóa sạch `data/interim/`, `data/processed/`, `ket_qua/` rồi chạy lại 1 lệnh phải sinh lại giống hệt từng con số:

| Thư mục / Tệp | Nội dung cụ thể |
| --- | --- |
| `data/interim/openalex_tho.parquet`<br>`data/interim/sjr_tho.parquet` | Bản gộp 8 năm của từng nguồn do bước `nap` sinh ra. |
| `data/processed/works_sach.parquet`<br>`data/processed/work_country_sach.parquet` | 2 bảng sạch chuẩn do bước `lam-sach` sinh ra (`50.835` dòng cấp bài báo và `41.034` dòng cấp bài báo–quốc gia). |
| `ket_qua/bang/b1_khu_nhieu_fwci_tong_the.csv` | So sánh `FWCI` (trung bình, trung vị, `IQR`) và `JCR_Ratio` giữa bài hợp tác quốc tế (`k >= 2`) và bài nội địa (`k = 1`) **trước và sau khi khử nhiễu** `Quartile × Phân vị SJR × Topic` (kèm bản đối chứng loại năm `2025` và phân tách `2018–2021` vs `2022–2025`). |
| `ket_qua/bang/b2_fwci_theo_quartile_topic.csv` | Bảng chéo 2 chiều *(4 hạng `Q1–Q4` $\times$ 3 nhánh AI)*: số bài, `FWCI` nhóm nội địa, `FWCI` nhóm hợp tác quốc tế, chênh lệch `%`, và `JCR_Ratio` trung vị. |
| `ket_qua/bang/b3_quoc_gia_fwci_va_sjr.csv` | Các quốc gia đạt sàn `>= 50` bài quy đổi: `weighted_papers`, `intl_collab_pct`, `%` 7 nhóm kênh (tổng `100%`), `sjr_median`, `sjr_iqr`, `fwci_domestic`, `fwci_intl`, `fwci_lift_raw_pct`, và `fwci_lift_adjusted_pct` (mức tăng `FWCI` sau khử nhiễu SJR). |
| `ket_qua/bang/b4_xu_huong_7nhom_nam.csv` | Diễn biến theo năm `2018–2025`: tổng bài, cơ cấu `%` 7 nhóm kênh, tỷ lệ hợp tác quốc tế và `FWCI` trung vị theo từng năm. |
| `ket_qua/hinh/h1_khu_nhieu_fwci.png` *(Slide 7)* | Biểu đồ phân rã chênh lệch `FWCI` (Hợp tác quốc tế vs Nội địa) trước và sau khi khử nhiễu `Quartile × SJR` (cho thấy rõ phần do "mác tạp chí" vs "lợi thế thật"). |
| `ket_qua/hinh/h2_heatmap_fwci_quartile_topic.png` *(Slide 8)* | Heatmap mức vượt trội `FWCI` (%) của bài hợp tác quốc tế so với nội địa trên ma trận *(4 hạng `Q1–Q4` $\times$ 3 nhánh AI)*. |
| `ket_qua/hinh/h3_quoc_gia_hop_tac_va_fwci.png` *(Slide 9)* | Biểu đồ phân tán Top 15 quốc gia: *Tỷ lệ hợp tác quốc tế* (trục hoành) vs *Mức tăng `FWCI` sau khử nhiễu SJR* (trục tung), kích thước theo sản lượng `1/k` và màu theo `Median_SJR`. |
| `ket_qua/hinh/h4_co_cau_7nhom_va_xu_huong.png` *(Báo cáo)* | Biểu đồ bổ trợ: cơ cấu 7 nhóm kênh xuất bản qua 2 kỳ `2018–2021` vs `2022–2025` và phân bố `JCR_Ratio`. |
| `ket_qua/tom_tat.json` | Tệp JSON mã hóa UTF-8 đúng khuôn Mục 5.4. Khóa `"ket_qua"` ghi trực tiếp: `fwci_vuot_troi_tho_pct`, `fwci_vuot_troi_sau_khu_nhieu_pct`, `ty_trong_do_mac_tap_chi_pct`, `nhanh_ai_vuot_troi_cao_nhat`, `quoc_gia_huong_loi_cao_nhat`, `so_bai_du_tang_khu_nhieu`. |
| `ket_qua/nhat_ky.log` | Nhật ký lần chạy gần nhất ghi bằng `logging`: thời điểm chạy, số dòng vào, số dòng ra, số dòng bị loại và lý do loại ở từng bước. |

### Nhóm E — Notebook khám phá, Tài liệu & Gói bàn giao

| Tệp | Nội dung cụ thể theo yêu cầu đề bài |
| --- | --- |
| `notebooks/1.0-khao-sat-ban-dau.ipynb` | Notebook khám phá phân bố `cited_by_count` (đặc biệt độ trễ năm `2025`), phân bố số bài theo quốc gia (để kiểm tra sàn `50`), và kiểm tra sơ bộ 4 khuyết tật trước khi chốt logic. |
| `tai_lieu/tu_dien_du_lieu.md` | Bảng mô tả đầy đủ các cột của dữ liệu thô và dữ liệu sạch: tên cột, kiểu dữ liệu, ý nghĩa, đơn vị đo, miền giá trị hợp lệ. |
| `README.md` | Có đúng **8 tiêu đề cấp hai (`##`) đúng chữ, đúng thứ tự** theo Mục 6.1: `Cau hoi phan tich`, `Nguon du lieu`, `Cach chay`, `Cau truc thu muc`, `Danh sach lop`, `Quyet dinh lam sach du lieu`, `Ket qua chinh`, `Moi truong`. |
| `PHAN_CONG.md` | Đúng **1 bảng 4 cột**: `MSSV`, `Họ tên`, `Các mô-đun và lớp phụ trách`, `Số commit` (khớp 100% lịch sử `git shortlog -sn`). |
| `tai_lieu/BAO_CAO.pdf` | 8–12 trang (không kể bìa & phụ lục), đủ 8 mục Mục 6.2. |
| `tai_lieu/SLIDE.pdf` | 10–12 trang kể cả bìa (cho 10 phút thuyết trình, không dán code vào slide), đúng bố cục từng trang ở Mục 6.3 (Slides 7–9 dùng đúng `h1`, `h2`, `h3`; Slide 11 nêu rõ giới hạn độ trễ trích dẫn năm `2025` và tỷ lệ bài không có quốc gia/SJR). |
| `MTH10605_<ma_lop>_Nhom23.zip` + `DUONG_DAN_KHO.txt` | Gói nộp cuối cùng `< 200 MB` gồm: toàn bộ kho mã (có `.git`), `data/raw/` (`109,4 MB`), `ket_qua/` lần chạy cuối, `tai_lieu/BAO_CAO.pdf`, `tai_lieu/SLIDE.pdf`, và `DUONG_DAN_KHO.txt` ghi link GitHub. Không chứa `.venv/` hay `__pycache__/`. |

---

## PHẦN 3 — KẾ HOẠCH CHO 4 NGƯỜI LÀM SONG SONG, KHÔNG ẢNH HƯỞNG TIẾN ĐỘ NHAU

### 3.1. Ba nguyên tắc giúp 4 người chạy cùng lúc mà không ai phải đợi ai

1. **Mỗi tệp chỉ có ĐÚNG 1 chủ sở hữu:** Tuyệt đối không 2 người cùng sửa 1 tệp `.py` hay `.md` $\to$ merge vào `main` không bao giờ xảy ra xung đột code.
2. **Dùng 3 bộ tệp mẫu nhỏ tạo sẵn ngay Ngày 0 để cắt đứt sự chờ đợi:**
   - Từ Ngày 1: **TV1** đọc dữ liệu thô thật (`data/raw/`); **TV2** đọc *mẫu thô* để viết code làm sạch; **TV3** đọc *mẫu đã làm sạch* để viết code tính `FWCI` & khử nhiễu; **TV4** đọc *mẫu bảng kết quả* để viết code vẽ 4 biểu đồ. **Bốn người chạy song song ngay từ ngày đầu tiên.**
3. **Trong lúc code, ai chạy `pytest` trên tệp test của riêng người đó:** Lỗi ở nhánh người khác hoàn toàn không làm gián đoạn tiến độ trên máy mình.

---

### 3.2. Bước chuẩn bị chung — Ngày 0 (Làm 1 lần lên `main` trước khi tách nhánh)

1. **Chia sẻ bộ dữ liệu gốc cho cả nhóm *(đã dọn xong Git, `.gitignore`, `.venv` và `requirements.txt` tại `0582b44`)*:**
   - Gửi thư mục [data/raw](file:///D:/do_an/data/raw) (`109,40 MB`, 16 tệp) qua Google Drive/OneDrive để 3 thành viên còn lại đặt đúng vào `data/raw/` trên máy cá nhân (tuyệt đối không sửa tay).
2. **Chốt cố định tên cột truyền qua lại giữa các bước:**
   - **Từ TV2 (`lam_sach.py`) sang TV3 (`phan_tich.py`):**
     - Bảng `works_sach`: `work_id`, `year`, `giai_doan` (`"2018-2021"` hoặc `"2022-2025"`), `publication_date`, `primary_topic_id`, `primary_topic_name`, `source_type`, `source_name`, `issn_key`, `cited_by_count`, `quartile`, `sjr_score`, `citations_per_doc_2y`, `open_access`, `open_access_diamond`, `nhom_phan_hang` *(7 nhãn)*, `country_count_k`, `is_intl_collab`.
     - Bảng `work_country_sach`: gồm toàn bộ cột của `works_sach` + thêm 2 cột `country_code` (ISO-2) và `weight` (`1.0 / k`).
   - **Từ TV3 (`phan_tich.py`) sang TV4 (`bieu_do.py`):**
     - `b1_khu_nhieu_fwci_tong_the.csv`: `pham_vi`, `so_bai`, `fwci_domestic_mean`, `fwci_intl_mean`, `fwci_domestic_median`, `fwci_intl_median`, `lift_raw_pct`, `lift_adjusted_pct`, `ty_trong_mac_tap_chi_pct`, `jcr_ratio_domestic`, `jcr_ratio_intl`.
     - `b2_fwci_theo_quartile_topic.csv`: `quartile`, `primary_topic_name`, `so_bai_domestic`, `so_bai_intl`, `fwci_domestic_median`, `fwci_intl_median`, `lift_pct`, `jcr_ratio_median`.
     - `b3_quoc_gia_fwci_va_sjr.csv`: `country_code`, `weighted_papers`, `intl_collab_pct`, `Q1_pct`..`Khong_ro_nguon_pct` (7 cột), `sjr_median`, `sjr_iqr`, `fwci_domestic`, `fwci_intl`, `fwci_lift_raw_pct`, `fwci_lift_adjusted_pct`.
     - `b4_xu_huong_7nhom_nam.csv`: `year`, `giai_doan`, `total_works`, `intl_collab_pct`, `Q1_pct`..`Khong_ro_nguon_pct` (7 cột), `fwci_median`.
3. **Đẩy bộ khung gốc lên `main` (TV1 làm):**
   - Đẩy `cau_hinh.yaml`, bản khung `src/phan_tich_ai/lop_co_so.py` (đã có các lớp lỗi `LoiDuLieu`, `ThieuCotError`, `LoiKhopKhoaError`), và 3 bộ tệp mẫu nhỏ trong `tests/du_lieu_mau/` lên `main`.
4. **Tạo 4 nhánh riêng (mỗi người tự chạy trên máy mình):**
   - `git pull origin main`, tạo `.venv` từ `requirements.txt`, rồi mở nhánh riêng: `feat/nap-va-cli` (TV1), `feat/lam-sach` (TV2), `feat/phan-tich` (TV3), `feat/bieu-do` (TV4).

---

### 3.3. Phân công chi tiết từng thành viên (2 code mạnh: TV1, TV2 — 2 code vừa: TV3, TV4)

*(Nhóm tự điền tên + MSSV tương ứng vào 4 vị trí TV1–TV4 trong `PHAN_CONG.md`)*

#### 1. Thành viên 1 *(Code mạnh #1)* — Nhánh `feat/nap-va-cli`
- **Các tệp sở hữu độc quyền:**
  - `cau_hinh.yaml`, `requirements.txt`, `.gitignore`
  - `src/phan_tich_ai/cau_hinh.py` (`CauHinh`)
  - `src/phan_tich_ai/lop_co_so.py` (`BoNapDuLieu(ABC)` và các lớp ngoại lệ)
  - `src/phan_tich_ai/nap.py` (`NapOpenAlex`, `NapSjr`, `nap_du_lieu`)
  - `src/phan_tich_ai/__init__.py` và `chay.py` *(nối toàn bộ ở Tuần 14)*
  - `tests/du_lieu_mau/*` và `tests/test_nap.py`
- **Đầu vào tự làm ngay từ Ngày 1:** 16 tệp thô trong [data/raw](file:///D:/do_an/data/raw) và tệp mẫu thô.
- **Công việc chính:**
  1. Hoàn thiện `CauHinh`, `BoNapDuLieu(ABC)` và 2 lớp con `NapOpenAlex`, `NapSjr` (xử lý cột `Publisher` bị lặp và cột `Total Docs. (<năm>)`).
  2. Viết `tests/test_nap.py` chạy xanh bằng `pytest tests/test_nap.py`.
  3. Quản lý các thay đổi chung nếu đồng đội cần thêm 1 khóa vào `cau_hinh.yaml`.
  4. Đầu Tuần 14: gộp 4 nhánh vào `main`, hoàn thiện `chay.py` (`argparse`, `logging`, `tom_tat.json`) và chạy toàn bộ chương trình trên dữ liệu thật.
- **Báo cáo, Slide & Vấn đáp:** Viết mục *Thiết kế lớp* trong `BAO_CAO.pdf`; thuyết trình **Slide 5–6** và chạy demo lệnh `python chay.py --giai-doan tat-ca`.

#### 2. Thành viên 2 *(Code mạnh #2)* — Nhánh `feat/lam-sach`
- **Các tệp sở hữu độc quyền:**
  - `src/phan_tich_ai/lam_sach.py` (`BoLamSach`, `lam_sach`, `thong_ke_lam_sach`)
  - `tests/test_lam_sach.py`
- **Đầu vào tự làm ngay từ Ngày 1:** Đọc trực tiếp `mau_oa_tho.json` & `mau_sjr_tho.csv` (không cần đợi TV1).
- **Công việc chính:**
  1. Làm sạch OpenAlex: tách `work_id`, ép `publication_date`, làm phẳng `authorships`, loại và đếm `18.333` bài thiếu quốc gia, khử `48.288` cặp trùng đồng tác giả cùng nước, tính `country_count_k`, `is_intl_collab` và `weight = 1/k`.
  2. Làm sạch SCImago: đổi dấu `,` $\to$ `.` sang `float64` cho `SJR` và `Citations / Doc. (2years)` (`citations_per_doc_2y`), chuẩn hóa `Open Access` / `Diamond`, tách chuỗi đa `Issn` + khử `6` khóa trùng.
  3. Ghép 2 nguồn 2 vòng (`issn_key` + `year`, rồi khớp dự phòng bằng mảng `issn`), gắn đúng 7 nhãn `nhom_phan_hang` và cột `giai_doan`, xuất đúng tên cột đã chốt cho `works_sach` và `work_country_sach`.
  4. Đảm bảo `lam_sach(df)` không sửa `df` gốc và `thong_ke_lam_sach` trả đủ 4 khóa bắt buộc.
  5. Viết `tests/test_lam_sach.py` gồm đủ **3 ca biên bắt buộc** (`bảng rỗng`, `thiếu cột`, `cột toàn null`) và **kiểm thử bất biến tính tay**.
- **Báo cáo, Slide & Vấn đáp:** Viết mục *Dữ liệu*, *Khuyết tật & Xử lý* và *Kiểm chứng* trong `BAO_CAO.pdf`; thuyết trình **Slide 3–4**.

#### 3. Thành viên 3 *(Code vừa #1)* — Nhánh `feat/phan-tich`
- **Các tệp sở hữu độc quyền:**
  - `src/phan_tich_ai/phan_tich.py` (`BoPhanTich`, `tong_hop`, `tra_loi_cau_hoi`)
  - `tests/test_phan_tich.py`
  - `notebooks/1.0-khao-sat-ban-dau.ipynb`
  - `tai_lieu/tu_dien_du_lieu.md`
- **Đầu vào tự làm ngay từ Ngày 1:** Đọc trực tiếp `mau_works_sach.csv` & `mau_work_country_sach.csv` (không cần đợi TV1 hay TV2).
- **Công việc chính:**
  1. Viết `notebooks/1.0-khao-sat-ban-dau.ipynb` (khảo sát độ trễ trích dẫn năm `2025` & sàn lọc quốc gia) và `tai_lieu/tu_dien_du_lieu.md`.
  2. Cài đặt lớp `BoPhanTich` (nhận `CauHinh` qua `__init__`, cài `__len__` và `__repr__`) để tính `FWCI`, `JCR_Ratio`, phân chia 4 phân vị `SJR`, **phân rã khử nhiễu** trên tầng `(Quartile × Phân vị SJR × Topic)`, bảng ma trận *(Quartile $\times$ Topic)*, tổng hợp quốc gia (`1/k`), và xu hướng 7 nhóm theo năm — xuất đúng 4 bảng `b1`..`b4`.
  3. Viết `tong_hop(df, theo)` và `tra_loi_cau_hoi(df)` trả về từ điển `"ket_qua"` cho `tom_tat.json`.
  4. Viết `tests/test_phan_tich.py` kiểm tra bất biến (trung bình `FWCI` theo `(topic, year)` $= 1.0$, tổng `%` 7 nhóm $= 100\%$, tổng `weight` $=$ số bài, ca biên thiếu cột nhóm).
- **Báo cáo, Slide & Vấn đáp:** Viết mục *Câu hỏi phân tích* và *Kết quả số liệu* trong `BAO_CAO.pdf`; thuyết trình **Slide 2** (Câu hỏi phân tích) và **Slide 10** (Con số trả lời chốt hạ).

#### 4. Thành viên 4 *(Code vừa #2)* — Nhánh `feat/bieu-do`
- **Các tệp sở hữu độc quyền:**
  - `src/phan_tich_ai/bieu_do.py` (`BoVeBieuDo`, `ve_bieu_do`)
  - `tests/test_bieu_do.py`
  - `README.md` và `PHAN_CONG.md`
  - Bản ghép hoàn chỉnh `tai_lieu/BAO_CAO.pdf` và `tai_lieu/SLIDE.pdf`
- **Đầu vào tự làm ngay từ Ngày 1:** Đọc trực tiếp 4 bảng kết quả mẫu `mau_b1..b4.csv` (không cần đợi TV3).
- **Công việc chính:**
  1. Cài đặt lớp `BoVeBieuDo` (nhận `CauHinh` qua `__init__`, dùng `@staticmethod` định dạng biểu đồ) và `ve_bieu_do(df, thu_muc_ra)` xuất 4 hình `h1`..`h4` (`.png`, `>= 150 dpi`, đủ nhãn trục, đơn vị, chú giải, không `plt.show()`).
  2. Viết `tests/test_bieu_do.py` kiểm tra xuất đủ file `.png` không rỗng vào thư mục tạm và xử lý ca biên bảng rỗng.
  3. Soạn sẵn khung `README.md` (đúng 8 mục `##` Mục 6.1) và `PHAN_CONG.md` (bảng 4 cột), đến Tuần 14 điền số liệu thật từ `tom_tat.json` và `git shortlog -sn`.
  4. Ghép 4 phần viết thành `BAO_CAO.pdf` (8–12 trang) và `SLIDE.pdf` (10–12 trang), rà soát trùng khớp 100% số liệu với `tom_tat.json`.
- **Báo cáo, Slide & Vấn đáp:** Viết mục *Diễn giải biểu đồ*, *Giới hạn kết quả*, *Phân công* trong `BAO_CAO.pdf`; thuyết trình **Slide 1, 7–9, 11** (3 biểu đồ `h1`–`h3` và giới hạn kết quả).

---

### 3.4. Lộ trình 4 tuần & Nhịp commit (bảo đảm mỗi người $\ge 10$ commit rải đều)

| Tuần | Mốc bắt buộc của đề bài | TV1 (`feat/nap-va-cli`) | TV2 (`feat/lam-sach`) | TV3 (`feat/phan-tich`) | TV4 (`feat/bieu-do`) |
| --- | --- | --- | --- | --- | --- |
| **Tuần 12** *(3–4 commit/người)* | Kho GitHub chuẩn khung, `nap_du_lieu` đọc đủ 2 nguồn | Đẩy bộ khung Ngày 0 (`cau_hinh.yaml`, `lop_co_so.py`, `du_lieu_mau/`) lên `main`; hoàn thiện `cau_hinh.py`, `nap.py`, `test_nap.py` rồi merge vào `main`. | Code xong làm sạch OpenAlex + làm sạch SJR (kèm `citations_per_doc_2y`) trên mẫu thô; viết khung `test_lam_sach.py`. | Làm xong `1.0-khao-sat-ban-dau.ipynb` và nháp `tu_dien_du_lieu.md`; dựng khung lớp `BoPhanTich` + công thức `FWCI`. | Dựng khung lớp `BoVeBieuDo`; vẽ xong bản nháp hình `h1`, `h2` trên bảng kết quả mẫu; dựng khung `README.md`. |
| **Tuần 13** *(3–4 commit/người)* | Khâu làm sạch chạy được + test + `tu_dien_du_lieu.md` đủ cột | Rà soát PR của TV2; chuẩn bị khung `chay.py` (`argparse`, `logging`, khuôn `tom_tat.json`) và `__init__.py`. | Hoàn thiện ghép `m:1` 2 vòng + 7 nhóm + đủ 3 ca biên & test tính tay; merge `feat/lam-sach` vào `main`. | Hoàn thiện `tu_dien_du_lieu.md` (merge sớm); code xong phân tầng khử nhiễu `FWCI`, `b1`..`b4`, `tra_loi_cau_hoi` và `test_phan_tich.py`. | Hoàn thiện cả 4 hình `h1`..`h4` ($\ge 150$ dpi) + `test_bieu_do.py`; dựng khung `SLIDE.pdf` và mục lục `BAO_CAO.pdf`. |
| **Tuần 14** *(3–4 commit/người)* | Chạy trọn gói 1 lệnh ra đủ `ket_qua/`, `README.md` xong | Merge nhánh TV3 & TV4 vào `main`; nối hoàn chỉnh `chay.py --giai-doan tat-ca`; kiểm tra chạy trên `.venv` mới (`< 5` phút, chạy 2 lần khớp số), cập nhật `requirements.txt` nếu cần. | Đối chiếu số liệu `thong_ke_lam_sach` và `nhat_ky.log` thật; viết xong phần Dữ liệu & Kiểm chứng cho báo cáo/slide. | Chạy kiểm chứng sàn `so_bai_toi_thieu` và đối chứng năm `2025` trên số thật; viết phần Kết quả số liệu cho báo cáo/slide. | Tinh chỉnh nhãn/bố cục 4 biểu đồ trên số liệu thật; điền số `tom_tat.json` vào `README.md`, `PHAN_CONG.md`; hoàn chỉnh `BAO_CAO.pdf` & `SLIDE.pdf`. |
| **Tuần 15** *(Bảo vệ)* | Nộp `.zip` trước bảo vệ 1 tuần; thuyết trình 10 phút + vấn đáp | Kiểm tra đủ 23 ô Phụ lục A; đóng gói `MTH10605_<ma_lop>_Nhom23.zip`; luyện sửa nhanh `cau_hinh.yaml` / cột nạp tại chỗ. | Luyện giải thích 2 bảng sạch, `1/k`, ghép 2 vòng & sửa nhanh quy tắc 7 nhóm tại chỗ. | Luyện giải thích `FWCI`, `JCR_Ratio`, phân tầng khử nhiễu & đổi số phân vị `SJR` tại chỗ. | Tổng duyệt thuyết trình 10 phút cả 4 người; luyện chỉnh nhanh Top-N, nhãn trục, màu trên `bieu_do.py` tại chỗ. |

### Quy tắc phối hợp ngắn gọn trong suốt 4 tuần
1. **Cách đặt thông điệp commit (Mục 5.8):** Ghi rõ việc đã làm (ví dụ: `Them cong thuc FWCI va phan tang khu nhieu SJR`, `Them 3 ca bien cho test_lam_sach`). Tuyệt đối không ghi `update`, `fix`, `final`.
2. **Không tự ý đổi tên cột đã chốt ở Mục 3.2:** Nếu cần thêm cột mới hoặc thêm tham số vào `cau_hinh.yaml`, báo nhóm để TV1 cập nhật lên `main`, sau đó 3 người còn lại chạy `git pull origin main`.
3. **Chốt số liệu duy nhất:** Sau khi `python chay.py --giai-doan tat-ca` chạy ra `ket_qua/tom_tat.json` lần cuối ở Tuần 14, cả nhóm chỉ lấy số liệu từ tệp đó và `ket_qua/bang/*.csv` để đưa vào `README.md`, `BAO_CAO.pdf` và `SLIDE.pdf`.
