# Phân tầng khử nhiễu FWCI: Uy tín tạp chí vs Hợp tác quốc tế trong công bố AI (2018–2025)

## Cau hoi phan tich

Trong giai đoạn 2018–2025, chỉ số trích dẫn chuẩn hóa theo chủ đề–năm (FWCI) của bài báo AI hợp tác quốc tế ($k \ge 2$) cao hơn bài nội địa ($k = 1$) bao nhiêu phần trăm, và mức vượt trội đó còn lại bao nhiêu phần trăm sau khi khử ảnh hưởng của uy tín tạp chí (so sánh trong cùng nhóm phân hạng kênh, cùng phân vị điểm SJR và cùng chủ đề) trên ba nhánh chủ đề AI và các quốc gia dẫn đầu?

## Nguon du lieu

Chương trình hợp nhất bắt buộc hai nguồn dữ liệu độc lập theo khóa ghép `(issn_key, year)`:

| Nguồn | Đường dẫn trong `data/raw/` | Quy mô (2018–2025) | Cách thu thập | Vai trò bắt buộc | Giấy phép |
| --- | --- | ---: | --- | --- | --- |
| **OpenAlex** | `openalex_ai_works_2018..2025.json` (8 tệp, `21,19 MB`) | `50.835` bài báo AI (**11 trường rút gọn**) | Gọi **OpenAlex REST API** (`/works`, phân trang `cursor`) rồi rút gọn/làm phẳng về 11 trường | Cung cấp lượt trích dẫn (`cited_by_count`), chủ đề AI, năm và quốc gia tác giả (`authorships`) để tính `FWCI`, `k`, `1/k`. | CC0 1.0 (OpenAlex) |
| **SCImagoJR** | `scimagojr_2018..2025.csv` (8 tệp, `88,21 MB`) | `268.135` dòng xếp hạng tạp chí (**đủ 26 cột gốc**) | **Tải thủ công** trực tiếp từ trang chủ `scimagojr.com` theo từng năm `2018–2025` | Cung cấp phân hạng (`Q1–Q4`), điểm uy tín `SJR` và `Citations / Doc. (2years)` để chia phân vị `SJR`, tính `JCR_Ratio` và khử nhiễu uy tín tạp chí. | Dữ liệu mở học thuật SCImagoJR |

**Lưu ý quan trọng về cấu trúc tệp OpenAlex trong `data/raw/`:** Tệp `openalex_ai_works_YYYY.json` **không phải bản ghi JSON đầy đủ nguyên gốc** từ OpenAlex REST API (vốn gồm hơn 40 trường lồng sâu như `title`, `abstract_inverted_index`, `doi`, `referenced_works`, `counts_by_year`, họ tên tác giả `author.display_name`, ORCID, `institutions`, ...). Khi tải từ API, dữ liệu đã được **lược bỏ các trường không dùng và toàn bộ thông tin định danh cá nhân (PII như tên tác giả)**, đồng thời làm phẳng thành đúng **11 trường** sau:

- **Giữ nguyên từ gốc:** `id`, `publication_year`, `publication_date`, `cited_by_count`.
- **Làm phẳng từ `primary_topic`:** `primary_topic_id` (`primary_topic.id`), `primary_topic_name` (`primary_topic.display_name`).
- **Làm phẳng từ `primary_location.source`:** `source_type` (`source.type`), `source_name` (`source.display_name`), `issn_l` (`source.issn_l`), `issn` (`source.issn`).
- **Rút gọn `authorships`:** mỗi phần tử tác giả chỉ giữ danh sách mã quốc gia `{"countries": [...]}` (đã loại bỏ thông tin cá nhân `author`, `institutions`, `raw_affiliation_strings`).

Mô tả đầy đủ toàn bộ cột, đơn vị và miền giá trị được lưu tại [tai_lieu/tu_dien_du_lieu.md](tai_lieu/tu_dien_du_lieu.md).

## Cach chay

1. **Chuẩn bị 16 tệp dữ liệu thô** đặt vào thư mục chỉ đọc `data/raw/` (giữ nguyên bản gốc, không mở lưu lại bằng Excel):
   - **Cách nhanh để tái lập đúng từng con số trong `ket_qua/tom_tat.json`:** Dùng trực tiếp bộ 16 tệp snapshot đính kèm trong gói nộp `data/raw/` (do OpenAlex cập nhật lượt trích dẫn `cited_by_count` theo thời gian thực nên gọi lại API ở thời điểm khác sẽ cho số liệu mới hơn).
   - **Tải lại Nguồn 1 — OpenAlex (qua REST API, phân trang `cursor` + rút gọn đúng 11 trường):** Gọi endpoint `https://api.openalex.org/works?filter=primary_topic.id:T10883|T10181|T10320,publication_year:YYYY&per-page=200&cursor=*` cho từng năm `YYYY` (`2018`–`2025`), duyệt tới khi `meta.next_cursor` là `null`, trích đúng 11 trường như đoạn mã tham khảo dưới đây rồi lưu thành `data/raw/openalex_ai_works_YYYY.json`:

```python
import json, urllib.parse, urllib.request
from pathlib import Path

BASE = "https://api.openalex.org/works"
SELECT = "id,publication_year,publication_date,primary_topic,primary_location,cited_by_count,authorships"
Path("data/raw").mkdir(parents=True, exist_ok=True)

for year in range(2018, 2026):
    cursor, rows = "*", []
    while cursor:
        params = urllib.parse.urlencode({
            "filter": f"primary_topic.id:T10883|T10181|T10320,publication_year:{year}",
            "per-page": 200, "select": SELECT, "cursor": cursor,
        })
        with urllib.request.urlopen(f"{BASE}?{params}") as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        for w in payload.get("results", []):
            topic = w.get("primary_topic") or {}
            src = (w.get("primary_location") or {}).get("source") or {}
            rows.append({
                "id": w.get("id"),
                "publication_year": w.get("publication_year"),
                "publication_date": w.get("publication_date"),
                "primary_topic_id": topic.get("id"),
                "primary_topic_name": topic.get("display_name"),
                "source_type": src.get("type"),
                "source_name": src.get("display_name"),
                "issn_l": src.get("issn_l"),
                "issn": src.get("issn"),
                "cited_by_count": w.get("cited_by_count"),
                "authorships": [{"countries": a.get("countries") or []} for a in (w.get("authorships") or [])],
            })
        cursor = (payload.get("meta") or {}).get("next_cursor")
    Path(f"data/raw/openalex_ai_works_{year}.json").write_text(
        json.dumps(rows, ensure_ascii=False), encoding="utf-8"
    )
```

   - **Tải lại Nguồn 2 — SCImagoJR (tải tay từ web):**
     1. Mở trang `https://www.scimagojr.com/journalrank.php`.
     2. Lần lượt chọn từng năm trong bộ lọc **Year** từ `2018` đến `2025` (giữ nguyên *All subject areas*, *All subject categories*, *All regions/countries*, *All types*).
     3. Nhấn nút **Download data** để tải tệp CSV phân cách bằng dấu `;` (đủ 26 cột gốc).
     4. Đổi tên tệp đã tải thành `scimagojr_2018.csv` … `scimagojr_2025.csv` và đặt vào `data/raw/`.

2. **Dựng môi trường ảo, cài phụ thuộc đã ghim phiên bản và chạy kiểm thử tự động:**

```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

pip install -r requirements.txt
pytest -q
```

3. Chạy trọn gói 4 giai đoạn bằng 1 lệnh duy nhất (hoặc chạy rời từng giai đoạn `nap`, `lam-sach`, `phan-tich`, `bieu-do`):

```bash
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```

4. **Cách gọi trực tiếp 6 hàm công khai trong gói `phan_tich`:**
   - `nap_du_lieu(duong_dan)`: truyền **một tệp cụ thể** (`.json` OpenAlex hoặc `.csv` SCImagoJR) hoặc **thư mục chỉ chứa một loại tệp**. Không truyền thẳng `data/raw` vì thư mục này có cả `.json` và `.csv` (hàm sẽ báo `LoiDuLieu`).
   - `lam_sach(df)` và `thong_ke_lam_sach(truoc, sau)`: làm sạch và đếm 4 nhóm khuyết tật trên từng bảng đơn lẻ (OpenAlex hoặc SCImagoJR).
   - `tong_hop(df, theo)`, `tra_loi_cau_hoi(df)` và `ve_bieu_do(df, thu_muc_ra)`: nhận bảng **`works_sach` đã ghép đủ hai nguồn** (có đủ các cột `quartile`, `sjr_score`, `citations_per_doc_2y`, `nhom_phan_hang`) — tạo bằng `BoLamSach().ghep_va_phan_nhom(df_oa, df_sjr)` hoặc đọc từ `data/processed/works_sach.parquet` sau khi chạy `chay.py`. Riêng `ve_bieu_do(works_sach, thu_muc_ra)` xuất `3` hình `h1, h2, h4`; để xuất đủ cả `4` hình gồm `h3` theo quốc gia thì gọi `BoVeBieuDo.ve_tat_ca` hoặc chạy qua `chay.py`.

```python
import sys
sys.path.insert(0, "src")

from phan_tich import (
    nap_du_lieu, lam_sach, thong_ke_lam_sach,
    tong_hop, tra_loi_cau_hoi, ve_bieu_do,
)
from phan_tich.lam_sach import BoLamSach

# 1. Nạp từng tệp đơn lẻ (hoặc thư mục chỉ chứa 1 loại tệp)
df_oa = nap_du_lieu("data/raw/openalex_ai_works_2018.json")
df_sjr = nap_du_lieu("data/raw/scimagojr_2018.csv")

# 2. Làm sạch và thống kê trên bảng đơn lẻ
df_oa_sach = lam_sach(df_oa)
tk = thong_ke_lam_sach(df_oa, df_oa_sach)

# 3. Ghép 2 nguồn để lấy works_sach rồi gọi các hàm phân tích & vẽ biểu đồ
works_sach, _ = BoLamSach().ghep_va_phan_nhom(df_oa, df_sjr)
bang_nhom = tong_hop(works_sach, ["nhom_phan_hang"])
ket_qua = tra_loi_cau_hoi(works_sach)
cac_hinh = ve_bieu_do(works_sach, "ket_qua/hinh_thu")
```

## Cau truc thu muc

```text
mth10605-do-an/
├── README.md
├── PHAN_CONG.md
├── DUONG_DAN_KHO.txt
├── requirements.txt
├── cau_hinh.yaml
├── chay.py
├── .gitignore
├── data/
│   ├── raw/                         # 16 tep goc (CHI DOC)
│   ├── external/                    # Bang tra cuu ngoai (neu bo sung)
│   ├── interim/                     # openalex_tho.parquet, sjr_tho.parquet
│   └── processed/                   # works_sach.parquet, work_country_sach.parquet
├── src/phan_tich/
│   ├── __init__.py                  # Tai xuat dung 6 ham cong khai bat buoc
│   ├── lop_co_so.py                 # 5 lop ngoai le & lop truu tuong BoNapDuLieu(ABC)
│   ├── cau_hinh.py                  # Lop CauHinh doc & kiem dinh cau_hinh.yaml
│   ├── nap.py                       # NapOpenAlex, NapSjr & ham nap_du_lieu
│   ├── lam_sach.py                  # BoLamSach & ham lam_sach, thong_ke_lam_sach
│   ├── phan_tich.py                 # BoPhanTich & ham tong_hop, tra_loi_cau_hoi
│   └── bieu_do.py                   # BoVeBieuDo & ham ve_bieu_do
├── tests/
│   ├── conftest.py
│   ├── du_lieu_mau/                 # 2 tep mau tho (< 100 KB/tep)
│   ├── test_nap.py
│   ├── test_lam_sach.py
│   ├── test_phan_tich.py
│   └── test_bieu_do.py
├── notebooks/
│   └── 1.0-khao-sat-ban-dau.ipynb
├── ket_qua/
│   ├── bang/                        # b1..b4 (.csv)
│   ├── hinh/                        # h1..h4 (.png, 150 dpi)
│   ├── tom_tat.json
│   └── nhat_ky.log
└── tai_lieu/
    ├── BAO_CAO.pdf
    ├── SLIDE.pdf
    └── tu_dien_du_lieu.md
```

## Danh sach lop

| Tên lớp | Tệp chứa | Trách nhiệm trong một câu |
| --- | --- | --- |
| `LoiDuLieu` | `src/phan_tich/lop_co_so.py` | Lớp ngoại lệ gốc kế thừa `Exception` cho mọi lỗi dữ liệu để CLI bắt gọn và thoát mã `1` không in traceback. |
| `ThieuCotError` | `src/phan_tich/lop_co_so.py` | Báo hiệu bảng dữ liệu đầu vào thiếu một hoặc nhiều cột bắt buộc theo lược đồ cấu hình. |
| `LoiKhopKhoaError` | `src/phan_tich/lop_co_so.py` | Báo hiệu phép ghép hai nguồn bị trùng khóa `(issn_key, year)` hoặc làm sai lệch số dòng ngoài ý muốn. |
| `CauHinhKhongHopLeError` | `src/phan_tich/lop_co_so.py` | Báo hiệu tệp `cau_hinh.yaml` thiếu khối/khóa bắt buộc hoặc có giá trị ngoài miền hợp lệ. |
| `KhongTimThayBangError` | `src/phan_tich/lop_co_so.py` | Báo hiệu mã bảng kết quả yêu cầu (`b1`..`b4`) chưa tồn tại khi truy xuất qua `BoPhanTich.__getitem__`. |
| `BoNapDuLieu` | `src/phan_tich/lop_co_so.py` | Lớp trừu tượng (`abc.ABC`) định nghĩa giao diện nạp chuẩn `nap()`, điều phối `nap_tu_duong_dan()` và kiểm tra cột/bảng. |
| `CauHinh` | `src/phan_tich/cau_hinh.py` | Đọc, kiểm định toàn bộ đường dẫn, cột, ngưỡng phân tích, nhãn/màu biểu đồ và hạt giống tái lập từ `cau_hinh.yaml`. |
| `NapOpenAlex` | `src/phan_tich/nap.py` | Lớp con của `BoNapDuLieu` đọc và chuẩn hóa sơ bộ một tệp hoặc thư mục tệp JSON OpenAlex. |
| `NapSjr` | `src/phan_tich/nap.py` | Lớp con của `BoNapDuLieu` đọc CSV SCImagoJR, loại cột `Publisher.1`, chuẩn hóa `total_docs_year` và gắn cột `year`. |
| `BoLamSach` | `src/phan_tich/lam_sach.py` | Làm sạch 4 khuyết tật, ghép hai nguồn hai vòng ưu tiên `sjr_score`, phân 7 nhóm kênh và kiểm định trước–sau. |
| `BoPhanTich` | `src/phan_tich/phan_tich.py` | Tính vector hóa `FWCI`, `JCR_Ratio`, phân vị `SJR`, phân rã khử nhiễu tầng (Kitagawa đối xứng) và xuất bốn bảng `b1..b4`. |
| `BoVeBieuDo` | `src/phan_tich/bieu_do.py` | Dựng và xuất bốn biểu đồ PNG chuẩn trình bày (`>= 150 dpi`, backend `Agg`) từ bốn bảng kết quả `b1..b4`. |

## Quyet dinh lam sach du lieu

Tổng hợp thống kê từ `ket_qua/tom_tat.json` (`thong_ke_lam_sach`): `gia_tri_thieu = 120.825`, `ban_ghi_trung = 48.294`, `kieu_sai = 1.094.918`, `danh_muc_chuan_hoa = 745.052`.

| Khuyết tật gặp phải | Cách xử lý | Lý do chọn cách đó |
| --- | --- | --- |
| **Giá trị thiếu (`120.825` mục)**: `18.333` bài thiếu quốc gia, `10.297` thiếu `issn_l`, `3.567` thiếu `source_type` (OpenAlex); `45.946` dòng `Quartile == "-"`, `28.457` thiếu `SJR`, `14.225` thiếu `Issn` (SCImago). | Giữ toàn bộ `50.835` bài trong `works_sach`, gắn 7 nhãn kênh không chồng lấn (ưu tiên `Q1–Q4` -> `Independence` -> `No_Rank` -> `Unknown`), đặt `is_intl_collab = <NA>` khi `k = 0`; loại `18.333` bài thiếu quốc gia khi dựng `work_country_sach` (`41.034` dòng). | Xóa bài thiếu quốc gia khỏi `works_sach` sẽ làm lệch mẫu số chuẩn hóa `FWCI` theo `(topic, year)` và bóp méo cơ cấu kênh `b4`; đặt `<NA>` khi `k = 0` ngăn gộp nhầm bài thiếu quốc gia vào nhóm nội địa (`k = 1`); ưu tiên `Independence` trước `Quartile == "-"` giữ đúng bản chất kênh hội nghị/sách chuỗi (như NeurIPS, VLDB). |
| **Bản ghi trùng (`48.294` mục)**: `48.288` cặp đồng tác giả cùng quốc gia trong cùng bài OpenAlex; cột `Publisher` lặp 2 lần ở header SCImago; `6` cặp `(issn_key, year)` trùng sau khi bung đa ISSN. | Khử trùng tập quốc gia duy nhất theo từng bài và phân bổ trọng số `1/k`; bỏ cột `Publisher.1` ở `NapSjr`; sắp xếp tất định giữ dòng có `sjr_score` cao hơn cho `6` khóa trùng SCImago. | Không khử trùng quốc gia cùng bài sẽ tính sai bài nội địa thành hợp tác quốc tế; không khử `6` khóa trùng bên SCImago sẽ làm phép ghép `many_to_one` nhân bản số dòng bài báo. |
| **Kiểu dữ liệu sai (`1.094.918` ô)**: `50.835` ô `publication_date` dạng chuỗi (OpenAlex) cùng các ô số thập phân dùng dấu phẩy `,` kiểu châu Âu trên 4 cột SCImagoJR (`SJR`, `Citations / Doc. (2years)`, `Ref. / Doc.`, `%Female`). | Đổi `,` thành `.` rồi ép `float64` (giá trị rỗng thành `NaN`); ép `publication_date` sang `datetime64[ns]`. | Bắt buộc có kiểu số thực chuẩn để chia phân vị `SJR` theo hạng phần trăm (`rank(method="average", pct=True)`) và tính `JCR_Ratio` vector hóa bằng NumPy/pandas. |
| **Danh mục chưa chuẩn hóa (`745.052` mục)**: mã `issn_l` có dấu `-`, `source_type` và mã quốc gia cần chuẩn hóa chữ hoa/thường (OpenAlex); chuỗi đa `Issn` không dấu `-`, cờ `Open Access` / `Open Access Diamond` dạng `"Yes"/"No"`, `SJR Best Quartile` và cột `Total Docs. (<năm>)` đổi tên theo năm (SCImago). | Xóa `-`/khoảng trắng và viết hoa ISSN; ghép vòng 1 theo `issn_l` (`21.523` bài) và vòng 2 theo toàn bộ mảng `issn` chọn `sjr_score` cao nhất (`531` bài); chuẩn hóa `total_docs_year` và kiểu `boolean`. | Ghép trực tiếp không chuẩn hóa định dạng ISSN khiến tỷ lệ khớp gần `0%`; ghép vòng 2 chọn `sjr_score` cao nhất tránh rơi nhầm tạp chí cùng mảng ISSN vào `No_Rank`. |

## Ket qua chinh

Toàn bộ số liệu dưới đây trùng khớp 100% với `ket_qua/tom_tat.json`, bốn bảng `ket_qua/bang/b1..b4.csv` và trình chiếu của nhóm:

- **Tổng quy mô dữ liệu sạch**: `50.835` bài báo AI (2018–2025), trong đó **`32.502` bài** có thông tin quốc gia tác giả (`41.034` dòng bài–quốc gia, tổng `weight = 32.502,0`).
- **Mức vượt trội thô (`lift_raw_pct`)**: Bài hợp tác quốc tế có `FWCI` trung bình **`2,6548`** so với **`1,1530`** của bài nội địa — cao hơn **`+130,24%`** (`JCR_Ratio` trung vị: `4,0404` vs `3,2258`).
- **Mức vượt trội sau khử nhiễu (`lift_adjusted_pct`)**: So sánh trong cùng tầng `(nhom_phan_hang × sjr_bin [gồm No_SJR] × primary_topic_id)` bằng phân rã Kitagawa đối xứng trên vùng chung, mức vượt trội thực còn **`+76,01%`**.
- **Tỷ trọng giải thích bởi "mác tạp chí/kênh công bố" (`ty_trong_mac_tap_chi_pct`)**: **`31,15%`** chênh lệch tuyệt đối đến từ việc bài hợp tác quốc tế tập trung nhiều hơn ở kênh uy tín cao (`Q1–Q2`, điểm `SJR` cao); **`68,85%`** còn lại là phần chênh lệch thực của hợp tác quốc tế trong cùng tầng.
- **Đối chứng độ trễ trích dẫn năm 2025 (`2018–2024`, `24.409` bài)**: Mức vượt trội thô **`+113,70%`** giảm xuống **`+65,28%`** sau khử nhiễu (mác tạp chí giải thích **`33,41%`**), và tăng mạnh từ kỳ `2018–2021` (**`+52,84%`**) sang kỳ `2022–2025` (**`+89,32%`**).
- **Theo nhánh chủ đề & Quartile (`b2`)**: Hợp tác quốc tế vượt trội mạnh nhất ở **`Q1 × Natural Language Processing Techniques` (`+102,56%`)** và duy trì dương ổn định suốt `Q1–Q3`; tại `Q4`, lợi thế suy giảm mạnh hoặc đảo chiều (`-23,45%` ở Ethics AI, `-2,38%` ở NLP).
- **Theo quốc gia (`b3`, `68` nước đạt sàn `>= 50` bài quy đổi `1/k`)**: Top 5 sản lượng quy đổi là `US` (`4.949,20`), `CN` (`3.675,75`), `IN` (`1.869,72`), `GB` (`1.660,74`), `DE` (`1.247,02`). Các nước có tỷ lệ `No_Rank` cao (`BR`, `IN`, `RU`, `ID`) có mức vượt trội thô rất lớn nhưng giảm mạnh sau khi khử nhiễu kênh và SJR.

## Moi truong

- **Hệ điều hành**: Windows 11 (x64, PowerShell)
- **Phiên bản Python**: `3.10.11`
- **Thư viện chính**: `pandas==2.3.3`, `numpy==2.2.6`, `pyarrow==25.0.1`, `PyYAML==6.0.4`, `matplotlib==3.10.9`, `pytest==9.2.0`
- **Seed tái lập (`seed`)**: `20262`
- **Kiểm thử tự động (`pytest -q`)**: `38/38` ca đạt
