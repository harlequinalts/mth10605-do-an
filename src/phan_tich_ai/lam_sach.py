"""Mo-dun lam sach du lieu, ghep hai nguon OpenAlex-SCImagoJR va phan 7 nhom.

Tong quan chuc nang cua tep nay:
    1. Lam sach bang OpenAlex (bai bao AI):
       - Kiem tra bang khong rong, du cot bat buoc va cot loi khong toan null.
       - Khu trung bai bao theo ma rut gon `work_id`.
       - Chuyen kieu ngay (`publication_date` -> datetime64), nam (`year` -> int64),
         va so trich dan (`cited_by_count` -> int64 khong am).
       - Chuan hoa ma dinh danh (`work_id`, `primary_topic_id`), loai kenh
         (`source_type`), ma ISSN (`issn_l`, danh sach `issn`) va ma quoc gia.
       - Khu trung tac gia cung quoc gia trong tung bai de tinh dung so quoc gia
         duy nhat `country_count_k`, co hop tac quoc te `is_intl_collab`, va tach
         bang `work_country_sach` voi trong so phan bo cong bang `weight = 1 / k`.
    2. Lam sach bang SCImagoJR (xep hang tap chi):
       - Chuyen cac cot so thap phan dinh dang chau Au (dau phay `,` -> dau cham `.`).
       - Chuan hoa co Open Access / Open Access Diamond sang kieu boolean co ho tro NA.
       - Chuan hoa `SJR Best Quartile` (chi giu Q1-Q4, doi ky hieu thieu `-` thanh None).
       - Bung (explode) cac dong chua nhieu ma ISSN phan cach boi dau phay `,` thanh
         bang tra cuu phang theo khoa `(issn_key, year)`.
       - Khu trung khoa `(issn_key, year)` theo thu tu xac dinh: giu ban ghi co diem
         `sjr_score` cao nhat (neu bang nhau thi uu tien `Sourceid` nho hon).
    3. Hop nhat 2 nguon bang phep ghep ngang (`merge`, them cot) 2 vong:
       - Kiem tra bat bien duy nhat cua khoa bang phai `(issn_key, year)` truoc khi ghep
         de bao dam khong bao gio bi nhan ban dong sai lech so lieu.
       - Vong 1: Ghep trai theo `(issn_l_key, year)` voi `validate="many_to_one"`.
       - Vong 2 (du phong): Voi cac bai chua khop o Vong 1, duyet danh sach `issn` de
         cuu them cac bai khop duoc voi SJR theo tung nam.
       - Phan loai moi bai bao vao dung 1 trong 7 nhom kenh doc lap (tong 100%):
         `Q1`, `Q2`, `Q3`, `Q4`, `No_Rank`, `Independence`, `Unknown`.

Quy uoc tinh 4 khoa thong ke trong `thong_ke_lam_sach` (de kiem thu tinh tay):
    - `gia_tri_thieu`:
        * OpenAlex: so bai thieu quoc gia (k = 0) + so o thieu `issn_l` + so o thieu
          `source_type` + so o thieu o cac cot loi khong duoc phep null.
        * SCImagoJR: so o `SJR Best Quartile` la ky hieu thieu/null + so o `SJR` thieu
          + so o `Issn` thieu/ky hieu thieu + so o `Citations / Doc. (2years)` thieu.
    - `ban_ghi_trung`:
        * OpenAlex: so bai bao trung `work_id` bi loai + so luot tac gia cung quoc gia
          bi trung lap trong cung mot bai bao.
        * SCImagoJR: so dong trung khoa `(issn_key, year)` bi loai sau khi bung da ISSN.
    - `kieu_sai`:
        * OpenAlex: so o `publication_date` dang chuoi can ep sang datetime + so o
          `publication_year`, `cited_by_count` dang chuoi hoac gia tri am can chuyen kieu.
        * SCImagoJR: so o chua dau phay thap phan chau Au `,` hoac chuoi so tren cac cot
          thap phan (`SJR`, `Citations / Doc. (2years)`, `Ref. / Doc.`, `%Female`)
          + so o `year` dang chuoi can ep sang so nguyen.
    - `danh_muc_chuan_hoa`:
        * OpenAlex: so o `issn_l` hop le can bo dau `-`/khoang trang/doi in hoa
          + so o `source_type` hop le can doi chu thuong/cat khoang trang
          + so ma quoc gia can cat khoang trang/doi in hoa.
        * SCImagoJR: so o `Issn` hop le can tach da ma/bo dau `-`/doi in hoa
          + so o `Open Access` va `Open Access Diamond` dang chuoi chuan hoa sang bool
          + so o `SJR Best Quartile` hop le can cat khoang trang/doi in hoa.
"""

# Cho phep dung cu phap chu thich kieu hien dai (vd: `str | Path`) tren moi ban Python 3.10+
from __future__ import annotations
import json
from pathlib import Path
# Any bieu thi kieu du lieu linh hoat cho cac tham so nhan nhieu dang dau vao,
# tranh thong bao loi kiem tra ma nguon (kiem tra kieu tinh)
from typing import Any
import numpy as np
import pandas as pd

# Nhap CauHinh de doc toan bo tham so, ten cot, nguong tu cau_hinh.yaml 
from .cau_hinh import CauHinh
# Nhap lop co so (dung ham kiem_tra_bang) va cac lop ngoai le rieng cua du an
from .lop_co_so import BoNapDuLieu, LoiDuLieu, LoiKhopKhoaError

# Danh sach ten cot so thap phan dinh dang chau Au (dung dau phay ',', can doi sang '.')
# co the xuat hien trong tep CSV SCImagoJR:
# 2 cot dau bat buoc phuc vu phan tich, 2 cot sau la cot mo rong (neu co se dem kieu_sai)
_COT_THAP_PHAN_SJR_BAT_BUOC: tuple[str, ...] = (
    "SJR",
    "Citations / Doc. (2years)",
)
_COT_THAP_PHAN_SJR_MO_RONG: tuple[str, ...] = (
    "Ref. / Doc.",
    "%Female",
)

# 4 khoa bat buoc trong tu dien tra ve cua ham thong_ke_lam_sach (muc 5.2 de bai)
_KHOA_THONG_KE: tuple[str, ...] = (
    "gia_tri_thieu",
    "ban_ghi_trung",
    "kieu_sai",
    "danh_muc_chuan_hoa",
)

# Bo ky hieu thieu mac dinh (dong bo voi cau_hinh.yaml khi goi staticmethod doc lap)
_KY_HIEU_THIEU_MAC_DINH: frozenset[str] = frozenset({"-", "NAN", "NONE"})

# Danh sach thu tu cot chuan cua bang works_sach sau khi ghep va phan 7 nhom
_THU_TU_COT_WORKS_SACH: tuple[str, ...] = (
    "work_id",
    "year",
    "publication_date",
    "giai_doan",
    "primary_topic_id",
    "primary_topic_name",
    "source_type",
    "source_name",
    "issn_l_key",
    "matched_issn_key",
    "match_round",
    "cited_by_count",
    "sjr_source_id",
    "quartile",
    "sjr_score",
    "citations_per_doc_2y",
    "is_open_access",
    "is_oa_diamond",
    "nhom_phan_hang",
    "country_count_k",
    "is_intl_collab",
)


def _la_thieu_don(gia_tri: Any) -> bool:
    """Kiem tra mot gia tri don le co phai null/NaN/None hay khong.
    Neu `gia_tri` la mot `list`, `dict` hoac mang `np.ndarray`, goi truc tiep
    `pd.isna(gia_tri)` se tra ve mang boolean chu khong phai True/False don le,
    Vi vay can kiem tra `isinstance` truoc khi goi `pd.isna`.
    """
    if gia_tri is None:
        return True
    if isinstance(gia_tri, (list, tuple, dict, set, np.ndarray)):
        return False
    return bool(pd.isna(gia_tri))


def _tao_thong_ke_rong() -> dict[str, int]:
    """Tao tu dien thong ke lam sach ban dau voi ca 4 khoa bang 0."""
    return {khoa: 0 for khoa in _KHOA_THONG_KE}


def _cong_thong_ke(a: dict[str, int], b: dict[str, int]) -> dict[str, int]:
    """Cong don hai tu dien thong ke 4 khoa thanh mot tu dien moi."""
    return {khoa: int(a.get(khoa, 0)) + int(b.get(khoa, 0)) for khoa in _KHOA_THONG_KE}


class BoLamSach:
    """Lop xu ly lam sach 4 khuyet tat, ghep 2 nguon 2 vong va phan 7 nhom kenh.

    Lop nay ap dung quan he chua voi doi tuong `CauHinh`
    duoc truyen qua `__init__`. Moi quy tac chuan hoa, ten cot va nguong loc
    deu lay tu `CauHinh` de chuong trinh chay dung ngay ca khi doi tep YAML
    hoac doi bo du lieu dau vao.

    Tham so:
        cau_hinh: Doi tuong CauHinh tuy chon (mac dinh doc tu cau_hinh.yaml).
    Tra ve:
        Doi tuong BoLamSach san sang lam sach va hop nhat du lieu.
    Ngoai le:
        CauHinhKhongHopLeError khi tep cau hinh mac dinh khong hop le.
    """

    def __init__(self, cau_hinh: CauHinh | None = None) -> None:
        """Khoi tao bo lam sach voi doi tuong CauHinh.

        Tham so:
            cau_hinh: Doi tuong CauHinh tuy chon; neu None se doc cau_hinh.yaml.
        Tra ve:
            Khong.
        Ngoai le:
            CauHinhKhongHopLeError khi cau_hinh mac dinh bi loi.
        """

        self._cau_hinh: CauHinh = (
            cau_hinh if cau_hinh is not None else CauHinh.mac_dinh()
        )
        # Luu thong ke 4 loai khuyet tat cua lan chay lam sach gan nhat
        self._thong_ke: dict[str, int] = _tao_thong_ke_rong()
        # Luu chi tiet doi chieu so dong va ket qua ghep 2 vong 
        self._chi_tiet_ghep: dict[str, int] = {
            "so_bai_vao": 0,
            "so_dong_sjr_tho": 0,
            "so_dong_sjr_sau_bung": 0,
            "so_bai_ra": 0,
            "so_dong_work_country": 0,
            "so_trung_khoa_sjr": 0,
            "so_khop_vong_1": 0,
            "so_khop_vong_2": 0,
            "so_khong_khop": 0,
        }

    # ------------------------------------------------------------------
    # CAC THUOC TINH CHI DOC (@property) VA PHUONG THUC DAC BIET
    # ------------------------------------------------------------------

    @property
    def cau_hinh(self) -> CauHinh:
        """Tra ve doi tuong CauHinh dang duoc BoLamSach su dung.

        Tham so:
            Khong.
        Tra ve:
            Doi tuong CauHinh bat bien.
        Ngoai le:
            Khong.
        """
        return self._cau_hinh

    @property
    def thong_ke(self) -> dict[str, int]:
        """Tra ve ban sao tu dien thong ke 4 khuyet tat cua lan chay gan nhat.

        Tham so:
            Khong.
        Tra ve:
            Tu dien gom 4 khoa: gia_tri_thieu, ban_ghi_trung,
            kieu_sai, danh_muc_chuan_hoa.
        Ngoai le:
            Khong.
        """
        return dict(self._thong_ke)

    @property
    def chi_tiet_ghep(self) -> dict[str, int]:
        """Tra ve ban sao chi tiet so dong vao/ra va so bai khop 2 vong ghep.

        Tham so:
            Khong.
        Tra ve:
            Tu dien chi tiet phuc vu ghi nhat ky va kiem chung khong nhan ban dong.
        Ngoai le:
            Khong.
        """
        return dict(self._chi_tiet_ghep)

    def __len__(self) -> int:
        """Tra ve so luong bai bao sach (`so_bai_ra`) tu lan chay gan nhat.

        Tham so:
            Khong.
        Tra ve:
            So nguyen khong am bieu thi so dong cua bang works_sach.
        Ngoai le:
            Khong.
        """
        return self._chi_tiet_ghep["so_bai_ra"]

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien ngan gon trang thai cua BoLamSach.

        Tham so:
            Khong.
        Tra ve:
            Chuoi tom tat so bai sach, so dong quoc gia va tong khuyet tat.
        Ngoai le:
            Khong.
        """
        tong_khuyet_tat = sum(self._thong_ke.values())
        return (
            f"BoLamSach(so_bai_sach={self._chi_tiet_ghep['so_bai_ra']}, "
            f"so_dong_quoc_gia={self._chi_tiet_ghep['so_dong_work_country']}, "
            f"tong_khuyet_tat={tong_khuyet_tat})"
        )

    # ------------------------------------------------------------------
    # CAC PHUONG THUC TINH (@staticmethod) CHUAN HOA TUNG GIA TRI / COT
    # ------------------------------------------------------------------

    @staticmethod
    def chuan_hoa_issn(
        gia_tri: Any,
        ky_hieu_thieu: frozenset[str] = _KY_HIEU_THIEU_MAC_DINH,
    ) -> str | None:
        """Chuan hoa mot ma ISSN ve dang in hoa 8 ky tu khong co dau gach ngang.

        Cong viec:
        - Xoa ki tu trang thua, xoa dau '-', doi thanh in hoa
        - Kiem tra xem co phai o rong that hay o rong dang ky hieu thieu mac dinh "NAN", "-",...

        Tham so:
            gia_tri: Gia tri ma ISSN tho can chuan hoa.
            ky_hieu_thieu: Tap chuoi in hoa duoc xem la gia tri thieu.
        Tra ve:
            Chuoi ISSN da bo dau "-" va in hoa, hoac None neu thieu/rong.
        Ngoai le:
            Khong.
        """
        if _la_thieu_don(gia_tri):
            return None
        # Chuyen ve chuoi, xoa moi khoang trang dau/cuoi, xoa dau '-', doi thanh in hoa
        chuoi_sach = str(gia_tri).strip().replace("-", "").replace(" ", "").upper()
        # Kiem tra neu sau khi don sach la chuoi rong hoac nam trong tap ky hieu thieu -> None
        if not chuoi_sach or chuoi_sach in ky_hieu_thieu:
            return None
        return chuoi_sach

    @staticmethod
    def rut_gon_id_openalex(
        gia_tri: Any,
        ky_hieu_thieu: frozenset[str] = _KY_HIEU_THIEU_MAC_DINH,
    ) -> str | None:
        """Rut gon URL dinh danh OpenAlex thanh ma ngan gon (vd: W1001, T10181).

        Cong viec:
        - Kiem tra xem co phai o rong that hay o rong dang ky hieu thieu mac dinh "NAN", "-",...
        - Loai khoang trang thua va dau '/' o cuoi URL

        Tham so:
            gia_tri: Chuoi URL hoac ma dinh danh OpenAlex tho.
            ky_hieu_thieu: Tap chuoi in hoa duoc xem la gia tri thieu.
        Tra ve:
            Ma ngan da cat khoang trang, hoac None neu gia tri bi thieu/rong.
        Ngoai le:
            Khong.
        """
        if _la_thieu_don(gia_tri):
            return None
        # Loai khoang trang thua va dau '/' du o cuoi URL
        chuoi = str(gia_tri).strip().rstrip("/")
        # Kiem tra neu sau khi don sach la chuoi rong hoac ky hieu thieu
        if not chuoi or chuoi.upper() in ky_hieu_thieu:
            return None
        # Tach theo dau '/' tu phai sang trai 1 lan va lay phan cuoi
        ma_ngan = chuoi.rsplit("/", 1)[-1].strip()
        if not ma_ngan or ma_ngan.upper() in ky_hieu_thieu:
            return None
        return ma_ngan

    @staticmethod
    def chuyen_so_thap_phan_chau_au(
        chuoi_cot: pd.Series,
        ky_hieu_thieu: frozenset[str] = _KY_HIEU_THIEU_MAC_DINH,
    ) -> tuple[pd.Series, int]:
        """Chuyen mot cot so thap phan dinh dang chau Au (dau phay ',') sang float.

        Cong viec:
        - Doi ',' thanh '.'
        - Doi ky hieu thieu '-' thanh NaN
        - Dung pd.to_numeric de ep thanh kieu 'float64'

        Tham so:
            chuoi_cot: Cot Series pandas can chuyen doi.
            ky_hieu_thieu: Tap chuoi in hoa duoc xem la gia tri thieu.
        Tra ve:
            Cap (Series kieu float64, so luong o sai kieu da duoc chuyen doi).
        Ngoai le:
            Khong.
        """
        # Neu cot da la kieu so (int/float), chi can ep float64 va khong co o sai kieu
        if pd.api.types.is_numeric_dtype(chuoi_cot):
            return chuoi_cot.astype("float64"), 0

        # Lay mat na boolean danh dau cac o khong bi null goc
        khong_null = chuoi_cot.notna()
        # Chuyen tam sang chuoi, cat khoang trang 2 dau
        dang_chuoi = chuoi_cot.where(khong_null, "").astype(str).str.strip()
        # Danh dau cac o mang ky hieu thieu (vd: "-", "NAN", "NONE") hoac chuoi rong
        la_thieu = (~khong_null) | (dang_chuoi == "") | (dang_chuoi.str.upper().isin(ky_hieu_thieu))
        # Chi dem cac o thuc su la chuoi (str)
        # map de chon tren toan bo chuoi_cot nhung gia tri chuoi thuc
        dang_chuoi_thuc = chuoi_cot.map(lambda x: isinstance(x, str))
        # Dem so o dang chuoi hop le 
        so_o_sai_kieu = int(((~la_thieu) & dang_chuoi_thuc).sum())

        # Thay dau phay chau Au ',' bang dau cham '.' chuan Python/NumPy
        chuoi_dau_cham = dang_chuoi.where(~la_thieu, np.nan).str.replace(",", ".", regex=False)
        # Ep kieu sang so thuc; gia tri khong hop le (neu co) tu dong thanh NaN
        cot_so = pd.to_numeric(chuoi_dau_cham, errors="coerce").astype("float64")
        return cot_so, so_o_sai_kieu

    @staticmethod
    def chuan_hoa_co_boolean(
        chuoi_cot: pd.Series,
        gia_tri_dung: frozenset[str],
        ky_hieu_thieu: frozenset[str] = _KY_HIEU_THIEU_MAC_DINH,
    ) -> tuple[pd.Series, int]:
        """Chuan hoa cot co dang chuoi ("Yes"/"No") sang kieu boolean co ho tro NA.

        Cong viec:
        - Kiem tra xem co la kieu boolean chua
        - Dang chuoi hop le sang boolean
        - Khoi tao Series boolean

        Tham so:
            chuoi_cot: Cot Series pandas chua gia tri dang "Yes"/"No" hoac bool.
            gia_tri_dung: Tap chuoi chu thuong quy uoc la True.
            ky_hieu_thieu: Tap chuoi in hoa quy uoc la gia tri thieu.
        Tra ve:
            Cap (Series kieu pandas "boolean", so o dang chuoi da duoc chuan hoa).
        Ngoai le:
            Khong.
        """
        # Neu cot da la kieu boolean san (True/False/NA) -> khong can chuan hoa them
        if pd.api.types.is_bool_dtype(chuoi_cot):
            return chuoi_cot.astype("boolean"), 0

        # Lay mat na boolean danh dau cac o khong bi null goc
        khong_null = chuoi_cot.notna()
        # Chuyen tam sang chuoi, cat khoang trang 2 dau
        dang_chuoi = chuoi_cot.where(khong_null, "").astype(str).str.strip()
        # Danh dau cac o mang ky hieu thieu (vd: "-", "NAN", "NONE") hoac chuoi rong
        la_thieu = (~khong_null) | (dang_chuoi == "") | (dang_chuoi.str.upper().isin(ky_hieu_thieu))
        
        # So o dang chuoi hop le (vd: "Yes", "No") da duoc chuan hoa sang True/False
        so_chuan_hoa = int((~la_thieu).sum())

        chu_thuong = dang_chuoi.str.lower()
        # Khoi tao Series kieu "boolean" toan pd.NA, sau do gan True/False cho cac o hop le
        ket_qua = pd.Series(pd.NA, index=chuoi_cot.index, dtype="boolean")
        ket_qua.loc[~la_thieu] = chu_thuong.loc[~la_thieu].isin(gia_tri_dung)
        return ket_qua, so_chuan_hoa

    @staticmethod
    def trich_quoc_gia_khong_trung(
        authorships: Any,
        ky_hieu_thieu: frozenset[str] = _KY_HIEU_THIEU_MAC_DINH,
    ) -> tuple[list[str], int, int]:
        """Trich danh sach ma quoc gia duy nhat tu truong `authorships` cua 1 bai bao.

        Cong viec:
        - Khu trung quoc gia cua tac gia tranh dem nham so quoc gia
        - Khu trung tranh xep nham thanh hop tac quoc te khi nhieu tac gia cung 1 quoc gia
        - Sap xep tang dan theo ma ISO-2

        Tham so:
            authorships: Gia tri truong `authorships` (list[dict], chuoi JSON hoac None).
            ky_hieu_thieu: Tap chuoi in hoa bi loai bo nhu gia tri thieu.
        Tra ve:
            Bo 3: (danh sach ma quoc gia duy nhat da sap xep, so luot trung, so ma chuan hoa).
        Ngoai le:
            Khong.
        """
        du_lieu = authorships
        # Phong truong hop cot authorships dang o dang chuoi JSON
        if isinstance(du_lieu, str):
            chuoi_tho = du_lieu.strip()
            if not chuoi_tho:
                return [], 0, 0
            try:
                du_lieu = json.loads(chuoi_tho)
            except json.JSONDecodeError:
                return [], 0, 0

        # Neu khong phai danh sach/mang hoac rong -> bai bao thieu thong tin quoc gia
        if not isinstance(du_lieu, (list, tuple, np.ndarray)) or len(du_lieu) == 0:
            return [], 0, 0

        # Gom tat ca luot xuat hien ma quoc gia tho cua cac tac gia trong bai
        danh_sach_tho: list[str] = []
        so_ma_chuan_hoa = 0
        for tac_gia in du_lieu:
            # Kiem tra tac_gia dung dinh dang dict cua JSON 
            if not isinstance(tac_gia, dict):
                continue
            cac_quoc_gia = tac_gia.get("countries")
            # Kiem tra quoc gia dung dinh dang cua JSON neu gap (str) ngau nhien thi doi thanh list
            if isinstance(cac_quoc_gia, str):
                cac_quoc_gia = [cac_quoc_gia]
            elif not isinstance(cac_quoc_gia, (list, tuple, np.ndarray)):
                continue
            for ma in cac_quoc_gia:
                if _la_thieu_don(ma):
                    continue
                # Lay va lam sach ma quoc gia
                chuoi_goc = str(ma)
                ma_sach = chuoi_goc.strip().upper()
                # Kiem tra ma co phai rong hay la nam trong ky hieu thieu
                if not ma_sach or ma_sach in ky_hieu_thieu:
                    continue
                # Neu chuoi goc co khoang trang thua hoac chu thuong -> ghi nhan chuan hoa
                if ma_sach != chuoi_goc:
                    so_ma_chuan_hoa += 1
                danh_sach_tho.append(ma_sach)

        if not danh_sach_tho:
            return [], 0, 0

        # Dung set() de khu trung va sorted() de sap xep theo bang chu cai
        quoc_gia_duy_nhat = sorted(set(danh_sach_tho))
        so_luot_trung = len(danh_sach_tho) - len(quoc_gia_duy_nhat)
        return quoc_gia_duy_nhat, so_luot_trung, so_ma_chuan_hoa

    # ------------------------------------------------------------------
    # CAC HAM NOI BO HO TRO NHAN DIEN LUOC DO VA TRICH DANH SACH ISSN
    # ------------------------------------------------------------------

    def _la_bang_sjr(self, df: pd.DataFrame) -> bool:
        """Phan biet bang dau vao thuoc  SCImagoJR hay OpenAlex."""
        cot_hien_co = set(df.columns)
        # Dem so cot khop voi SJR va OpenAlex
        khop_sjr = len(cot_hien_co & set(self._cau_hinh.cot_sjr_lam_sach))
        khop_oa = len(cot_hien_co & set(self._cau_hinh.cot_openalex_bat_buoc))
        return khop_sjr > khop_oa

    def _trich_danh_sach_issn_du_phong(
        self, gia_tri_issn: Any, issn_l_key: str | None
    ) -> list[str]:
        """Chuan hoa mang `issn` thanh danh sach khoa du phong cho vong thu 2 ghep bang.

        Giai thich:
            Mot tap chi thuong co nhieu ma: Ma chinh issn-l va nhieu ma phu issn khac,
            tuy nhien co mot so bai bao neu chi dua vao ma chinh thi khong the tim thay 
            khoa trong bang SCImagoJR de thuc hien ghep. Khi do phai su dung nhung khoa 
            du phong.
        
        Cong viec:
        -Giu nguyen thu tu xuat hien, loai trung lap va bo qua `issn_l_key`
        """
        du_lieu = gia_tri_issn
        if isinstance(du_lieu, str):
            chuoi_tho = du_lieu.strip()
            if not chuoi_tho:
                return []
            try:
                du_lieu = json.loads(chuoi_tho)
            except json.JSONDecodeError:
                # Truong hop chuoi ISSN phan cach boi dau phay (khong phai mang JSON)
                du_lieu = chuoi_tho.split(",")

        if not isinstance(du_lieu, (list, tuple, np.ndarray)):
            return []

        ket_qua: list[str] = []
        da_thay: set[str] = set()
        # Them khoa (chinh) vao da_thay
        if issn_l_key is not None:
            da_thay.add(issn_l_key)

        # Lam viec voi tung khoa phu
        for phan_tu in du_lieu:
            khoa = self.chuan_hoa_issn(phan_tu, self._cau_hinh.ky_hieu_thieu)
            # Kiem tra xem khoa nay phai khoa chinh khong, khong phai -> Them vao ket_qua
            if khoa is not None and khoa not in da_thay:
                da_thay.add(khoa)
                ket_qua.append(khoa)
        return ket_qua

    def _gan_giai_doan(self, cot_nam: pd.Series) -> pd.Series:
        """Gan nhan giai doan (`truoc`/`sau`/...) tu `cau_hinh.giai_doan` bang np.select.

        Cong viec:
        - Tao danh sach cac dieu kien va nhan tuong ung
        - Su dung np.select de gan nhan cho toan bo cot
        """
        # Chuan bi danh sach dieu kien va danh sach nhan tuong ung cho np.select
        cac_dieu_kien: list[pd.Series] = []
        cac_nhan: list[str] = []
        for ten_ky, (nam_dau, nam_cuoi) in self._cau_hinh.giai_doan.items():
            cac_dieu_kien.append((cot_nam >= nam_dau) & (cot_nam <= nam_cuoi))
            cac_nhan.append(ten_ky)

        # Dung np.select de gan nhan cho toan bo cot trong 1 buoc
        mang_kq = np.select(cac_dieu_kien, cac_nhan, default="__NGOAI_KY__")
        # Chuyen gia tri ngoai khoang cau hinh thanh None
        ket_qua = pd.Series(mang_kq, index=cot_nam.index, dtype="object")
        ket_qua = ket_qua.where(ket_qua != "__NGOAI_KY__", None)
        return ket_qua

    # ------------------------------------------------------------------
    # GIAI DOAN 1: LAM SACH BANG OPENALEX
    # ------------------------------------------------------------------

    def lam_sach_openalex(
        self,
        df_oa: pd.DataFrame,
        ten_tep: Path | str = "",
    ) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, int]]:
        """Lam sach bang bai bao OpenAlex va tach bang `work_country_sach`.
        
        Tham so:
            df_oa: Bang du lieu tho OpenAlex .
            ten_tep: Duong dan/ten tep ngu canh de bao loi ro rang khi co ngoai le.
        Tra ve:
            Tuple bo 3 gia tri: (df_oa_sach, work_country_sach, thong_ke_oa).
        Ngoai le:
            LoiDuLieu: Khi bang rong hoac cot loi toan gia tri thieu.
            ThieuCotError: Khi bang thieu cot bat buoc trong `cot_openalex_bat_buoc`.

        Cong viec:
        Buoc 1: Kiem tra 3 dieu kien: khong rong, du 11 cot, 6 cot loi khong toan null
        Buoc 2: Dem gia tri thieu o cac cot loi
        Buoc 3: Rut gon va khu trung ma bai bao
        Buoc 4: Chuyen kieu cot `publication_date`: chuoi (str) -> datetime64[ns])
        Buoc 5: Chuyen kieu cot `publication_year` sang so nguyen `year`
        Buoc 6: Chuyen kieu cot `cited_by_count` sang so nguyen khong am
        Buoc 7: Chuan hoa `primary_topic_id`, `primary_topic_name`, `source_name`
        Buoc 8: Chuan hoa `source_type`: cat khoang trang, doi chu thuong, xu ly thieu
        Buoc 9: Chuan hoa khoa `issn_l` -> `issn_l_key` va mang cac khoa `issn`
        Buoc 10: Trich va khu trung quoc gia tung bai
        """
        ch = self._cau_hinh
        # Buoc 1: Kiem tra 3 dieu kien bien: khong rong, du 11 cot, 6 cot loi khong toan null
        BoNapDuLieu.kiem_tra_bang(
            df_oa,
            ch.cot_openalex_bat_buoc,
            ch.cot_openalex_khong_toan_null,
            ten_tep=ten_tep,
        )

        # Tao ban sao doc lap de khong lam thay doi df_oa goc truyen vao
        df = df_oa.copy()
        tk = _tao_thong_ke_rong()

        # Buoc 2: Dem gia tri thieu o cac cot loi truoc khi chuyen kieu/loc
        for cot_loi in ch.cot_openalex_khong_toan_null:
            tk["gia_tri_thieu"] += int(df[cot_loi].isna().sum())

        # Buoc 3: Rut gon va chuan hoa ma bai bao `work_id`, khu trung theo `work_id`
        df["work_id"] = df["id"].map(
            lambda v: self.rut_gon_id_openalex(v, ch.ky_hieu_thieu)
        )
        # Truong hop cot 'id' bi loi (khong co gia tri hop le nao)
        if df["work_id"].isna().all():
            raise LoiDuLieu(f"Cot 'id' khong co gia tri hop le nao ({ten_tep}).")

        # Loai cac dong thieu work_id 
        df = df.dropna(subset=["work_id"]).copy()
        so_truoc_khu_trung = len(df)
        # Giu ban ghi xuat hien dau tien de bao dam tinh xac dinh (deterministic)
        df = df.drop_duplicates(subset=["work_id"], keep="first").reset_index(drop=True)
        tk["ban_ghi_trung"] += so_truoc_khu_trung - len(df)

        # Buoc 4: Chuyen kieu cot `publication_date` chuoi (str) -> datetime64[ns]
        # Kiem tra xem cot 'publication_date' da thuoc kieu datetime nao chua
        if not pd.api.types.is_datetime64_any_dtype(df["publication_date"]):
            tk["kieu_sai"] += int(df["publication_date"].notna().sum())
        # Ep kieu ngang thang sang datetime64[ns] va bien gia tri loi thanh NaT
        df["publication_date"] = pd.to_datetime(df["publication_date"], errors="coerce")

        # Buoc 5: Chuyen kieu cot `publication_year` sang so nguyen `year`
        # Kiem tra xem cot 'puplication_year' co thuoc kieu so hay khong
        if not pd.api.types.is_numeric_dtype(df["publication_year"]):
            tk["kieu_sai"] += int(df["publication_year"].notna().sum())
        # Ep kieu nam sang so nguyen va bien gia tri loi thanh NaN
        nam_so = pd.to_numeric(df["publication_year"], errors="coerce")
        # Truong hop khong co nam nao hop le
        if nam_so.isna().all():
            raise LoiDuLieu(
                f"Cot 'publication_year' toan gia tri khong hop le ({ten_tep})."
            )
        # Loai bo cac dong co nam khong hop le 
        hop_le_nam = nam_so.notna()
        df = df.loc[hop_le_nam].copy().reset_index(drop=True)
        df["year"] = nam_so.loc[hop_le_nam].astype("int64").to_numpy()

        # Buoc 6: Chuyen kieu cot `cited_by_count` sang so nguyen khong am
        # Kiem tra cot 'cited_by_count' co phai so hay khong
        if not pd.api.types.is_numeric_dtype(df["cited_by_count"]):
            tk["kieu_sai"] += int(df["cited_by_count"].notna().sum())
        # Ep kieu sang so nguyen va bien gia tri loi thanh NaN
        trich_dan_so = pd.to_numeric(df["cited_by_count"], errors="coerce")
        if trich_dan_so.isna().all():
            raise LoiDuLieu(
                f"Cot 'cited_by_count' toan gia tri khong hop le ({ten_tep})."
            )
        # Neu co gia tri am do loi du lieu -> dem vao kieu_sai va chan duoi ve 0
        so_am = int((trich_dan_so < 0).sum())
        tk["kieu_sai"] += so_am
        # Moi gia tri bi thieu dien 0, moi gia tri nho hon 0 dien 0
        df["cited_by_count"] = trich_dan_so.fillna(0).clip(lower=0).astype("int64")

        # Buoc 7: Chuan hoa `primary_topic_id`, `primary_topic_name`, `source_name`
        df["primary_topic_id"] = df["primary_topic_id"].map(
            lambda v: self.rut_gon_id_openalex(v, ch.ky_hieu_thieu)
        )
        # (a or b) -> a neu a True, b neu a False
        df["primary_topic_name"] = df["primary_topic_name"].map(
            lambda v: None if _la_thieu_don(v) else (str(v).strip() or None)
        )
        df["source_name"] = df["source_name"].map(
            lambda v: None if _la_thieu_don(v) else (str(v).strip() or None)
        )

        # Buoc 8: Chuan hoa `source_type`: cat khoang trang, doi chu thuong, xu ly thieu
        st_sach: list[str | None] = []
        for gia_tri in df["source_type"]:
            # Kiem tra xem gia tri co thieu hay khong
            if _la_thieu_don(gia_tri):
                tk["gia_tri_thieu"] += 1
                st_sach.append(None)
                continue
            # Cat khoang trang, doi chu thuong
            chuoi_goc = str(gia_tri)
            chuoi_chuan = chuoi_goc.strip().lower()
            # Kiem tra gia tri thieu 1 lan nua tranh cac truong hop dac biet
            if not chuoi_chuan or chuoi_chuan.upper() in ch.ky_hieu_thieu:
                tk["gia_tri_thieu"] += 1
                st_sach.append(None)
                continue
            if chuoi_chuan != chuoi_goc:
                tk["danh_muc_chuan_hoa"] += 1
            st_sach.append(chuoi_chuan)
        df["source_type"] = pd.Series(st_sach, index=df.index, dtype="object")

        # Buoc 9: Chuan hoa khoa `issn_l` -> `issn_l_key` va mang `issn` cho Vong 2
        issn_l_keys: list[str | None] = []
        for gia_tri in df["issn_l"]:
            khoa_sach = self.chuan_hoa_issn(gia_tri, ch.ky_hieu_thieu)
            if khoa_sach is None:
                tk["gia_tri_thieu"] += 1
            elif str(gia_tri) != khoa_sach:
                # Ghi nhan da chuan hoa issn thanh cong: da bo dau '-', khoang trang, in hoa ma ISSN
                tk["danh_muc_chuan_hoa"] += 1
            issn_l_keys.append(khoa_sach)
        df["issn_l_key"] = pd.Series(issn_l_keys, index=df.index, dtype="object")

        # Them ca nhung khoa du phong cho ghep bang
        df["_issn_du_phong"] = [
            self._trich_danh_sach_issn_du_phong(ds_issn, il_key)
            for ds_issn, il_key in zip(df["issn"], df["issn_l_key"])
        ]

        # Buoc 10: Trich va khu trung quoc gia tung bai 
        # Danh sach cac quoc gia (duy nhat)
        ds_k: list[int] = []
        # Danh sach co T/F hop tac quoc te
        ds_intl: list[Any] = []
        # Dong bang work_country_sach
        dong_work_country: list[dict[str, Any]] = []
        nguong_qt = ch.nguong_hop_tac_quoc_te

        for work_id, auths in zip(df["work_id"], df["authorships"]):
            cac_nuoc, so_trung_nuoc, so_nuoc_chuan_hoa = (
                self.trich_quoc_gia_khong_trung(auths, ch.ky_hieu_thieu)
            )
            tk["ban_ghi_trung"] += so_trung_nuoc
            tk["danh_muc_chuan_hoa"] += so_nuoc_chuan_hoa

            k = len(cac_nuoc)
            ds_k.append(k)
            if k == 0:
                # Bai thieu quoc gia: giu trong works_sach gan NA
                tk["gia_tri_thieu"] += 1
                ds_intl.append(pd.NA)
            else:
                # k >= nguong -> Hop tac quoc te (True); 
                # k == 1 -> Noi dia (False)
                ds_intl.append(k >= nguong_qt)
                # Trong so la phan cong lao moi nuoc dong gop vao 1 bai bao
                trong_so = 1.0 / float(k)
                for ma_nuoc in cac_nuoc:
                    dong_work_country.append(
                        {
                            "work_id": work_id,
                            "country_code": ma_nuoc,
                            "weight": trong_so,
                        }
                    )

        df["country_count_k"] = pd.Series(ds_k, index=df.index, dtype="int64")
        df["is_intl_collab"] = pd.Series(ds_intl, index=df.index, dtype="boolean")
        df["giai_doan"] = self._gan_giai_doan(df["year"])

        # Tao bang work_country_sach voi dung 3 cot chuan 
        if dong_work_country:
            df_wc = pd.DataFrame(dong_work_country)
            df_wc["weight"] = df_wc["weight"].astype("float64")
        else:
            # Tat ca cac bai bao deu thieu quoc gia -> tao DataFrame rong du 3 cot tranh loi
            df_wc = pd.DataFrame(
                {
                    "work_id": pd.Series(dtype="object"),
                    "country_code": pd.Series(dtype="object"),
                    "weight": pd.Series(dtype="float64"),
                }
            )

        # Chi giu cac cot sach cua OpenAlex (bo cac cot `id`, `issn`, `authorships`)
        cac_cot_oa_sach = [
            "work_id",
            "year",
            "publication_date",
            "giai_doan",
            "primary_topic_id",
            "primary_topic_name",
            "source_type",
            "source_name",
            "issn_l_key",
            "_issn_du_phong",
            "cited_by_count",
            "country_count_k",
            "is_intl_collab",
        ]
        return df[cac_cot_oa_sach].copy(), df_wc, tk

    # ------------------------------------------------------------------
    # GIAI DOAN 2: LAM SACH BANG SCIMAGOJR VA BUNG DA MA ISSN
    # ------------------------------------------------------------------

    def lam_sach_sjr(
        self,
        df_sjr: pd.DataFrame,
        ten_tep: Path | str = "",
    ) -> tuple[pd.DataFrame, dict[str, int], int]:
        """Lam sach bang SCImagoJR, bung da ma ISSN va khu trung khoa (issn_key, year).

        Tham so:
            df_sjr: Bang du lieu tho SCImagoJR (da nap tu CSV va bo sung cot `year`).
            ten_tep: Duong dan/ten tep ngu canh de bao loi ro rang khi co ngoai le.
        Tra ve:
            Bo 3 gia tri: (df_sjr_sach, thong_ke_sjr, so_trung_khoa_sjr).
            Moi dong trong `df_sjr_sach` co cap khoa `(issn_key, year)` duy nhat.
        Ngoai le:
            LoiDuLieu: Khi bang rong, cot loi toan null hoac khong con ma ISSN hop le.
            ThieuCotError: Khi bang thieu cot bat buoc trong `cot_sjr_lam_sach`.
            LoiKhopKhoaError: Khi khoa `(issn_key, year)` khong duy nhat sau khu trung.

        Cong viec:
        Buoc 1: Kiem tra bang SJR khong rong, du cot lam sach va cot loi khong toan null
        Buoc 2: Ep kieu cot `year` sang so nguyen int64
        Buoc 3: Chuyen doi cac cot so thap phan dinh dang chau Au
        Buoc 4: Chuan hoa `SJR Best Quartile` 
        Buoc 5: Chuan hoa Open Access va Open Access Diamond sang boolean co ho tro NA
        Buoc 6: Tach nhieu ma ISSN trong cung 1 o va dem khuyet tat
        Buoc 7: Sap xep va khu trung khoa
        """
        ch = self._cau_hinh
        # Buoc 1: Kiem tra bang SJR khong rong, du cot lam sach va cot loi khong toan null
        BoNapDuLieu.kiem_tra_bang(
            df_sjr,
            ch.cot_sjr_lam_sach,
            ch.cot_sjr_khong_toan_null,
            ten_tep=ten_tep,
        )

        # Tao ban sao tranh lam hong du lieu goc
        df = df_sjr.copy()
        tk = _tao_thong_ke_rong()

        # Buoc 2: Ep kieu cot `year` sang so nguyen int64
        if not pd.api.types.is_numeric_dtype(df["year"]):
            tk["kieu_sai"] += int(df["year"].notna().sum())
        nam_so = pd.to_numeric(df["year"], errors="coerce")
        if nam_so.isna().all():
            raise LoiDuLieu(f"Cot 'year' cua SCImagoJR toan gia tri loi ({ten_tep}).")
        # Loc ra nhung gia tri thieu
        df = df.loc[nam_so.notna()].copy().reset_index(drop=True)
        # Ep kieu cac gia tri hop le
        df["year"] = nam_so.loc[nam_so.notna()].astype("int64").to_numpy()

        # Buoc 3: Chuyen doi cac cot so thap phan dinh dang chau Au (',' -> '.')
        sjr_score, loi_sjr = self.chuyen_so_thap_phan_chau_au(
            df["SJR"], ch.ky_hieu_thieu
        )
        cit_2y, loi_cit = self.chuyen_so_thap_phan_chau_au(
            df["Citations / Doc. (2years)"], ch.ky_hieu_thieu
        )
        tk["kieu_sai"] += loi_sjr + loi_cit
        # Dem them o sai kieu dau phay chau Au o cac cot mo rong 
        for cot_phu in _COT_THAP_PHAN_SJR_MO_RONG:
            if cot_phu in df.columns:
                _, loi_phu = self.chuyen_so_thap_phan_chau_au(
                    df[cot_phu], ch.ky_hieu_thieu
                )
                tk["kieu_sai"] += loi_phu

        # Dem gia tri thieu o SJR va Citations / Doc. (2years) sau khi ep kieu
        tk["gia_tri_thieu"] += int(sjr_score.isna().sum()) + int(cit_2y.isna().sum())
        df["sjr_score"] = sjr_score
        df["citations_per_doc_2y"] = cit_2y

        # Buoc 4: Chuan hoa `SJR Best Quartile` (chi giu cac hang trong cau_hinh.nhom_quartile)
        tap_quartile = set(ch.nhom_quartile) # {"Q1", "Q2", "Q3", "Q4"}
        q_sach: list[str | None] = []
        for gia_tri in df["SJR Best Quartile"]:
            # Kiem tra gia tri thieu
            if _la_thieu_don(gia_tri):
                tk["gia_tri_thieu"] += 1
                q_sach.append(None)
                continue
            # Cat khoang trong, doi in hoa
            chuoi_goc = str(gia_tri)
            chuoi_chuan = chuoi_goc.strip().upper()
            if chuoi_chuan in tap_quartile:
                if chuoi_chuan != chuoi_goc:
                    tk["danh_muc_chuan_hoa"] += 1
                q_sach.append(chuoi_chuan)
            else:
                # Ky hieu "-" hoac gia tri ngoai Q1->Q4 duoc chuyen thanh None
                tk["gia_tri_thieu"] += 1
                q_sach.append(None)
        df["quartile"] = pd.Series(q_sach, index=df.index, dtype="object")

        # Buoc 5: Chuan hoa co Open Access va Open Access Diamond sang boolean co ho tro NA
        oa_bool, so_chuan_oa = self.chuan_hoa_co_boolean(
            df["Open Access"], ch.gia_tri_dung_oa, ch.ky_hieu_thieu
        )
        oad_bool, so_chuan_oad = self.chuan_hoa_co_boolean(
            df["Open Access Diamond"], ch.gia_tri_dung_oa, ch.ky_hieu_thieu
        )
        tk["danh_muc_chuan_hoa"] += so_chuan_oa + so_chuan_oad
        df["is_open_access"] = oa_bool
        df["is_oa_diamond"] = oad_bool

        # Chuan bi cot sjr_source_id de khu trung SJR (Neu co)
        co_source_id = "Sourceid" in df.columns
        if co_source_id:
            df["sjr_source_id"] = pd.to_numeric(
                df["Sourceid"], errors="coerce"
            ).astype("Int64")

        # Buoc 6: Tach nhieu ma ISSN trong cung 1 o va dem khuyet tat
        danh_sach_tach: list[list[str]] = []
        for gia_tri in df["Issn"]:
            # Kiem tra gia tri thieu
            if _la_thieu_don(gia_tri):
                tk["gia_tri_thieu"] += 1
                danh_sach_tach.append([])
                continue
            # Thuc hien tach cac ma
            chuoi_goc = str(gia_tri)
            cac_phan = chuoi_goc.split(",")
            cac_ma_hop_le: list[str] = []
            for phan in cac_phan:
                # Chuan hoa tung ma
                ma = self.chuan_hoa_issn(phan, ch.ky_hieu_thieu)
                if ma is not None:
                    cac_ma_hop_le.append(ma)

            if not cac_ma_hop_le:
                # Truong hop Issn la "-" hoac toan ky hieu thieu
                tk["gia_tri_thieu"] += 1
            elif len(cac_ma_hop_le) > 1 or chuoi_goc != cac_ma_hop_le[0]:
                # Ghi nhan da tach ma ISSN thanh cong
                tk["danh_muc_chuan_hoa"] += 1
            # Khu trung trong cung 1 dong, lap lai cung 1 ma Issn
            # Giong set nhung van giu nguyen thu tu ban dau cua cac ma
            danh_sach_tach.append(list(dict.fromkeys(cac_ma_hop_le)))

        df["issn_key"] = danh_sach_tach
        # Chon danh sach cot can giu truoc khi bung ra thanh cac hang
        cot_giu = [
            "issn_key",
            "year",
            "sjr_score",
            "quartile",
            "citations_per_doc_2y",
            "is_open_access",
            "is_oa_diamond",
        ]
        if co_source_id:
            cot_giu.append("sjr_source_id")

        # Bung cot "issn_key" nhan moi dong thanh nhieu dong tuong ung tung ma ISSN hop le
        df_bung = df[cot_giu].explode("issn_key", ignore_index=True)
        # Loai bo cac dong khong co ma ISSN hop le
        df_bung = df_bung.dropna(subset=["issn_key"]).reset_index(drop=True)
        if df_bung.empty:
            raise LoiDuLieu(
                f"Cot 'Issn' khong co ma ISSN hop le nao sau khi chuan hoa ({ten_tep})."
            )

        # Buoc 7: Sap xep va khu trung khoa (issn_key, year)
        # Khoa (issn_key, year) xac dinh duy nhat.
        # Quy tac: cung (issn_key, year) -> uu tien sjr_score cao nhat (NaN xep cuoi)
        # Neu sjr_score bang nhau thi uu tien sjr_source_id nho nhat.
        cot_sap_xep = ["issn_key", "year", "sjr_score"]
        # True: tang dan, False: giam dan
        chieu_tang = [True, True, False]
        if co_source_id:
            cot_sap_xep.append("sjr_source_id")
            chieu_tang.append(True)

        # kind="mergesort" la thuat toan sap xep on dinh
        # Neu hai dong co cung gia tri o 1 cot thi thu tu ban dau duoc giu nguyen.
        df_bung = df_bung.sort_values(
            by=cot_sap_xep,
            ascending=chieu_tang,
            na_position="last",
            kind="mergesort",
        )
        so_sau_bung = len(df_bung)
        df_sjr_sach = df_bung.drop_duplicates(
            subset=["issn_key", "year"], keep="first"
        ).reset_index(drop=True)
        so_trung_khoa_sjr = so_sau_bung - len(df_sjr_sach)
        tk["ban_ghi_trung"] += so_trung_khoa_sjr

        # Kiem tra khoa (issn_key, year) bat buoc phai duy nhat
        if df_sjr_sach.duplicated(subset=["issn_key", "year"]).any():
            raise LoiKhopKhoaError(
                "Bang SCImagoJR sach van ton tai khoa (issn_key, year) trung lap."
            )

        return df_sjr_sach, tk, so_trung_khoa_sjr

    # ------------------------------------------------------------------
    # GIAI DOAN 3: GHEP HAI NGUON HAI VONG 
    # ------------------------------------------------------------------

    def ghep_hai_vong(
        self,
        df_oa_sach: pd.DataFrame,
        df_sjr_sach: pd.DataFrame,
    ) -> tuple[pd.DataFrame, dict[str, int]]:
        """Ghep 2 vong OpenAlex voi SCImagoJR theo khoa `(issn_key, year)`.

        Quy trinh 2 vong:
            - Vong 1: Ghep bang `issn_l_key` ISSN chinh + `year`.
            - Vong 2: Voi cac bai chua khop o 'Vong 1', duyet danh sach `_issn_du_phong`
              de tim ma ISSN dau tien khop duoc voi SJR cung nam.

        Tham so:
            df_oa_sach: Bang OpenAlex da lam sach (tu `lam_sach_openalex`).
            df_sjr_sach: Bang SCImagoJR da lam sach, duy nhat theo `(issn_key, year)`.
        Tra ve:
            Cap (bang da ghep du cot SJR, tu dien thong ke chi tiet so bai khop tung vong).
        Ngoai le:
            LoiKhopKhoaError: Khi bang SJR co khoa trung/null hoac ghep lam doi so dong.
        """
        # Kiem tra dieu kien tien quyet cua bang phai
        if df_sjr_sach[["issn_key", "year"]].isna().any().any():
            raise LoiKhopKhoaError(
                "Bang SJR sach chua gia tri null o khoa ghep (issn_key, year)."
            )
        if df_sjr_sach.duplicated(subset=["issn_key", "year"]).any():
            raise LoiKhopKhoaError(
                "Khoa ghep (issn_key, year) o bang SJR khong duy nhat."
            )

        so_bai_goc = len(df_oa_sach)
        # Danh sach cac cot thuoc tinh lay tu bang SJR (khong gom 2 cot khoa)
        cot_thuoc_tinh_sjr = [
            c for c in df_sjr_sach.columns if c not in ("issn_key", "year")
        ]

        # VONG 1: Left-merge theo (issn_l_key, year) voi validate="many_to_one"
        # validate="many_to_one" ep pandas kiem tra bang phai duy nhat 1 khoa/dong (chong nhan doi)
        # how="left" giu nguyen so bai bao
        df_ghep = df_oa_sach.merge(
            df_sjr_sach,
            left_on=["issn_l_key", "year"],
            right_on=["issn_key", "year"],
            how="left",
            validate="many_to_one",
            indicator="_trang_thai_v1",
        )

        # Kiem tra bat bien so dong ngay sau 'Vong 1'
        if len(df_ghep) != so_bai_goc:
            raise LoiKhopKhoaError(
                f"Phep ghep Vong 1 lam thay doi so dong: truoc={so_bai_goc}, sau={len(df_ghep)}."
            )

        # Kiem tra cac dong da ghep thanh cong o 'Vong 1'
        khop_v1 = df_ghep["_trang_thai_v1"] == "both"
        so_khop_v1 = int(khop_v1.sum())

        # Ghi nhan ma ISSN da khop va so vong khop (1 = vong 1, 2 = vong 2, 0 = khong khop)
        df_ghep["matched_issn_key"] = pd.Series(
            np.where(khop_v1, df_ghep["issn_l_key"], None),
            index=df_ghep.index,
            dtype="object",
        )
        df_ghep["match_round"] = pd.Series(
            np.where(khop_v1, 1, 0),
            index=df_ghep.index,
            dtype="int64",
        )
        # Xoa cot phu sinh ra tu merge truoc khi buoc sang 'Vong 2'
        df_ghep = df_ghep.drop(columns=["issn_key", "_trang_thai_v1"])

        # VONG 2: Ghep cac bai chua khop Vong 1 bang mang `_issn_du_phong`
        so_khop_v2 = 0
        if "_issn_du_phong" in df_ghep.columns:
            # Tao tap hop cac cap (issn_key, year) cua SCImagoJR de tra cuu
            tap_khoa_sjr: set[tuple[str, int]] = set(
                zip(df_sjr_sach["issn_key"], df_sjr_sach["year"])
            )
            # Cac dong chua ghep duoc o 'Vong 1'
            chi_muc_chua_khop = df_ghep.index[~khop_v1]
            ban_ghi_cuu: list[dict[str, Any]] = []

            for idx in chi_muc_chua_khop:
                # Lay danh sach cac ma du phong
                ds_du_phong = df_ghep.at[idx, "_issn_du_phong"]
                # Bo qua truong hop loi
                if not isinstance(ds_du_phong, list) or not ds_du_phong:
                    continue
                nam_bai = int(df_ghep.at[idx, "year"])
                for ma_thu in ds_du_phong:
                    if (ma_thu, nam_bai) in tap_khoa_sjr:
                        ban_ghi_cuu.append(
                            {
                                "_idx_goc": idx,
                                "issn_key": ma_thu,
                                "year": nam_bai,
                            }
                        )
                        # Dung ngay khi tim thay ma khop dau tien de bao dam 1 bai chi khop 1 dong
                        break

            if ban_ghi_cuu:
                df_cuu = pd.DataFrame(ban_ghi_cuu).merge(
                    df_sjr_sach,
                    on=["issn_key", "year"],
                    how="left",
                    validate="many_to_one",
                )
                so_khop_v2 = len(df_cuu)
                chi_muc_cuu = df_cuu["_idx_goc"].to_numpy()
                # Dien lai cac cot thuoc tinh SJR cho cac dong duoc cuu thanh cong o Vong 2
                for cot in cot_thuoc_tinh_sjr:
                    # Thay the tung o NaN 
                    df_ghep.loc[chi_muc_cuu, cot] = df_cuu[cot].to_numpy()
                df_ghep.loc[chi_muc_cuu, "matched_issn_key"] = (
                    df_cuu["issn_key"].to_numpy()
                )
                df_ghep.loc[chi_muc_cuu, "match_round"] = 2

        # Kiem tra bat bien so dong lan cuoi sau ca 2 vong ghep
        if len(df_ghep) != so_bai_goc:
            raise LoiKhopKhoaError(
                f"Phep ghep 2 vong lam thay doi so dong: truoc={so_bai_goc}, sau={len(df_ghep)}."
            )

        chi_tiet_vong = {
            "so_khop_vong_1": so_khop_v1,
            "so_khop_vong_2": so_khop_v2,
            "so_khong_khop": so_bai_goc - so_khop_v1 - so_khop_v2,
        }
        return df_ghep, chi_tiet_vong

    # ------------------------------------------------------------------
    # GIAI DOAN 4: PHAN LOAI 7 NHOM KENH DOC LAP 
    # ------------------------------------------------------------------

    def phan_loai_7_nhom(self, df_da_ghep: pd.DataFrame) -> pd.DataFrame:
        """Phan loai moi bai bao vao dung 1 trong 7 nhom kenh khong chong lan.

        Thu tu uu tien (lay tu `cau_hinh.yaml`):
            - Co `quartile` thuoc `nhom_quartile` (Q1, Q2, Q3, Q4) -> giu dung `quartile`.
            - Khong co hang Q1-Q4 va `source_type == nguon_journal` -> `nhan_no_rank`.
            - Khong co hang Q1-Q4 va `source_type` thuoc `nguon_independence`
              -> `nhan_independence`.
            - Truong hop con lai -> `nhan_unknown`.

        Tham so:
            df_da_ghep: Bang bai bao da duoc ghep voi SCImagoJR.
        Tra ve:
            Bang pandas hoan chinh co cot `nhom_phan_hang` va sap xep cot chuan.
        Ngoai le:
            ThieuCotError: Khi thieu cot bat buoc de phan nhom.
        """
        ch = self._cau_hinh
        # Tien kiem tra va tao ban sao tranh lam hong du lieu
        BoNapDuLieu.kiem_tra_cot_bat_buoc(df_da_ghep, ("quartile", "source_type"))
        df = df_da_ghep.copy()

        # Cac dieu kien phan nhom theo dung thu tu uu tien
        co_quartile = df["quartile"].isin(ch.nhom_quartile)
        la_journal = df["source_type"] == ch.nguon_journal
        la_independence = df["source_type"].isin(ch.nguon_independence)

        # np.select danh gia tung dieu kien tu tren xuong, khop dau tien la dung
        df["nhom_phan_hang"] = pd.Series(
            np.select(
                [co_quartile, la_journal, la_independence],
                [df["quartile"], ch.nhan_no_rank, ch.nhan_independence],
                default=ch.nhan_unknown,
            ),
            index=df.index,
            dtype="object",
        )

        # Loai bo cot tam `_issn_du_phong` (chua kieu list)
        if "_issn_du_phong" in df.columns:
            df = df.drop(columns=["_issn_du_phong"])

        # Sap xep lai thu tu cot gon gang, de doc 
        cot_uu_tien = [c for c in _THU_TU_COT_WORKS_SACH if c in df.columns]
        cot_con_lai = [c for c in df.columns if c not in cot_uu_tien]
        return df[cot_uu_tien + cot_con_lai].copy()

    # ------------------------------------------------------------------
    # DIEU PHOI TOAN BO KHAU LAM SACH VA GHEP 2 NGUON 
    # ------------------------------------------------------------------

    def ghep_va_phan_nhom(
        self,
        df_oa: pd.DataFrame,
        df_sjr: pd.DataFrame,
        ten_tep_oa: Path | str = "",
        ten_tep_sjr: Path | str = "",
    ) -> tuple[pd.DataFrame, pd.DataFrame]:
        """Thuc hien: lam sach 2 nguon, ghep 2 vong, phan 7 nhom va tach 2 bang.

        Cong viec:
        - Lam sach tung nguon
        - Tach bang work_country_sach va bung da ma ISSN
        - Ghep 2 vong
        - Phan loai 7 nhom
        - Kiem tra ket qua dau ra
        - Cap nhat thong ke 4 khuyet tat va chi tiet ghep cho ghi nhat ky

        Tham so:
            df_oa: Bang du lieu tho OpenAlex.
            df_sjr: Bang du lieu tho SCImagoJR.
            ten_tep_oa: Ten/duong dan tep OpenAlex de hien thi khi bao loi.
            ten_tep_sjr: Ten/duong dan tep SCImagoJR de hien thi khi bao loi.
        Tra ve:
            Cap bang sach `(works_sach, work_country_sach)` san sang cho `BoPhanTich`.
        Ngoai le:
            LoiDuLieu: Khi bang rong hoac cot loi toan gia tri thieu.
            ThieuCotError: Khi thieu cot bat buoc o bat ky bang nao.
            LoiKhopKhoaError: Khi khoa ghep SJR trung hoac ghep lam doi so dong.
        """
        so_bai_vao = 0 if df_oa is None else len(df_oa)
        so_dong_sjr_tho = 0 if df_sjr is None else len(df_sjr)

        # 1. Lam sach nguon OpenAlex va tach bang work_country_sach
        df_oa_sach, df_wc, tk_oa = self.lam_sach_openalex(df_oa, ten_tep=ten_tep_oa)

        # 2. Lam sach nguon SCImagoJR va bung nhieu ma ISSN
        df_sjr_sach, tk_sjr, so_trung_khoa_sjr = self.lam_sach_sjr(
            df_sjr, ten_tep=ten_tep_sjr
        )

        # 3. Ghep 2 vong theo khoa (issn_key, year)
        df_da_ghep, chi_tiet_vong = self.ghep_hai_vong(df_oa_sach, df_sjr_sach)

        # 4. Phan loai 7 nhom kenh doc lap 
        works_sach = self.phan_loai_7_nhom(df_da_ghep)

        # 5. Kiem tra bang dau ra works_sach co du 12 cot bat buoc cua khau phan tich
        BoNapDuLieu.kiem_tra_cot_bat_buoc(
            works_sach, self._cau_hinh.cot_phan_tich_bat_buoc
        )
        BoNapDuLieu.kiem_tra_cot_bat_buoc(
            df_wc, self._cau_hinh.cot_quoc_gia_bat_buoc
        )

        # 6. Cap nhat thong ke 4 khuyet tat va chi tiet ghep cho chay.py ghi nhat ky
        self._thong_ke = _cong_thong_ke(tk_oa, tk_sjr)
        self._chi_tiet_ghep = {
            "so_bai_vao": so_bai_vao,
            "so_dong_sjr_tho": so_dong_sjr_tho,
            "so_dong_sjr_sau_bung": len(df_sjr_sach),
            "so_bai_ra": len(works_sach),
            "so_dong_work_country": len(df_wc),
            "so_trung_khoa_sjr": so_trung_khoa_sjr,
            "so_khop_vong_1": chi_tiet_vong["so_khop_vong_1"],
            "so_khop_vong_2": chi_tiet_vong["so_khop_vong_2"],
            "so_khong_khop": chi_tiet_vong["so_khong_khop"],
        }

        return works_sach, df_wc

    # ------------------------------------------------------------------
    # GIAO DIEN CHO HAI HAM CONG KHAI 
    # ------------------------------------------------------------------

    def lam_sach_bang(
        self,
        df: pd.DataFrame,
        ten_tep: Path | str = "",
    ) -> pd.DataFrame:
        """Tu dong nhan dien va lam sach mot bang tho don le (OpenAlex hoac SCImagoJR).

        Tham so:
            df: Bang du lieu tho OpenAlex hoac SCImagoJR.
            ten_tep: Ten/duong dan tep ngu canh tuy chon de bao loi ro rang.
        Tra ve:
            Bang pandas moi da duoc lam sach (khong sua doi `df` dau vao).
        Ngoai le:
            LoiDuLieu: Khi bang rong hoac cot loi toan gia tri thieu.
            ThieuCotError: Khi bang thieu cot bat buoc.
        """
        if df is None or df.empty:
            ngu_canh = f"Tep '{ten_tep}': " if ten_tep else ""
            raise LoiDuLieu(f"{ngu_canh}Bang du lieu dau vao rong.")

        if self._la_bang_sjr(df):
            df_sjr_sach, tk_sjr, so_trung_khoa = self.lam_sach_sjr(
                df, ten_tep=ten_tep
            )
            self._thong_ke = tk_sjr
            self._chi_tiet_ghep["so_dong_sjr_tho"] = len(df)
            self._chi_tiet_ghep["so_dong_sjr_sau_bung"] = len(df_sjr_sach)
            self._chi_tiet_ghep["so_trung_khoa_sjr"] = so_trung_khoa
            return df_sjr_sach

        df_oa_sach, df_wc, tk_oa = self.lam_sach_openalex(df, ten_tep=ten_tep)
        # Bo cot tam `_issn_du_phong` de bang gon hon va de so sanh 
        if "_issn_du_phong" in df_oa_sach.columns:
            df_oa_sach = df_oa_sach.drop(columns=["_issn_du_phong"])
        self._thong_ke = tk_oa
        self._chi_tiet_ghep["so_bai_vao"] = len(df)
        self._chi_tiet_ghep["so_bai_ra"] = len(df_oa_sach)
        self._chi_tiet_ghep["so_dong_work_country"] = len(df_wc)
        return df_oa_sach

    def tinh_thong_ke_lam_sach(
        self,
        truoc: pd.DataFrame,
        sau: pd.DataFrame,
    ) -> dict[str, int]:
        """Tinh thong ke 4 nhom khuyet tat da xu ly giua bang `truoc` va `sau`.

        Tham so:
            truoc: Bang du lieu tho truoc khi lam sach (OpenAlex hoac SCImagoJR).
            sau: Bang du lieu sau khi lam sach.
        Tra ve:
            Tu dien gom dung 4 khoa so nguyen: `gia_tri_thieu`, `ban_ghi_trung`,
            `kieu_sai`, `danh_muc_chuan_hoa`.
        Ngoai le:
            LoiDuLieu: Khi bang `truoc` rong, `sau` khong hop le hoac cot loi toan null.
            ThieuCotError: Khi bang `truoc` thieu cot bat buoc.
        """
        if truoc is None or truoc.empty:
            raise LoiDuLieu("Bang du lieu `truoc` khong duoc rong.")
        if not isinstance(sau, pd.DataFrame):
            raise LoiDuLieu("Tham so `sau` phai la mot pandas DataFrame hop le.")

        # Chay lai quy tac dem tren `truoc` (khong sua doi `truoc`) va doi chieu voi `sau`
        if self._la_bang_sjr(truoc):
            _, tk, _ = self.lam_sach_sjr(truoc)
            # Neu `sau` chua duoc khu trung khoa hay la mot bang tho chua lam sach
            if "issn_key" not in sau.columns:
                tk["ban_ghi_trung"] = 0
            else:
                trung_con_lai = int(
                    sau.duplicated(subset=["issn_key", "year"]).sum()
                    if "year" in sau.columns
                    else 0
                )
                tk["ban_ghi_trung"] = max(0, tk["ban_ghi_trung"] - trung_con_lai)
            return {khoa: int(tk[khoa]) for khoa in _KHOA_THONG_KE}

        _, _, tk = self.lam_sach_openalex(truoc)
        # Neu `sau` van con chua cac dong trung `work_id`, tru di so dong trung chua khu
        if "work_id" in sau.columns:
            trung_con_lai = int(sau["work_id"].duplicated().sum())
            tk["ban_ghi_trung"] = max(0, tk["ban_ghi_trung"] - trung_con_lai)
        return {khoa: int(tk[khoa]) for khoa in _KHOA_THONG_KE}


# ----------------------------------------------------------------------
# HAI HAM LOP VO MONG
# ----------------------------------------------------------------------


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Ham vo mong lam sach bang du lieu tho (OpenAlex hoac SCImagoJR).

    Tham so:
        df: Bang du lieu tho OpenAlex hoac SCImagoJR can lam sach.
    Tra ve:
        Bang pandas moi da qua xu ly lam sach (khong thay doi `df` dau vao).
    Ngoai le:
        LoiDuLieu: Khi bang rong hoac cot loi toan gia tri thieu.
        ThieuCotError: Khi bang thieu mot hoac nhieu cot bat buoc.
    """
    return BoLamSach().lam_sach_bang(df)


def thong_ke_lam_sach(
    truoc: pd.DataFrame, sau: pd.DataFrame
) -> dict[str, int]:
    """Ham vo mong tinh thong ke 4 nhom khuyet tat giua bang `truoc` va `sau`.

    Tham so:
        truoc: Bang du lieu tho truoc khi lam sach.
        sau: Bang du lieu da qua xu ly lam sach.
    Tra ve:
        Tu dien gom dung 4 khoa so nguyen: `gia_tri_thieu`, `ban_ghi_trung`,
        `kieu_sai`, `danh_muc_chuan_hoa`.
    Ngoai le:
        LoiDuLieu: Khi bang `truoc` rong, `sau` khong hop le hoac cot loi toan null.
        ThieuCotError: Khi bang `truoc` thieu mot hoac nhieu cot bat buoc.
    """
    return BoLamSach().tinh_thong_ke_lam_sach(truoc, sau)
