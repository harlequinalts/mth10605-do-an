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

    @staticmethod
    def _lam_tron(gia_tri: Any, so_chu_so: int = 4) -> float:
        if pd.isna(gia_tri):
            return float("nan")
        return round(float(gia_tri), so_chu_so)

    @staticmethod
    def _tinh_lift_phan_tang(
        df_hop_le: pd.DataFrame, cot_tang: list[str]
    ) -> tuple[float, float, float]:
        if df_hop_le.empty:
            return float("nan"), float("nan"), float("nan")
        intl_b = df_hop_le["_intl_bool"]
        dom_vals = df_hop_le.loc[~intl_b, "FWCI"]
        intl_vals = df_hop_le.loc[intl_b, "FWCI"]
        if dom_vals.empty or intl_vals.empty:
            return float("nan"), float("nan"), float("nan")
        dom_mean, intl_mean = float(dom_vals.mean()), float(intl_vals.mean())
        if dom_mean <= 0.0:
            return float("nan"), float("nan"), float("nan")
        lift_raw = (intl_mean - dom_mean) / dom_mean * 100.0

        nhom = (
            df_hop_le.groupby(cot_tang + ["_intl_bool"], dropna=False, observed=True)["FWCI"]
            .agg(["count", "mean"])
            .unstack("_intl_bool")
        )
        if ("count", False) not in nhom.columns or ("count", True) not in nhom.columns:
            return lift_raw, float("nan"), float("nan")
        du_cap = nhom.loc[
            (nhom[("count", False)].fillna(0) >= 1) & (nhom[("count", True)].fillna(0) >= 1)
        ]
        if du_cap.empty:
            return lift_raw, float("nan"), float("nan")

        n_s = du_cap[("count", False)] + du_cap[("count", True)]
        tong_n = float(n_s.sum())
        delta_adj = float((n_s * (du_cap[("mean", True)] - du_cap[("mean", False)])).sum() / tong_n)
        dom_w = float((n_s * du_cap[("mean", False)]).sum() / tong_n)
        if dom_w <= 0.0:
            return lift_raw, float("nan"), float("nan")
        lift_adj = delta_adj / dom_w * 100.0
        ty_trong = (
            float("nan")
            if abs(lift_raw) < 1e-12
            else (lift_raw - lift_adj) / lift_raw * 100.0
        )
        return lift_raw, lift_adj, ty_trong

    def phan_ra_khu_nhieu(self) -> pd.DataFrame:
        df = self._df_chi_so if self._df_chi_so is not None else self.tinh_fwci_va_jcr()
        hop_le = df.loc[
            (df["country_count_k"] >= 1) & df["FWCI"].notna() & df["is_intl_collab"].notna()
        ].copy()
        hop_le["_intl_bool"] = hop_le["is_intl_collab"].astype(bool)
        dom = hop_le.loc[~hop_le["_intl_bool"]]
        intl = hop_le.loc[hop_le["_intl_bool"]]
        cot_tang = list(
            getattr(self._cau_hinh, "cot_phan_tang", ("nhom_phan_hang", "sjr_bin", "primary_topic_id"))
        )
        lift_raw, lift_adj, ty_trong = self._tinh_lift_phan_tang(hop_le, cot_tang)

        # TODO: tach giai doan va bo sung dong doi chung bo nam cuoi
        ket_qua = pd.DataFrame([{
            "pham_vi": "toan_bo",
            "so_bai": int(len(hop_le)),
            "fwci_domestic_mean": self._lam_tron(dom["FWCI"].mean() if not dom.empty else float("nan")),
            "fwci_intl_mean": self._lam_tron(intl["FWCI"].mean() if not intl.empty else float("nan")),
            "lift_raw_pct": self._lam_tron(lift_raw),
            "lift_adjusted_pct": self._lam_tron(lift_adj),
            "ty_trong_mac_tap_chi_pct": self._lam_tron(ty_trong),
        }])
        self._bang_ket_qua["b1"] = ket_qua
        return ket_qua

    def bang_quartile_topic(self) -> pd.DataFrame:
        df = self._df_chi_so if self._df_chi_so is not None else self.tinh_fwci_va_jcr()
        nhom_q = getattr(self._cau_hinh, "nhom_quartile", ("Q1", "Q2", "Q3", "Q4"))
        hop_le = df.loc[
            df["quartile"].isin(nhom_q)
            & (df["country_count_k"] >= 1)
            & df["FWCI"].notna()
            & df["is_intl_collab"].notna()
        ].copy()
        cols = [
            "quartile", "primary_topic_name", "so_bai_domestic", "so_bai_intl",
            "fwci_domestic_median", "fwci_intl_median", "lift_pct", "jcr_ratio_median",
        ]
        if hop_le.empty:
            ket_qua = pd.DataFrame(columns=cols)
            self._bang_ket_qua["b2"] = ket_qua
            return ket_qua

        hop_le["_intl"] = hop_le["is_intl_collab"].astype(bool)
        g = (
            hop_le.groupby(["quartile", "primary_topic_name", "_intl"])["FWCI"]
            .agg(["count", "median", "mean"])
            .unstack("_intl")
        )
        jcr_s = hop_le.groupby(["quartile", "primary_topic_name"])["JCR_Ratio"].median()

        dong_list = []
        for q in nhom_q:
            for cd in sorted(hop_le["primary_topic_name"].dropna().unique()):
                if (q, cd) not in g.index:
                    continue
                r = g.loc[(q, cd)]
                c_d = r.get(("count", False), 0)
                c_i = r.get(("count", True), 0)
                n_d = 0 if pd.isna(c_d) else int(c_d)
                n_i = 0 if pd.isna(c_i) else int(c_i)
                md_d = r[("median", False)] if ("median", False) in r else float("nan")
                md_i = r[("median", True)] if ("median", True) in r else float("nan")
                mn_d = r[("mean", False)] if ("mean", False) in r else float("nan")
                mn_i = r[("mean", True)] if ("mean", True) in r else float("nan")
                lift = (
                    (mn_i - mn_d) / mn_d * 100.0
                    if (not pd.isna(mn_d) and mn_d > 0.0 and not pd.isna(mn_i))
                    else float("nan")
                )
                dong_list.append({
                    "quartile": q,
                    "primary_topic_name": cd,
                    "so_bai_domestic": n_d,
                    "so_bai_intl": n_i,
                    "fwci_domestic_median": self._lam_tron(md_d),
                    "fwci_intl_median": self._lam_tron(md_i),
                    "lift_pct": self._lam_tron(lift),
                    "jcr_ratio_median": self._lam_tron(jcr_s.get((q, cd), float("nan"))),
                })
        ket_qua = pd.DataFrame(dong_list, columns=cols)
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
