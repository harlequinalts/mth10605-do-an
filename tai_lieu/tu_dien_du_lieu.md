# Từ điển dữ liệu

Tài liệu mô tả mọi cột của dữ liệu thô, dữ liệu sạch và bảng kết quả: ý nghĩa, đơn vị, miền giá trị.

**Quy ước đọc bảng**

- Số trong dấu `mã` viết như chương trình in ra (dấu chấm là dấu thập phân). Số trong câu văn viết kiểu Việt Nam (`50.835` là năm mươi nghìn tám trăm ba mươi lăm).
- Khoảng `[a, b]` ở cột *Miền giá trị* là giá trị nhỏ nhất và lớn nhất có thật trong bộ dữ liệu 2018–2025.
- *Thiếu* là số dòng không có giá trị.
- `k` là số quốc gia khác nhau trong danh sách tác giả của một bài.

**Mục lục**

1. [Các bảng và quan hệ giữa chúng](#1-các-bảng-và-quan-hệ-giữa-chúng)
2. [Dữ liệu thô OpenAlex](#2-dữ-liệu-thô-openalex)
3. [Dữ liệu thô SCImagoJR](#3-dữ-liệu-thô-scimagojr)
4. [Bảng sạch works_sach](#4-bảng-sạch-works_sach)
5. [Bảng sạch work_country_sach](#5-bảng-sạch-work_country_sach)
6. [Chỉ số tính thêm và công thức](#6-chỉ-số-tính-thêm-và-công-thức)
7. [Bảng kết quả b1 đến b4](#7-bảng-kết-quả-b1-đến-b4)
8. [Tệp thống kê và tóm tắt](#8-tệp-thống-kê-và-tóm-tắt)

## 1. Các bảng và quan hệ giữa chúng

| Bảng | Tệp | Mỗi dòng là | Số dòng | Số cột | Khóa |
| --- | --- | --- | ---: | ---: | --- |
| OpenAlex thô | `data/raw/openalex_ai_works_<năm>.json` (8 tệp) | một bài báo | 50.835 | 11 | `id` |
| SCImagoJR thô | `data/raw/scimagojr_<năm>.csv` (8 tệp) | một ấn phẩm trong một năm | 268.135 | 26 | `Sourceid` + năm |
| `openalex_tho` | `data/interim/openalex_tho.parquet` | một bài báo | 50.835 | 11 | `id` |
| `sjr_tho` | `data/interim/sjr_tho.parquet` | một ấn phẩm trong một năm | 268.135 | 26 | `Sourceid` + `year` |
| `works_sach` | `data/processed/works_sach.parquet` | một bài báo | 50.835 | 21 | `work_id` |
| `work_country_sach` | `data/processed/work_country_sach.parquet` | một cặp (bài báo, quốc gia) | 41.034 | 3 | `work_id` + `country_code` |

**Khóa ghép hai nguồn: `(issn_key, year)`.** ISSN là mã định danh của một ấn phẩm nhiều kỳ, còn hạng và điểm SJR được công bố lại mỗi năm. Vì vậy, hai dòng có cùng ISSN và cùng năm nói về cùng một tạp chí trong cùng một kỳ xếp hạng.

Ghép làm hai vòng, đều là ghép trái và `validate="many_to_one"`:

| Vòng | Khóa phía OpenAlex | Số bài khớp |
| --- | --- | ---: |
| 1 | `issn_l` đã chuẩn hóa + `year` | 21.523 |
| 2 | mã đầu tiên trong mảng `issn` có mặt ở SCImagoJR cùng năm | 531 |
| Không khớp | giữ lại, các cột SCImagoJR để trống | 28.781 |

Số dòng trước và sau khi ghép đều là 50.835, vì khóa ở bảng SCImagoJR là duy nhất sau khi khử trùng.

## 2. Dữ liệu thô OpenAlex

`openalex_tho.parquet` có cùng 11 cột. Riêng `issn` và `authorships` được đổi sang chuỗi JSON để ghi được vào parquet.

| Cột | Kiểu | Ý nghĩa | Đơn vị | Miền giá trị | Thiếu |
| --- | --- | --- | --- | --- | ---: |
| `id` | chuỗi | Địa chỉ định danh bài báo trên OpenAlex | — | `https://openalex.org/W...`, không trùng | 0 |
| `publication_year` | số nguyên | Năm xuất bản | năm | `[2018, 2025]` | 0 |
| `publication_date` | chuỗi | Ngày xuất bản | ngày, `YYYY-MM-DD` | `2018-01-01` đến `2025-12-31` | 0 |
| `primary_topic_id` | chuỗi | Địa chỉ định danh chủ đề chính | — | 3 giá trị, xem mục 4 | 0 |
| `primary_topic_name` | chuỗi | Tên chủ đề chính | — | 3 giá trị, xem mục 4 | 0 |
| `source_type` | chuỗi | Loại kênh xuất bản | — | `journal`, `repository`, `conference`, `book series`, `other` | 3.567 |
| `source_name` | chuỗi | Tên kênh xuất bản | — | 13.115 tên khác nhau | 3.567 |
| `issn_l` | chuỗi | ISSN liên kết, mã đại diện của tạp chí | — | dạng `0891-2017` | 10.297 |
| `issn` | danh sách chuỗi | Mọi mã ISSN của tạp chí (bản in, bản điện tử) | — | ví dụ `["0891-2017", "1530-9312"]` | 10.269 |
| `cited_by_count` | số nguyên | Tổng số lượt bài được trích dẫn, tích lũy đến lúc tải dữ liệu | lượt trích dẫn | `[0, 10210]` | 0 |
| `authorships` | danh sách | Mỗi phần tử là một tác giả, chỉ chứa `countries` | — | ví dụ `[{"countries": ["US"]}, {"countries": ["CA"]}]` | 0 (*) |

(*) 743 bài có danh sách rỗng và 17.590 bài có tác giả nhưng không ghi quốc gia. Tổng cộng 18.333 bài không xác định được quốc gia. Dữ liệu không chứa tên tác giả.

## 3. Dữ liệu thô SCImagoJR

Tệp CSV phân cách bằng `;`, mã hóa `utf-8-sig`, số thập phân dùng dấu phẩy. Tiêu đề có 26 cột, trong đó `Publisher` lặp hai lần. Khi nạp, chương trình bỏ cột lặp và thêm `year`, nên bảng `sjr_tho` vẫn có 26 cột.

Cột *Dùng* cho biết cột có đi tiếp vào bảng sạch hay không.

| Cột | Kiểu khi nạp | Ý nghĩa | Đơn vị | Miền giá trị | Thiếu | Dùng |
| --- | --- | --- | --- | --- | ---: | :---: |
| `Rank` | số nguyên | Thứ hạng của ấn phẩm trong năm | hạng | `[1, 37452]` | 0 | |
| `Sourceid` | số nguyên | Mã ấn phẩm của SCImagoJR | — | `[12001, 21101393939]` | 0 | ✓ |
| `Title` | chuỗi | Tên ấn phẩm | — | 46.737 tên khác nhau | 0 | |
| `Type` | chuỗi | Loại ấn phẩm | — | `journal`, `conference and proceedings`, `book series`, `trade journal` | 0 | |
| `Issn` | chuỗi | Một hoặc nhiều mã ISSN, ngăn bằng dấu phẩy, không gạch ngang | — | ví dụ `15424863, 00079235`; `-` là thiếu | 14.225 | ✓ |
| `Publisher` | chuỗi | Nhà xuất bản | — | 9.676 tên khác nhau | 20.166 | |
| `Open Access` | chuỗi | Tạp chí truy cập mở | — | `Yes`, `No` | 0 | ✓ |
| `Open Access Diamond` | chuỗi | Truy cập mở, không thu phí tác giả | — | `Yes`, `No` | 0 | ✓ |
| `SJR` | chuỗi, dấu phẩy | Số trích dẫn có trọng số trung bình trong năm mà các bài của ba năm trước nhận được | điểm SJR | `[0.1, 145.004]` | 28.457 | ✓ |
| `SJR Best Quartile` | chuỗi | Hạng tứ phân vị tốt nhất của ấn phẩm | — | `Q1` (cao nhất) đến `Q4`; `-` là chưa xếp hạng | 45.946 | ✓ |
| `H index` | số nguyên | Số h lớn nhất sao cho có h bài, mỗi bài được trích dẫn ít nhất h lần | bài | `[0, 1495]` | 0 | |
| `total_docs_year` | số nguyên | Số tài liệu xuất bản trong năm. Tên gốc là `Total Docs. (<năm>)`, đổi theo từng tệp nên được thống nhất khi nạp | tài liệu | `[0, 44996]` | 0 | |
| `Total Docs. (3years)` | số nguyên | Số tài liệu xuất bản trong ba năm trước | tài liệu | `[0, 84676]` | 0 | |
| `Total Refs.` | số nguyên | Tổng số tài liệu tham khảo trong các bài của năm | tài liệu tham khảo | `[0, 2233151]` | 0 | |
| `Total Citations (3years)` | số nguyên | Số trích dẫn trong năm mà tài liệu của ba năm trước nhận được | lượt trích dẫn | `[0, 452297]` | 0 | |
| `Citable Docs. (3years)` | số nguyên | Số bài nghiên cứu, bài tổng quan và bài hội nghị trong ba năm trước | tài liệu | `[0, 82358]` | 0 | |
| `Citations / Doc. (2years)` | chuỗi, dấu phẩy | Số trích dẫn trong năm mà một tài liệu của hai năm trước nhận được, tính trung bình | lượt trích dẫn/tài liệu | `[0, 387.59]` | 0 | ✓ |
| `Ref. / Doc.` | chuỗi, dấu phẩy | Số tài liệu tham khảo trung bình mỗi tài liệu | tài liệu tham khảo/tài liệu | `[0, 6119]` | 0 | |
| `%Female` | chuỗi, dấu phẩy | Tỷ lệ tác giả nữ, suy ra từ tên | % | `[0, 100]` | 0 | |
| `Overton` | số nguyên | Số tài liệu được văn bản chính sách trích dẫn, theo cơ sở dữ liệu Overton | tài liệu | `[0, 3342]` | 0 | |
| `Country` | chuỗi | Quốc gia của ấn phẩm (không phải của tác giả) | — | 126 giá trị | 0 | |
| `Region` | chuỗi | Khu vực của ấn phẩm | — | 9 giá trị | 0 | |
| `Coverage` | chuỗi | Các khoảng năm ấn phẩm được lập chỉ mục | năm | ví dụ `1950-2026` | 14.502 | |
| `Categories` | chuỗi | Các chuyên ngành, có thể kèm hạng trong từng ngành | — | ví dụ `Hematology (Q1); Oncology (Q1)` | 0 | |
| `Areas` | chuỗi | Các lĩnh vực lớn | — | ví dụ `Medicine` | 0 | |
| `year` | số nguyên | Năm xếp hạng, lấy từ tên tệp | năm | `[2018, 2025]` | 0 | ✓ |

Hai cột `Ref. / Doc.` và `%Female` không vào bảng sạch, nhưng số ô dùng dấu phẩy của chúng được đếm vào `kieu_sai`.

Định nghĩa các chỉ số của SCImagoJR theo trang trợ giúp <https://www.scimagojr.com/help.php>.

## 4. Bảng sạch works_sach

| Cột | Kiểu | Ý nghĩa | Đơn vị | Miền giá trị | Thiếu |
| --- | --- | --- | --- | --- | ---: |
| `work_id` | chuỗi | Mã bài báo, phần cuối của `id` | — | dạng `W2788481061`, không trùng | 0 |
| `year` | số nguyên | Năm xuất bản | năm | `[2018, 2025]` | 0 |
| `publication_date` | ngày giờ | Ngày xuất bản | ngày | `2018-01-01` đến `2025-12-31` | 0 |
| `giai_doan` | chuỗi | Kỳ phân tích, khai báo trong `cau_hinh.yaml` | — | `truoc` (2018–2021): 19.312 bài; `sau` (2022–2025): 31.523 bài | 0 |
| `primary_topic_id` | chuỗi | Mã chủ đề chính | — | `T10883`, `T10181`, `T10320` | 0 |
| `primary_topic_name` | chuỗi | Tên chủ đề chính | — | 3 giá trị, xem bảng dưới | 0 |
| `source_type` | chuỗi | Loại kênh, chữ thường | — | `journal` 41.835; `repository` 5.214; `conference` 164; `other` 36; `book series` 19 | 3.567 |
| `source_name` | chuỗi | Tên kênh xuất bản | — | 13.115 tên khác nhau | 3.567 |
| `issn_l_key` | chuỗi | `issn_l` đã bỏ gạch ngang, viết hoa | — | 8 ký tự, ví dụ `08912017` | 10.297 |
| `matched_issn_key` | chuỗi | Mã ISSN đã khớp được với SCImagoJR | — | 8 ký tự | 28.781 |
| `match_round` | số nguyên | Vòng ghép đã khớp | — | `1`, `2`; `0` là không khớp | 0 |
| `cited_by_count` | số nguyên | Số lượt trích dẫn tích lũy | lượt trích dẫn | `[0, 10210]` | 0 |
| `sjr_source_id` | số nguyên | `Sourceid` của tạp chí khớp được | — | `[12049, 21101392386]` | 28.781 |
| `quartile` | chuỗi | Hạng tứ phân vị của tạp chí trong năm đăng bài | — | `Q1`, `Q2`, `Q3`, `Q4` | 30.377 |
| `sjr_score` | số thực | Điểm SJR của tạp chí trong năm đăng bài | điểm SJR | `[0.1, 35.995]` | 30.255 |
| `citations_per_doc_2y` | số thực | Số trích dẫn trung bình mỗi tài liệu, cửa sổ hai năm, của tạp chí | lượt trích dẫn/tài liệu | `[0, 199]` | 28.781 |
| `is_open_access` | đúng/sai | Tạp chí truy cập mở | — | `True` 7.719; `False` 14.335 | 28.781 |
| `is_oa_diamond` | đúng/sai | Tạp chí truy cập mở không thu phí tác giả | — | `True` 1.905; `False` 20.149 | 28.781 |
| `nhom_phan_hang` | chuỗi | Một trong 7 nhóm kênh xuất bản | — | 7 nhãn, xem bảng dưới | 0 |
| `country_count_k` | số nguyên | Số quốc gia khác nhau trong bài (`k`) | quốc gia | `[0, 24]`; `0` là không rõ | 0 |
| `is_intl_collab` | đúng/sai | Hợp tác quốc tế, đúng khi `k >= 2` | — | `True` 6.017; `False` 26.485 | 18.333 |

Số thiếu của `sjr_score` và `quartile` lớn hơn số bài không khớp (28.781), vì trong 22.054 bài khớp có 1.474 bài rơi vào tạp chí chưa có điểm SJR và 1.596 bài rơi vào tạp chí chưa có hạng.

**Ba chủ đề**

| `primary_topic_id` | `primary_topic_name` | Số bài |
| --- | --- | ---: |
| `T10883` | Ethics and Social Impacts of AI | 26.492 |
| `T10181` | Natural Language Processing Techniques | 14.111 |
| `T10320` | Neural Networks and Applications | 10.232 |

**Bảy nhóm kênh.** Xét lần lượt từ trên xuống, mỗi bài thuộc đúng một nhóm.

| `nhom_phan_hang` | Điều kiện | Số bài |
| --- | --- | ---: |
| `Q1` | Tạp chí khớp được, hạng Q1 | 11.662 |
| `Q2` | Tạp chí khớp được, hạng Q2 | 4.773 |
| `Q3` | Tạp chí khớp được, hạng Q3 | 2.658 |
| `Q4` | Tạp chí khớp được, hạng Q4 | 1.365 |
| `No_Rank` | Không có hạng, `source_type` là `journal` | 21.419 |
| `Independence` | Không có hạng, `source_type` là `repository`, `conference`, `book series` hoặc `other` | 5.391 |
| `Unknown` | Không có hạng, không rõ `source_type` | 3.567 |

## 5. Bảng sạch work_country_sach

Chỉ gồm 32.502 bài xác định được quốc gia. Mỗi quốc gia chỉ tính một lần trong một bài, dù có nhiều tác giả cùng nước.

| Cột | Kiểu | Ý nghĩa | Đơn vị | Miền giá trị | Thiếu |
| --- | --- | --- | --- | --- | ---: |
| `work_id` | chuỗi | Mã bài báo, nối với `works_sach` | — | 32.502 mã khác nhau | 0 |
| `country_code` | chuỗi | Mã quốc gia ISO 3166-1 hai chữ cái | — | 166 mã, ví dụ `VN`, `US` | 0 |
| `weight` | số thực | Phần đóng góp của quốc gia vào bài, bằng `1/k` | bài quy đổi | `[0.0417, 1]`, tức `1/24` đến `1` | 0 |

Tổng `weight` trong mỗi bài bằng 1, nên tổng toàn bảng bằng đúng số bài: 32.502.

## 6. Chỉ số tính thêm và công thức

`BoPhanTich.tinh_fwci_va_jcr()` thêm ba cột vào `works_sach`. Ba cột này nằm trong bộ nhớ, không ghi ra tệp.

| Cột | Kiểu | Ý nghĩa | Đơn vị | Miền giá trị | Thiếu |
| --- | --- | --- | --- | --- | ---: |
| `FWCI` | số thực | Trích dẫn của bài so với trung bình các bài cùng chủ đề, cùng năm | lần (chuẩn = 1) | `[0, 494.5978]` | 0 |
| `JCR_Ratio` | số thực | Trích dẫn của bài so với mức trung bình của chính tạp chí đăng bài | lần | `[0, 4541.9689]` | 29.263 |
| `sjr_bin` | chuỗi | Nhóm phân vị điểm SJR trong cùng năm | — | `SJR_1` (thấp nhất) đến `SJR_4` (cao nhất), `No_SJR` khi thiếu điểm | 0 |

### 6.1. FWCI

```text
FWCI_i = cited_by_count_i / trung bình cited_by_count của các bài cùng (primary_topic_id, year)
```

- Mẫu số tính trên **mọi** bài, kể cả bài không rõ quốc gia. Trung bình FWCI trong mỗi nhóm (chủ đề, năm) vì thế luôn bằng 1.
- Mẫu số bằng 0 hoặc thiếu khóa nhóm thì FWCI là giá trị thiếu.
- Đây là FWCI tính trong phạm vi bộ dữ liệu của đồ án, không phải FWCI do Scopus hay OpenAlex công bố.

### 6.2. JCR_Ratio

```text
JCR_Ratio_i = cited_by_count_i / citations_per_doc_2y của tạp chí trong năm đăng bài
```

- Thiếu khi bài không khớp tạp chí hoặc mẫu số bằng 0.
- Tử số là trích dẫn tích lũy, mẫu số là cửa sổ hai năm. Bài cũ có lợi thế, nên chỉ so sánh các bài cùng năm hoặc cùng kỳ.

### 6.3. sjr_bin

```text
hạng_i  = hạng phần trăm của sjr_score_i trong năm (điểm bằng nhau thì cùng hạng trung bình)
sjr_bin = SJR_b, với b = làm tròn lên (4 × hạng_i)
```

Số phân vị (4) là khóa `so_phan_vi_sjr` trong `cau_hinh.yaml`.

### 6.4. Mức vượt trội trước và sau khử nhiễu

Bài tham gia: `k >= 1` và có FWCI. Ký hiệu nội địa là D (`k = 1`), quốc tế là I (`k >= 2`).

**Mức vượt trội thô**

```text
lift_raw_pct = (trung bình FWCI của I / trung bình FWCI của D − 1) × 100
```

**Khử nhiễu.** Mỗi tầng `s` là một tổ hợp (`nhom_phan_hang`, `sjr_bin`, `primary_topic_id`). Chỉ giữ các tầng có ít nhất một bài D và một bài I.

```text
w_D(s), w_I(s) = tỷ trọng của tầng s trong nhóm D, nhóm I
w(s)           = (w_D(s) + w_I(s)) / 2
A_D            = Σ w(s) × trung bình FWCI của D trong tầng s
A_I            = Σ w(s) × trung bình FWCI của I trong tầng s

lift_adjusted_pct = (A_I / A_D − 1) × 100
```

Hai nhóm dùng chung cơ cấu tầng `w(s)`, nên phần chênh lệch do hai nhóm đăng ở các kênh khác nhau bị loại đi. Trên toàn giai đoạn có 57 tầng, trong đó 46 tầng đủ cả hai nhóm. 11 tầng còn lại chỉ chứa 23 bài.

**Tỷ trọng do "mác tạp chí"**

```text
M_D, M_I = trung bình FWCI của D, của I, trên các tầng được giữ
D_tổng   = M_I − M_D
D_tầng   = A_I − A_D

ty_trong_mac_tap_chi_pct = (D_tổng − D_tầng) / D_tổng × 100
```

Tỷ trọng này tính trên **hiệu FWCI tuyệt đối**, còn hai mức vượt trội là **tỷ lệ phần trăm** với hai mẫu số khác nhau (`M_D` và `A_D`). Vì vậy không thể lấy `(lift_raw_pct − lift_adjusted_pct) / lift_raw_pct` để ra `ty_trong_mac_tap_chi_pct`.

## 7. Bảng kết quả b1 đến b4

Các tệp nằm trong `ket_qua/bang/`, mã hóa `utf-8-sig`, số thực làm tròn 4 chữ số. Trong tên cột, `domestic` là nội địa (`k = 1`), `intl` là hợp tác quốc tế (`k >= 2`).

### 7.1. b1_khu_nhieu_fwci.csv

4 dòng, mỗi dòng là một phạm vi thời gian.

| Cột | Ý nghĩa | Đơn vị | Miền giá trị |
| --- | --- | --- | --- |
| `pham_vi` | Phạm vi tính | — | `toan_giai_doan_2018_2025`, `doi_chung_bo_2025`, `ky_truoc_2018_2021`, `ky_sau_2022_2025` |
| `so_bai` | Số bài có quốc gia và có FWCI | bài | `[10978, 32502]` |
| `fwci_domestic_mean` | FWCI trung bình, nội địa | lần | `[1.0694, 1.3157]` |
| `fwci_intl_mean` | FWCI trung bình, quốc tế | lần | `[2.4758, 2.7249]` |
| `fwci_domestic_median` | FWCI trung vị, nội địa | lần | `[0.3085, 0.3192]` |
| `fwci_intl_median` | FWCI trung vị, quốc tế | lần | `[0.8699, 0.922]` |
| `lift_raw_pct` | Mức vượt trội thô của FWCI trung bình | % | `[90.9626, 154.8017]` |
| `lift_adjusted_pct` | Mức vượt trội sau khử nhiễu | % | `[52.8448, 89.319]` |
| `ty_trong_mac_tap_chi_pct` | Phần chênh lệch do cơ cấu kênh đăng | % | `[30.1023, 34.5004]` |
| `jcr_ratio_domestic` | JCR_Ratio trung vị, nội địa | lần | `[2.3187, 5.8824]` |
| `jcr_ratio_intl` | JCR_Ratio trung vị, quốc tế | lần | `[2.9851, 7.2269]` |

### 7.2. b2_fwci_theo_quartile_topic.csv

12 dòng, mỗi dòng là một ô (hạng, chủ đề). Chỉ gồm bài có hạng Q1–Q4.

| Cột | Ý nghĩa | Đơn vị | Miền giá trị |
| --- | --- | --- | --- |
| `quartile` | Hạng tứ phân vị | — | `Q1` đến `Q4` |
| `primary_topic_name` | Tên chủ đề | — | 3 giá trị |
| `so_bai_domestic` | Số bài nội địa | bài | `[173, 4255]` |
| `so_bai_intl` | Số bài quốc tế | bài | `[23, 1630]` |
| `fwci_domestic_median` | FWCI trung vị, nội địa | lần | `[0.0945, 1.1178]` |
| `fwci_intl_median` | FWCI trung vị, quốc tế | lần | `[0.1221, 2.0421]` |
| `lift_pct` | Mức vượt trội của FWCI **trung bình** (không phải trung vị) | % | `[-23.4454, 102.5611]` |
| `jcr_ratio_median` | JCR_Ratio trung vị, gộp cả hai nhóm | lần | `[2.2459, 8]` |

### 7.3. b3_quoc_gia_fwci_va_sjr.csv

68 dòng, mỗi dòng là một quốc gia có từ 50 bài quy đổi trở lên (khóa `so_bai_toi_thieu`), xếp theo `weighted_papers` giảm dần.

| Cột | Ý nghĩa | Đơn vị | Miền giá trị |
| --- | --- | --- | --- |
| `country_code` | Mã quốc gia hai chữ cái | — | 68 mã |
| `weighted_papers` | Sản lượng quy đổi, tổng `weight` | bài quy đổi | `[54.2179, 4949.1989]` |
| `intl_collab_pct` | Tỷ lệ bài hợp tác quốc tế | % | `[4.8872, 73.3918]` |
| `Q1_pct` | Tỷ lệ bài thuộc nhóm `Q1` | % | `[1.1278, 72.807]` |
| `Q2_pct` | Tỷ lệ bài thuộc nhóm `Q2` | % | `[3.0075, 28.6486]` |
| `Q3_pct` | Tỷ lệ bài thuộc nhóm `Q3` | % | `[0.7519, 22.8814]` |
| `Q4_pct` | Tỷ lệ bài thuộc nhóm `Q4` | % | `[0.2924, 13.6691]` |
| `No_Rank_pct` | Tỷ lệ bài thuộc nhóm `No_Rank` | % | `[12.2807, 84.8346]` |
| `Independence_pct` | Tỷ lệ bài thuộc nhóm `Independence` | % | `[0, 18.1998]` |
| `Unknown_pct` | Tỷ lệ bài thuộc nhóm `Unknown` | % | `[0, 6.7669]` |
| `sjr_median` | Trung vị điểm SJR | điểm SJR | `[0.268, 1.416]` |
| `sjr_iqr` | Khoảng tứ phân vị của điểm SJR | điểm SJR | `[0.1765, 1.7495]` |
| `fwci_domestic` | FWCI trung bình, nội địa | lần | `[0.1547, 3.5713]` |
| `fwci_intl` | FWCI trung bình, quốc tế | lần | `[0.6012, 14.7275]` |
| `fwci_lift_raw_pct` | Mức vượt trội thô | % | `[-27.9705, 1111.5398]` |
| `fwci_lift_adjusted_pct` | Mức vượt trội sau khử nhiễu, tính riêng trong từng nước | % | `[-37.3559, 2130.1891]` |

Trọng số `1/k` chỉ dùng cho `weighted_papers`. Các tỷ lệ, FWCI và mức vượt trội đếm mỗi bài của một nước là 1. Bảy tỷ lệ nhóm kênh của một nước cộng lại bằng 100.

### 7.4. b4_xu_huong_7nhom_nam.csv

8 dòng, mỗi dòng là một năm.

| Cột | Ý nghĩa | Đơn vị | Miền giá trị |
| --- | --- | --- | --- |
| `year` | Năm xuất bản | năm | `[2018, 2025]` |
| `giai_doan` | Kỳ phân tích | — | `2018-2021`, `2022-2025` |
| `total_works` | Số bài, kể cả bài không rõ quốc gia | bài | `[4092, 13105]` |
| `intl_collab_pct` | Tỷ lệ hợp tác quốc tế, chỉ trên bài rõ quốc gia | % | `[16.6747, 20.9257]` |
| `Q1_pct` | Tỷ lệ bài thuộc nhóm `Q1` | % | `[13.783, 30.9985]` |
| `Q2_pct` | Tỷ lệ bài thuộc nhóm `Q2` | % | `[7.419, 14.3572]` |
| `Q3_pct` | Tỷ lệ bài thuộc nhóm `Q3` | % | `[3.243, 7.7877]` |
| `Q4_pct` | Tỷ lệ bài thuộc nhóm `Q4` | % | `[1.8924, 3.9485]` |
| `No_Rank_pct` | Tỷ lệ bài thuộc nhóm `No_Rank` | % | `[35.2037, 49.3132]` |
| `Independence_pct` | Tỷ lệ bài thuộc nhóm `Independence` | % | `[5.6181, 15.7268]` |
| `Unknown_pct` | Tỷ lệ bài thuộc nhóm `Unknown` | % | `[1.0877, 18.8905]` |
| `fwci_median` | FWCI trung vị của mọi bài trong năm | lần | `[0.0951, 0.2561]` |

### 7.5. Bảng trả về của hàm tong_hop

`tong_hop(df, theo)` trả về các cột nhóm trong `theo` và sáu cột sau, không ghi ra tệp.

| Cột | Ý nghĩa | Đơn vị |
| --- | --- | --- |
| `so_bai` | Số bài trong nhóm | bài |
| `cited_mean` | Trích dẫn trung bình | lượt trích dẫn |
| `cited_median` | Trích dẫn trung vị | lượt trích dẫn |
| `fwci_mean` | FWCI trung bình | lần |
| `fwci_median` | FWCI trung vị | lần |
| `intl_collab_pct` | Tỷ lệ hợp tác quốc tế, chỉ trên bài rõ quốc gia | % |

## 8. Tệp thống kê và tóm tắt

### 8.1. Bốn khóa của thong_ke_lam_sach

Có trong `data/processed/thong_ke_lam_sach.json` và `ket_qua/tom_tat.json`.

| Khóa | Đếm cái gì | OpenAlex | SCImagoJR | Tổng |
| --- | --- | ---: | ---: | ---: |
| `gia_tri_thieu` | Ô hoặc bài thiếu thông tin | 32.197 | 88.628 | 120.825 |
| `ban_ghi_trung` | Lượt quốc gia lặp trong một bài; dòng trùng khóa `(issn_key, year)` | 48.288 | 6 | 48.294 |
| `kieu_sai` | Ô ngày dạng chuỗi; ô số dùng dấu phẩy thập phân | 50.835 | 1.044.083 | 1.094.918 |
| `danh_muc_chuan_hoa` | Ô ISSN và ô `Yes`/`No` được đưa về dạng chuẩn | 40.538 | 704.514 | 745.052 |

### 8.2. Khóa "ket_qua" trong tom_tat.json

Lấy từ dòng `toan_giai_doan_2018_2025` của b1, trừ khóa cuối.

| Khóa | Ý nghĩa | Đơn vị | Giá trị |
| --- | --- | --- | ---: |
| `so_bai` | Số bài tham gia so sánh | bài | `32502` |
| `so_bai_co_quoc_gia` | Như `so_bai`, tên gọi rõ nghĩa hơn | bài | `32502` |
| `fwci_noi_dia_trung_binh` | FWCI trung bình, nội địa | lần | `1.153` |
| `fwci_quoc_te_trung_binh` | FWCI trung bình, quốc tế | lần | `2.6548` |
| `muc_vuot_troi_tho_pct` | Mức vượt trội thô | % | `130.24` |
| `muc_vuot_troi_sau_khu_nhieu_pct` | Mức vượt trội sau khử nhiễu | % | `76.01` |
| `ty_trong_mac_tap_chi_pct` | Phần chênh lệch do cơ cấu kênh đăng | % | `31.15` |
| `jcr_ratio_noi_dia_trung_vi` | JCR_Ratio trung vị, nội địa | lần | `3.2258` |
| `jcr_ratio_quoc_te_trung_vi` | JCR_Ratio trung vị, quốc tế | lần | `4.0404` |
| `muc_vuot_troi_sau_khu_nhieu_bo_nam_cuoi_pct` | Mức vượt trội sau khử nhiễu khi bỏ năm 2025 | % | `65.28` |
