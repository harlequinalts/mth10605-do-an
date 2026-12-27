from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from .lop_co_so import CauHinhKhongHopLeError

_TEP_CAU_HINH_MAC_DINH = Path(__file__).resolve().parents[2] / "cau_hinh.yaml"
_KHOA_MAU_TEP_HOP_LE = ("mau_tep_openalex", "mau_tep_sjr")


def _la_int(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _chuoi(v: Any, ten: str) -> str:
    if not isinstance(v, str) or not v.strip():
        raise CauHinhKhongHopLeError(f"'{ten}' phai la chuoi khong rong.")
    return v.strip()


def _ds_chuoi(ds: Any, ten: str, toi_thieu: int = 1) -> tuple[str, ...]:
    if not isinstance(ds, (list, tuple)) or len(ds) < toi_thieu:
        raise CauHinhKhongHopLeError(f"'{ten}' phai la danh sach >= {toi_thieu} chuoi.")
    return tuple(_chuoi(x, ten) for x in ds)


def _anh_xa_chuoi(
    raw: Any, ten: str, khoa_can: tuple[str, ...] = ()
) -> dict[str, str]:
    if not isinstance(raw, dict):
        raise CauHinhKhongHopLeError(f"'{ten}' phai la dict anh xa chuoi.")
    ket_qua: dict[str, str] = {}
    for k, v in raw.items():
        khoa = _chuoi(k, f"{ten}.key")
        if khoa in ket_qua:
            raise CauHinhKhongHopLeError(f"'{ten}' chua khoa trung sau strip: '{khoa}'.")
        ket_qua[khoa] = _chuoi(v, f"{ten}.{khoa}")
    if not all(k in ket_qua for k in khoa_can):
        raise CauHinhKhongHopLeError(f"Khoi '{ten}' thieu khoa bat buoc: {khoa_can}")
    return ket_qua


def _doc_giai_doan(raw: Any) -> dict[str, tuple[int, int]]:
    if not isinstance(raw, dict) or not raw:
        raise CauHinhKhongHopLeError("du_lieu.giai_doan phai la dict khong rong.")
    ket_qua: dict[str, tuple[int, int]] = {}
    for k, cap in raw.items():
        ten = _chuoi(k, "du_lieu.giai_doan.key")
        if ten in ket_qua:
            raise CauHinhKhongHopLeError(
                f"du_lieu.giai_doan chua khoa trung sau strip: '{ten}'."
            )
        if not isinstance(cap, (list, tuple)) or len(cap) != 2:
            raise CauHinhKhongHopLeError(f"Giai doan '{ten}' phai gom dung 2 nam.")
        ket_qua[ten] = (cap[0], cap[1])
    return ket_qua


@dataclass(frozen=True)
class CauHinh:
    """Doc, kiem dinh va cung cap tham so cau hinh bat bien tu cau_hinh.yaml.

    Tham so:
        Cac truong cau hinh du an, duong dan, tep, du lieu, cot, chuan hoa,
        phan tich, bieu do va he thong duoc doc tu tep YAML.
    Tra ve:
        Doi tuong CauHinh bat bien (frozen dataclass).
    Ngoai le:
        CauHinhKhongHopLeError khi bat ky truong nao thieu hoac sai mien gia tri.
    """

    nhom: str
    thanh_vien: tuple[str, ...]
    cau_hoi: str
    nguon_du_lieu: tuple[dict[str, str], ...]
    du_lieu_tho: Path
    du_lieu_trung_gian: Path
    du_lieu_sach: Path
    ket_qua_bang: Path
    ket_qua_hinh: Path
    tom_tat: Path
    nhat_ky: Path
    tep_trung_gian: dict[str, str]
    tep_sach: dict[str, str]
    tep_bang: dict[str, str]
    tep_hinh: dict[str, str]
    mau_tep_openalex: str
    mau_tep_sjr: str
    ky_tu_phan_cach_sjr: str
    ma_hoa_sjr: str
    giai_doan: dict[str, tuple[int, int]]
    cot_openalex_bat_buoc: tuple[str, ...]
    cot_openalex_khong_toan_null: tuple[str, ...]
    cot_sjr_bat_buoc: tuple[str, ...]
    cot_sjr_lam_sach: tuple[str, ...]
    cot_sjr_khong_toan_null: tuple[str, ...]
    cot_phan_tich_bat_buoc: tuple[str, ...]
    cot_phan_tich_khong_toan_null: tuple[str, ...]
    cot_quoc_gia_bat_buoc: tuple[str, ...]
    cot_quoc_gia_khong_toan_null: tuple[str, ...]
    nhom_quartile: tuple[str, ...]
    nguon_journal: str
    nguon_independence: frozenset[str]
    ky_hieu_thieu: frozenset[str]
    gia_tri_dung_oa: frozenset[str]
    nguong_hop_tac_quoc_te: int
    so_bai_toi_thieu: int
    top_n: int
    so_phan_vi_sjr: int
    loai_nam_cuoi: bool
    nhom_phan_hang: tuple[str, ...]
    cot_phan_tang: tuple[str, ...]
    so_chu_so_thap_phan: int
    so_chu_so_phan_tram: int
    nhan_chu_de: dict[str, str]
    nhan_ky: dict[str, str]
    mau_nhom: dict[str, str]
    mau_mac_dinh: str
    seed: int
    dpi: int
    nguon: Path | None = None

    def __post_init__(self) -> None:
        """Kiem dinh mien gia tri va tinh nhat quan cua toan bo truong cau hinh.

        Tham so:
            Khong (chay tu dong ngay sau __init__ cua dataclass).
        Tra ve:
            Khong.
        Ngoai le:
            CauHinhKhongHopLeError khi cau truc, kieu hoac mien gia tri khong hop le.
        """
        if len(self.nguon_du_lieu) < 2:
            raise CauHinhKhongHopLeError("du_an.nguon_du_lieu phai co it nhat 2 nguon.")
        for muc in self.nguon_du_lieu:
            if not isinstance(muc, dict):
                raise CauHinhKhongHopLeError("Moi muc nguon_du_lieu phai la dict.")
            for khoa in ("ten", "loai", "khoa_mau_tep"):
                _chuoi(muc.get(khoa), f"nguon_du_lieu.{khoa}")
            khoa_mau = _chuoi(muc.get("khoa_mau_tep"), "nguon_du_lieu.khoa_mau_tep")
            if khoa_mau not in _KHOA_MAU_TEP_HOP_LE:
                raise CauHinhKhongHopLeError(
                    f"khoa_mau_tep '{khoa_mau}' khong hop le."
                )

        if not self.giai_doan:
            raise CauHinhKhongHopLeError("du_lieu.giai_doan khong duoc rong.")
        for ten, cap in self.giai_doan.items():
            if (
                not isinstance(cap, (list, tuple))
                or len(cap) != 2
                or not (_la_int(cap[0]) and _la_int(cap[1]) and 1900 <= cap[0] <= cap[1] <= 2100)
            ):
                raise CauHinhKhongHopLeError(
                    f"Giai doan '{ten}' phai gom 2 nam tang dan trong [1900, 2100]."
                )
        cac_khoang = sorted(self.giai_doan.items(), key=lambda m: (m[1][0], m[1][1]))
        for i in range(len(cac_khoang) - 1):
            ten1, (_, b1) = cac_khoang[i]
            ten2, (a2, _) = cac_khoang[i + 1]
            if a2 <= b1:
                raise CauHinhKhongHopLeError(
                    f"Cac khoang giai_doan chong lap giua '{ten1}' va '{ten2}'."
                )

        for con, cha in (
            (self.cot_openalex_khong_toan_null, self.cot_openalex_bat_buoc),
            (self.cot_sjr_khong_toan_null, self.cot_sjr_lam_sach),
            (self.cot_phan_tich_khong_toan_null, self.cot_phan_tich_bat_buoc),
            (self.cot_quoc_gia_khong_toan_null, self.cot_quoc_gia_bat_buoc),
        ):
            if not set(con).issubset(cha):
                raise CauHinhKhongHopLeError(
                    f"Danh sach cot khong toan null chua cot ngoai tap bat buoc: {con}"
                )

        if not self.cot_phan_tang or len(set(self.cot_phan_tang)) != len(self.cot_phan_tang):
            raise CauHinhKhongHopLeError("cot_phan_tang phai khong rong va khong trung lap.")
        if not isinstance(self.loai_nam_cuoi, bool):
            raise CauHinhKhongHopLeError("loai_nam_cuoi_khi_kiem_chung phai la bool.")
        if not _la_int(self.seed):
            raise CauHinhKhongHopLeError("seed phai la so nguyen.")

        for ten, gia_tri, nho_nhat, lon_nhat in (
            ("nguong_hop_tac_quoc_te", self.nguong_hop_tac_quoc_te, 2, None),
            ("so_phan_vi_sjr", self.so_phan_vi_sjr, 2, None),
            ("so_bai_toi_thieu", self.so_bai_toi_thieu, 1, None),
            ("top_n", self.top_n, 1, None),
            ("so_chu_so_thap_phan", self.so_chu_so_thap_phan, 0, 10),
            ("so_chu_so_phan_tram", self.so_chu_so_phan_tram, 0, 10),
            ("dpi", self.dpi, 150, None),
        ):
            if not _la_int(gia_tri) or gia_tri < nho_nhat or (
                lon_nhat is not None and gia_tri > lon_nhat
            ):
                raise CauHinhKhongHopLeError(f"Tham so '{ten}' khong hop le: {gia_tri}")

        so_q = len(self.nhom_quartile)
        nhom = self.nhom_phan_hang
        if (
            len(nhom) != so_q + 3
            or nhom[:so_q] != self.nhom_quartile
            or len(set(nhom)) != len(nhom)
        ):
            raise CauHinhKhongHopLeError(
                "nhom_phan_hang phai gom nhom_quartile + 3 nhan khong trung "
                "(No_Rank, Independence, Unknown)."
            )

    @property
    def nhan_no_rank(self) -> str:
        """Tra ve nhan nhom tap chi chua xep hang (No_Rank) tu cau hinh.

        Tham so:
            Khong.
        Tra ve:
            Chuoi ten nhom khong xep hang trong nhom_phan_hang.
        Ngoai le:
            Khong.
        """
        return self.nhom_phan_hang[len(self.nhom_quartile)]

    @property
    def nhan_independence(self) -> str:
        """Tra ve nhan nhom kenh doc lap (Independence) tu cau hinh.

        Tham so:
            Khong.
        Tra ve:
            Chuoi ten nhom kenh doc lap trong nhom_phan_hang.
        Ngoai le:
            Khong.
        """
        return self.nhom_phan_hang[len(self.nhom_quartile) + 1]

    @property
    def nhan_unknown(self) -> str:
        """Tra ve nhan nhom kenh khong ro (Unknown) tu cau hinh.

        Tham so:
            Khong.
        Tra ve:
            Chuoi ten nhom kenh khong ro nguon trong nhom_phan_hang.
        Ngoai le:
            Khong.
        """
        return self.nhom_phan_hang[len(self.nhom_quartile) + 2]

    @classmethod
    def tu_tep(cls, duong_dan: Path | str) -> CauHinh:
        """Doc va kiem dinh cau hinh tu tep YAML.

        Tham so:
            duong_dan: Duong dan toi tep cau_hinh.yaml.
        Tra ve:
            Doi tuong CauHinh bat bien da qua kiem dinh.
        Ngoai le:
            CauHinhKhongHopLeError khi tep thieu, loi cu phap hoac sai mien gia tri.
        """
        path = Path(duong_dan)
        if not path.is_file():
            raise CauHinhKhongHopLeError(f"Khong tim thay tep cau hinh: {path}")
        try:
            raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError) as loi:
            raise CauHinhKhongHopLeError(f"Khong doc duoc {path}: {loi}") from loi
        if not isinstance(raw, dict):
            raise CauHinhKhongHopLeError("Noi dung cau_hinh.yaml phai la dict.")
        try:
            da, dd, tep = raw["du_an"], raw["duong_dan"], raw["tep"]
            dl, cot, ch = raw["du_lieu"], raw["cot"], raw["chuan_hoa"]
            pt, bd, ht = raw["phan_tich"], raw["bieu_do"], raw["he_thong"]
            ind = _ds_chuoi(ch["nguon_independence"], "chuan_hoa.nguon_independence")
            thieu = _ds_chuoi(ch["ky_hieu_thieu"], "chuan_hoa.ky_hieu_thieu")
            oa_ok = _ds_chuoi(ch["gia_tri_dung_oa"], "chuan_hoa.gia_tri_dung_oa")
            return cls(
                nhom=_chuoi(da["nhom"], "du_an.nhom"),
                thanh_vien=_ds_chuoi(da["thanh_vien"], "du_an.thanh_vien"),
                cau_hoi=_chuoi(da["cau_hoi"], "du_an.cau_hoi"),
                nguon_du_lieu=tuple(
                    _anh_xa_chuoi(m, "du_an.nguon_du_lieu") for m in da["nguon_du_lieu"]
                ),
                du_lieu_tho=Path(_chuoi(dd["du_lieu_tho"], "duong_dan.du_lieu_tho")),
                du_lieu_trung_gian=Path(
                    _chuoi(dd["du_lieu_trung_gian"], "duong_dan.du_lieu_trung_gian")
                ),
                du_lieu_sach=Path(_chuoi(dd["du_lieu_sach"], "duong_dan.du_lieu_sach")),
                ket_qua_bang=Path(_chuoi(dd["ket_qua_bang"], "duong_dan.ket_qua_bang")),
                ket_qua_hinh=Path(_chuoi(dd["ket_qua_hinh"], "duong_dan.ket_qua_hinh")),
                tom_tat=Path(_chuoi(dd["tom_tat"], "duong_dan.tom_tat")),
                nhat_ky=Path(_chuoi(dd["nhat_ky"], "duong_dan.nhat_ky")),
                tep_trung_gian=_anh_xa_chuoi(
                    tep["trung_gian"], "tep.trung_gian", ("openalex", "sjr")
                ),
                tep_sach=_anh_xa_chuoi(
                    tep["sach"], "tep.sach", ("works", "work_country", "thong_ke_lam_sach")
                ),
                tep_bang=_anh_xa_chuoi(tep["bang"], "tep.bang", ("b1", "b2", "b3", "b4")),
                tep_hinh=_anh_xa_chuoi(tep["hinh"], "tep.hinh", ("h1", "h2", "h3", "h4")),
                mau_tep_openalex=_chuoi(dl["mau_tep_openalex"], "du_lieu.mau_tep_openalex"),
                mau_tep_sjr=_chuoi(dl["mau_tep_sjr"], "du_lieu.mau_tep_sjr"),
                ky_tu_phan_cach_sjr=_chuoi(
                    dl["ky_tu_phan_cach_sjr"], "du_lieu.ky_tu_phan_cach_sjr"
                ),
                ma_hoa_sjr=_chuoi(dl["ma_hoa_sjr"], "du_lieu.ma_hoa_sjr"),
                giai_doan=_doc_giai_doan(dl["giai_doan"]),
                cot_openalex_bat_buoc=_ds_chuoi(
                    cot["openalex_bat_buoc"], "cot.openalex_bat_buoc"
                ),
                cot_openalex_khong_toan_null=_ds_chuoi(
                    cot["openalex_khong_toan_null"], "cot.openalex_khong_toan_null"
                ),
                cot_sjr_bat_buoc=_ds_chuoi(cot["sjr_bat_buoc"], "cot.sjr_bat_buoc"),
                cot_sjr_lam_sach=_ds_chuoi(cot["sjr_lam_sach"], "cot.sjr_lam_sach"),
                cot_sjr_khong_toan_null=_ds_chuoi(
                    cot["sjr_khong_toan_null"], "cot.sjr_khong_toan_null"
                ),
                cot_phan_tich_bat_buoc=_ds_chuoi(
                    cot["phan_tich_bat_buoc"], "cot.phan_tich_bat_buoc"
                ),
                cot_phan_tich_khong_toan_null=_ds_chuoi(
                    cot["phan_tich_khong_toan_null"], "cot.phan_tich_khong_toan_null"
                ),
                cot_quoc_gia_bat_buoc=_ds_chuoi(
                    cot["quoc_gia_bat_buoc"], "cot.quoc_gia_bat_buoc"
                ),
                cot_quoc_gia_khong_toan_null=_ds_chuoi(
                    cot["quoc_gia_khong_toan_null"], "cot.quoc_gia_khong_toan_null"
                ),
                nhom_quartile=_ds_chuoi(ch["nhom_quartile"], "chuan_hoa.nhom_quartile"),
                nguon_journal=_chuoi(ch["nguon_journal"], "chuan_hoa.nguon_journal").lower(),
                nguon_independence=frozenset(x.lower() for x in ind),
                ky_hieu_thieu=frozenset(x.upper() for x in thieu),
                gia_tri_dung_oa=frozenset(x.lower() for x in oa_ok),
                nguong_hop_tac_quoc_te=ch["nguong_hop_tac_quoc_te"],
                so_bai_toi_thieu=pt["so_bai_toi_thieu"],
                top_n=pt["top_n"],
                so_phan_vi_sjr=pt["so_phan_vi_sjr"],
                loai_nam_cuoi=pt["loai_nam_cuoi_khi_kiem_chung"],
                nhom_phan_hang=_ds_chuoi(pt["nhom_phan_hang"], "phan_tich.nhom_phan_hang", 4),
                cot_phan_tang=_ds_chuoi(pt["cot_phan_tang"], "phan_tich.cot_phan_tang"),
                so_chu_so_thap_phan=pt["so_chu_so_thap_phan"],
                so_chu_so_phan_tram=pt["so_chu_so_phan_tram"],
                nhan_chu_de=_anh_xa_chuoi(bd["nhan_chu_de"], "bieu_do.nhan_chu_de"),
                nhan_ky=_anh_xa_chuoi(bd["nhan_ky"], "bieu_do.nhan_ky"),
                mau_nhom=_anh_xa_chuoi(bd["mau_nhom"], "bieu_do.mau_nhom"),
                mau_mac_dinh=_chuoi(bd["mau_mac_dinh"], "bieu_do.mau_mac_dinh"),
                seed=ht["seed"],
                dpi=ht["dpi"],
                nguon=path,
            )
        except (KeyError, TypeError, ValueError, IndexError, AttributeError) as loi:
            raise CauHinhKhongHopLeError(f"Cau hinh thieu khoa hoac sai kieu: {loi}") from loi

    @classmethod
    def mac_dinh(cls) -> CauHinh:
        """Doc cau hinh mac dinh tu cau_hinh.yaml o thu muc goc.

        Tham so:
            Khong.
        Tra ve:
            Doi tuong CauHinh mac dinh.
        Ngoai le:
            CauHinhKhongHopLeError khi tep cau hinh mac dinh loi.
        """
        return cls.tu_tep(_TEP_CAU_HINH_MAC_DINH)

    @property
    def nguon_du_lieu_mo_ta(self) -> list[dict[str, str]]:
        """Tra ve mo ta cac nguon du lieu cho ket_qua/tom_tat.json.

        Tham so:
            Khong.
        Tra ve:
            Danh sach dict gom ten, loai va duong_dan cua tung nguon.
        Ngoai le:
            Khong.
        """
        bang_mau = {
            "mau_tep_openalex": self.mau_tep_openalex,
            "mau_tep_sjr": self.mau_tep_sjr,
        }
        return [
            {
                "ten": muc["ten"],
                "loai": muc["loai"],
                "duong_dan": (self.du_lieu_tho / bang_mau[muc["khoa_mau_tep"]]).as_posix(),
            }
            for muc in self.nguon_du_lieu
        ]

    def __repr__(self) -> str:
        """Tra ve chuoi tom tat doi tuong CauHinh.

        Tham so:
            Khong.
        Tra ve:
            Chuoi mo ta nguon tep YAML va gia tri seed.
        Ngoai le:
            Khong.
        """
        src = self.nguon.as_posix() if self.nguon else "dict"
        return f"CauHinh(nguon={src!r}, seed={self.seed})"
