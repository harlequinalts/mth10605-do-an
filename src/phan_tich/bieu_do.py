from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import BoNapDuLieu, LoiDuLieu


class BoVeBieuDo:
<<<<<<< HEAD:src/phan_tich_ai/bieu_do.py
    """Lop tao va xuat cac bieu do phan tich FWCI, SJR va hop tac quoc te ra anh PNG.

    Tham so:
        cau_hinh: Doi tuong CauHinh tuy chinh; neu None se dung CauHinh.mac_dinh().
    Tra ve:
        Khoi tao doi tuong BoVeBieuDo.
    Ngoai le:
        Khong.
    """

=======
>>>>>>> d57dcd50b87aba4a7db54e1a6afa80cc23af8d14:src/phan_tich/bieu_do.py
    def __init__(self, cau_hinh: CauHinh | None = None) -> None:
        self._cau_hinh = cau_hinh if cau_hinh is not None else CauHinh.mac_dinh()

    @property
    def dpi(self) -> int:
        """Tra ve do phan giai xuat anh (DPI).

        Tham so: khong.
        Tra ve: so nguyen DPI tu cau hinh.
        Ngoai le: khong.
        """
        return self._cau_hinh.dpi

    @staticmethod
    def _plt() -> Any:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        return plt

    @staticmethod
    def dinh_dang_bieu_do(
        ax: Any,
        tieu_de: str,
        nhan_x: str,
        don_vi_x: str | None,
        nhan_y: str,
        don_vi_y: str | None,
        size_tieu_de: int = 11,
        size_nhan: int = 10,
    ) -> None:
<<<<<<< HEAD:src/phan_tich_ai/bieu_do.py
        """Dinh dang tieu de, nhan truc, luoi va chu thich cho mot truc bieu do matplotlib.

        Tham so:
            ax: Doi tuong Axes cua matplotlib can dinh dang.
            tieu_de: Chuoi tieu de cua bieu do.
            nhan_x: Ten nhan truc hoanh.
            don_vi_x: Don vi truc hoanh (hoac None neu khong co).
            nhan_y: Ten nhan truc tung.
            don_vi_y: Don vi truc tung (hoac None neu khong co).
            size_tieu_de: Co chu cua tieu de (mac dinh 11).
            size_nhan: Co chu cua nhan truc (mac dinh 10).
        Tra ve:
            None.
        Ngoai le:
            Khong.
        """
        ax.set_title(tieu_de, fontsize=size_tieu_de, fontweight="bold", color="black")
        label_x = f"{nhan_x} ({don_vi_x})" if don_vi_x else nhan_x
        label_y = f"{nhan_y} ({don_vi_y})" if don_vi_y else nhan_y
        ax.set_xlabel(label_x, fontsize=size_nhan)
        ax.set_ylabel(label_y, fontsize=size_nhan)
        ax.grid(True, alpha=0.5)
        handles, _ = ax.get_legend_handles_labels()
        if handles:
            ax.legend()

    def luu_hinh(self, fig: Any, duong_dan: Path) -> Path:
        """Luu doi tuong Figure cua matplotlib ra tep anh va giai phong bo nho.

        Tham so:
            fig: Doi tuong Figure cua matplotlib can luu.
            duong_dan: Duong dan tep anh dich (Path).
        Tra ve:
            Duong dan Path cua tep hinh da duoc luu.
        Ngoai le:
            OSError neu khong the tao thu muc hoac ghi tep.
        """
=======
        ax.set_title(tieu_de, fontsize=size_tieu_de, fontweight="bold", color="black")
        label_x = f"{nhan_x} ({don_vi_x})" if don_vi_x else nhan_x
        label_y = f"{nhan_y} ({don_vi_y})" if don_vi_y else nhan_y
        ax.set_xlabel(label_x, fontsize=size_nhan)
        ax.set_ylabel(label_y, fontsize=size_nhan)
        ax.grid(True, alpha=0.5)
        handles, _ = ax.get_legend_handles_labels()
        if handles:
            ax.legend()

    def luu_hinh(self, fig: Any, duong_dan: Path) -> Path:
>>>>>>> d57dcd50b87aba4a7db54e1a6afa80cc23af8d14:src/phan_tich/bieu_do.py
        duong_dan.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(duong_dan, dpi=self._cau_hinh.dpi, bbox_inches="tight", facecolor="white")
        self._plt().close(fig)
        return duong_dan

    @staticmethod
    def dinh_dang_nhan_pham_vi(
        ma_pham_vi: str, nhan_ky_map: dict[str, str] | None = None
    ) -> str:
<<<<<<< HEAD:src/phan_tich_ai/bieu_do.py
        """Chuyen ma pham vi trong bang b1 thanh nhan truc hoanh de doc.

        Tham so:
            ma_pham_vi: Ma dinh danh pham vi phan tich trong cot pham_vi cua bang b1.
            nhan_ky_map: Tu dien anh xa ten ky sang nhan tieng Viet (tuy chon).
        Tra ve:
            Chuoi nhan da dinh dang de hien thi tren truc hoanh.
        Ngoai le:
            Khong.
        """
=======
        """chuyen ma pham vi trong bang b1 thanh nhan truc hoanh de doc"""
>>>>>>> d57dcd50b87aba4a7db54e1a6afa80cc23af8d14:src/phan_tich/bieu_do.py
        s = str(ma_pham_vi).strip()
        p = s.split("_")
        if s.startswith("toan_giai_doan_") and len(p) >= 5:
            return f"Toàn giai đoạn\n({p[-2]}–{p[-1]})"
        if s.startswith("doi_chung_bo_") and len(p) >= 4:
            return f"Đối chứng\nbỏ {p[-1]}"
        if s.startswith("ky_") and len(p) >= 4:
            ten_ky = "_".join(p[1:-2])
            bang_ky = nhan_ky_map if nhan_ky_map is not None else {
                "truoc": "Kỳ trước", "sau": "Kỳ sau",
            }
            nhan_ky = bang_ky.get(ten_ky, f"Kỳ {ten_ky.replace('_', ' ')}")
            return f"{nhan_ky}\n({p[-2]}–{p[-1]})"
        if s.startswith("giai_doan_") and len(p) >= 4:
            return f"Giai đoạn\n({p[-2]}–{p[-1]})"
        return s.replace("_", " ")

    def bieu_do_khu_nhieu_fwci_tong_the(self, b1: pd.DataFrame, duong_dan: Path) -> Path:
<<<<<<< HEAD:src/phan_tich_ai/bieu_do.py
        """Ve bieu do b1 so sanh muc vuot troi FWCI truoc va sau khu nhieu, xuat ra PNG.

        Tham so:
            b1: Bang du lieu ket qua khu nhieu tong the (chua cac cot pham_vi, lift_raw_pct,
                lift_adjusted_pct, ty_trong_mac_tap_chi_pct).
            duong_dan: Duong dan tep anh PNG dau ra.
        Tra ve:
            Duong dan Path cua tep hinh PNG da xuat.
        Ngoai le:
            ThieuCotError khi bang b1 thieu cot bat buoc.
        """
=======
        """Ve bieu do b1
        Xuat ra png vao thu muc ra"""
>>>>>>> d57dcd50b87aba4a7db54e1a6afa80cc23af8d14:src/phan_tich/bieu_do.py
        BoNapDuLieu.kiem_tra_bang(
            b1, ("pham_vi", "lift_raw_pct", "lift_adjusted_pct", "ty_trong_mac_tap_chi_pct")
        )
        fig, ax = self._plt().subplots(figsize=(8, 4.5))
        nhan = [self.dinh_dang_nhan_pham_vi(str(v), self._cau_hinh.nhan_ky) for v in b1["pham_vi"]]
        x, rong = np.arange(len(nhan)), 0.36
        raw_v = b1["lift_raw_pct"].to_numpy(dtype=float)
        adj_v = b1["lift_adjusted_pct"].to_numpy(dtype=float)
        sh_v = b1["ty_trong_mac_tap_chi_pct"].to_numpy(dtype=float)

        b_raw = ax.bar(
            x - rong / 2, raw_v, width=rong, color="#2E86C1",
            label="Mức vượt trội thô (chưa khử nhiễu)",
        )
        b_adj = ax.bar(
            x + rong / 2, adj_v, width=rong, color="#E67E22",
            label="Mức vượt trội sau khử nhiễu (cùng tầng tạp chí–SJR–chủ đề)",
        )

        hop_le = np.concatenate([raw_v, adj_v])
        hop_le = hop_le[~np.isnan(hop_le)]
        y_min = float(np.min(hop_le)) if hop_le.size > 0 else 0.0
        y_lo = 0.0 if y_min >= 0.0 else y_min * 1.2
        y_hi = max(10.0, (float(np.max(hop_le)) if hop_le.size > 0 else 10.0) * 1.28)
        span = max(1.0, y_hi - y_lo)
        ax.set_ylim(y_lo, y_hi)
        ax.set_xticks(x)
        ax.set_xticklabels(nhan, fontsize=9.5)
        ax.set_axisbelow(True)

<<<<<<< HEAD:src/phan_tich_ai/bieu_do.py
=======
        """ghi nhan tren moi cot"""
>>>>>>> d57dcd50b87aba4a7db54e1a6afa80cc23af8d14:src/phan_tich/bieu_do.py
        for bars, mau in ((b_raw, "#1A5276"), (b_adj, "#935116")):
            for r in bars:
                h = r.get_height()
                if not np.isnan(h):
                    ax.text(
                        r.get_x() + r.get_width() / 2, h + span * 0.018, f"+{h:.1f}%",
                        ha="center", va="bottom", fontsize=9, fontweight="bold", color=mau,
                    )

<<<<<<< HEAD:src/phan_tich_ai/bieu_do.py
=======
        """chu thich mac tap chi"""
>>>>>>> d57dcd50b87aba4a7db54e1a6afa80cc23af8d14:src/phan_tich/bieu_do.py
        for idx, (hr, ha_v, sh) in enumerate(zip(raw_v, adj_v, sh_v)):
            if not np.isnan(sh) and not np.isnan(hr):
                dinh = max(v for v in (hr, ha_v, 0.0) if not np.isnan(v))
                ax.text(
                    x[idx], dinh + span * 0.085, f"Mác tạp chí: {sh:.1f}%",
                    ha="center", va="bottom", fontsize=8.5,
                    bbox={"boxstyle": "round,pad=0.25", "fc": "#FEF9E7", "ec": "#D4AC0D"},
                )

        self.dinh_dang_bieu_do(
            ax,
            tieu_de=(
                "Mức vượt trội FWCI của bài hợp tác quốc tế so với bài nội địa "
                "trước và sau khi khử ảnh hưởng uy tín tạp chí (SJR)"
            ),
            nhan_x="Phạm vi phân tích và kiểm chứng độ nhạy", don_vi_x=None,
            nhan_y="Mức vượt trội FWCI trung bình", don_vi_y="%",
        )
        return self.luu_hinh(fig, duong_dan)

    def bieu_do_fwci_theo_quartile_topic(self, b2: pd.DataFrame, duong_dan: Path) -> Path:
<<<<<<< HEAD:src/phan_tich_ai/bieu_do.py
        """Ve bieu do nhiet (heatmap) phan hoa loi the trich dan FWCI theo Quartile va chu de AI.

        Tham so:
            b2: Bang du lieu phan theo quartile va primary_topic_name (gom cac cot quartile,
                primary_topic_name, so_bai_domestic, so_bai_intl, lift_pct).
            duong_dan: Duong dan tep anh PNG dau ra.
        Tra ve:
            Duong dan Path cua tep hinh PNG da xuat.
        Ngoai le:
            ThieuCotError khi bang b2 thieu cot bat buoc.
        """
        BoNapDuLieu.kiem_tra_bang(
            b2, ("quartile", "primary_topic_name", "so_bai_domestic", "so_bai_intl", "lift_pct")
        )
        df = b2.copy()
        df["tong_so_bai"] = df["so_bai_domestic"].fillna(0) + df["so_bai_intl"].fillna(0)

=======
        BoNapDuLieu.kiem_tra_bang(
            b2, ("quartile", "primary_topic_name", "so_bai_domestic", "so_bai_intl", "lift_pct")
        )
        """tinh n tong so bai"""
        df = b2.copy()
        df["tong_so_bai"] = df["so_bai_domestic"].fillna(0) + df["so_bai_intl"].fillna(0)

        """viet hoa"""
>>>>>>> d57dcd50b87aba4a7db54e1a6afa80cc23af8d14:src/phan_tich/bieu_do.py
        topic_map = self._cau_hinh.nhan_chu_de
        thu_tu_q = list(self._cau_hinh.nhom_quartile)
        thu_tu_topic = list(topic_map.keys())

        piv_lift = df.pivot(index="quartile", columns="primary_topic_name", values="lift_pct")
        piv_n = df.pivot(index="quartile", columns="primary_topic_name", values="tong_so_bai")

        piv_lift = piv_lift.reindex(index=thu_tu_q, columns=thu_tu_topic)
        piv_n = piv_n.reindex(index=thu_tu_q, columns=thu_tu_topic)

<<<<<<< HEAD:src/phan_tich_ai/bieu_do.py
=======
        """ve heatmap"""
>>>>>>> d57dcd50b87aba4a7db54e1a6afa80cc23af8d14:src/phan_tich/bieu_do.py
        fig, ax = self._plt().subplots(figsize=(9, 5.5))
        data = piv_lift.to_numpy(dtype=float)
        im = ax.imshow(data, cmap="YlGnBu", aspect="auto")

        cbar = fig.colorbar(im, ax=ax, pad=0.03)
        cbar.set_label("Mức vượt trội FWCI trung bình (%)", fontsize=10, labelpad=8)

<<<<<<< HEAD:src/phan_tich_ai/bieu_do.py
        vmin, vmax = (0.0, 1.0) if np.all(np.isnan(data)) else (
            float(np.nanmin(data)), float(np.nanmax(data))
        )
        nguong_mau = vmin + (vmax - vmin) * 0.55
=======
        """chen nhan vao giua tung o"""
        vmin, vmax = (0.0, 1.0) if np.all(np.isnan(data)) else (
            float(np.nanmin(data)), float(np.nanmax(data))
        )
        nguong_mau = vmin + (vmax - vmin) * 0.55  # Ô tối thì chữ trắng, ô sáng thì chữ đen
>>>>>>> d57dcd50b87aba4a7db54e1a6afa80cc23af8d14:src/phan_tich/bieu_do.py

        for i in range(data.shape[0]):
            for j in range(data.shape[1]):
                val = data[i, j]
                if not np.isnan(val):
                    dau = "+" if val > 0 else ""
                    mau_chu = "white" if val > nguong_mau else "black"
                    noi_dung = f"{dau}{val:.1f}%\n(n={int(piv_n.iloc[i, j]):,})"
                    ax.text(j, i, noi_dung, ha="center", va="center", color=mau_chu, fontsize=10)

        ax.set_xticks(np.arange(len(thu_tu_topic)))
        ax.set_xticklabels(
            [topic_map[t] for t in thu_tu_topic], fontsize=9.5, rotation=5, ha="right"
        )
        ax.set_yticks(np.arange(len(thu_tu_q)))
        ax.set_yticklabels(thu_tu_q, fontsize=10, fontweight="bold")

        self.dinh_dang_bieu_do(
            ax,
            tieu_de=(
                "Phân hóa lợi thế trích dẫn FWCI (%) của hợp tác quốc tế "
                "trên ma trận Phân hạng tạp chí (Q1 - Q4) x Nhánh chủ đề AI"
            ),
            nhan_x="Nhánh chủ đề AI", don_vi_x="OpenAlex Primary Topic",
            nhan_y="Phân hạng tạp chí SCImagoJR", don_vi_y="Quartile",
        )
<<<<<<< HEAD:src/phan_tich_ai/bieu_do.py
=======
        """tat duong ke vi heatmap khong can"""
>>>>>>> d57dcd50b87aba4a7db54e1a6afa80cc23af8d14:src/phan_tich/bieu_do.py
        ax.grid(False)
        return self.luu_hinh(fig, duong_dan)

    def bieu_do_quoc_gia_hop_tac_va_fwci(self, b3: pd.DataFrame, duong_dan: Path) -> Path:
<<<<<<< HEAD:src/phan_tich_ai/bieu_do.py
        """Ve bieu do b3 so sanh FWCI va diem SJR cua top quoc gia dan dau, xuat ra PNG.

        Tham so:
            b3: Bang du lieu thong ke theo quoc gia (gom cac cot country_code, weighted_papers,
                fwci_domestic, fwci_intl, sjr_median, Q1_pct).
            duong_dan: Duong dan tep anh PNG dau ra.
        Tra ve:
            Duong dan Path cua tep hinh PNG da xuat.
        Ngoai le:
            ThieuCotError khi bang b3 thieu cot bat buoc.
        """
=======
        """ve bieu do b3
        xuat ra png vao thu muc ra"""
>>>>>>> d57dcd50b87aba4a7db54e1a6afa80cc23af8d14:src/phan_tich/bieu_do.py
        BoNapDuLieu.kiem_tra_bang(
            b3, ("country_code", "weighted_papers", "fwci_domestic", "fwci_intl",
                 "sjr_median", "Q1_pct")
        )
<<<<<<< HEAD:src/phan_tich_ai/bieu_do.py
=======
        """lay top 15"""
>>>>>>> d57dcd50b87aba4a7db54e1a6afa80cc23af8d14:src/phan_tich/bieu_do.py
        top_df = (
            b3.sort_values("weighted_papers", ascending=False)
            .head(self._cau_hinh.top_n)
            .reset_index(drop=True)
        )
<<<<<<< HEAD:src/phan_tich_ai/bieu_do.py
=======
        """tao nhan top 15 truc y"""
>>>>>>> d57dcd50b87aba4a7db54e1a6afa80cc23af8d14:src/phan_tich/bieu_do.py
        nhan_y = [
            f"{row['country_code']} ({int(round(row['weighted_papers'])):,})"
            for _, row in top_df.iterrows()
        ]
        y = np.arange(len(top_df))
<<<<<<< HEAD:src/phan_tich_ai/bieu_do.py

        fwci_dom = top_df["fwci_domestic"].to_numpy(dtype=float)
        fwci_intl = top_df["fwci_intl"].to_numpy(dtype=float)
        sjr_med = top_df["sjr_median"].to_numpy(dtype=float)
        q1_pct = top_df["Q1_pct"].to_numpy(dtype=float)

        fig, (ax1, ax2) = self._plt().subplots(1, 2, figsize=(13, 6.8), sharey=True)
=======

        """dua data vao mang"""
        fwci_dom = top_df["fwci_domestic"].to_numpy(dtype=float)
        fwci_intl = top_df["fwci_intl"].to_numpy(dtype=float)
        sjr_med = top_df["sjr_median"].to_numpy(dtype=float)
        q1_pct = top_df["Q1_pct"].to_numpy(dtype=float)

        fig, (ax1, ax2) = self._plt().subplots(1, 2, figsize=(13, 6.8), sharey=True)
        """tieu de chung"""
>>>>>>> d57dcd50b87aba4a7db54e1a6afa80cc23af8d14:src/phan_tich/bieu_do.py
        fig.suptitle(
            f"H3. Top {len(top_df)} quốc gia dẫn đầu: FWCI và SJR",
            fontsize=13, fontweight="bold", y=0.98,
        )

        h_bar = 0.36
        ax1.barh(
            y - h_bar / 2, fwci_dom, height=h_bar,
            color="#5DADE2", label="FWCI nội địa (k = 1)", zorder=3,
        )
        ax1.barh(
            y + h_bar / 2, fwci_intl, height=h_bar,
            color="#1B4F72", label="FWCI hợp tác quốc tế (k ≥ 2)", zorder=3,
        )
<<<<<<< HEAD:src/phan_tich_ai/bieu_do.py
=======
        """ghi nhan truc y"""
>>>>>>> d57dcd50b87aba4a7db54e1a6afa80cc23af8d14:src/phan_tich/bieu_do.py
        ax1.set_yticks(y)
        ax1.set_yticklabels(nhan_y, fontsize=9.5)
        self.dinh_dang_bieu_do(
            ax1, tieu_de="So sánh FWCI: Nội địa với Hợp tác quốc tế",
            nhan_x="FWCI trung bình", don_vi_x="đơn vị chuẩn hóa, chuẩn = 1,0",
            nhan_y="Quốc gia", don_vi_y="ISO-2 & sản lượng quy đổi 1/k",
        )

<<<<<<< HEAD:src/phan_tich_ai/bieu_do.py
        ax2.barh(y, sjr_med, height=0.56, color="#E67E22", label="Điểm SJR trung vị", zorder=3)
=======
        """bieu do uy tin"""
        ax2.barh(y, sjr_med, height=0.56, color="#E67E22", label="Điểm SJR trung vị", zorder=3)
        """ghi nhan ben phai"""
>>>>>>> d57dcd50b87aba4a7db54e1a6afa80cc23af8d14:src/phan_tich/bieu_do.py
        for idx, (sjr, q1) in enumerate(zip(sjr_med, q1_pct)):
            if not np.isnan(sjr):
                ax2.text(
                    sjr + 0.02, y[idx], f"{sjr:.2f} (Q1: {int(round(q1))}%)",
                    ha="left", va="center", fontsize=8.8, color="black",
                )
<<<<<<< HEAD:src/phan_tich_ai/bieu_do.py
=======
        """dat gioi han truc x"""
>>>>>>> d57dcd50b87aba4a7db54e1a6afa80cc23af8d14:src/phan_tich/bieu_do.py
        co_sjr = len(sjr_med) > 0 and not np.all(np.isnan(sjr_med))
        sjr_max = float(np.nanmax(sjr_med)) if co_sjr else 1.0
        ax2.set_xlim(0, sjr_max * 1.45)
        self.dinh_dang_bieu_do(
            ax2, tieu_de="Uy tín tạp chí (SJR trung vị & tỷ lệ Q1)",
            nhan_x="Điểm SJR trung vị", don_vi_x="chỉ số SCImago", nhan_y="", don_vi_y="",
        )
        return self.luu_hinh(fig, duong_dan)

    def bieu_do_co_cau_7_nhom_va_trung_vi_vuot_chuan(
        self, b4: pd.DataFrame, duong_dan: Path
    ) -> Path:
<<<<<<< HEAD:src/phan_tich_ai/bieu_do.py
        """Ve bieu do b4 gom co cau 7 nhom kenh cong bo va dien bien ty le hop tac quoc te.

        Tham so:
            b4: Bang du lieu xu huong theo nam (gom cac cot year, total_works, intl_collab_pct,
                Q1_pct, Q2_pct, Q3_pct, Q4_pct, No_Rank_pct, Independence_pct, Unknown_pct).
            duong_dan: Duong dan tep anh PNG dau ra.
        Tra ve:
            Duong dan Path cua tep hinh PNG da xuat.
        Ngoai le:
            ThieuCotError khi bang b4 thieu cot bat buoc.
        """
=======
>>>>>>> d57dcd50b87aba4a7db54e1a6afa80cc23af8d14:src/phan_tich/bieu_do.py
        BoNapDuLieu.kiem_tra_bang(
            b4, ("year", "total_works", "intl_collab_pct", "Q1_pct", "Q2_pct", "Q3_pct",
                 "Q4_pct", "No_Rank_pct", "Independence_pct", "Unknown_pct")
        )
<<<<<<< HEAD:src/phan_tich_ai/bieu_do.py
=======
        """hai bieu do bo cuc doc"""
>>>>>>> d57dcd50b87aba4a7db54e1a6afa80cc23af8d14:src/phan_tich/bieu_do.py
        fig, (ax1, ax2) = self._plt().subplots(
            2, 1, figsize=(11, 7.2), sharex=True,
            gridspec_kw={"height_ratios": [2, 1], "hspace": 0.25},
        )
        df = b4.sort_values("year").reset_index(drop=True)
        years = df["year"].to_numpy(dtype=int)
        x = np.arange(len(years))
        totals = df["total_works"].to_numpy(dtype=float)
        intl_pct = df["intl_collab_pct"].to_numpy(dtype=float)

        fig.suptitle(
            "H4. Diễn biến cơ cấu 7 nhóm kênh công bố và tỷ lệ hợp tác quốc tế (2018–2025)",
            fontsize=13, fontweight="bold", y=0.97,
        )

        nhom_7 = [
            (f"{nhom}_pct", nhom, self._cau_hinh.mau_nhom.get(nhom, self._cau_hinh.mau_mac_dinh))
            for nhom in self._cau_hinh.nhom_phan_hang
        ]
        bottom = np.zeros(len(years))
        for cot, nhan, mau in nhom_7:
            vals = df[cot].to_numpy(dtype=float)
            ax1.bar(x, vals, width=0.62, bottom=bottom, color=mau, label=nhan, zorder=3)
            bottom += vals

        for idx, n_val in enumerate(totals):
            if not np.isnan(n_val):
                ax1.text(
                    x[idx], 102, f"n={int(n_val):,}",
                    ha="center", va="bottom", fontsize=9, color="#2C3E50",
                )
        self.dinh_dang_bieu_do(
            ax1, tieu_de="Cơ cấu 7 nhóm kênh xuất bản AI theo năm (tổng = 100%)",
            nhan_x="Năm xuất bản", don_vi_x=None, nhan_y="Tỷ trọng bài báo", don_vi_y="%",
        )
<<<<<<< HEAD:src/phan_tich_ai/bieu_do.py
=======
        """dat gioi hạn truc y tranh de chu"""
>>>>>>> d57dcd50b87aba4a7db54e1a6afa80cc23af8d14:src/phan_tich/bieu_do.py
        ax1.set_ylim(0, 113)
        ax1.grid(False, axis="x")
        ax1.grid(True, axis="y", linestyle="--", alpha=0.5, zorder=0)
        ax1.set_axisbelow(True)
<<<<<<< HEAD:src/phan_tich_ai/bieu_do.py
=======
        """tao chu thich nam gon giua 2 bieu do"""
>>>>>>> d57dcd50b87aba4a7db54e1a6afa80cc23af8d14:src/phan_tich/bieu_do.py
        ax1.legend(
            loc="upper center", bbox_to_anchor=(0.5, -0.06), ncol=7, frameon=False, fontsize=9
        )

        ax2.plot(
            x, intl_pct, color="#C0392B", linewidth=2.2,
            marker="o", markersize=6.5, label="Tỷ lệ bài hợp tác quốc tế (k ≥ 2)", zorder=3,
        )
<<<<<<< HEAD:src/phan_tich_ai/bieu_do.py
=======
        """ghi gia tri tai cac diem moc"""
>>>>>>> d57dcd50b87aba4a7db54e1a6afa80cc23af8d14:src/phan_tich/bieu_do.py
        for idx, val in enumerate(intl_pct):
            if not np.isnan(val):
                ax2.text(
                    x[idx], val + 1.2, f"{val:.1f}%",
                    ha="center", va="bottom", fontsize=9, fontweight="bold", color="#922B21",
                )
        self.dinh_dang_bieu_do(
            ax2, tieu_de="", nhan_x="Năm xuất bản", don_vi_x="",
            nhan_y="Tỷ lệ hợp tác quốc tế", don_vi_y="%",
        )
<<<<<<< HEAD:src/phan_tich_ai/bieu_do.py
        ax2.set_xticks(x)
        ax2.set_xticklabels([str(yr) for yr in years], fontsize=10)
=======
        """ghi nhan truc x"""
        ax2.set_xticks(x)
        ax2.set_xticklabels([str(yr) for yr in years], fontsize=10)
        """dat gioi han truc y tranh de chu"""
>>>>>>> d57dcd50b87aba4a7db54e1a6afa80cc23af8d14:src/phan_tich/bieu_do.py
        co_intl = len(intl_pct) > 0 and not np.all(np.isnan(intl_pct))
        max_intl = float(np.nanmax(intl_pct)) if co_intl else 20.0
        ax2.set_ylim(0, max(26.0, max_intl * 1.25))
        return self.luu_hinh(fig, duong_dan)

    def ve_tat_ca(
        self, cac_bang: dict[str, pd.DataFrame], thu_muc_ra: str | Path
    ) -> list[Path]:
<<<<<<< HEAD:src/phan_tich_ai/bieu_do.py
        """Ve ca 4 bieu do (b1, b2, b3, b4) va xuat ra thu muc dich.

        Tham so:
            cac_bang: Tu dien chua 4 bang du lieu voi khoa 'b1', 'b2', 'b3', 'b4'.
            thu_muc_ra: Duong dan thu muc dich luu cac tep hinh PNG.
        Tra ve:
            Danh sach duong dan Path cua 4 tep hinh PNG da xuat.
        Ngoai le:
            KeyError neu thieu khoa trong cac_bang; ThieuCotError neu bang thieu cot bat buoc.
        """
=======
        """ve 4 bieu do vao thu muc ra"""
>>>>>>> d57dcd50b87aba4a7db54e1a6afa80cc23af8d14:src/phan_tich/bieu_do.py
        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)
        hinh = self._cau_hinh.tep_hinh
        return [
            self.bieu_do_khu_nhieu_fwci_tong_the(cac_bang["b1"], thu_muc / hinh["h1"]),
            self.bieu_do_fwci_theo_quartile_topic(cac_bang["b2"], thu_muc / hinh["h2"]),
            self.bieu_do_quoc_gia_hop_tac_va_fwci(cac_bang["b3"], thu_muc / hinh["h3"]),
            self.bieu_do_co_cau_7_nhom_va_trung_vi_vuot_chuan(cac_bang["b4"], thu_muc / hinh["h4"]),
        ]

<<<<<<< HEAD:src/phan_tich_ai/bieu_do.py
    def ve_tu_works(self, df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
        """Tinh cac bang ket qua tu bang works_sach va xuat bieu do PNG.

        Tham so:
            df: Bang works_sach (hoac cap (works_sach, work_country_sach)).
            thu_muc_ra: Thu muc dich luu cac tep hinh PNG.
        Tra ve:
            Danh sach duong dan cac tep hinh PNG da duoc xuat.
        Ngoai le:
            LoiDuLieu khi bang dau vao rong; ThieuCotError khi thieu cot bat buoc.
        """
        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)

        works_sach, wc_sach = df if isinstance(df, tuple) else (df, None)
        if not isinstance(works_sach, pd.DataFrame) or works_sach.empty:
            raise LoiDuLieu("Bang du lieu dau vao rong.")

=======

    def ve_tu_works(self, df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
        """Tinh cac bang ket qua tu bang works_sach va xuat bieu do PNG.

        Tham so:
            df: Bang works_sach (hoac cap (works_sach, work_country_sach)).
            thu_muc_ra: Thu muc dich luu cac tep hinh PNG.
        Tra ve:
            Danh sach duong dan cac tep hinh PNG da duoc xuat.
        Ngoai le:
            LoiDuLieu khi bang dau vao rong; ThieuCotError khi thieu cot bat buoc.
        """
        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)

        works_sach, wc_sach = df if isinstance(df, tuple) else (df, None)
        if not isinstance(works_sach, pd.DataFrame) or works_sach.empty:
            raise LoiDuLieu("Bang du lieu dau vao rong.")

>>>>>>> d57dcd50b87aba4a7db54e1a6afa80cc23af8d14:src/phan_tich/bieu_do.py
        from .phan_tich import BoPhanTich

        bo_pt = BoPhanTich(works_sach, wc_sach, self._cau_hinh)
        if isinstance(wc_sach, pd.DataFrame) and not wc_sach.empty:
            cac_bang, _ = bo_pt.chay_tat_ca()
            return self.ve_tat_ca(cac_bang, thu_muc)

        hinh = self._cau_hinh.tep_hinh
        cac_tep = [
            self.bieu_do_khu_nhieu_fwci_tong_the(
                bo_pt.phan_ra_khu_nhieu(), thu_muc / hinh["h1"]
            )
        ]
        b2 = bo_pt.bang_quartile_topic()
        if not b2.empty:
            cac_tep.append(
                self.bieu_do_fwci_theo_quartile_topic(b2, thu_muc / hinh["h2"])
            )
        cac_tep.append(
            self.bieu_do_co_cau_7_nhom_va_trung_vi_vuot_chuan(
                bo_pt.bang_xu_huong_nam(), thu_muc / hinh["h4"]
            )
        )
        return cac_tep


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ham vo mong ve cac bieu do PNG tu bang works_sach vao thu_muc_ra.

    Tham so:
        df: Bang du lieu sach da hop nhat hai nguon (works_sach).
        thu_muc_ra: Duong dan thu muc luu cac tep bieu do PNG.
    Tra ve:
        Danh sach duong dan cac tep bieu do PNG da xuat ra.
    Ngoai le:
        LoiDuLieu khi bang rong; ThieuCotError khi thieu cot bat buoc.
    """
<<<<<<< HEAD:src/phan_tich_ai/bieu_do.py
    return BoVeBieuDo().ve_tu_works(df, thu_muc_ra)
=======
    return BoVeBieuDo().ve_tu_works(df, thu_muc_ra)
>>>>>>> d57dcd50b87aba4a7db54e1a6afa80cc23af8d14:src/phan_tich/bieu_do.py
