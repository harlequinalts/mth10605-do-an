from dataclasses import dataclass

@classmethod
def CauHinh():
    

def CauHinhBieuDo():
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path
from types import MappingProxyType
from typing import Any, TypedDict

import yaml

from .lop_co_so import CauHinhKhongHopLeError

_TEP_CAU_HINH_MAC_DINH = Path(__file__).resolve().parents[2] / "cau_hinh.yaml"
_KHOA_MAU_TEP_HOP_LE: frozenset[str] = frozenset({"mau_tep_openalex", "mau_tep_sjr"})
_NAM_TOI_THIEU = 1900
_NAM_TOI_DA = 2100
_CHU_SO_TOI_DA = 10


class _DuongDanVaTep(TypedDict):
    """Kieu tu dien chua cac truong duong dan thu muc va anh xa ten tep.

    Tham so:
        Cac khoa duong dan thu muc va ten tep tu khoi duong_dan, tep trong YAML.
    Tra ve:
        Khong (kieu TypedDict phuc vu kiem tra tinh cho _tach_duong_dan_va_tep).
    Ngoai le:
        Khong.
    """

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


class _CotVaChuanHoa(TypedDict):
    """Kieu tu dien chua danh sach cot luoc do va quy tac chuan hoa.

    Tham so:
        Cac khoa cot bat buoc/khong toan null va quy tac chuan hoa tu YAML.
    Tra ve:
        Khong (kieu TypedDict phuc vu kiem tra tinh cho _tach_cot_va_chuan_hoa).
    Ngoai le:
        Khong.
    """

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


def _la_int(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _ds_chuoi(ds: Any, ten: str, toi_thieu: int = 1) -> tuple[str, ...]:
    if not isinstance(ds, list) or len(ds) < toi_thieu or not all(
        isinstance(x, str) and x.strip() for x in ds
    ):
        raise CauHinhKhongHopLeError(f"'{ten}' phai la danh sach >= {toi_thieu} chuoi.")
    return tuple(x.strip() for x in ds)


def _chuoi(v: Any, ten: str) -> str:
    if not isinstance(v, str) or not v.strip():
        raise CauHinhKhongHopLeError(f"'{ten}' phai la chuoi khong rong.")
    return v.strip()


def _chuan_hoa_khoa_khong_trung(dich: Mapping[str, Any], khoa: Any, ten: str) -> str:
    khoa_sach = _chuoi(khoa, f"{ten}.key")
    if khoa_sach in dich:
        raise CauHinhKhongHopLeError(
            f"'{ten}' chua khoa trung sau khi cat khoang trang: '{khoa_sach}'."
        )
    return khoa_sach


def _anh_xa_chuoi(raw: Any, ten: str) -> dict[str, str]:
    if not isinstance(raw, Mapping):
        raise CauHinhKhongHopLeError(f"'{ten}' phai la Mapping anh xa chuoi.")
    ket_qua: dict[str, str] = {}
    for k, v in raw.items():
        khoa_sach = _chuan_hoa_khoa_khong_trung(ket_qua, k, ten)
        ket_qua[khoa_sach] = _chuoi(v, f"{ten}.{khoa_sach}")
    return ket_qua


def _dong_bang_anh_xa_chuoi(val: Any, ten: str) -> MappingProxyType[str, str]:
    return MappingProxyType(_anh_xa_chuoi(val, ten))


def _kiem_tra_tap_con_cot(
    con: tuple[str, ...], cha: tuple[str, ...], ten_con: str, ten_cha: str
) -> None:
    thieu = [c for c in con if c not in cha]
    if thieu:
        raise CauHinhKhongHopLeError(
            f"'{ten_con}' chua cot khong nam trong '{ten_cha}': {thieu}"
        )


def _kiem_tra_nguon_du_lieu(
    nguon_du_lieu: tuple[Mapping[str, str], ...],
) -> tuple[MappingProxyType[str, str], ...]:
    if not isinstance(nguon_du_lieu, (tuple, list)) or len(nguon_du_lieu) < 2:
        raise CauHinhKhongHopLeError(
            "du_an.nguon_du_lieu phai la danh sach/tuple co it nhat 2 nguon."
        )
    ket_qua: list[MappingProxyType[str, str]] = []
    for muc in nguon_du_lieu:
        muc_chuan = _anh_xa_chuoi(muc, "du_an.nguon_du_lieu")
        for k in ("ten", "loai", "khoa_mau_tep"):
            if k not in muc_chuan:
                raise CauHinhKhongHopLeError(
                    "Moi muc du_an.nguon_du_lieu phai co ten, loai, khoa_mau_tep khong rong."
                )
        khoa = muc_chuan["khoa_mau_tep"]
        if khoa not in _KHOA_MAU_TEP_HOP_LE:
            raise CauHinhKhongHopLeError(
                f"khoa_mau_tep '{khoa}' khong nam trong danh sach cho phep "
                f"{sorted(_KHOA_MAU_TEP_HOP_LE)}."
            )
        ket_qua.append(MappingProxyType(muc_chuan))
    return tuple(ket_qua)


def _kiem_tra_giai_doan(
    giai_doan: Mapping[str, tuple[int, int]],
) -> MappingProxyType[str, tuple[int, int]]:
    if not isinstance(giai_doan, Mapping) or not giai_doan:
        raise CauHinhKhongHopLeError("du_lieu.giai_doan phai la Mapping khong rong.")
    chuan: dict[str, tuple[int, int]] = {}
    for ten, cap in giai_doan.items():
        ten_sach = _chuan_hoa_khoa_khong_trung(chuan, ten, "du_lieu.giai_doan")
        if (
            not isinstance(cap, (list, tuple))
            or len(cap) != 2
            or not (_la_int(cap[0]) and _la_int(cap[1]))
            or not (_NAM_TOI_THIEU <= cap[0] <= cap[1] <= _NAM_TOI_DA)
        ):
            raise CauHinhKhongHopLeError(
                f"Giai doan '{ten_sach}' phai gom 2 nam tang dan trong "
                f"[{_NAM_TOI_THIEU}, {_NAM_TOI_DA}]."
            )
        chuan[ten_sach] = (cap[0], cap[1])
    cac_khoang = sorted(chuan.items(), key=lambda muc: (muc[1][0], muc[1][1]))
    for (ten1, (_, b1)), (ten2, (a2, _)) in pairwise(cac_khoang):
        if a2 <= b1:
            raise CauHinhKhongHopLeError(
                f"Cac khoang giai_doan chong lap giua '{ten1}' va '{ten2}'."
            )
    return MappingProxyType(chuan)


def _lay_anh_xa_tep(
    tep_raw: dict[str, Any], nhom: str, khoa_can: tuple[str, ...]
) -> dict[str, str]:
    sub = _anh_xa_chuoi(tep_raw[nhom], f"tep.{nhom}")
    if not all(k in sub for k in khoa_can):
        raise CauHinhKhongHopLeError(f"Khoi 'tep.{nhom}' thieu khoa bat buoc: {khoa_can}")
    return sub


def _tach_duong_dan_va_tep(
    dd: dict[str, Any], tep: dict[str, Any]
) -> _DuongDanVaTep:
    return {
        "du_lieu_tho": Path(_chuoi(dd["du_lieu_tho"], "duong_dan.du_lieu_tho")),
        "du_lieu_trung_gian": Path(
            _chuoi(dd["du_lieu_trung_gian"], "duong_dan.du_lieu_trung_gian")
        ),
        "du_lieu_sach": Path(_chuoi(dd["du_lieu_sach"], "duong_dan.du_lieu_sach")),
        "ket_qua_bang": Path(_chuoi(dd["ket_qua_bang"], "duong_dan.ket_qua_bang")),
        "ket_qua_hinh": Path(_chuoi(dd["ket_qua_hinh"], "duong_dan.ket_qua_hinh")),
        "tom_tat": Path(_chuoi(dd["tom_tat"], "duong_dan.tom_tat")),
        "nhat_ky": Path(_chuoi(dd["nhat_ky"], "duong_dan.nhat_ky")),
        "tep_trung_gian": _lay_anh_xa_tep(tep, "trung_gian", ("openalex", "sjr")),
        "tep_sach": _lay_anh_xa_tep(
            tep, "sach", ("works", "work_country", "thong_ke_lam_sach")
        ),
        "tep_bang": _lay_anh_xa_tep(tep, "bang", ("b1", "b2", "b3", "b4")),
        "tep_hinh": _lay_anh_xa_tep(tep, "hinh", ("h1", "h2", "h3", "h4")),
    }


def _tach_cot_va_chuan_hoa(
    cot: dict[str, Any], ch: dict[str, Any]
) -> _CotVaChuanHoa:
    ind = _ds_chuoi(ch["nguon_independence"], "chuan_hoa.nguon_independence")
    thieu = _ds_chuoi(ch["ky_hieu_thieu"], "chuan_hoa.ky_hieu_thieu")
    oa_ok = _ds_chuoi(ch["gia_tri_dung_oa"], "chuan_hoa.gia_tri_dung_oa")
    return {
        "cot_openalex_bat_buoc": _ds_chuoi(cot["openalex_bat_buoc"], "cot.openalex_bat_buoc"),
        "cot_openalex_khong_toan_null": _ds_chuoi(
            cot["openalex_khong_toan_null"], "cot.openalex_khong_toan_null"
        ),
        "cot_sjr_bat_buoc": _ds_chuoi(cot["sjr_bat_buoc"], "cot.sjr_bat_buoc"),
        "cot_sjr_lam_sach": _ds_chuoi(cot["sjr_lam_sach"], "cot.sjr_lam_sach"),
        "cot_sjr_khong_toan_null": _ds_chuoi(
            cot["sjr_khong_toan_null"], "cot.sjr_khong_toan_null"
        ),
        "cot_phan_tich_bat_buoc": _ds_chuoi(
            cot["phan_tich_bat_buoc"], "cot.phan_tich_bat_buoc"
        ),
        "cot_phan_tich_khong_toan_null": _ds_chuoi(
            cot["phan_tich_khong_toan_null"], "cot.phan_tich_khong_toan_null"
        ),
        "cot_quoc_gia_bat_buoc": _ds_chuoi(cot["quoc_gia_bat_buoc"], "cot.quoc_gia_bat_buoc"),
        "cot_quoc_gia_khong_toan_null": _ds_chuoi(
            cot["quoc_gia_khong_toan_null"], "cot.quoc_gia_khong_toan_null"
        ),
        "nhom_quartile": _ds_chuoi(ch["nhom_quartile"], "chuan_hoa.nhom_quartile"),
        "nguon_journal": _chuoi(ch["nguon_journal"], "chuan_hoa.nguon_journal").lower(),
        "nguon_independence": frozenset(x.strip().lower() for x in ind),
        "ky_hieu_thieu": frozenset(x.strip().upper() for x in thieu),
        "gia_tri_dung_oa": frozenset(x.strip().lower() for x in oa_ok),
        "nguong_hop_tac_quoc_te": ch["nguong_hop_tac_quoc_te"],
    }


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
    nguon_du_lieu: tuple[Mapping[str, str], ...]
    du_lieu_tho: Path
    du_lieu_trung_gian: Path
    du_lieu_sach: Path
    ket_qua_bang: Path
    ket_qua_hinh: Path
    tom_tat: Path
    nhat_ky: Path
    tep_trung_gian: Mapping[str, str]
    tep_sach: Mapping[str, str]
    tep_bang: Mapping[str, str]
    tep_hinh: Mapping[str, str]
    mau_tep_openalex: str
    mau_tep_sjr: str
    ky_tu_phan_cach_sjr: str
    ma_hoa_sjr: str
    giai_doan: Mapping[str, tuple[int, int]]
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
    nhan_chu_de: Mapping[str, str]
    nhan_ky: Mapping[str, str]
    mau_nhom: Mapping[str, str]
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
        object.__setattr__(self, "nguon_du_lieu", _kiem_tra_nguon_du_lieu(self.nguon_du_lieu))
        object.__setattr__(self, "giai_doan", _kiem_tra_giai_doan(self.giai_doan))
        for ten_truong in (
            "tep_trung_gian",
            "tep_sach",
            "tep_bang",
            "tep_hinh",
            "nhan_chu_de",
            "nhan_ky",
            "mau_nhom",
        ):
            object.__setattr__(
                self, ten_truong, _dong_bang_anh_xa_chuoi(getattr(self, ten_truong), ten_truong)
            )
        _kiem_tra_tap_con_cot(
            self.cot_openalex_khong_toan_null,
            self.cot_openalex_bat_buoc,
            "cot_openalex_khong_toan_null",
            "cot_openalex_bat_buoc",
        )
        _kiem_tra_tap_con_cot(
            self.cot_sjr_khong_toan_null,
            self.cot_sjr_lam_sach,
            "cot_sjr_khong_toan_null",
            "cot_sjr_lam_sach",
        )
        _kiem_tra_tap_con_cot(
            self.cot_phan_tich_khong_toan_null,
            self.cot_phan_tich_bat_buoc,
            "cot_phan_tich_khong_toan_null",
            "cot_phan_tich_bat_buoc",
        )
        _kiem_tra_tap_con_cot(
            self.cot_quoc_gia_khong_toan_null,
            self.cot_quoc_gia_bat_buoc,
            "cot_quoc_gia_khong_toan_null",
            "cot_quoc_gia_bat_buoc",
        )
        if not self.cot_phan_tang or len(set(self.cot_phan_tang)) != len(self.cot_phan_tang):
            raise CauHinhKhongHopLeError(
                "cot_phan_tang phai khong rong va khong chua ten cot trung lap."
            )
        if not isinstance(self.loai_nam_cuoi, bool):
            raise CauHinhKhongHopLeError("loai_nam_cuoi_khi_kiem_chung phai la bool.")
        if not (_la_int(self.nguong_hop_tac_quoc_te) and self.nguong_hop_tac_quoc_te >= 2):
            raise CauHinhKhongHopLeError("nguong_hop_tac_quoc_te phai la so nguyen >= 2.")
        if not (_la_int(self.so_phan_vi_sjr) and self.so_phan_vi_sjr >= 2):
            raise CauHinhKhongHopLeError("so_phan_vi_sjr phai la so nguyen >= 2.")
        if not (_la_int(self.so_bai_toi_thieu) and self.so_bai_toi_thieu > 0):
            raise CauHinhKhongHopLeError("so_bai_toi_thieu phai la so nguyen > 0.")
        if not (_la_int(self.top_n) and self.top_n > 0):
            raise CauHinhKhongHopLeError("top_n phai la so nguyen > 0.")
        if not (
            _la_int(self.so_chu_so_thap_phan)
            and 0 <= self.so_chu_so_thap_phan <= _CHU_SO_TOI_DA
        ):
            raise CauHinhKhongHopLeError(
                f"so_chu_so_thap_phan phai la so nguyen trong [0, {_CHU_SO_TOI_DA}]."
            )
        if not (
            _la_int(self.so_chu_so_phan_tram)
            and 0 <= self.so_chu_so_phan_tram <= _CHU_SO_TOI_DA
        ):
            raise CauHinhKhongHopLeError(
                f"so_chu_so_phan_tram phai la so nguyen trong [0, {_CHU_SO_TOI_DA}]."
            )
        nhom = self.nhom_phan_hang
        so_q = len(self.nhom_quartile)
        if (
            len(nhom) != so_q + 3
            or tuple(nhom[:so_q]) != tuple(self.nhom_quartile)
            or len(set(nhom)) != len(nhom)
        ):
            raise CauHinhKhongHopLeError(
                "nhom_phan_hang phai gom nhom_quartile + 3 nhan khong trung "
                "(No_Rank, Independence, Unknown)."
            )
        if not _la_int(self.seed) or not _la_int(self.dpi) or self.dpi < 150:
            raise CauHinhKhongHopLeError("seed phai la so nguyen va dpi phai >= 150.")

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
            Chuoi ten nhom khong ro nguon trong nhom_phan_hang.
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
            return cls(
                nhom=_chuoi(da["nhom"], "du_an.nhom"),
                thanh_vien=_ds_chuoi(da["thanh_vien"], "du_an.thanh_vien"),
                cau_hoi=_chuoi(da["cau_hoi"], "du_an.cau_hoi"),
                nguon_du_lieu=tuple(dict(m) for m in da["nguon_du_lieu"]),
                mau_tep_openalex=_chuoi(dl["mau_tep_openalex"], "du_lieu.mau_tep_openalex"),
                mau_tep_sjr=_chuoi(dl["mau_tep_sjr"], "du_lieu.mau_tep_sjr"),
                ky_tu_phan_cach_sjr=_chuoi(
                    dl["ky_tu_phan_cach_sjr"], "du_lieu.ky_tu_phan_cach_sjr"
                ),
                ma_hoa_sjr=_chuoi(dl["ma_hoa_sjr"], "du_lieu.ma_hoa_sjr"),
                giai_doan=dl["giai_doan"],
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
                **_tach_duong_dan_va_tep(dd, tep),
                **_tach_cot_va_chuan_hoa(cot, ch),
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
        bang_mau = {k: str(getattr(self, k)) for k in _KHOA_MAU_TEP_HOP_LE}
        ket_qua: list[dict[str, str]] = []
        for muc in self.nguon_du_lieu:
            duong_dan = self.du_lieu_tho / bang_mau[str(muc["khoa_mau_tep"])]
            ket_qua.append(
                {
                    "ten": str(muc["ten"]),
                    "loai": str(muc["loai"]),
                    "duong_dan": duong_dan.as_posix(),
                }
            )
        return ket_qua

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
