"""Mo-dun phan tich: FWCI, JCR_Ratio, phan vi SJR, phan ra khu nhieu tang va 4 bang b1..b4.

Dinh nghia chi so (can chep nguyen van sang tu_dien_du_lieu.md va bao cao):

    FWCI_j      = c_j / mean(c | primary_topic_id, year)
                  NaN khi mau so <= 0 (ca nhom 0 trich dan) hoac thieu khoa nhom.
    JCR_Ratio_j = c_j / citations_per_doc_2y(tap chi, year)
                  NaN khi mau so <= 0 hoac thieu. Tu so la trich dan TICH LUY, mau so la
                  cua so 2 nam -> chi so KHONG chuan hoa theo tuoi bai; chi so sanh trong cung nam.
    sjr_bin_j   = "SJR_b", b = ceil(q * hang_phan_tram(sjr_j | year)), b thuoc 1..q.
                  Gia tri trung nhau luon cung mot bin; "SJR_q" luon la nhom cao nhat moi nam.
                  "No_SJR" khi thieu diem SJR.

Phan ra khu nhieu (chuan hoa truc tiep + phan ra Kitagawa hai nhan to, chinh xac, khong du):
    Tang s theo cot_phan_tang; d = noi dia (k = 1), i = quoc te (k >= 2).
    Vung chung C = {s : n_d,s >= n_min va n_i,s >= n_min}.
    Tren C: w_d,s = n_d,s / N_d ; w_i,s = n_i,s / N_i ; M_d = sum w_d m_d ; M_i = sum w_i m_i.
    Co cau chuan w*_s: "doi_xung" = (w_d + w_i) / 2 (mac dinh), "quoc_te" = w_i, "noi_dia" = w_d.
    lift_raw_pct            = (M_i / M_d - 1) * 100 tren TOAN mau hop le.
    lift_raw_vung_chung_pct = (M_i / M_d - 1) * 100 tren C.
    lift_adjusted_pct       = (sum w* m_i / sum w* m_d - 1) * 100 tren C.
    Chenh tuyet doi D = M_i - M_d = [thanh phan trong tang] + [thanh phan co cau],
        trong tang = sum w* (m_i - m_d) ; co cau = D - trong tang.
    ty_trong_mac_tap_chi_pct = co cau / D * 100 (tren thang FWCI tuyet doi, cung mot mau C).

Dong chay du lieu trong lop BoPhanTich:
    works_sach --tinh_fwci_va_jcr--> bang chi so (them FWCI, JCR_Ratio, sjr_bin)
        --phan_ra_khu_nhieu-->  b1 (toan mau, doi chung bo nam cuoi, tung giai doan)
        --bang_quartile_topic--> b2 (quartile x chu de)
        --bang_quoc_gia-->       b3 (ghep them work_country_sach, trong so 1/k)
        --bang_xu_huong_nam-->   b4 (theo tung nam)
    chay_tat_ca() goi lan luot 4 buoc tren roi rut tom_tat tu b1.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import BoNapDuLieu, CauHinhKhongHopLeError, KhongTimThayBangError, LoiDuLieu

# Gia tri du phong CHI dung khi CauHinh chua khai bao khoa tuong ung.
# Theo nguyen tac chong hardcode, can bo sung 5 khoa nay vao cau_hinh.yaml va CauHinh.
_MAC_DINH_THAM_SO: dict[str, Any] = {
    "so_bai_toi_thieu_tang": 1,
    "chuan_phan_ra": "doi_xung",
    "so_lan_bootstrap": 1000,
    "muc_tin_cay": 0.95,
    "seed": 20262,
}
_CHUAN_HOP_LE = ("doi_xung", "quoc_te", "noi_dia")
_KHOA_PHAN_RA = (
    "so_bai_domestic",
    "so_bai_intl",
    "lift_raw_pct",
    "so_tang",
    "so_tang_ngoai_vung_chung",
    "so_bai_vung_chung",
    "lift_raw_vung_chung_pct",
    "lift_adjusted_pct",
    "thanh_phan_co_cau_fwci",
    "thanh_phan_trong_tang_fwci",
    "ty_trong_mac_tap_chi_pct",
)
_KHOA_KHOANG_TIN_CAY = ("lift_raw_pct", "lift_adjusted_pct", "ty_trong_mac_tap_chi_pct")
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
        CauHinhKhongHopLeError khi tham so phan ra khong hop le.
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
            df_country: Bang bai bao - quoc gia (work_country_sach) hoac None (mac dinh).
            cau_hinh: Doi tuong CauHinh tuy chon (mac dinh doc cau_hinh.yaml).
            ten_tep_works: Ten tep ngu canh cho df_works khi bao loi.
            ten_tep_country: Ten tep ngu canh cho df_country khi bao loi.
        Tra ve:
            Khong.
        Ngoai le:
            LoiDuLieu khi df_works rong; ThieuCotError khi thieu cot bat buoc;
            CauHinhKhongHopLeError khi tham so phan ra khong hop le.
        """
        # Buoc 1: dung cau hinh duoc tiem vao; neu khong co thi doc cau_hinh.yaml mac dinh.
        if cau_hinh is not None:
            self._cau_hinh = cau_hinh
        else:
            self._cau_hinh = CauHinh.mac_dinh()

        # Buoc 2: kiem tra bang bai bao ngay tu dau (bao loi som, truoc khi tinh toan).
        BoNapDuLieu.kiem_tra_bang(
            df_works,
            self._cau_hinh.cot_phan_tich_bat_buoc,
            self._cau_hinh.cot_phan_tich_khong_toan_null,
            ten_tep=ten_tep_works,
        )
        self._df_works = df_works.copy()

        # Buoc 3: bang bai bao - quoc gia la tuy chon (chi can cho bang b3).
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

        # Buoc 4: kiem tra 5 tham so phan ra, roi khoi tao bo nho dem ket qua.
        self._kiem_tra_tham_so_phan_ra()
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

    # ================================================================= THAM SO
    def _tham_so(self, ten: str) -> Any:
        """Doc tham so phan ra tu CauHinh, du phong bang _MAC_DINH_THAM_SO.

        Tham so:
            ten: Ten khoa tham so (vd. "so_lan_bootstrap").
        Tra ve:
            Gia tri tham so.
        Ngoai le:
            KeyError khi ten khong co trong _MAC_DINH_THAM_SO.
        """
        gia_tri_du_phong = _MAC_DINH_THAM_SO[ten]
        return getattr(self._cau_hinh, ten, gia_tri_du_phong)

    @staticmethod
    def _la_so_nguyen_that(gia_tri: Any) -> bool:
        """Kiem tra gia tri la so nguyen that su (loai tru True/False).

        Tham so:
            gia_tri: Gia tri can kiem tra.
        Tra ve:
            True khi la int hoac numpy integer va khong phai bool.
        Ngoai le:
            Khong.
        """
        # bool la lop con cua int trong Python, nen phai loai rieng.
        if isinstance(gia_tri, bool):
            return False
        return isinstance(gia_tri, (int, np.integer))

    def _kiem_tra_tham_so_phan_ra(self) -> None:
        """Kiem dinh 5 tham so phan ra ngay khi khoi tao.

        Tham so:
            Khong.
        Tra ve:
            Khong.
        Ngoai le:
            CauHinhKhongHopLeError khi mot tham so nam ngoai mien hop le.
        """
        so_bai_toi_thieu_tang = self._tham_so("so_bai_toi_thieu_tang")
        if not self._la_so_nguyen_that(so_bai_toi_thieu_tang) or so_bai_toi_thieu_tang < 1:
            raise CauHinhKhongHopLeError("so_bai_toi_thieu_tang phai la so nguyen >= 1.")

        chuan_phan_ra = self._tham_so("chuan_phan_ra")
        if chuan_phan_ra not in _CHUAN_HOP_LE:
            raise CauHinhKhongHopLeError(f"chuan_phan_ra phai thuoc {_CHUAN_HOP_LE}.")

        so_lan_bootstrap = self._tham_so("so_lan_bootstrap")
        if not self._la_so_nguyen_that(so_lan_bootstrap) or so_lan_bootstrap < 0:
            raise CauHinhKhongHopLeError("so_lan_bootstrap phai la so nguyen >= 0.")

        muc_tin_cay = self._tham_so("muc_tin_cay")
        muc_tin_cay_la_so = isinstance(muc_tin_cay, (int, float))
        if not muc_tin_cay_la_so or not 0.0 < float(muc_tin_cay) < 1.0:
            raise CauHinhKhongHopLeError("muc_tin_cay phai nam trong khoang (0, 1).")

        seed = self._tham_so("seed")
        if not self._la_so_nguyen_that(seed):
            raise CauHinhKhongHopLeError("seed phai la so nguyen.")

    # ============================================================ TIEN ICH SO
    @staticmethod
    def _lam_tron(gia_tri: Any, so_chu_so: int = 4, json_safe: bool = False) -> float | None:
        """Lam tron mot gia tri so, giu NaN (hoac None khi can JSON hop le).

        Tham so:
            gia_tri: Gia tri can lam tron.
            so_chu_so: So chu so thap phan.
            json_safe: True de tra None thay cho NaN.
        Tra ve:
            So thuc da lam tron, NaN hoac None.
        Ngoai le:
            Khong.
        """
        la_gia_tri_thieu = gia_tri is None or pd.isna(gia_tri)
        if la_gia_tri_thieu:
            # JSON chuan khong co NaN, nen tom_tat.json can None.
            return None if json_safe else _NAN
        return round(float(gia_tri), so_chu_so)

    @staticmethod
    def _lift_pct(tu: float, mau: float) -> float:
        """Tinh muc vuot troi phan tram (tu / mau - 1) * 100 an toan.

        Tham so:
            tu: Gia tri nhom quoc te.
            mau: Gia tri nhom noi dia (mau so).
        Tra ve:
            Muc vuot troi (%) hoac NaN khi mau <= 0 hoac khong huu han.
        Ngoai le:
            Khong.
        """
        ca_hai_huu_han = np.isfinite(tu) and np.isfinite(mau)
        if not ca_hai_huu_han or mau <= 0.0:
            # Mau so 0 hoac am thi ty le vuot troi khong co nghia.
            return _NAN
        ty_so = float(tu) / float(mau)
        return (ty_so - 1.0) * 100.0

    @staticmethod
    def _trung_binh_hoac_nan(chuoi_so: pd.Series) -> float:
        """Trung binh cua chuoi so, tra NaN khi chuoi rong.

        Tham so:
            chuoi_so: Series so thuc.
        Tra ve:
            Gia tri trung binh hoac NaN.
        Ngoai le:
            Khong.
        """
        if chuoi_so.empty:
            return _NAN
        return chuoi_so.mean()

    @staticmethod
    def _trung_vi_hoac_nan(chuoi_so: pd.Series) -> float:
        """Trung vi cua chuoi so, tra NaN khi chuoi rong.

        Tham so:
            chuoi_so: Series so thuc.
        Tra ve:
            Gia tri trung vi hoac NaN.
        Ngoai le:
            Khong.
        """
        if chuoi_so.empty:
            return _NAN
        return chuoi_so.median()

    @staticmethod
    def _mat_na_co_quoc_gia(df: pd.DataFrame) -> np.ndarray:
        """Mat na bai co it nhat mot ma quoc gia (k >= 1), an toan voi <NA>.

        Tham so:
            df: Bang co cot country_count_k.
        Tra ve:
            Mang bool cung do dai voi df.
        Ngoai le:
            KeyError khi thieu cot country_count_k.
        """
        so_quoc_gia_k = pd.to_numeric(df["country_count_k"], errors="coerce")
        # Doi <NA> thanh 0 de bai thieu quoc gia bi loai thay vi gay loi so sanh.
        so_quoc_gia_k = so_quoc_gia_k.astype("float64").fillna(0.0)
        co_quoc_gia = so_quoc_gia_k >= 1
        return co_quoc_gia.to_numpy(dtype=bool)

    @staticmethod
    def _loc_bai_hop_le(df: pd.DataFrame) -> pd.DataFrame:
        """Loc bai dua vao so sanh ND/QT va gan cot bool _intl_bool.

        Tham so:
            df: Bang chi so co cac cot country_count_k, FWCI, is_intl_collab.
        Tra ve:
            Bang moi gom bai k >= 1, FWCI khac NaN, is_intl_collab khac <NA>.
        Ngoai le:
            KeyError khi thieu cot can thiet.
        """
        co_quoc_gia = BoPhanTich._mat_na_co_quoc_gia(df)
        co_fwci = df["FWCI"].notna().to_numpy(dtype=bool)
        biet_nhom = df["is_intl_collab"].notna().to_numpy(dtype=bool)
        la_bai_hop_le = co_quoc_gia & co_fwci & biet_nhom

        bang_hop_le = df.loc[la_bai_hop_le].copy()
        # Sau khi bo <NA>, doi sang bool thuong de dung ~ va lam chi muc.
        bang_hop_le["_intl_bool"] = bang_hop_le["is_intl_collab"].astype(bool)
        return bang_hop_le

    # ===================================================== CHI SO TUNG BAI BAO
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
        # Buoc 1: ep trich dan ve float64 de chi co mot kieu "thieu" la NaN.
        trich_dan = pd.to_numeric(df[cot_trich_dan], errors="coerce").astype("float64")

        # Buoc 2: trung binh trich dan cua nhom (chu de, nam), trai lai cho tung dong.
        # list(...) la bat buoc: pandas hieu tuple la MOT khoa duy nhat.
        bang_tam = df.assign(_c=trich_dan)
        trung_binh_nhom = bang_tam.groupby(list(cot_nhom))["_c"].transform("mean")

        # Buoc 3: FWCI = trich dan / trung binh nhom.
        # Nhom toan 0 trich dan (mau so = 0) hoac thieu khoa (NaN) -> FWCI = NaN.
        fwci = trich_dan / trung_binh_nhom
        return fwci.where(trung_binh_nhom > 0)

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
            Series JCR_Ratio; NaN khi mau so <= 0 hoac thieu. Khong chuan hoa theo tuoi bai.
        Ngoai le:
            KeyError khi thieu cot.
        """
        trich_dan_bai = pd.to_numeric(df[cot_trich_dan], errors="coerce").astype("float64")
        trich_dan_tap_chi_2y = pd.to_numeric(df[cot_trich_dan_2y], errors="coerce").astype(
            "float64"
        )
        jcr_ratio = trich_dan_bai / trich_dan_tap_chi_2y
        return jcr_ratio.where(trich_dan_tap_chi_2y > 0)

    @staticmethod
    def _nhan_bin_cho_mot_nam(diem_sjr_cua_nam: np.ndarray, so_bin: int) -> list[str]:
        """Gan nhan SJR_1..SJR_q cho cac bai trong cung mot nam.

        Tham so:
            diem_sjr_cua_nam: Mang diem SJR (khong NaN) cua mot nam.
            so_bin: So phan vi q.
        Tra ve:
            Danh sach nhan "SJR_b" theo dung thu tu dau vao.
        Ngoai le:
            Khong.
        """
        # Hang phan tram trung binh: cac bai cung diem SJR nhan cung hang -> cung bin.
        hang_phan_tram = pd.Series(diem_sjr_cua_nam).rank(method="average", pct=True).to_numpy()
        # b = ceil(q * hang); tru 1e-9 de sai so dau phay dong khong day bai sang bin tren.
        chi_so_bin = np.ceil(hang_phan_tram * so_bin - 1e-9)
        chi_so_bin = np.clip(chi_so_bin, 1, so_bin).astype(int)
        return [f"SJR_{so}" for so in chi_so_bin]

    @staticmethod
    def gan_phan_vi_sjr(
        df: pd.DataFrame, so_bin: int, cot_sjr: str = "sjr_score", cot_nam: str = "year"
    ) -> pd.Series:
        """Gan nhan phan vi SJR theo hang phan tram trong tung nam (on dinh khi co gia tri trung).

        Tham so:
            df: Bang chua cot diem SJR va cot nam.
            so_bin: So phan vi q (>= 1).
            cot_sjr: Ten cot diem SJR.
            cot_nam: Ten cot nam.
        Tra ve:
            Series nhan "SJR_1".."SJR_q" hoac "No_SJR"; gia tri trung xep theo hang trung binh;
            nam chi co 1 gia tri SJR duy nhat -> "SJR_1".
        Ngoai le:
            CauHinhKhongHopLeError khi so_bin < 1.
        """
        so_bin = int(so_bin)
        if so_bin < 1:
            raise CauHinhKhongHopLeError("so_phan_vi_sjr phai >= 1.")

        diem_sjr = pd.to_numeric(df[cot_sjr], errors="coerce").astype("float64").to_numpy()
        nam_xuat_ban = pd.to_numeric(df[cot_nam], errors="coerce").astype("float64").to_numpy()

        # Mac dinh moi bai la "No_SJR"; chi bai co ca diem SJR lan nam moi duoc xep bin.
        nhan_bin = np.full(len(df), "No_SJR", dtype=object)
        co_sjr_va_nam = np.isfinite(diem_sjr) & np.isfinite(nam_xuat_ban)

        # Xep hang RIENG tung nam, vi diem SJR thay doi theo nam.
        for nam in np.unique(nam_xuat_ban[co_sjr_va_nam]):
            vi_tri_cua_nam = np.flatnonzero(co_sjr_va_nam & (nam_xuat_ban == nam))
            diem_sjr_cua_nam = diem_sjr[vi_tri_cua_nam]

            # Ca nam chi co mot muc diem: khong the chia phan vi.
            if np.unique(diem_sjr_cua_nam).size < 2:
                nhan_bin[vi_tri_cua_nam] = "SJR_1"
                continue

            nhan_bin[vi_tri_cua_nam] = BoPhanTich._nhan_bin_cho_mot_nam(diem_sjr_cua_nam, so_bin)

        return pd.Series(nhan_bin, index=df.index, dtype="object")

    # ======================================================= PHAN RA KHU NHIEU
    @staticmethod
    def _ma_tang(df: pd.DataFrame, cot_tang: list[str]) -> np.ndarray:
        """Ma hoa moi to hop gia tri cot_tang thanh mot so nguyen (giu ca khoa thieu).

        Tham so:
            df: Bang chua cac cot tang.
            cot_tang: Danh sach cot tao tich tang.
        Tra ve:
            Mang int64 ma tang, cung do dai df.
        Ngoai le:
            KeyError khi thieu cot tang.
        """
        if not cot_tang:
            return np.zeros(len(df), dtype=np.int64)
        khoa_tang = df[list(cot_tang)].astype("object")
        # Thay NaN bang chuoi "<NA>" de bai thieu khoa van thanh mot tang rieng, khong bi bo.
        khoa_tang = khoa_tang.where(khoa_tang.notna(), "<NA>")
        so_thu_tu_tang = khoa_tang.groupby(list(cot_tang), sort=False).ngroup()
        return so_thu_tu_tang.to_numpy(dtype=np.int64)

    @staticmethod
    def _chon_co_cau_chuan(
        ty_trong_noi_dia: np.ndarray, ty_trong_quoc_te: np.ndarray, chuan: str
    ) -> np.ndarray:
        """Chon co cau chuan w* dung chung cho hai nhom khi chuan hoa truc tiep.

        Tham so:
            ty_trong_noi_dia: w_d theo tang.
            ty_trong_quoc_te: w_i theo tang.
            chuan: "doi_xung" | "quoc_te" | "noi_dia".
        Tra ve:
            Mang w* theo tang.
        Ngoai le:
            Khong (chuan da duoc kiem tra truoc).
        """
        if chuan == "doi_xung":
            # Trung binh hai co cau -> phan ra Kitagawa doi xung, khong con so du tuong tac.
            return (ty_trong_noi_dia + ty_trong_quoc_te) / 2.0
        if chuan == "quoc_te":
            return ty_trong_quoc_te
        return ty_trong_noi_dia

    @staticmethod
    def _phan_ra_tu_mang(
        dem_d: np.ndarray,
        tong_d: np.ndarray,
        dem_i: np.ndarray,
        tong_i: np.ndarray,
        so_bai_toi_thieu_tang: int = 1,
        chuan: str = "doi_xung",
    ) -> dict[str, float]:
        """Phan ra chenh lech FWCI tu so bai va tong FWCI cua tung tang (xem docstring mo-dun).

        Tham so:
            dem_d, tong_d: So bai va tong FWCI nhom noi dia theo tang.
            dem_i, tong_i: So bai va tong FWCI nhom quoc te theo tang.
            so_bai_toi_thieu_tang: So bai toi thieu moi nhom de tang vao vung chung.
            chuan: Co cau chuan "doi_xung" | "quoc_te" | "noi_dia".
        Tra ve:
            Dict 11 khoa _KHOA_PHAN_RA; gia tri NaN khi khong xac dinh.
        Ngoai le:
            CauHinhKhongHopLeError khi chuan khong hop le.
        """
        if chuan not in _CHUAN_HOP_LE:
            raise CauHinhKhongHopLeError(f"chuan_phan_ra phai thuoc {_CHUAN_HOP_LE}.")

        so_bai_noi_dia_theo_tang = np.asarray(dem_d, float)
        tong_fwci_noi_dia_theo_tang = np.asarray(tong_d, float)
        so_bai_quoc_te_theo_tang = np.asarray(dem_i, float)
        tong_fwci_quoc_te_theo_tang = np.asarray(tong_i, float)

        ket_qua: dict[str, float] = {khoa: _NAN for khoa in _KHOA_PHAN_RA}

        # --- Buoc 1: lift tho tren TOAN mau (chua khu nhieu) ---
        tong_bai_noi_dia = float(so_bai_noi_dia_theo_tang.sum())
        tong_bai_quoc_te = float(so_bai_quoc_te_theo_tang.sum())
        ket_qua["so_bai_domestic"] = int(tong_bai_noi_dia)
        ket_qua["so_bai_intl"] = int(tong_bai_quoc_te)
        if tong_bai_noi_dia > 0 and tong_bai_quoc_te > 0:
            fwci_trung_binh_noi_dia = tong_fwci_noi_dia_theo_tang.sum() / tong_bai_noi_dia
            fwci_trung_binh_quoc_te = tong_fwci_quoc_te_theo_tang.sum() / tong_bai_quoc_te
            ket_qua["lift_raw_pct"] = BoPhanTich._lift_pct(
                fwci_trung_binh_quoc_te, fwci_trung_binh_noi_dia
            )

        # --- Buoc 2: xac dinh vung chung C (tang co du ca hai nhom) ---
        so_bai_toi_thieu = max(1, int(so_bai_toi_thieu_tang))
        so_bai_theo_tang = so_bai_noi_dia_theo_tang + so_bai_quoc_te_theo_tang
        tang_co_bai = so_bai_theo_tang > 0
        tang_trong_vung_chung = (so_bai_noi_dia_theo_tang >= so_bai_toi_thieu) & (
            so_bai_quoc_te_theo_tang >= so_bai_toi_thieu
        )
        ket_qua["so_tang"] = int(tang_co_bai.sum())
        ket_qua["so_tang_ngoai_vung_chung"] = int((tang_co_bai & ~tang_trong_vung_chung).sum())
        ket_qua["so_bai_vung_chung"] = int(so_bai_theo_tang[tang_trong_vung_chung].sum())
        if not tang_trong_vung_chung.any():
            return ket_qua

        # --- Buoc 3: FWCI trung binh va ty trong tung tang, chi tren C ---
        so_bai_noi_dia = so_bai_noi_dia_theo_tang[tang_trong_vung_chung]
        so_bai_quoc_te = so_bai_quoc_te_theo_tang[tang_trong_vung_chung]
        fwci_tang_noi_dia = tong_fwci_noi_dia_theo_tang[tang_trong_vung_chung] / so_bai_noi_dia
        fwci_tang_quoc_te = tong_fwci_quoc_te_theo_tang[tang_trong_vung_chung] / so_bai_quoc_te
        ty_trong_tang_noi_dia = so_bai_noi_dia / so_bai_noi_dia.sum()  # w_d
        ty_trong_tang_quoc_te = so_bai_quoc_te / so_bai_quoc_te.sum()  # w_i
        ty_trong_chuan = BoPhanTich._chon_co_cau_chuan(
            ty_trong_tang_noi_dia, ty_trong_tang_quoc_te, chuan
        )  # w*

        # --- Buoc 4: trung binh co trong so (toan tu @ = tong cac tich w * m) ---
        fwci_noi_dia_vung_chung = float(ty_trong_tang_noi_dia @ fwci_tang_noi_dia)  # M_d
        fwci_quoc_te_vung_chung = float(ty_trong_tang_quoc_te @ fwci_tang_quoc_te)  # M_i
        fwci_noi_dia_chuan_hoa = float(ty_trong_chuan @ fwci_tang_noi_dia)  # sum w* m_d
        fwci_quoc_te_chuan_hoa = float(ty_trong_chuan @ fwci_tang_quoc_te)  # sum w* m_i

        # --- Buoc 5: phan ra Kitagawa D = trong tang + co cau ---
        chenh_lech_tuyet_doi = fwci_quoc_te_vung_chung - fwci_noi_dia_vung_chung  # D
        thanh_phan_trong_tang = fwci_quoc_te_chuan_hoa - fwci_noi_dia_chuan_hoa
        # Co cau = phan con lai; bang dung sum (w_i - w_d)(m_i + m_d) / 2 khi chuan doi xung.
        thanh_phan_co_cau = chenh_lech_tuyet_doi - thanh_phan_trong_tang

        ket_qua["lift_raw_vung_chung_pct"] = BoPhanTich._lift_pct(
            fwci_quoc_te_vung_chung, fwci_noi_dia_vung_chung
        )
        ket_qua["lift_adjusted_pct"] = BoPhanTich._lift_pct(
            fwci_quoc_te_chuan_hoa, fwci_noi_dia_chuan_hoa
        )
        ket_qua["thanh_phan_co_cau_fwci"] = thanh_phan_co_cau
        ket_qua["thanh_phan_trong_tang_fwci"] = thanh_phan_trong_tang
        # D gan 0 thi ty trong khong xac dinh (chia cho so gan 0 se phat no).
        if abs(chenh_lech_tuyet_doi) > 1e-12:
            ket_qua["ty_trong_mac_tap_chi_pct"] = thanh_phan_co_cau / chenh_lech_tuyet_doi * 100.0
        else:
            ket_qua["ty_trong_mac_tap_chi_pct"] = _NAN
        return ket_qua

    @staticmethod
    def _mang_tang(
        df: pd.DataFrame, cot_tang: list[str], cot_quoc_te: str, cot_fwci: str
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray, int]:
        """Chuan bi ma o (tang x nhom), gia tri FWCI va so tang cho phan ra/bootstrap.

        Tham so:
            df: Bang bai hop le.
            cot_tang: Danh sach cot tang.
            cot_quoc_te: Ten cot bool nhom quoc te.
            cot_fwci: Ten cot FWCI.
        Tra ve:
            (ma_o, fwci, la_quoc_te, so_tang) chi gom dong co FWCI huu han.
        Ngoai le:
            KeyError khi thieu cot.
        """
        fwci = pd.to_numeric(df[cot_fwci], errors="coerce").astype("float64").to_numpy()
        fwci_huu_han = np.isfinite(fwci)
        bang_co_fwci = df.loc[fwci_huu_han]

        la_quoc_te = bang_co_fwci[cot_quoc_te].to_numpy(dtype=bool)
        ma_tang = BoPhanTich._ma_tang(bang_co_fwci, cot_tang)
        so_tang = int(ma_tang.max()) + 1 if ma_tang.size else 0

        # Ma o = 2 * tang + nhom: o chan la noi dia, o le la quoc te cua cung mot tang.
        ma_o = ma_tang * 2 + la_quoc_te.astype(np.int64)
        return ma_o, fwci[fwci_huu_han], la_quoc_te, so_tang

    @staticmethod
    def _dem_va_tong_theo_o(
        ma_o: np.ndarray, fwci: np.ndarray, so_tang: int
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """Dem so bai va cong FWCI theo tung o, roi tach theo nhom.

        Tham so:
            ma_o: Ma o (2 * tang + nhom) cua tung bai.
            fwci: FWCI cua tung bai, cung do dai ma_o.
            so_tang: Tong so tang.
        Tra ve:
            (so_bai_noi_dia, tong_fwci_noi_dia, so_bai_quoc_te, tong_fwci_quoc_te) theo tang.
        Ngoai le:
            Khong.
        """
        # minlength giu du 2 * so_tang o, ke ca o khong co bai nao.
        so_bai_theo_o = np.bincount(ma_o, minlength=2 * so_tang).astype(float)
        tong_fwci_theo_o = np.bincount(ma_o, weights=fwci, minlength=2 * so_tang)
        # O chan (0::2) la noi dia, o le (1::2) la quoc te.
        return (
            so_bai_theo_o[0::2],
            tong_fwci_theo_o[0::2],
            so_bai_theo_o[1::2],
            tong_fwci_theo_o[1::2],
        )

    @staticmethod
    def phan_ra_tang(
        df: pd.DataFrame,
        cot_tang: list[str],
        so_bai_toi_thieu_tang: int = 1,
        chuan: str = "doi_xung",
        cot_quoc_te: str = "_intl_bool",
        cot_fwci: str = "FWCI",
    ) -> dict[str, float]:
        """Phan ra khu nhieu FWCI tren mot bang bai hop le (cong thuc o docstring mo-dun).

        Tham so:
            df: Bang bai hop le (moi dong mot bai) co cot_tang, cot_quoc_te, cot_fwci.
            cot_tang: Danh sach cot tao tich tang (vd. nhom_phan_hang, sjr_bin, topic).
            so_bai_toi_thieu_tang: So bai toi thieu MOI nhom de tang vao vung chung.
            chuan: Co cau chuan "doi_xung" | "quoc_te" | "noi_dia".
            cot_quoc_te: Ten cot bool nhom quoc te.
            cot_fwci: Ten cot FWCI.
        Tra ve:
            Dict 11 khoa _KHOA_PHAN_RA (so bai, so tang, vung chung, lift, thanh phan, ty trong).
        Ngoai le:
            KeyError khi thieu cot; CauHinhKhongHopLeError khi chuan khong hop le.
        """
        ma_o, fwci, _, so_tang = BoPhanTich._mang_tang(df, cot_tang, cot_quoc_te, cot_fwci)
        so_bai_nd, tong_fwci_nd, so_bai_qt, tong_fwci_qt = BoPhanTich._dem_va_tong_theo_o(
            ma_o, fwci, so_tang
        )
        return BoPhanTich._phan_ra_tu_mang(
            so_bai_nd, tong_fwci_nd, so_bai_qt, tong_fwci_qt, so_bai_toi_thieu_tang, chuan
        )

    @staticmethod
    def _tinh_lift_phan_tang(
        df_hop_le: pd.DataFrame, cot_tang: list[str]
    ) -> tuple[float, float, float]:
        """Lop vo tuong thich nguoc cho ma/kiem thu cu; dung phan_ra_tang cho ma moi.

        Tham so:
            df_hop_le: Bang bai hop le co _intl_bool va FWCI.
            cot_tang: Danh sach cot tang.
        Tra ve:
            (lift_raw_pct, lift_adjusted_pct, ty_trong_mac_tap_chi_pct) theo dinh nghia moi.
        Ngoai le:
            KeyError khi thieu cot.
        """
        ket_qua = BoPhanTich.phan_ra_tang(df_hop_le, cot_tang)
        return (
            ket_qua["lift_raw_pct"],
            ket_qua["lift_adjusted_pct"],
            ket_qua["ty_trong_mac_tap_chi_pct"],
        )

    @staticmethod
    def bootstrap_phan_ra(
        df: pd.DataFrame,
        cot_tang: list[str],
        so_lan: int,
        seed: int,
        muc_tin_cay: float = 0.95,
        so_bai_toi_thieu_tang: int = 1,
        chuan: str = "doi_xung",
        cot_quoc_te: str = "_intl_bool",
        cot_fwci: str = "FWCI",
    ) -> dict[str, tuple[float, float]]:
        """Khoang tin cay bootstrap phan vi (lay mau lai bai bao) cho lift va ty trong mac.

        Tham so:
            df: Bang bai hop le nhu phan_ra_tang.
            cot_tang: Danh sach cot tang.
            so_lan: So lan lay mau lai (0 = tat bootstrap).
            seed: Hat giong numpy.random.default_rng de tai lap.
            muc_tin_cay: Muc tin cay (vd. 0.95).
            so_bai_toi_thieu_tang: Nhu phan_ra_tang.
            chuan: Nhu phan_ra_tang.
            cot_quoc_te: Ten cot bool nhom quoc te.
            cot_fwci: Ten cot FWCI.
        Tra ve:
            Dict {lift_raw_pct, lift_adjusted_pct, ty_trong_mac_tap_chi_pct}
            -> (can_duoi, can_tren); (NaN, NaN) khi so_lan = 0.
        Ngoai le:
            KeyError khi thieu cot.
        """
        khoang_rong = {khoa: (_NAN, _NAN) for khoa in _KHOA_KHOANG_TIN_CAY}
        so_lan = int(so_lan)
        if so_lan <= 0 or df.empty:
            return khoang_rong

        ma_o, fwci, _, so_tang = BoPhanTich._mang_tang(df, cot_tang, cot_quoc_te, cot_fwci)
        so_bai = ma_o.size
        if so_bai == 0:
            return khoang_rong

        # Buoc 1: lap so_lan lan; moi lan rut lai so_bai bai CO HOAN LAI va phan ra lai.
        bo_sinh_ngau_nhien = np.random.default_rng(int(seed))
        ket_qua_moi_lan = np.full((so_lan, len(_KHOA_KHOANG_TIN_CAY)), np.nan)
        for lan in range(so_lan):
            chi_so_duoc_rut = bo_sinh_ngau_nhien.integers(0, so_bai, size=so_bai)
            so_bai_nd, tong_fwci_nd, so_bai_qt, tong_fwci_qt = BoPhanTich._dem_va_tong_theo_o(
                ma_o[chi_so_duoc_rut], fwci[chi_so_duoc_rut], so_tang
            )
            phan_ra_lan_nay = BoPhanTich._phan_ra_tu_mang(
                so_bai_nd, tong_fwci_nd, so_bai_qt, tong_fwci_qt, so_bai_toi_thieu_tang, chuan
            )
            ket_qua_moi_lan[lan] = [phan_ra_lan_nay[khoa] for khoa in _KHOA_KHOANG_TIN_CAY]

        # Buoc 2: lay phan vi hai dau (vd. 2,5% va 97,5%), bo qua cac lan ra NaN.
        phan_tram_moi_dau = (1.0 - float(muc_tin_cay)) / 2.0 * 100.0
        khoang_tin_cay: dict[str, tuple[float, float]] = {}
        for vi_tri_cot, khoa in enumerate(_KHOA_KHOANG_TIN_CAY):
            gia_tri_cot = ket_qua_moi_lan[:, vi_tri_cot]
            gia_tri_huu_han = gia_tri_cot[np.isfinite(gia_tri_cot)]
            if gia_tri_huu_han.size == 0:
                khoang_tin_cay[khoa] = (_NAN, _NAN)
                continue
            can_duoi = float(np.percentile(gia_tri_huu_han, phan_tram_moi_dau))
            can_tren = float(np.percentile(gia_tri_huu_han, 100.0 - phan_tram_moi_dau))
            khoang_tin_cay[khoa] = (can_duoi, can_tren)
        return khoang_tin_cay

    # ============================================================ BANG CHI SO
    def tinh_fwci_va_jcr(self) -> pd.DataFrame:
        """Tinh FWCI theo (primary_topic_id, year), JCR_Ratio va phan vi sjr_bin.

        Tham so:
            Khong.
        Tra ve:
            Bang moi bo sung cac cot FWCI, JCR_Ratio va sjr_bin (dinh nghia o docstring mo-dun).
        Ngoai le:
            CauHinhKhongHopLeError khi so_phan_vi_sjr < 1.
        """
        bang_chi_so = self._df_works.copy()
        bang_chi_so["FWCI"] = self.tinh_fwci_theo_nhom(bang_chi_so)
        bang_chi_so["JCR_Ratio"] = self.tinh_jcr_ratio(bang_chi_so)
        bang_chi_so["sjr_bin"] = self.gan_phan_vi_sjr(bang_chi_so, self._cau_hinh.so_phan_vi_sjr)
        self._df_chi_so = bang_chi_so
        return bang_chi_so.copy()

    def _lay_df_chi_so(self) -> pd.DataFrame:
        """Tra ve bang chi so, tinh mot lan neu chua co.

        Tham so:
            Khong.
        Tra ve:
            Bang works kem FWCI, JCR_Ratio, sjr_bin.
        Ngoai le:
            Nhu tinh_fwci_va_jcr.
        """
        if self._df_chi_so is None:
            self.tinh_fwci_va_jcr()
        assert self._df_chi_so is not None
        return self._df_chi_so

    # ------------------------------------------------------------------ b1
    def _tinh_dong_b1(self, bang_pham_vi: pd.DataFrame, ten_pham_vi: str) -> dict[str, Any]:
        """Tinh mot dong bang b1 cho mot pham vi thoi gian.

        Tham so:
            bang_pham_vi: Bang chi so da loc theo pham vi.
            ten_pham_vi: Nhan pham vi (vd. "toan_giai_doan_2018_2025").
        Tra ve:
            Dict 11 cot cu (giu nguyen thu tu) va cac cot chan doan/khoang tin cay bo sung.
        Ngoai le:
            KeyError khi thieu cot can thiet.
        """
        so_chu_so = self._cau_hinh.so_chu_so_thap_phan
        lam_tron = self._lam_tron
        so_bai_toi_thieu_tang = self._tham_so("so_bai_toi_thieu_tang")
        chuan = self._tham_so("chuan_phan_ra")
        cot_tang = list(self._cau_hinh.cot_phan_tang)
        # Kiem dinh do nhay: them "year" vao tang neu cau hinh chua co.
        if "year" in cot_tang:
            cot_tang_them_nam = cot_tang
        else:
            cot_tang_them_nam = [*cot_tang, "year"]

        # Buoc 1: loc bai hop le va tach hai nhom.
        bang_hop_le = self._loc_bai_hop_le(bang_pham_vi)
        nhom_noi_dia = bang_hop_le.loc[~bang_hop_le["_intl_bool"]]
        nhom_quoc_te = bang_hop_le.loc[bang_hop_le["_intl_bool"]]
        so_bai = int(len(bang_hop_le))

        # Buoc 2: phan ra khu nhieu (tang cau hinh, va tang them nam) + bootstrap.
        phan_ra = self.phan_ra_tang(bang_hop_le, cot_tang, so_bai_toi_thieu_tang, chuan)
        phan_ra_them_nam = self.phan_ra_tang(
            bang_hop_le, cot_tang_them_nam, so_bai_toi_thieu_tang, chuan
        )
        khoang_tin_cay = self.bootstrap_phan_ra(
            bang_hop_le,
            cot_tang,
            self._tham_so("so_lan_bootstrap"),
            self._tham_so("seed"),
            self._tham_so("muc_tin_cay"),
            so_bai_toi_thieu_tang,
            chuan,
        )

        # Buoc 3: thong ke mo ta FWCI va JCR_Ratio cua tung nhom.
        fwci_trung_binh_noi_dia = self._trung_binh_hoac_nan(nhom_noi_dia["FWCI"])
        fwci_trung_binh_quoc_te = self._trung_binh_hoac_nan(nhom_quoc_te["FWCI"])
        fwci_trung_vi_noi_dia = float(self._trung_vi_hoac_nan(nhom_noi_dia["FWCI"]))
        fwci_trung_vi_quoc_te = float(self._trung_vi_hoac_nan(nhom_quoc_te["FWCI"]))
        jcr_noi_dia = nhom_noi_dia["JCR_Ratio"].dropna()
        jcr_quoc_te = nhom_quoc_te["JCR_Ratio"].dropna()
        if so_bai:
            ty_le_vung_chung = phan_ra["so_bai_vung_chung"] / so_bai * 100.0
        else:
            ty_le_vung_chung = _NAN

        # Buoc 4: ghep dong; 11 cot dau giu nguyen ten va thu tu cu.
        return {
            "pham_vi": ten_pham_vi,
            "so_bai": so_bai,
            "fwci_domestic_mean": lam_tron(fwci_trung_binh_noi_dia, so_chu_so),
            "fwci_intl_mean": lam_tron(fwci_trung_binh_quoc_te, so_chu_so),
            "fwci_domestic_median": lam_tron(fwci_trung_vi_noi_dia, so_chu_so),
            "fwci_intl_median": lam_tron(fwci_trung_vi_quoc_te, so_chu_so),
            "lift_raw_pct": lam_tron(phan_ra["lift_raw_pct"], so_chu_so),
            "lift_adjusted_pct": lam_tron(phan_ra["lift_adjusted_pct"], so_chu_so),
            "ty_trong_mac_tap_chi_pct": lam_tron(phan_ra["ty_trong_mac_tap_chi_pct"], so_chu_so),
            "jcr_ratio_domestic": lam_tron(self._trung_vi_hoac_nan(jcr_noi_dia), so_chu_so),
            "jcr_ratio_intl": lam_tron(self._trung_vi_hoac_nan(jcr_quoc_te), so_chu_so),
            # --- cot bo sung (khong doi ten/thu tu 11 cot cu o tren) ---
            "so_bai_domestic": int(len(nhom_noi_dia)),
            "so_bai_intl": int(len(nhom_quoc_te)),
            "lift_median_pct": lam_tron(
                self._lift_pct(fwci_trung_vi_quoc_te, fwci_trung_vi_noi_dia), so_chu_so
            ),
            "so_tang": phan_ra["so_tang"],
            "so_tang_ngoai_vung_chung": phan_ra["so_tang_ngoai_vung_chung"],
            "so_bai_vung_chung": phan_ra["so_bai_vung_chung"],
            "ty_le_vung_chung_pct": lam_tron(ty_le_vung_chung, so_chu_so),
            "lift_raw_vung_chung_pct": lam_tron(phan_ra["lift_raw_vung_chung_pct"], so_chu_so),
            "thanh_phan_co_cau_fwci": lam_tron(phan_ra["thanh_phan_co_cau_fwci"], so_chu_so),
            "thanh_phan_trong_tang_fwci": lam_tron(
                phan_ra["thanh_phan_trong_tang_fwci"], so_chu_so
            ),
            "lift_adjusted_them_nam_pct": lam_tron(
                phan_ra_them_nam["lift_adjusted_pct"], so_chu_so
            ),
            "so_bai_jcr_domestic": int(len(jcr_noi_dia)),
            "so_bai_jcr_intl": int(len(jcr_quoc_te)),
            "lift_raw_ci_thap": lam_tron(khoang_tin_cay["lift_raw_pct"][0], so_chu_so),
            "lift_raw_ci_cao": lam_tron(khoang_tin_cay["lift_raw_pct"][1], so_chu_so),
            "lift_adjusted_ci_thap": lam_tron(khoang_tin_cay["lift_adjusted_pct"][0], so_chu_so),
            "lift_adjusted_ci_cao": lam_tron(khoang_tin_cay["lift_adjusted_pct"][1], so_chu_so),
            "ty_trong_mac_tap_chi_ci_thap": lam_tron(
                khoang_tin_cay["ty_trong_mac_tap_chi_pct"][0], so_chu_so
            ),
            "ty_trong_mac_tap_chi_ci_cao": lam_tron(
                khoang_tin_cay["ty_trong_mac_tap_chi_pct"][1], so_chu_so
            ),
        }

    def _cac_giai_doan_cho_b1(self, bang_chi_so: pd.DataFrame) -> list[tuple[pd.DataFrame, str]]:
        """Liet ke cac phan ky (bang con, ma pham vi) de tinh them dong cho b1.

        Tham so:
            bang_chi_so: Bang chi so day du.
        Tra ve:
            Danh sach cap (bang con cua mot giai doan, ma pham vi).
        Ngoai le:
            Khong.
        """
        nhan_giai_doan = bang_chi_so["giai_doan"].astype(str)
        nhan_co_trong_du_lieu = set(bang_chi_so["giai_doan"].dropna().astype(str).unique())

        # Uu tien: giai doan khai bao trong cau hinh.
        # Ho tro ca hai quy uoc nhan trong cot `giai_doan`: "2018-2021" va khoa "truoc".
        giai_doan_khop: list[tuple[set[str], str]] = []
        for ten, (nam_bat_dau, nam_ket_thuc) in self._cau_hinh.giai_doan.items():
            ung_vien = {f"{nam_bat_dau}-{nam_ket_thuc}", str(ten)}
            khop = ung_vien & nhan_co_trong_du_lieu
            if khop:
                giai_doan_khop.append((khop, f"ky_{ten}_{nam_bat_dau}_{nam_ket_thuc}"))

        cac_giai_doan: list[tuple[pd.DataFrame, str]] = []
        if giai_doan_khop:
            for tap_nhan, ma_pham_vi in giai_doan_khop:
                cac_giai_doan.append((bang_chi_so.loc[nhan_giai_doan.isin(tap_nhan)], ma_pham_vi))
            return cac_giai_doan

        # Du phong: lay moi nhan giai_doan co trong du lieu, sap theo nam bat dau.
        nam_bat_dau_moi_giai_doan = bang_chi_so.groupby("giai_doan", dropna=True)["year"].min()
        for nhan in nam_bat_dau_moi_giai_doan.sort_values().index:
            nhan_chuoi = str(nhan)
            ma_pham_vi = f"giai_doan_{nhan_chuoi.replace('-', '_').replace(' ', '_')}"
            cac_giai_doan.append((bang_chi_so.loc[nhan_giai_doan == nhan_chuoi], ma_pham_vi))
        return cac_giai_doan

    def phan_ra_khu_nhieu(self) -> pd.DataFrame:
        """Phan ra khu nhieu FWCI theo tang cau hinh de xuat bang b1.

        Tham so:
            Khong.
        Tra ve:
            Bang b1_khu_nhieu_fwci_tong_the: 11 cot chuan cu + cot chan doan vung chung,
            lift trung vi, do nhay them nam va khoang tin cay bootstrap.
        Ngoai le:
            LoiDuLieu khi bang du lieu rong.
        """
        bang_chi_so = self._lay_df_chi_so()
        nam_dau = int(bang_chi_so["year"].min())
        nam_cuoi = int(bang_chi_so["year"].max())

        # Dong 1: toan giai doan.
        cac_dong = [self._tinh_dong_b1(bang_chi_so, f"toan_giai_doan_{nam_dau}_{nam_cuoi}")]

        # Dong 2: doi chung bo nam cuoi (nam cuoi chua kip tich luy trich dan).
        if self._cau_hinh.loai_nam_cuoi and nam_cuoi > nam_dau:
            bang_bo_nam_cuoi = bang_chi_so.loc[bang_chi_so["year"] < nam_cuoi]
            cac_dong.append(self._tinh_dong_b1(bang_bo_nam_cuoi, f"doi_chung_bo_{nam_cuoi}"))

        # Cac dong tiep theo: tung phan ky.
        for bang_giai_doan, ma_pham_vi in self._cac_giai_doan_cho_b1(bang_chi_so):
            cac_dong.append(self._tinh_dong_b1(bang_giai_doan, ma_pham_vi))

        bang_b1 = pd.DataFrame(cac_dong)
        self._bang_ket_qua["b1"] = bang_b1
        return bang_b1

    # ------------------------------------------------------------------ b2
    @staticmethod
    def _lay_thong_ke_o(thong_ke_o: pd.Series, ten_thong_ke: str, la_quoc_te: bool) -> float:
        """Lay mot thong ke (count/median/mean) cua mot nhom trong o, NaN khi o thieu nhom.

        Tham so:
            thong_ke_o: Dong thong ke cua o, chi muc (ten_thong_ke, la_quoc_te).
            ten_thong_ke: "count" | "median" | "mean".
            la_quoc_te: True cho nhom quoc te, False cho noi dia.
        Tra ve:
            Gia tri so thuc hoac NaN.
        Ngoai le:
            Khong.
        """
        khoa = (ten_thong_ke, la_quoc_te)
        if khoa in thong_ke_o and not pd.isna(thong_ke_o[khoa]):
            return float(thong_ke_o[khoa])
        return _NAN

    def _tao_dong_quartile_topic(
        self, quartile: str, chu_de: str, thong_ke_o: pd.Series, jcr_trung_vi: float
    ) -> dict[str, Any]:
        """Tao mot dong bang b2 cho o (quartile, chu de).

        Tham so:
            quartile: Nhan quartile.
            chu_de: Ten chu de.
            thong_ke_o: Dong thong ke (count/median/mean x False/True) cua o.
            jcr_trung_vi: JCR_Ratio trung vi cua o.
        Tra ve:
            Dict 8 cot cu + cot trung binh, lift trung vi va co du_co_mau.
        Ngoai le:
            Khong.
        """
        so_chu_so = self._cau_hinh.so_chu_so_thap_phan
        lam_tron = self._lam_tron
        lay = self._lay_thong_ke_o

        so_bai_noi_dia_tho = lay(thong_ke_o, "count", False)
        so_bai_quoc_te_tho = lay(thong_ke_o, "count", True)
        so_bai_noi_dia = int(so_bai_noi_dia_tho) if np.isfinite(so_bai_noi_dia_tho) else 0
        so_bai_quoc_te = int(so_bai_quoc_te_tho) if np.isfinite(so_bai_quoc_te_tho) else 0
        fwci_trung_vi_noi_dia = lay(thong_ke_o, "median", False)
        fwci_trung_vi_quoc_te = lay(thong_ke_o, "median", True)
        fwci_trung_binh_noi_dia = lay(thong_ke_o, "mean", False)
        fwci_trung_binh_quoc_te = lay(thong_ke_o, "mean", True)

        lift_theo_trung_binh = self._lift_pct(fwci_trung_binh_quoc_te, fwci_trung_binh_noi_dia)
        lift_theo_trung_vi = self._lift_pct(fwci_trung_vi_quoc_te, fwci_trung_vi_noi_dia)
        du_co_mau = min(so_bai_noi_dia, so_bai_quoc_te) >= self._cau_hinh.so_bai_toi_thieu
        return {
            "quartile": quartile,
            "primary_topic_name": chu_de,
            "so_bai_domestic": so_bai_noi_dia,
            "so_bai_intl": so_bai_quoc_te,
            "fwci_domestic_median": lam_tron(fwci_trung_vi_noi_dia, so_chu_so),
            "fwci_intl_median": lam_tron(fwci_trung_vi_quoc_te, so_chu_so),
            "lift_pct": lam_tron(lift_theo_trung_binh, so_chu_so),  # theo TRUNG BINH
            "jcr_ratio_median": lam_tron(jcr_trung_vi, so_chu_so),
            "fwci_domestic_mean": lam_tron(fwci_trung_binh_noi_dia, so_chu_so),
            "fwci_intl_mean": lam_tron(fwci_trung_binh_quoc_te, so_chu_so),
            "lift_median_pct": lam_tron(lift_theo_trung_vi, so_chu_so),
            "du_co_mau": bool(du_co_mau),
        }

    def bang_quartile_topic(self) -> pd.DataFrame:
        """Tong hop FWCI va JCR_Ratio theo tung cap (quartile, primary_topic_name) -> b2.

        Tham so:
            Khong.
        Tra ve:
            Bang b2_fwci_theo_quartile_topic: 8 cot cu (lift_pct = lift theo TRUNG BINH)
            + fwci_*_mean, lift_median_pct va du_co_mau (min(n_ND, n_QT) >= so_bai_toi_thieu).
        Ngoai le:
            LoiDuLieu khi bang du lieu rong.
        """
        bang_chi_so = self._lay_df_chi_so()
        cac_quartile = self._cau_hinh.nhom_quartile
        cac_cot_b2 = [
            "quartile", "primary_topic_name", "so_bai_domestic", "so_bai_intl",
            "fwci_domestic_median", "fwci_intl_median", "lift_pct", "jcr_ratio_median",
            "fwci_domestic_mean", "fwci_intl_mean", "lift_median_pct", "du_co_mau",
        ]

        # Buoc 1: chi giu bai thuoc Q1..Q4 va hop le cho so sanh ND/QT.
        thuoc_quartile = bang_chi_so["quartile"].isin(cac_quartile).to_numpy(dtype=bool)
        bang_hop_le = self._loc_bai_hop_le(bang_chi_so.loc[thuoc_quartile])
        if bang_hop_le.empty:
            bang_b2 = pd.DataFrame(columns=cac_cot_b2)
            self._bang_ket_qua["b2"] = bang_b2
            return bang_b2

        # Buoc 2: thong ke FWCI theo (quartile, chu de, nhom); unstack dua nhom thanh cot.
        cot_o = ["quartile", "primary_topic_name"]
        thong_ke_fwci = (
            bang_hop_le.groupby([*cot_o, "_intl_bool"])["FWCI"]
            .agg(["count", "median", "mean"])
            .unstack("_intl_bool")
        )
        jcr_trung_vi_theo_o = bang_hop_le.groupby(cot_o)["JCR_Ratio"].median()

        # Buoc 3: moi o (quartile, chu de) co du lieu -> mot dong, theo thu tu cau hinh.
        cac_chu_de = sorted(bang_hop_le["primary_topic_name"].dropna().unique())
        cac_dong = []
        for quartile in cac_quartile:
            for chu_de in cac_chu_de:
                if (quartile, chu_de) not in thong_ke_fwci.index:
                    continue
                dong = self._tao_dong_quartile_topic(
                    quartile,
                    chu_de,
                    thong_ke_fwci.loc[(quartile, chu_de)],
                    jcr_trung_vi_theo_o.get((quartile, chu_de), _NAN),
                )
                cac_dong.append(dong)

        bang_b2 = pd.DataFrame(cac_dong, columns=cac_cot_b2)
        self._bang_ket_qua["b2"] = bang_b2
        return bang_b2

    # ------------------------------------------------------------------ b3
    def _tao_dong_quoc_gia(
        self,
        ma_quoc_gia: Any,
        san_luong_quy_doi: float,
        ty_le_kenh: pd.DataFrame,
        ty_le_quoc_te_theo_nuoc: pd.Series,
        sjr_trung_vi_theo_nuoc: pd.Series,
        sjr_iqr_theo_nuoc: pd.Series,
        fwci_theo_nuoc_va_nhom: pd.DataFrame,
        phan_ra_theo_nuoc: dict[Any, dict[str, float]],
    ) -> dict[str, Any]:
        """Tao mot dong bang b3 cho mot quoc gia.

        Tham so:
            ma_quoc_gia: Ma quoc gia ISO-2.
            san_luong_quy_doi: San luong quy doi 1/k.
            ty_le_kenh: Ty le 7 nhom kenh theo quoc gia (%).
            ty_le_quoc_te_theo_nuoc: Ty le hop tac quoc te theo quoc gia (%).
            sjr_trung_vi_theo_nuoc, sjr_iqr_theo_nuoc: Trung vi va IQR diem SJR.
            fwci_theo_nuoc_va_nhom: FWCI trung binh theo (quoc gia, nhom).
            phan_ra_theo_nuoc: Ket qua phan_ra_tang theo quoc gia.
        Tra ve:
            Dict cot b3 cu + so bai tung nhom, ty le vung chung va du_co_mau.
        Ngoai le:
            Khong.
        """
        so_chu_so = self._cau_hinh.so_chu_so_thap_phan
        lam_tron = self._lam_tron

        # Phan 1: san luong, ty le hop tac va co cau 7 nhom kenh.
        dong: dict[str, Any] = {
            "country_code": str(ma_quoc_gia),
            "weighted_papers": lam_tron(float(san_luong_quy_doi), so_chu_so),
            "intl_collab_pct": lam_tron(ty_le_quoc_te_theo_nuoc.get(ma_quoc_gia, _NAN), so_chu_so),
        }
        for nhom_kenh in self._cau_hinh.nhom_phan_hang:
            dong[f"{nhom_kenh}_pct"] = lam_tron(ty_le_kenh.loc[ma_quoc_gia, nhom_kenh], so_chu_so)

        # Phan 2: FWCI tung nhom va ket qua phan ra cua nuoc nay.
        phan_ra_rong = {khoa: _NAN for khoa in _KHOA_PHAN_RA}
        phan_ra = phan_ra_theo_nuoc.get(ma_quoc_gia, phan_ra_rong)
        nuoc_co_fwci = ma_quoc_gia in fwci_theo_nuoc_va_nhom.index
        if nuoc_co_fwci and False in fwci_theo_nuoc_va_nhom.columns:
            fwci_noi_dia = fwci_theo_nuoc_va_nhom.loc[ma_quoc_gia, False]
        else:
            fwci_noi_dia = _NAN
        if nuoc_co_fwci and True in fwci_theo_nuoc_va_nhom.columns:
            fwci_quoc_te = fwci_theo_nuoc_va_nhom.loc[ma_quoc_gia, True]
        else:
            fwci_quoc_te = _NAN

        so_bai_noi_dia = self._nan_thanh_0(phan_ra["so_bai_domestic"])
        so_bai_quoc_te = self._nan_thanh_0(phan_ra["so_bai_intl"])
        so_bai_vung_chung = self._nan_thanh_0(phan_ra["so_bai_vung_chung"])
        tong_hai_nhom = so_bai_noi_dia + so_bai_quoc_te
        if tong_hai_nhom:
            ty_le_vung_chung = so_bai_vung_chung / tong_hai_nhom * 100.0
        else:
            ty_le_vung_chung = _NAN
        du_co_mau = min(so_bai_noi_dia, so_bai_quoc_te) >= self._cau_hinh.so_bai_toi_thieu

        dong.update({
            "sjr_median": lam_tron(sjr_trung_vi_theo_nuoc.get(ma_quoc_gia, _NAN), so_chu_so),
            "sjr_iqr": lam_tron(sjr_iqr_theo_nuoc.get(ma_quoc_gia, _NAN), so_chu_so),
            "fwci_domestic": lam_tron(fwci_noi_dia, so_chu_so),
            "fwci_intl": lam_tron(fwci_quoc_te, so_chu_so),
            "fwci_lift_raw_pct": lam_tron(phan_ra["lift_raw_pct"], so_chu_so),
            "fwci_lift_adjusted_pct": lam_tron(phan_ra["lift_adjusted_pct"], so_chu_so),
            "so_bai_domestic": so_bai_noi_dia,
            "so_bai_intl": so_bai_quoc_te,
            "ty_le_vung_chung_pct": lam_tron(ty_le_vung_chung, so_chu_so),
            "du_co_mau": bool(du_co_mau),
        })
        return dong

    @staticmethod
    def _nan_thanh_0(gia_tri: Any) -> int:
        """Doi so dem sang int, NaN thanh 0.

        Tham so:
            gia_tri: So dem (co the la NaN).
        Tra ve:
            So nguyen.
        Ngoai le:
            Khong.
        """
        if pd.isna(gia_tri):
            return 0
        return int(gia_tri)

    def _ghep_bang_quoc_gia(self) -> pd.DataFrame:
        """Ghep work_country_sach voi bang chi so: moi dong la mot cap (bai, quoc gia).

        Tham so:
            Khong.
        Tra ve:
            Bang bai - quoc gia kem cac cot chi so cua bai.
        Ngoai le:
            LoiDuLieu khi thieu hoac rong df_country.
        """
        if self._df_country is None or self._df_country.empty:
            raise LoiDuLieu("Can bang work_country_sach khong rong de tinh bang quoc gia.")
        # dict.fromkeys bo cot trung ma van giu thu tu.
        cot_chi_so_can = list(
            dict.fromkeys([
                "work_id", "primary_topic_id", "sjr_score", "nhom_phan_hang",
                "country_count_k", "is_intl_collab", "FWCI", "JCR_Ratio", "sjr_bin",
                *self._cau_hinh.cot_phan_tang,
            ])
        )
        bang_quoc_gia_goc = self._df_country[["work_id", "country_code", "weight"]]
        bang_chi_so = self._lay_df_chi_so()[cot_chi_so_can]
        # many_to_one: moi bai chi khop dung mot dong chi so -> khong nhan ban dong.
        return bang_quoc_gia_goc.merge(
            bang_chi_so, on="work_id", how="left", validate="many_to_one"
        )

    def bang_quoc_gia(self) -> pd.DataFrame:
        """Tong hop chi so theo quoc gia (loc nguong san so_bai_toi_thieu) -> b3.

        Tham so:
            Khong.
        Tra ve:
            Bang b3_quoc_gia_fwci_va_sjr: cot cu + so_bai_domestic, so_bai_intl (dem bai, khong
            trong so), ty_le_vung_chung_pct va du_co_mau.
        Ngoai le:
            LoiDuLieu khi thieu hoac rong df_country.
        """
        # Buoc 1: ghep bai - quoc gia voi chi so cua bai.
        bang_bai_quoc_gia = self._ghep_bang_quoc_gia()

        # Buoc 2: san luong quy doi = tong trong so 1/k; giu nuoc dat nguong san.
        # Bai co k nuoc dong gop 1/k cho moi nuoc, nen moi bai cong lai dung bang 1.
        san_luong_quy_doi = bang_bai_quoc_gia.groupby("country_code")["weight"].sum()
        dat_nguong = san_luong_quy_doi >= self._cau_hinh.so_bai_toi_thieu
        nuoc_dat_nguong = san_luong_quy_doi.loc[dat_nguong].sort_values(ascending=False)

        bang_nuoc_dat = bang_bai_quoc_gia.loc[
            bang_bai_quoc_gia["country_code"].isin(nuoc_dat_nguong.index)
        ].copy()
        bang_nuoc_dat["_sjr_num"] = pd.to_numeric(bang_nuoc_dat["sjr_score"], errors="coerce")
        bang_nuoc_dat["_intl_b"] = bang_nuoc_dat["is_intl_collab"].astype("boolean")
        cac_nhom_kenh = self._cau_hinh.nhom_phan_hang
        cot_tang = list(self._cau_hinh.cot_phan_tang)
        so_bai_toi_thieu_tang = self._tham_so("so_bai_toi_thieu_tang")
        chuan = self._tham_so("chuan_phan_ra")

        # Buoc 3: co cau 7 nhom kenh (%) va ty le hop tac quoc te (%) cua tung nuoc.
        ty_le_kenh = pd.crosstab(
            bang_nuoc_dat["country_code"], bang_nuoc_dat["nhom_phan_hang"], normalize="index"
        ) * 100.0
        ty_le_kenh = ty_le_kenh.reindex(
            index=nuoc_dat_nguong.index, columns=cac_nhom_kenh, fill_value=0.0
        )
        bang_biet_nhom = bang_nuoc_dat.dropna(subset=["_intl_b"])
        ty_le_quoc_te_theo_nuoc = bang_biet_nhom.groupby("country_code")["_intl_b"].mean() * 100.0

        # Buoc 4: trung vi va IQR diem SJR cua tung nuoc.
        sjr_theo_nuoc = bang_nuoc_dat.groupby("country_code")["_sjr_num"]
        sjr_trung_vi_theo_nuoc = sjr_theo_nuoc.median()
        sjr_iqr_theo_nuoc = sjr_theo_nuoc.quantile(0.75) - sjr_theo_nuoc.quantile(0.25)

        # Buoc 5: FWCI tung nhom va phan ra khu nhieu rieng cho tung nuoc.
        bang_hop_le = self._loc_bai_hop_le(bang_nuoc_dat)
        fwci_theo_nuoc_va_nhom = (
            bang_hop_le.groupby(["country_code", "_intl_bool"])["FWCI"].mean().unstack("_intl_bool")
        )
        phan_ra_theo_nuoc = {}
        for ma_quoc_gia, bang_cua_nuoc in bang_hop_le.groupby("country_code", sort=False):
            phan_ra_theo_nuoc[ma_quoc_gia] = self.phan_ra_tang(
                bang_cua_nuoc, cot_tang, so_bai_toi_thieu_tang, chuan
            )

        # Buoc 6: moi nuoc mot dong, theo san luong giam dan.
        cac_dong = []
        for ma_quoc_gia, san_luong in nuoc_dat_nguong.items():
            dong = self._tao_dong_quoc_gia(
                ma_quoc_gia,
                float(san_luong),
                ty_le_kenh,
                ty_le_quoc_te_theo_nuoc,
                sjr_trung_vi_theo_nuoc,
                sjr_iqr_theo_nuoc,
                fwci_theo_nuoc_va_nhom,
                phan_ra_theo_nuoc,
            )
            cac_dong.append(dong)

        cac_cot_b3 = [
            "country_code", "weighted_papers", "intl_collab_pct",
            *[f"{nhom_kenh}_pct" for nhom_kenh in cac_nhom_kenh],
            "sjr_median", "sjr_iqr", "fwci_domestic", "fwci_intl",
            "fwci_lift_raw_pct", "fwci_lift_adjusted_pct",
            "so_bai_domestic", "so_bai_intl", "ty_le_vung_chung_pct", "du_co_mau",
        ]
        bang_b3 = pd.DataFrame(cac_dong, columns=cac_cot_b3)
        self._bang_ket_qua["b3"] = bang_b3
        return bang_b3

    # ------------------------------------------------------------------ b4
    def bang_xu_huong_nam(self) -> pd.DataFrame:
        """Tong hop xu huong cac nhom kenh va hop tac quoc te theo tung nam -> b4.

        Tham so:
            Khong.
        Tra ve:
            Bang b4_xu_huong_7nhom_nam theo tung nam xuat ban (fwci_median tren moi bai cua nam).
        Ngoai le:
            LoiDuLieu khi bang du lieu rong.
        """
        so_chu_so = self._cau_hinh.so_chu_so_thap_phan
        lam_tron = self._lam_tron
        cac_nhom_kenh = self._cau_hinh.nhom_phan_hang
        bang_chi_so = self._lay_df_chi_so().copy()
        bang_chi_so["_intl_b"] = bang_chi_so["is_intl_collab"].astype("boolean")

        # Buoc 1: tong so bai va co cau 7 nhom kenh (%) cua tung nam (tren MOI bai).
        tong_bai_theo_nam = bang_chi_so.groupby("year")["work_id"].count()
        ty_le_kenh_theo_nam = pd.crosstab(
            bang_chi_so["year"], bang_chi_so["nhom_phan_hang"], normalize="index"
        ) * 100.0
        ty_le_kenh_theo_nam = ty_le_kenh_theo_nam.reindex(
            index=tong_bai_theo_nam.index, columns=cac_nhom_kenh, fill_value=0.0
        )
        giai_doan_theo_nam = bang_chi_so.groupby("year")["giai_doan"].first()
        fwci_trung_vi_theo_nam = bang_chi_so.groupby("year")["FWCI"].median()

        # Buoc 2: ty le hop tac quoc te chi tinh tren bai co ma quoc gia (k >= 1).
        bang_co_quoc_gia = bang_chi_so.loc[self._mat_na_co_quoc_gia(bang_chi_so)]
        bang_co_quoc_gia = bang_co_quoc_gia.dropna(subset=["_intl_b"])
        ty_le_quoc_te_theo_nam = bang_co_quoc_gia.groupby("year")["_intl_b"].mean() * 100.0

        # Buoc 3: moi nam mot dong (hien thi ro khoang nam "2018-2021" thay vi khoa "truoc").
        anh_xa_giai_doan = {
            str(ten): f"{nam_bat_dau}-{nam_ket_thuc}"
            for ten, (nam_bat_dau, nam_ket_thuc) in self._cau_hinh.giai_doan.items()
        }
        cac_dong = []
        for nam in sorted(tong_bai_theo_nam.index):
            nhan_gd_goc = str(giai_doan_theo_nam.loc[nam])
            dong: dict[str, Any] = {
                "year": int(nam),
                "giai_doan": anh_xa_giai_doan.get(nhan_gd_goc, nhan_gd_goc),
                "total_works": int(tong_bai_theo_nam.loc[nam]),
                "intl_collab_pct": lam_tron(ty_le_quoc_te_theo_nam.get(nam, _NAN), so_chu_so),
            }
            for nhom_kenh in cac_nhom_kenh:
                dong[f"{nhom_kenh}_pct"] = lam_tron(
                    ty_le_kenh_theo_nam.loc[nam, nhom_kenh], so_chu_so
                )
            dong["fwci_median"] = lam_tron(fwci_trung_vi_theo_nam.loc[nam], so_chu_so)
            cac_dong.append(dong)

        bang_b4 = pd.DataFrame(cac_dong)
        self._bang_ket_qua["b4"] = bang_b4
        return bang_b4

    # ======================================================== TONG HOP MO TA
    @staticmethod
    def _ty_le_quoc_te_pct(cot_quoc_te: pd.Series) -> float:
        """Ty le bai quoc te (%) trong mot nhom, bo qua <NA>.

        Tham so:
            cot_quoc_te: Series boolean nullable cua mot nhom.
        Tra ve:
            Ty le phan tram hoac NaN khi ca nhom thieu thong tin.
        Ngoai le:
            Khong.
        """
        if not cot_quoc_te.notna().any():
            return _NAN
        return float(cot_quoc_te.dropna().mean() * 100.0)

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
        danh_sach_cot = [theo] if isinstance(theo, str) else theo
        cot_nhom = list(dict.fromkeys(danh_sach_cot))  # bo trung, giu thu tu
        if not cot_nhom:
            raise LoiDuLieu("Danh sach cot nhom `theo` khong duoc rong.")

        bang_chi_so = self._lay_df_chi_so().copy()
        BoNapDuLieu.kiem_tra_cot_bat_buoc(bang_chi_so, cot_nhom)
        # Bai thieu quoc gia (k = 0) dat <NA> de khong bi tinh la noi dia.
        la_quoc_te = bang_chi_so["is_intl_collab"].astype("boolean")
        bang_chi_so["_intl_hl"] = la_quoc_te.where(self._mat_na_co_quoc_gia(bang_chi_so), pd.NA)

        bang_tong_hop = (
            bang_chi_so.groupby(cot_nhom, dropna=False, observed=True)
            .agg(
                so_bai=("work_id", "count"),
                cited_mean=("cited_by_count", "mean"),
                cited_median=("cited_by_count", "median"),
                fwci_mean=("FWCI", "mean"),
                fwci_median=("FWCI", "median"),
                intl_collab_pct=("_intl_hl", BoPhanTich._ty_le_quoc_te_pct),
            )
            .reset_index()
        )
        for cot in ("cited_mean", "cited_median", "fwci_mean", "fwci_median", "intl_collab_pct"):
            bang_tong_hop[cot] = bang_tong_hop[cot].round(so_chu_so)
        return bang_tong_hop

    # ============================================================== TOM TAT
    @staticmethod
    def tom_tat_tu_b1(
        b1: pd.DataFrame, cau_hinh: CauHinh | None = None
    ) -> dict[str, object]:
        """Rut trich tu dien so lieu cot loi tu bang b1 cho tom_tat.json.

        Tham so:
            b1: Bang b1_khu_nhieu_fwci_tong_the.
            cau_hinh: Doi tuong CauHinh tuy chon lay so chu so lam tron.
        Tra ve:
            Dict cac con so ket qua chinh (khoa cu giu nguyen; khoa moi chi them khi b1 co cot).
        Ngoai le:
            LoiDuLieu khi b1 rong/thieu so_bai; ThieuCotError khi thieu cot bat buoc.
        """
        cot_b1_bat_buoc = (
            "pham_vi", "so_bai", "fwci_domestic_mean", "fwci_intl_mean",
            "lift_raw_pct", "lift_adjusted_pct", "ty_trong_mac_tap_chi_pct",
            "jcr_ratio_domestic", "jcr_ratio_intl",
        )
        BoNapDuLieu.kiem_tra_bang(b1, cot_b1_bat_buoc)
        cau_hinh_dung = cau_hinh if cau_hinh is not None else CauHinh.mac_dinh()
        so_chu_so = cau_hinh_dung.so_chu_so_thap_phan
        so_chu_so_pct = cau_hinh_dung.so_chu_so_phan_tram
        lam_tron = BoPhanTich._lam_tron

        # Dong dau tien cua b1 luon la "toan giai doan".
        dong_toan_giai_doan = b1.iloc[0]
        if pd.isna(dong_toan_giai_doan["so_bai"]):
            raise LoiDuLieu("Cot 'so_bai' trong bang b1 khong duoc thieu (NaN).")

        # Phan 1: cac khoa cot loi (json_safe=True: NaN -> None).
        tom_tat: dict[str, object] = {
            "so_bai": int(dong_toan_giai_doan["so_bai"]),  # khoa cu, giu de tuong thich nguoc
            "so_bai_co_quoc_gia": int(dong_toan_giai_doan["so_bai"]),
            "fwci_noi_dia_trung_binh": lam_tron(
                dong_toan_giai_doan["fwci_domestic_mean"], so_chu_so, True
            ),
            "fwci_quoc_te_trung_binh": lam_tron(
                dong_toan_giai_doan["fwci_intl_mean"], so_chu_so, True
            ),
            "muc_vuot_troi_tho_pct": lam_tron(
                dong_toan_giai_doan["lift_raw_pct"], so_chu_so_pct, True
            ),
            "muc_vuot_troi_sau_khu_nhieu_pct": lam_tron(
                dong_toan_giai_doan["lift_adjusted_pct"], so_chu_so_pct, True
            ),
            "ty_trong_mac_tap_chi_pct": lam_tron(
                dong_toan_giai_doan["ty_trong_mac_tap_chi_pct"], so_chu_so_pct, True
            ),
            "jcr_ratio_noi_dia_trung_vi": lam_tron(
                dong_toan_giai_doan["jcr_ratio_domestic"], so_chu_so, True
            ),
            "jcr_ratio_quoc_te_trung_vi": lam_tron(
                dong_toan_giai_doan["jcr_ratio_intl"], so_chu_so, True
            ),
            "chuan_phan_ra": getattr(
                cau_hinh_dung, "chuan_phan_ra", _MAC_DINH_THAM_SO["chuan_phan_ra"]
            ),
        }

        # Phan 2: cac khoa bo sung, chi them khi b1 co cot tuong ung.
        cot_b1_sang_khoa_tom_tat = {
            "ty_le_vung_chung_pct": "ty_le_bai_vung_chung_pct",
            "lift_median_pct": "muc_vuot_troi_trung_vi_pct",
            "lift_raw_vung_chung_pct": "muc_vuot_troi_tho_vung_chung_pct",
            "lift_adjusted_them_nam_pct": "muc_vuot_troi_sau_khu_nhieu_them_nam_pct",
        }
        for cot_b1, khoa_tom_tat in cot_b1_sang_khoa_tom_tat.items():
            if cot_b1 in b1.columns:
                tom_tat[khoa_tom_tat] = lam_tron(dong_toan_giai_doan[cot_b1], so_chu_so_pct, True)

        # Phan 3: khoang tin cay [can duoi, can tren] (ho tro ca ten cot moi va cu).
        khoa_sang_cap_cot_ci = {
            "muc_vuot_troi_tho_ci_pct": [("lift_raw_ci_thap", "lift_raw_ci_cao")],
            "muc_vuot_troi_sau_khu_nhieu_ci_pct": [
                ("lift_adjusted_ci_thap", "lift_adjusted_ci_cao")
            ],
            "ty_trong_mac_tap_chi_ci_pct": [
                ("ty_trong_mac_tap_chi_ci_thap", "ty_trong_mac_tap_chi_ci_cao"),
                ("ty_trong_ci_thap", "ty_trong_ci_cao"),
            ],
        }
        for khoa_tom_tat, cac_cap_cot in khoa_sang_cap_cot_ci.items():
            for cot_thap, cot_cao in cac_cap_cot:
                if cot_thap in b1.columns and cot_cao in b1.columns:
                    tom_tat[khoa_tom_tat] = [
                        lam_tron(dong_toan_giai_doan[cot_thap], so_chu_so_pct, True),
                        lam_tron(dong_toan_giai_doan[cot_cao], so_chu_so_pct, True),
                    ]
                    break

        # Phan 4: ket qua doi chung bo nam cuoi (neu co).
        la_dong_doi_chung = b1["pham_vi"].astype(str).str.startswith("doi_chung_bo_")
        bang_doi_chung = b1.loc[la_dong_doi_chung]
        if not bang_doi_chung.empty:
            lift_doi_chung = bang_doi_chung.iloc[0]["lift_adjusted_pct"]
            if not pd.isna(lift_doi_chung):
                tom_tat["muc_vuot_troi_sau_khu_nhieu_bo_nam_cuoi_pct"] = round(
                    float(lift_doi_chung), so_chu_so_pct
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
        if "b1" in self._bang_ket_qua:
            bang_b1 = self._bang_ket_qua["b1"]
        else:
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
        self.phan_ra_khu_nhieu()  # b1
        self.bang_quartile_topic()  # b2
        self.bang_quoc_gia()  # b3
        self.bang_xu_huong_nam()  # b4
        return dict(self._bang_ket_qua), self.tra_loi_cau_hoi()

    # ====================================================== GIAO THUC PYTHON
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
