TỔNG HỢP 10 CÔNG THỨC TÍNH TOÁN CHI TIẾT TRONG phan\_tich.py



Ký hiệu chung:

&#x20; - c\_i          : số lượt trích dẫn của bài báo i (cited\_by\_count)

&#x20; - G\_{t, y}     : tập các bài cùng chủ đề t (primary\_topic\_id) và cùng năm y

&#x20; - D, I         : tập bài Nội địa (is\_intl\_collab == False) và Quốc tế (True)

&#x20; - w\_i = 1 / k\_i: trọng số phân bổ công bằng cho bài có k\_i quốc gia đồng tác giả

&#x20; - P\_25, P\_50, P\_75: phân vị thứ 25%, 50% (trung vị), 75%



(CT1) FWCI — Chỉ số trích dẫn chuẩn hóa theo chủ đề \& năm \[hàm bo\_sung\_chi\_so]:

&#x20;     mean\_{t, y} = (1 / |G\_{t, y}|) \* SUM\_{j thuộc G\_{t, y}} c\_j

&#x20;     FWCI\_i      = c\_i / mean\_{t, y}    nếu mean\_{t, y} > 0

&#x20;                 = NaN                  nếu mean\_{t, y} <= 0 hoặc NaN

&#x20;     -> Bất biến toán học: TB(FWCI) trên mọi nhóm G\_{t,y} (mean > 0) LUÔN = 1.0.



(CT2) JCR\_Ratio — Tỷ số trích dẫn so với mức 2 năm của tạp chí \[hàm bo\_sung\_chi\_so]:

&#x20;     JCR\_Ratio\_i = c\_i / citations\_per\_doc\_2y\_i   nếu citations\_per\_doc\_2y\_i hữu hạn \& > 0

&#x20;                 = NaN                            ngược lại



(CT3) Phân vị điểm SJR theo từng năm (`sjr\_phan\_vi`) \[hàm bo\_sung\_chi\_so]:

&#x20;     - Lọc bài hợp lệ trong năm y: sjr\_score != NaN VÀ quartile thuộc {Q1, Q2, Q3, Q4}.

&#x20;     - Số bậc Q = min(so\_phan\_vi\_sjr, N\_y) (mặc định Q = 4; nếu Q < 2 -> gán "P1").

&#x20;     - Phá hòa giá trị trùng: r\_i = rank(method="first") trên sjr\_score -> r\_i thuộc {1..N\_y}.

&#x20;     - Chia đều N\_y hạng thành Q khoảng bằng pd.qcut(r, q=Q) -> nhãn "P1" (thấp) .. "P4" (cao).



(CT4) Thống kê mô tả thô \& IQR \[hàm \_phan\_ra\_mot\_pham\_vi, b1, b2, b3, b4]:

&#x20;     Mean(X)   = (1 / |X|) \* SUM\_{i thuộc X} x\_i                  (làm tròn 4 chữ số)

&#x20;     Median(X) = P\_50(X)                                          (làm tròn 4 chữ số)

&#x20;     IQR(X)    = P\_75(X) - P\_25(X)                                (làm tròn 4 chữ số)



(CT5) Mức vượt trội FWCI thô (`lift\_raw\_pct`) \[hàm \_phan\_ra\_mot\_pham\_vi, b1, b2]:

&#x20;     Lift\_raw (%) = ((Mean\_I - Mean\_D) / Mean\_D) \* 100            (làm tròn 2 chữ số)

&#x20;     Điều kiện    : Mean\_D hữu hạn, Mean\_D > 0 và Mean\_I hữu hạn; ngược lại = NaN.



(CT6) Khử nhiễu phân tầng chuẩn hóa trực tiếp (`lift\_adjusted\_pct`) \[hàm \_phan\_ra\_mot\_pham\_vi, b1]:

&#x20;     - Định nghĩa tầng s = (quartile, sjr\_phan\_vi, primary\_topic\_id).

&#x20;     - Chỉ giữ tập tầng hợp lệ S\* có ĐỦ CẢ nội địa (n\_{s,0} >= 1) lẫn quốc tế (n\_{s,1} >= 1).

&#x20;     - Với mỗi tầng s thuộc S\*:

&#x20;         n\_s   = n\_{s,0} + n\_{s,1}              (tổng cỡ tầng s)

&#x20;         m\_{s,0} = Mean(FWCI | s, Nội địa)

&#x20;         m\_{s,1} = Mean(FWCI | s, Quốc tế)

&#x20;     - Tổng số bài đủ tầng:  N\_du\_tang = SUM\_{s thuộc S\*} n\_s

&#x20;     - Trung bình chuẩn hóa (ép 2 nhóm dùng chung cơ cấu tầng n\_s):

&#x20;         Adj\_D = (SUM\_{s thuộc S\*} n\_s \* m\_{s,0}) / N\_du\_tang

&#x20;         Adj\_I = (SUM\_{s thuộc S\*} n\_s \* m\_{s,1}) / N\_du\_tang

&#x20;     - Mức vượt trội sau khử nhiễu (làm tròn 2 chữ số):

&#x20;         Lift\_adj (%) = ((Adj\_I - Adj\_D) / Adj\_D) \* 100

&#x20;                      = ((SUM n\_s\*m\_{s,1} - SUM n\_s\*m\_{s,0}) / (SUM n\_s\*m\_{s,0})) \* 100



(CT7) Tỷ trọng phần vượt trội do "mác tạp chí" (`ty\_trong\_mac\_tap\_chi\_pct`) \[b1]:

&#x20;     TyTrongMac (%) = ((Lift\_raw - Lift\_adj) / Lift\_raw) \* 100    (làm tròn 2 chữ số)

&#x20;     Điều kiện      : |Lift\_raw| > 1e-12 và Lift\_adj hữu hạn; ngược lại = NaN.

&#x20;     Ý nghĩa        : Phần trăm chênh lệch thô biến mất sau khi khóa cùng hạng/SJR/chủ đề.



(CT8) Các công thức có trọng số phân bổ công bằng 1/k cho từng quốc gia g \[hàm tao\_bang\_b3\_quoc\_gia]:

&#x20;     Gọi C\_g là tập dòng của quốc gia g trong work\_country\_sach, mỗi dòng có w\_i = 1 / k\_i.

&#x20;     - Sản lượng quy đổi (làm tròn 2 chữ số):

&#x20;         W\_g = SUM\_{i thuộc C\_g} w\_i              (chỉ giữ nước có W\_g >= so\_bai\_toi\_thieu = 50)

&#x20;     - Tỷ lệ hợp tác quốc tế trọng số (làm tròn 2 chữ số):

&#x20;         Intl\_pct\_g = (SUM\_{i thuộc C\_g, intl} w\_i / W\_g) \* 100

&#x20;     - Cơ cấu 7 nhóm kênh xuất bản trọng số (làm tròn 4 chữ số, tổng 7 nhóm = 100%):

&#x20;         Nhom\_h\_pct\_g = (SUM\_{i thuộc C\_g, nhom == h} w\_i / W\_g) \* 100

&#x20;     - FWCI trung bình có trọng số 1/k (làm tròn 4 chữ số):

&#x20;         FWCI\_D\_g = (SUM\_{i thuộc C\_{g,D}} w\_i \* FWCI\_i) / (SUM\_{i thuộc C\_{g,D}} w\_i)

&#x20;         FWCI\_I\_g = (SUM\_{i thuộc C\_{g,I}} w\_i \* FWCI\_i) / (SUM\_{i thuộc C\_{g,I}} w\_i)

&#x20;         Lift\_raw\_g (%) = ((FWCI\_I\_g - FWCI\_D\_g) / FWCI\_D\_g) \* 100   (làm tròn 2 chữ số)

&#x20;     - Khử nhiễu SJR nội bộ quốc gia có trọng số 1/k (làm tròn 2 chữ số):

&#x20;         Trong từng tầng s = (quartile, sjr\_phan\_vi, primary\_topic\_id) của nước g có đủ t0 \& t1:

&#x20;           W\_{g,s}   = SUM\_{i thuộc s} w\_i

&#x20;           m0\_{g,s}  = (SUM\_{i thuộc t0} w\_i \* FWCI\_i) / (SUM\_{i thuộc t0} w\_i)

&#x20;           m1\_{g,s}  = (SUM\_{i thuộc t1} w\_i \* FWCI\_i) / (SUM\_{i thuộc t1} w\_i)

&#x20;         T0\_g = SUM\_s (W\_{g,s} \* m0\_{g,s}),    T1\_g = SUM\_s (W\_{g,s} \* m1\_{g,s})

&#x20;         Lift\_adj\_g (%) = ((T1\_g - T0\_g) / T0\_g) \* 100



(CT9) Cơ cấu 7 nhóm kênh \& tỷ lệ hợp tác theo từng năm y \[hàm tao\_bang\_b4\_xu\_huong]:

&#x20;     Với năm y có N\_y = |G\_y| bài:

&#x20;       Intl\_pct\_y   = (số bài is\_intl\_collab == True / số bài không thiếu quốc gia) \* 100  (2 chữ số)

&#x20;       Nhom\_h\_pct\_y = (số bài có nhom\_phan\_hang == h / N\_y) \* 100                          (4 chữ số)

&#x20;     -> Bất biến toán học: SUM\_{h trong 7 nhóm} Nhom\_h\_pct\_y == 100.0% ở mọi năm y.



(CT10) Rút 2 nhãn cực trị trong \_rut\_ket\_qua\_chinh():

&#x20;     - nhanh\_ai\_vuot\_troi\_cao\_nhat = argmax\_{topic} Mean(lift\_pct trên các hạng Q1..Q4 của topic đó trong b2)

&#x20;     - quoc\_gia\_huong\_loi\_cao\_nhat = argmax\_{g thuộc Top-N của b3} fwci\_lift\_adjusted\_pct\_g  (N = top\_n = 15)







