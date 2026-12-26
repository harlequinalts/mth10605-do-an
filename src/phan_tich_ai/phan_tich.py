"""Mo-dun phan tich: FWCI, JCR_Ratio, phan vi SJR, khu nhieu tang va 4 bang b1..b4."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import BoNapDuLieu, CauHinhKhongHopLeError, KhongTimThayBangError, LoiDuLieu

_NAN = float("nan")


class BoPhanTich:
    """Tinh FWCI, JCR_Ratio, khu nhieu tang va xuat 4 bang ket qua chinh.

    Tham so:
        df_works: Bang du lieu da lam sach va hop nhat hai nguon (works_sach).
        df_country: Bang phu bai bao - quoc gia (work_country_sach) hoac None.
        cau_hinh: Doi tuong CauHinh tuy chon (quan he chua has-a).
    Tra ve:
        Doi tuong BoPhanTich san sang tinh chi so va xuat b1..b4.
    Ngoai le:
        LoiDuLieu khi df_works rong; ThieuCotError khi thieu cot bat buoc;
        CauHinhKhongHopLeError khi seed khong hop le.
    """

    def __init__(
        self,
        df_works: pd.DataFrame,
        df_country: pd.DataFrame | None = None,
        cau_hinh: CauHinh | None = None,
        ten_tep_works: Path | str = "",
        ten_tep_country: Path | str = "",
    ) -> None:
        """Khoi tao bo phan tich (quan he chua voi CauHinh).

        Tham so:
            df_works: Bang sach da hop nhat hai nguon (works_sach).
            df_country: Bang bai bao - quoc gia (work_country_sach) hoac None.
            cau_hinh: Doi tuong CauHinh tuy chon (mac dinh doc cau_hinh.yaml).
            ten_tep_works: Ten tep ngu canh cho df_works khi bao loi.
            ten_tep_country: Ten tep ngu canh cho df_country khi bao loi.
        Tra ve:
            Khong.
        Ngoai le:
            LoiDuLieu khi df_works rong; ThieuCotError khi thieu cot bat buoc;
            CauHinhKhongHopLeError khi seed khong phai so nguyen.
        """
        self._cau_hinh = cau_hinh if cau_hinh is not None else CauHinh.mac_dinh()
        if isinstance(self._cau_hinh.seed, bool) or not isinstance(
            self._cau_hinh.seed, (int, np.integer)
        ):
            raise CauHinhKhongHopLeError("seed phai la so nguyen.")

        BoNapDuLieu.kiem_tra_bang(
            df_works,
            self._cau_hinh.cot_phan_tich_bat_buoc,
            self._cau_hinh.cot_phan_tich_khong_toan_null,
            ten_tep=ten_tep_works,
        )
        self._df_works = df_works.copy()

        self._df_country: pd.DataFrame | None = None
        if df_country is not None:
            if not df_country.empty:
                BoNapDuLieu.kiem_tra_bang(
                    df_country,
                    self._cau_hinh.cot_quoc_gia_bat_buoc,
                    self._cau_hinh.cot_quoc_gia_khong_toan_null,
                    ten_tep=ten_tep_country,
                )
            self._df_country = df_country.copy()

        self._df_chi_so: pd.DataFrame | None = None
        self._bang_ket_qua: dict[str, pd.DataFrame] = {}

    @property
    def cau_hinh(self) -> CauHinh:
        """Tra ve doi tuong cau hinh dang su dung.

        Tham so:
            Khong.
        Tra ve:
            Doi tuong CauHinh.
        Ngoai le:
            Khong.
        """
        return self._cau_hinh

    @staticmethod
    def _lam_tron(gia_tri: Any, so_chu_so: int = 4, json_safe: bool = False) -> float | None:
        if gia_tri is None or pd.isna(gia_tri):
            return None if json_safe else _NAN
        return round(float(gia_tri), so_chu_so)

    @staticmethod
    def _lift_pct(tu: float, mau: float) -> float:
        if not (np.isfinite(tu) and np.isfinite(mau)) or mau <= 0.0:
            return _NAN
        return (float(tu) / float(mau) - 1.0) * 100.0

    @staticmethod
    def _mat_na_co_quoc_gia(df: pd.DataFrame) -> np.ndarray:
        k = pd.to_numeric(df["country_count_k"], errors="coerce").astype("float64").fillna(0.0)
        return (k >= 1).to_numpy(dtype=bool)

    @staticmethod
    def _loc_bai_hop_le(df: pd.DataFrame) -> pd.DataFrame:
        hop_le = (
            BoPhanTich._mat_na_co_quoc_gia(df)
            & df["FWCI"].notna().to_numpy(dtype=bool)
            & df["is_intl_collab"].notna().to_numpy(dtype=bool)
        )
        bang = df.loc[hop_le].copy()
        bang["_intl_bool"] = bang["is_intl_collab"].astype(bool)
        return bang

    @staticmethod
    def tinh_fwci_theo_nhom(
        df: pd.DataFrame,
        cot_trich_dan: str = "cited_by_count",
        cot_nhom: tuple[str, ...] = ("primary_topic_id", "year"),
    ) -> pd.Series:
        """Tinh FWCI = trich dan / trung binh trich dan cua nhom (topic, year).

        Tham so:
            df: Bang chua cot trich dan va cac cot nhom.
            cot_trich_dan: Ten cot so trich dan.
            cot_nhom: Cac cot xac dinh nhom chuan hoa.
        Tra ve:
            Series FWCI cung chi muc df; NaN khi mau so <= 0 hoac thieu khoa nhom.
        Ngoai le:
            KeyError khi thieu cot.
        """
        trich_dan = pd.to_numeric(df[cot_trich_dan], errors="coerce").astype("float64")
        tb_nhom = df.assign(_c=trich_dan).groupby(list(cot_nhom))["_c"].transform("mean")
        return (trich_dan / tb_nhom).where(tb_nhom > 0)

    @staticmethod
    def tinh_jcr_ratio(
        df: pd.DataFrame,
        cot_trich_dan: str = "cited_by_count",
        cot_trich_dan_2y: str = "citations_per_doc_2y",
    ) -> pd.Series:
        """Tinh JCR_Ratio = trich dan bai / Citations per Doc (2 nam) cua tap chi.

        Tham so:
            df: Bang chua hai cot trich dan.
            cot_trich_dan: Ten cot trich dan tich luy cua bai.
            cot_trich_dan_2y: Ten cot trich dan trung binh 2 nam cua tap chi.
        Tra ve:
            Series JCR_Ratio; NaN khi mau so <= 0 hoac thieu.
        Ngoai le:
            KeyError khi thieu cot.
        """
        c_bai = pd.to_numeric(df[cot_trich_dan], errors="coerce").astype("float64")
        c_2y = pd.to_numeric(df[cot_trich_dan_2y], errors="coerce").astype("float64")
        return (c_bai / c_2y).where(c_2y > 0)

    @staticmethod
    def gan_phan_vi_sjr(
        df: pd.DataFrame, so_bin: int, cot_sjr: str = "sjr_score", cot_nam: str = "year"
    ) -> pd.Series:
        """Gan nhan phan vi SJR theo hang phan tram trong tung nam.

        Tham so:
            df: Bang chua cot diem SJR va cot nam.
            so_bin: So phan vi q (>= 1).
            cot_sjr: Ten cot diem SJR.
            cot_nam: Ten cot nam.
        Tra ve:
            Series nhan "SJR_1".."SJR_q" hoac "No_SJR".
        Ngoai le:
            CauHinhKhongHopLeError khi so_bin < 1.
        """
        so_bin = int(so_bin)
        if so_bin < 1:
            raise CauHinhKhongHopLeError("so_phan_vi_sjr phai >= 1.")

        sjr = pd.to_numeric(df[cot_sjr], errors="coerce").astype("float64").to_numpy()
        nam_arr = pd.to_numeric(df[cot_nam], errors="coerce").astype("float64").to_numpy()
        nhan_bin = np.full(len(df), "No_SJR", dtype=object)
        hop_le = np.isfinite(sjr) & np.isfinite(nam_arr)

        for nam in np.unique(nam_arr[hop_le]):
            vi_tri = np.flatnonzero(hop_le & (nam_arr == nam))
            diem = sjr[vi_tri]
            if np.unique(diem).size < 2:
                nhan_bin[vi_tri] = "SJR_1"
                continue
            hang = pd.Series(diem).rank(method="average", pct=True).to_numpy()
            chi_so = np.clip(np.ceil(hang * so_bin - 1e-9), 1, so_bin).astype(int)
            nhan_bin[vi_tri] = [f"SJR_{so}" for so in chi_so]
        return pd.Series(nhan_bin, index=df.index, dtype="object")

    @staticmethod
    def phan_ra_tang(
        df: pd.DataFrame,
        cot_tang: list[str],
        cot_quoc_te: str = "_intl_bool",
        cot_fwci: str = "FWCI",
    ) -> dict[str, float]:
        """Phan ra khu nhieu FWCI doi xung theo tang cau hinh.

        Tham so:
            df: Bang bai hop le co cot_tang, cot_quoc_te va cot_fwci.
            cot_tang: Danh sach cot tao tich tang (vd. nhom_phan_hang, sjr_bin, topic).
            cot_quoc_te: Ten cot bool nhom quoc te.
            cot_fwci: Ten cot FWCI.
        Tra ve:
            Dict gom lift_raw_pct, lift_adjusted_pct va ty_trong_mac_tap_chi_pct.
        Ngoai le:
            KeyError khi thieu cot.
        """
        kq: dict[str, float] = {
            "lift_raw_pct": _NAN,
            "lift_adjusted_pct": _NAN,
            "ty_trong_mac_tap_chi_pct": _NAN,
        }
        fwci = pd.to_numeric(df[cot_fwci], errors="coerce").astype("float64").to_numpy()
        huu_han = np.isfinite(fwci)
        bang = df.loc[huu_han]
        if bang.empty:
            return kq

        fwci = fwci[huu_han]
        la_qt = bang[cot_quoc_te].to_numpy(dtype=bool)
        if cot_tang:
            khoa = bang[list(cot_tang)].astype("object")
            khoa = khoa.where(khoa.notna(), "<NA>")
            ma_tang = khoa.groupby(list(cot_tang), sort=False).ngroup().to_numpy(dtype=np.int64)
            so_tang = int(ma_tang.max()) + 1
        else:
            ma_tang = np.zeros(len(bang), dtype=np.int64)
            so_tang = 1

        ma_o = ma_tang * 2 + la_qt.astype(np.int64)
        dem = np.bincount(ma_o, minlength=2 * so_tang).astype(float)
        tong = np.bincount(ma_o, weights=fwci, minlength=2 * so_tang)
        dem_d, tong_d = dem[0::2], tong[0::2]
        dem_i, tong_i = dem[1::2], tong[1::2]

        n_d, n_i = float(dem_d.sum()), float(dem_i.sum())
        if n_d > 0 and n_i > 0:
            kq["lift_raw_pct"] = BoPhanTich._lift_pct(tong_i.sum() / n_i, tong_d.sum() / n_d)

        vung_chung = (dem_d >= 1) & (dem_i >= 1)
        if not vung_chung.any():
            return kq

        nd_c, qt_c = dem_d[vung_chung], dem_i[vung_chung]
        m_d = tong_d[vung_chung] / nd_c
        m_i = tong_i[vung_chung] / qt_c
        w_d, w_i = nd_c / nd_c.sum(), qt_c / qt_c.sum()
        w_chuan = (w_d + w_i) / 2.0

        tb_d_c, tb_i_c = float(w_d @ m_d), float(w_i @ m_i)
        tb_d_chuan, tb_i_chuan = float(w_chuan @ m_d), float(w_chuan @ m_i)
        kq["lift_adjusted_pct"] = BoPhanTich._lift_pct(tb_i_chuan, tb_d_chuan)

        chenh = tb_i_c - tb_d_c
        co_cau = chenh - (tb_i_chuan - tb_d_chuan)
        if abs(chenh) > 1e-12:
            kq["ty_trong_mac_tap_chi_pct"] = co_cau / chenh * 100.0
        return kq

    def tinh_fwci_va_jcr(self) -> pd.DataFrame:
        """Tinh FWCI theo (primary_topic_id, year), JCR_Ratio va phan vi sjr_bin.

        Tham so:
            Khong.
        Tra ve:
            Bang moi bo sung cac cot FWCI, JCR_Ratio va sjr_bin.
        Ngoai le:
            CauHinhKhongHopLeError khi so_phan_vi_sjr < 1.
        """
        bang = self._df_works.copy()
        bang["FWCI"] = self.tinh_fwci_theo_nhom(bang)
        bang["JCR_Ratio"] = self.tinh_jcr_ratio(bang)
        bang["sjr_bin"] = self.gan_phan_vi_sjr(bang, self._cau_hinh.so_phan_vi_sjr)
        self._df_chi_so = bang
        return bang.copy()

    def _lay_df_chi_so(self) -> pd.DataFrame:
        if self._df_chi_so is None:
            self.tinh_fwci_va_jcr()
        assert self._df_chi_so is not None
        return self._df_chi_so

    def _tinh_dong_b1(self, bang_pham_vi: pd.DataFrame, ten_pham_vi: str) -> dict[str, Any]:
        so_chu_so = self._cau_hinh.so_chu_so_thap_phan
        lam_tron = self._lam_tron
        cot_tang = list(self._cau_hinh.cot_phan_tang)

        bang_hop_le = self._loc_bai_hop_le(bang_pham_vi)
        nd = bang_hop_le.loc[~bang_hop_le["_intl_bool"]]
        qt = bang_hop_le.loc[bang_hop_le["_intl_bool"]]
        phan_ra = self.phan_ra_tang(bang_hop_le, cot_tang)

        jcr_nd = nd["JCR_Ratio"].dropna()
        jcr_qt = qt["JCR_Ratio"].dropna()
        return {
            "pham_vi": ten_pham_vi,
            "so_bai": int(len(bang_hop_le)),
            "fwci_domestic_mean": lam_tron(_NAN if nd.empty else nd["FWCI"].mean(), so_chu_so),
            "fwci_intl_mean": lam_tron(_NAN if qt.empty else qt["FWCI"].mean(), so_chu_so),
            "fwci_domestic_median": lam_tron(_NAN if nd.empty else nd["FWCI"].median(), so_chu_so),
            "fwci_intl_median": lam_tron(_NAN if qt.empty else qt["FWCI"].median(), so_chu_so),
            "lift_raw_pct": lam_tron(phan_ra["lift_raw_pct"], so_chu_so),
            "lift_adjusted_pct": lam_tron(phan_ra["lift_adjusted_pct"], so_chu_so),
            "ty_trong_mac_tap_chi_pct": lam_tron(phan_ra["ty_trong_mac_tap_chi_pct"], so_chu_so),
            "jcr_ratio_domestic": lam_tron(_NAN if jcr_nd.empty else jcr_nd.median(), so_chu_so),
            "jcr_ratio_intl": lam_tron(_NAN if jcr_qt.empty else jcr_qt.median(), so_chu_so),
        }

    def _cac_giai_doan_cho_b1(self, bang_chi_so: pd.DataFrame) -> list[tuple[pd.DataFrame, str]]:
        nhan_gd = bang_chi_so["giai_doan"].astype(str)
        nhan_co = set(bang_chi_so["giai_doan"].dropna().astype(str).unique())

        cac_gd: list[tuple[pd.DataFrame, str]] = []
        for ten, (nam_dau, nam_cuoi) in self._cau_hinh.giai_doan.items():
            khop = {f"{nam_dau}-{nam_cuoi}", str(ten)} & nhan_co
            if khop:
                ma_ky = f"ky_{ten}_{nam_dau}_{nam_cuoi}"
                cac_gd.append((bang_chi_so.loc[nhan_gd.isin(khop)], ma_ky))
        if cac_gd:
            return cac_gd

        nam_min = bang_chi_so.groupby("giai_doan", dropna=True)["year"].min()
        for nhan in nam_min.sort_values().index:
            chuoi = str(nhan)
            ma = f"giai_doan_{chuoi.replace('-', '_').replace(' ', '_')}"
            cac_gd.append((bang_chi_so.loc[nhan_gd == chuoi], ma))
        return cac_gd

    def phan_ra_khu_nhieu(self) -> pd.DataFrame:
        """Phan ra khu nhieu FWCI theo tang cau hinh de xuat bang b1.

        Tham so:
            Khong.
        Tra ve:
            Bang b1 gom 11 cot chuan (toan giai doan, doi chung bo nam cuoi va tung ky).
        Ngoai le:
            LoiDuLieu khi bang du lieu rong.
        """
        bang_chi_so = self._lay_df_chi_so()
        nam_dau = int(bang_chi_so["year"].min())
        nam_cuoi = int(bang_chi_so["year"].max())

        cac_dong = [self._tinh_dong_b1(bang_chi_so, f"toan_giai_doan_{nam_dau}_{nam_cuoi}")]
        if self._cau_hinh.loai_nam_cuoi and nam_cuoi > nam_dau:
            bang_bo = bang_chi_so.loc[bang_chi_so["year"] < nam_cuoi]
            cac_dong.append(self._tinh_dong_b1(bang_bo, f"doi_chung_bo_{nam_cuoi}"))
        for bang_gd, ma_pv in self._cac_giai_doan_cho_b1(bang_chi_so):
            cac_dong.append(self._tinh_dong_b1(bang_gd, ma_pv))

        bang_b1 = pd.DataFrame(cac_dong)
        self._bang_ket_qua["b1"] = bang_b1
        return bang_b1

    def bang_quartile_topic(self) -> pd.DataFrame:
        """Tong hop FWCI va JCR_Ratio theo tung cap (quartile, primary_topic_name) -> b2.

        Tham so:
            Khong.
        Tra ve:
            Bang b2 gom 8 cot chuan theo tung cap quartile x chu de.
        Ngoai le:
            LoiDuLieu khi bang du lieu rong.
        """
        bang_chi_so = self._lay_df_chi_so()
        cac_q = self._cau_hinh.nhom_quartile
        so_chu_so = self._cau_hinh.so_chu_so_thap_phan
        lam_tron = self._lam_tron
        cac_cot_b2 = [
            "quartile", "primary_topic_name", "so_bai_domestic", "so_bai_intl",
            "fwci_domestic_median", "fwci_intl_median", "lift_pct", "jcr_ratio_median",
        ]

        thuoc_q = bang_chi_so["quartile"].isin(cac_q).to_numpy(dtype=bool)
        bang_hop_le = self._loc_bai_hop_le(bang_chi_so.loc[thuoc_q])
        if bang_hop_le.empty:
            bang_b2 = pd.DataFrame(columns=cac_cot_b2)
            self._bang_ket_qua["b2"] = bang_b2
            return bang_b2

        cot_o = ["quartile", "primary_topic_name"]
        tk = (
            bang_hop_le.groupby([*cot_o, "_intl_bool"])["FWCI"]
            .agg(["count", "median", "mean"])
            .unstack("_intl_bool")
        )
        jcr_o = bang_hop_le.groupby(cot_o)["JCR_Ratio"].median()

        def _lay(row: pd.Series, stat: str, qt_flag: bool) -> float:
            khoa = (stat, qt_flag)
            return float(row[khoa]) if khoa in row and not pd.isna(row[khoa]) else _NAN

        cac_dong = []
        for q in cac_q:
            for chu_de in sorted(bang_hop_le["primary_topic_name"].dropna().unique()):
                if (q, chu_de) not in tk.index:
                    continue
                row = tk.loc[(q, chu_de)]
                n_d, n_i = _lay(row, "count", False), _lay(row, "count", True)
                lift = self._lift_pct(_lay(row, "mean", True), _lay(row, "mean", False))
                cac_dong.append({
                    "quartile": q,
                    "primary_topic_name": chu_de,
                    "so_bai_domestic": int(n_d) if np.isfinite(n_d) else 0,
                    "so_bai_intl": int(n_i) if np.isfinite(n_i) else 0,
                    "fwci_domestic_median": lam_tron(_lay(row, "median", False), so_chu_so),
                    "fwci_intl_median": lam_tron(_lay(row, "median", True), so_chu_so),
                    "lift_pct": lam_tron(lift, so_chu_so),
                    "jcr_ratio_median": lam_tron(jcr_o.get((q, chu_de), _NAN), so_chu_so),
                })

        bang_b2 = pd.DataFrame(cac_dong, columns=cac_cot_b2)
        self._bang_ket_qua["b2"] = bang_b2
        return bang_b2

    def bang_quoc_gia(self) -> pd.DataFrame:
        """Tong hop chi so theo quoc gia (loc nguong san so_bai_toi_thieu) -> b3.

        Tham so:
            Khong.
        Tra ve:
            Bang b3 gom 16 cot chuan cho cac quoc gia dat nguong bai toi thieu.
        Ngoai le:
            LoiDuLieu khi thieu hoac rong df_country.
        """
        if self._df_country is None or self._df_country.empty:
            raise LoiDuLieu("Can bang work_country_sach khong rong de tinh bang quoc gia.")

        cot_can = list(dict.fromkeys([
            "work_id", "primary_topic_id", "sjr_score", "nhom_phan_hang",
            "country_count_k", "is_intl_collab", "FWCI", "JCR_Ratio", "sjr_bin",
            *self._cau_hinh.cot_phan_tang,
        ]))
        bang_qg = self._df_country[["work_id", "country_code", "weight"]].merge(
            self._lay_df_chi_so()[cot_can], on="work_id", how="left", validate="many_to_one"
        )

        san_luong = bang_qg.groupby("country_code")["weight"].sum()
        nuoc_dat = san_luong.loc[san_luong >= self._cau_hinh.so_bai_toi_thieu].sort_values(
            ascending=False
        )
        bang_dat = bang_qg.loc[bang_qg["country_code"].isin(nuoc_dat.index)].copy()
        bang_dat["_sjr_num"] = pd.to_numeric(bang_dat["sjr_score"], errors="coerce")
        bang_dat["_intl_b"] = bang_dat["is_intl_collab"].astype("boolean")

        cac_nhom = self._cau_hinh.nhom_phan_hang
        cot_tang = list(self._cau_hinh.cot_phan_tang)
        so_chu_so = self._cau_hinh.so_chu_so_thap_phan
        lam_tron = self._lam_tron

        ty_le_kenh = (
            pd.crosstab(bang_dat["country_code"], bang_dat["nhom_phan_hang"], normalize="index")
            * 100.0
        ).reindex(index=nuoc_dat.index, columns=cac_nhom, fill_value=0.0)
        ty_le_qt = bang_dat.dropna(subset=["_intl_b"]).groupby("country_code")["_intl_b"].mean()
        ty_le_qt = ty_le_qt * 100.0

        sjr_gr = bang_dat.groupby("country_code")["_sjr_num"]
        sjr_med = sjr_gr.median()
        sjr_iqr = sjr_gr.quantile(0.75) - sjr_gr.quantile(0.25)

        bang_hl = self._loc_bai_hop_le(bang_dat)
        fwci_qg = bang_hl.groupby(["country_code", "_intl_bool"])["FWCI"].mean().unstack(
            "_intl_bool"
        )
        phan_ra_qg = {
            ma: self.phan_ra_tang(nhom_df, cot_tang)
            for ma, nhom_df in bang_hl.groupby("country_code", sort=False)
        }

        cac_dong = []
        for ma, sl in nuoc_dat.items():
            dong: dict[str, Any] = {
                "country_code": str(ma),
                "weighted_papers": lam_tron(float(sl), so_chu_so),
                "intl_collab_pct": lam_tron(ty_le_qt.get(ma, _NAN), so_chu_so),
            }
            for nhom in cac_nhom:
                dong[f"{nhom}_pct"] = lam_tron(ty_le_kenh.loc[ma, nhom], so_chu_so)
            pr = phan_ra_qg.get(ma, {})
            co_fwci = ma in fwci_qg.index
            f_d = fwci_qg.loc[ma, False] if co_fwci and False in fwci_qg.columns else _NAN
            f_i = fwci_qg.loc[ma, True] if co_fwci and True in fwci_qg.columns else _NAN
            dong.update({
                "sjr_median": lam_tron(sjr_med.get(ma, _NAN), so_chu_so),
                "sjr_iqr": lam_tron(sjr_iqr.get(ma, _NAN), so_chu_so),
                "fwci_domestic": lam_tron(f_d, so_chu_so),
                "fwci_intl": lam_tron(f_i, so_chu_so),
                "fwci_lift_raw_pct": lam_tron(pr.get("lift_raw_pct", _NAN), so_chu_so),
                "fwci_lift_adjusted_pct": lam_tron(pr.get("lift_adjusted_pct", _NAN), so_chu_so),
            })
            cac_dong.append(dong)

        cac_cot_b3 = [
            "country_code", "weighted_papers", "intl_collab_pct",
            *[f"{nhom}_pct" for nhom in cac_nhom],
            "sjr_median", "sjr_iqr", "fwci_domestic", "fwci_intl",
            "fwci_lift_raw_pct", "fwci_lift_adjusted_pct",
        ]
        bang_b3 = pd.DataFrame(cac_dong, columns=cac_cot_b3)
        self._bang_ket_qua["b3"] = bang_b3
        return bang_b3

    def bang_xu_huong_nam(self) -> pd.DataFrame:
        """Tong hop xu huong cac nhom kenh va hop tac quoc te theo tung nam -> b4.

        Tham so:
            Khong.
        Tra ve:
            Bang b4_xu_huong_7nhom_nam theo tung nam xuat ban.
        Ngoai le:
            LoiDuLieu khi bang du lieu rong.
        """
        so_chu_so = self._cau_hinh.so_chu_so_thap_phan
        lam_tron = self._lam_tron
        cac_nhom = self._cau_hinh.nhom_phan_hang
        bang = self._lay_df_chi_so().copy()
        bang["_intl_b"] = bang["is_intl_collab"].astype("boolean")

        tong_nam = bang.groupby("year")["work_id"].count()
        ty_le_kenh = (
            pd.crosstab(bang["year"], bang["nhom_phan_hang"], normalize="index") * 100.0
        ).reindex(index=tong_nam.index, columns=cac_nhom, fill_value=0.0)
        gd_nam = bang.groupby("year")["giai_doan"].first()
        fwci_med = bang.groupby("year")["FWCI"].median()

        co_qg = bang.loc[self._mat_na_co_quoc_gia(bang)].dropna(subset=["_intl_b"])
        ty_le_qt = co_qg.groupby("year")["_intl_b"].mean() * 100.0

        anh_xa_gd = {
            str(ten): f"{dau}-{cuoi}" for ten, (dau, cuoi) in self._cau_hinh.giai_doan.items()
        }
        cac_dong = []
        for nam in sorted(tong_nam.index):
            gd_goc = str(gd_nam.loc[nam])
            dong: dict[str, Any] = {
                "year": int(nam),
                "giai_doan": anh_xa_gd.get(gd_goc, gd_goc),
                "total_works": int(tong_nam.loc[nam]),
                "intl_collab_pct": lam_tron(ty_le_qt.get(nam, _NAN), so_chu_so),
            }
            for nhom in cac_nhom:
                dong[f"{nhom}_pct"] = lam_tron(ty_le_kenh.loc[nam, nhom], so_chu_so)
            dong["fwci_median"] = lam_tron(fwci_med.loc[nam], so_chu_so)
            cac_dong.append(dong)

        bang_b4 = pd.DataFrame(cac_dong)
        self._bang_ket_qua["b4"] = bang_b4
        return bang_b4

    def tong_hop_theo(self, theo: list[str] | str) -> pd.DataFrame:
        """Tong hop thong ke mo ta (so bai, trich dan, FWCI, hop tac quoc te) theo cot nhom.

        Tham so:
            theo: Ten cot hoac danh sach ten cot dung de gom nhom.
        Tra ve:
            Bang moi gom cac cot nhom va cac chi so thong ke mo ta.
        Ngoai le:
            ThieuCotError khi thieu cot trong theo; LoiDuLieu khi theo rong.
        """
        so_chu_so = self._cau_hinh.so_chu_so_thap_phan
        ds_cot = [theo] if isinstance(theo, str) else theo
        cot_nhom = list(dict.fromkeys(ds_cot))
        if not cot_nhom:
            raise LoiDuLieu("Danh sach cot nhom `theo` khong duoc rong.")

        bang = self._lay_df_chi_so().copy()
        BoNapDuLieu.kiem_tra_cot_bat_buoc(bang, cot_nhom)
        la_qt = bang["is_intl_collab"].astype("boolean")
        bang["_intl_hl"] = la_qt.where(self._mat_na_co_quoc_gia(bang), pd.NA)

        def _ty_le_qt(s: pd.Series) -> float:
            return float(s.dropna().mean() * 100.0) if s.notna().any() else _NAN

        kq = (
            bang.groupby(cot_nhom, dropna=False, observed=True)
            .agg(
                so_bai=("work_id", "count"),
                cited_mean=("cited_by_count", "mean"),
                cited_median=("cited_by_count", "median"),
                fwci_mean=("FWCI", "mean"),
                fwci_median=("FWCI", "median"),
                intl_collab_pct=("_intl_hl", _ty_le_qt),
            )
            .reset_index()
        )
        for cot in ("cited_mean", "cited_median", "fwci_mean", "fwci_median", "intl_collab_pct"):
            kq[cot] = kq[cot].round(so_chu_so)
        return kq

    @staticmethod
    def tom_tat_tu_b1(
        b1: pd.DataFrame, cau_hinh: CauHinh | None = None
    ) -> dict[str, object]:
        """Rut trich tu dien so lieu cot loi tu bang b1 cho tom_tat.json.

        Tham so:
            b1: Bang b1_khu_nhieu_fwci.
            cau_hinh: Doi tuong CauHinh tuy chon lay so chu so lam tron.
        Tra ve:
            Dict cac con so ket qua chinh.
        Ngoai le:
            LoiDuLieu khi b1 rong/thieu so_bai; ThieuCotError khi thieu cot bat buoc.
        """
        cot_can = (
            "pham_vi", "so_bai", "fwci_domestic_mean", "fwci_intl_mean",
            "lift_raw_pct", "lift_adjusted_pct", "ty_trong_mac_tap_chi_pct",
            "jcr_ratio_domestic", "jcr_ratio_intl",
        )
        BoNapDuLieu.kiem_tra_bang(b1, cot_can)
        ch = cau_hinh if cau_hinh is not None else CauHinh.mac_dinh()
        so_tp, so_pct = ch.so_chu_so_thap_phan, ch.so_chu_so_phan_tram
        lam_tron = BoPhanTich._lam_tron

        dong0 = b1.iloc[0]
        if pd.isna(dong0["so_bai"]):
            raise LoiDuLieu("Cot 'so_bai' trong bang b1 khong duoc thieu (NaN).")

        tom_tat: dict[str, object] = {
            "so_bai": int(dong0["so_bai"]),
            "so_bai_co_quoc_gia": int(dong0["so_bai"]),
            "fwci_noi_dia_trung_binh": lam_tron(dong0["fwci_domestic_mean"], so_tp, True),
            "fwci_quoc_te_trung_binh": lam_tron(dong0["fwci_intl_mean"], so_tp, True),
            "muc_vuot_troi_tho_pct": lam_tron(dong0["lift_raw_pct"], so_pct, True),
            "muc_vuot_troi_sau_khu_nhieu_pct": lam_tron(dong0["lift_adjusted_pct"], so_pct, True),
            "ty_trong_mac_tap_chi_pct": lam_tron(dong0["ty_trong_mac_tap_chi_pct"], so_pct, True),
            "jcr_ratio_noi_dia_trung_vi": lam_tron(dong0["jcr_ratio_domestic"], so_tp, True),
            "jcr_ratio_quoc_te_trung_vi": lam_tron(dong0["jcr_ratio_intl"], so_tp, True),
        }

        bang_dc = b1.loc[b1["pham_vi"].astype(str).str.startswith("doi_chung_bo_")]
        if not bang_dc.empty and not pd.isna(bang_dc.iloc[0]["lift_adjusted_pct"]):
            tom_tat["muc_vuot_troi_sau_khu_nhieu_bo_nam_cuoi_pct"] = round(
                float(bang_dc.iloc[0]["lift_adjusted_pct"]), so_pct
            )
        return tom_tat

    def tra_loi_cau_hoi(self) -> dict[str, object]:
        """Rut trich tu dien so lieu cot loi tra loi truc tiep cau hoi phan tich.

        Tham so:
            Khong.
        Tra ve:
            Dict cac chi so chinh phuc vu tom_tat.json va bao cao.
        Ngoai le:
            LoiDuLieu khi khong du du lieu.
        """
        bang_b1 = self._bang_ket_qua.get("b1")
        if bang_b1 is None:
            bang_b1 = self.phan_ra_khu_nhieu()
        return self.tom_tat_tu_b1(bang_b1, self._cau_hinh)

    def chay_tat_ca(self) -> tuple[dict[str, pd.DataFrame], dict[str, object]]:
        """Tinh du 4 bang ket qua b1..b4 va tu dien tra loi cau hoi.

        Tham so:
            Khong.
        Tra ve:
            Bo (dict 4 bang b1..b4, dict ket_qua_chinh).
        Ngoai le:
            LoiDuLieu khi du lieu khong hop le.
        """
        self.phan_ra_khu_nhieu()
        self.bang_quartile_topic()
        self.bang_quoc_gia()
        self.bang_xu_huong_nam()
        return dict(self._bang_ket_qua), self.tra_loi_cau_hoi()

    def __len__(self) -> int:
        """Tra ve tong so bai bao dang phan tich.

        Tham so:
            Khong.
        Tra ve:
            So dong cua bang works_sach.
        Ngoai le:
            Khong.
        """
        return len(self._df_works)

    def __getitem__(self, ten_bang: str) -> pd.DataFrame:
        """Truy xuat nhanh bang ket qua da tinh theo khoa ('b1'..'b4').

        Tham so:
            ten_bang: Ma bang ket qua can lay ('b1'..'b4').
        Tra ve:
            Bang pandas tuong ung voi ten_bang.
        Ngoai le:
            KhongTimThayBangError khi ma bang chua ton tai.
        """
        if ten_bang not in self._bang_ket_qua:
            raise KhongTimThayBangError(
                f"Khong tim thay bang '{ten_bang}' (co: {list(self._bang_ket_qua)})."
            )
        return self._bang_ket_qua[ten_bang]

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien bo phan tich.

        Tham so:
            Khong.
        Tra ve:
            Chuoi tom tat so bai va danh sach ma bang da tinh.
        Ngoai le:
            Khong.
        """
        return f"BoPhanTich(so_bai={len(self._df_works)}, bang={list(self._bang_ket_qua)})"


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Ham vo mong tong hop so lieu theo cac cot duoc chi dinh tu works_sach.

    Tham so:
        df: Bang du lieu sach da hop nhat hai nguon (works_sach).
        theo: Danh sach ten cot dung de gom nhom.
    Tra ve:
        Bang moi, moi dong la mot nhom, kem cac cot thong ke mo ta.
    Ngoai le:
        LoiDuLieu khi bang rong; ThieuCotError khi thieu cot bat buoc hoac cot trong theo.
    """
    return BoPhanTich(df, None).tong_hop_theo(theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Ham vo mong tra loi cau hoi phan tich chinh tu bang works_sach da hop nhat.

    Tham so:
        df: Bang du lieu sach da hop nhat hai nguon (works_sach).
    Tra ve:
        Dict cac con so ket qua chinh cho tom_tat.json va bao cao.
    Ngoai le:
        LoiDuLieu khi bang rong; ThieuCotError khi thieu cot bat buoc.
    """
    return BoPhanTich(df, None).tra_loi_cau_hoi()
