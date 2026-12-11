from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from .lop_co_so import LoiDuLieu


class BoPhanTich:
    """Ban nhap so bo cho phan tich FWCI va hop tac quoc te."""

    def __init__(
        self,
        df_works: pd.DataFrame,
        df_country: pd.DataFrame | None = None,
        cau_hinh: Any = None,
    ) -> None:
        if df_works.empty:
            raise LoiDuLieu("Bang df_works khong duoc rong.")
        self._cau_hinh = cau_hinh
        self._df_works = df_works.copy()
        self._df_country = df_country.copy() if df_country is not None else None
        self._df_chi_so: pd.DataFrame | None = None
        self._bang_ket_qua: dict[str, pd.DataFrame] = {}

    def tinh_fwci_va_jcr(self) -> pd.DataFrame:
        df = self._df_works.copy()
        tb_nhom = df.groupby(["primary_topic_id", "year"])["cited_by_count"].transform("mean")
        df["FWCI"] = np.where(tb_nhom > 0, df["cited_by_count"] / tb_nhom, np.nan)
        cit_2y = pd.to_numeric(df["citations_per_doc_2y"], errors="coerce")
        df["JCR_Ratio"] = np.where(cit_2y > 0, df["cited_by_count"] / cit_2y, np.nan)
        so_bin = getattr(self._cau_hinh, "so_phan_vi_sjr", 4)
        sjr_num = pd.to_numeric(df["sjr_score"], errors="coerce")
        sjr_bins = pd.Series("No_SJR", index=df.index, dtype="object")
        for _, chi_muc in df.groupby("year").groups.items():
            hop_le = sjr_num.loc[chi_muc].dropna()
            if hop_le.nunique() < 2:
                if not hop_le.empty:
                    sjr_bins.loc[hop_le.index] = "SJR_1"
                continue
            q_thuc = min(so_bin, int(hop_le.nunique()))
            nhom_so = pd.qcut(hop_le, q=q_thuc, labels=False, duplicates="drop")
            sjr_bins.loc[hop_le.index] = nhom_so.map(lambda b: f"SJR_{int(b) + 1}")
        df["sjr_bin"] = sjr_bins
        self._df_chi_so = df
        return df.copy()

    def phan_ra_khu_nhieu(self) -> pd.DataFrame:
        df = self._df_chi_so if self._df_chi_so is not None else self.tinh_fwci_va_jcr()
        hop_le = df.loc[df["FWCI"].notna() & df["is_intl_collab"].notna()].copy()
        intl_b = hop_le["is_intl_collab"].astype(bool)
        dom_mean = float(hop_le.loc[~intl_b, "FWCI"].mean())
        intl_mean = float(hop_le.loc[intl_b, "FWCI"].mean())
        lift_raw = (intl_mean - dom_mean) / dom_mean * 100.0 if dom_mean > 0 else float("nan")

        # TODO: them khu nhieu phan tang (lift_adjusted_pct) va tach giai doan
        ket_qua = pd.DataFrame([{
            "pham_vi": "toan_bo",
            "so_bai": int(len(hop_le)),
            "fwci_domestic_mean": round(dom_mean, 4),
            "fwci_intl_mean": round(intl_mean, 4),
            "lift_raw_pct": round(lift_raw, 4),
        }])
        self._bang_ket_qua["b1"] = ket_qua
        return ket_qua

    def bang_quartile_topic(self) -> pd.DataFrame:
        # TODO: tong hop FWCI theo (quartile, primary_topic_name)
        ket_qua = pd.DataFrame()
        self._bang_ket_qua["b2"] = ket_qua
        return ket_qua

    def bang_quoc_gia(self) -> pd.DataFrame:
        # TODO: ghep work_country va tinh chi so theo quoc gia
        ket_qua = pd.DataFrame()
        self._bang_ket_qua["b3"] = ket_qua
        return ket_qua

    def bang_xu_huong_nam(self) -> pd.DataFrame:
        df = self._df_chi_so if self._df_chi_so is not None else self.tinh_fwci_va_jcr()
        ket_qua = (
            df.groupby("year", as_index=False)
            .agg(total_works=("work_id", "count"), fwci_median=("FWCI", "median"))
        )
        # TODO: bo sung ty le 7 nhom kenh va intl_collab_pct
        self._bang_ket_qua["b4"] = ket_qua
        return ket_qua

    def tong_hop_theo(self, theo: list[str] | str) -> pd.DataFrame:
        cac_cot = [theo] if isinstance(theo, str) else list(theo)
        df = self._df_chi_so if self._df_chi_so is not None else self.tinh_fwci_va_jcr()
        return (
            df.groupby(cac_cot, as_index=False)
            .agg(so_bai=("work_id", "count"), fwci_mean=("FWCI", "mean"))
        )

    def tra_loi_cau_hoi(self) -> dict[str, object]:
        b1 = self._bang_ket_qua.get("b1")
        if b1 is None:
            b1 = self.phan_ra_khu_nhieu()
        d = b1.iloc[0]
        return {
            "so_bai": int(d["so_bai"]),
            "fwci_noi_dia_trung_binh": float(d["fwci_domestic_mean"]),
            "fwci_quoc_te_trung_binh": float(d["fwci_intl_mean"]),
            "muc_vuot_troi_tho_pct": float(d["lift_raw_pct"]),
        }

    def chay_tat_ca(self) -> tuple[dict[str, pd.DataFrame], dict[str, object]]:
        self.phan_ra_khu_nhieu()
        self.bang_quartile_topic()
        self.bang_quoc_gia()
        self.bang_xu_huong_nam()
        return dict(self._bang_ket_qua), self.tra_loi_cau_hoi()


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    return BoPhanTich(df).tong_hop_theo(theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    return BoPhanTich(df).tra_loi_cau_hoi()
