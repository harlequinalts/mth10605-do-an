from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from .lop_co_so import CauHinhKhongHopLeError

_TEP_CAU_HINH_MAC_DINH = Path(__file__).resolve().parents[2] / "cau_hinh.yaml"


def _la_int(v: Any) -> bool:
    """Kiem tra so nguyen

    Tham so:
        v: data object bat ky
    Tra ve:
        1: Neu la int
        0: Neu khong la int
    Ngoai le:
        Khong co
    """
    return isinstance(v, int) and not isinstance(v, bool)
    # tránh nó là bool do bool 0, bool 1 vẫn tính là int

def _ds_chuoi(
    ds: Any,
    ten: str,
    toi_thieu: int = 1
) -> tuple[str, ...]:
    """Kiem tra tinh hop le cua danh sach va tra ve danh sach dang tuple

    Tham so:
        ds: mot danh sach cac chuoi str
        ten: ten cua danh sach
        toi_thieu: so dong toi thieu cua danh sach
    Tra ve:
        tuple cua danh sach (bien danh sach thanh immutable)
    Ngoai le:
        CauHinhKhongHopLe:
            1. ds khong la list
            2. so dong khong dat toi thieu
            3. ton tai phan tu cua ds khong phai str
            4. ton tai phan tu cua ds la rong
    """
    if not isinstance(ds, list) or len(ds) < toi_thieu or not all(isinstance(x, str) and x.strip() for x in ds):
        raise CauHinhKhongHopLeError(f"'{ten}' phai la danh sach co toi thieu {toi_thieu} chuoi.")
    return tuple(ds)

def _chuoi(
    v: Any,
    ten: str
) -> str:
    """Kiem tra gia tri la chuoi khong rong va cat khoang thua
    
    Tham so:
        v: object bat ky
        ten: ten cua object
    Tra ve:
        chuoi duoc cat khoang thua
    Ngoai le:
        CauHinhKhongHopLeError:
            1. neu v khong phai str
            2. v la chuoi rong/chi chua khoang trang
    """
    if not isinstance(v, str) or not v.strip():
        raise CauHinhKhongHopLeError(f"'{ten}' phai la chuoi khong rong")
    return v.strip()

def _lay_anh_xa_tep(
    tep_raw: dict[str, Any],
    nhom: str,
    khoa_can: tuple[str, ...]
) -> dict[str, str]:
    """Kiem tra va trich xuat danh ten ten tep trong mot nhom cua khoi 'tep'
    
    Tham so:
        tep_raw: tu dien chua du lieu khoi 'tep' doc tu YAML
        nhom: ten nhom tep can lay (vd: 'trung_gian', 'sach', 'bang')
        khoa_con: tuple cac khoa bat buoc phai co trong nhom
    Tra ve:
        dict[str, str] anh xa khoa sang ten tep da duoc cat khoang trang
    Ngoai le:
        CauHinhKhongHopLeError:
            1. sub khong phai la dict
            2. thieu it nhat mot khoa trong khoa_con
            3. ton tai gia tri tep khong phai str/la chuoi rong
    """
    sub = tep_raw[nhom]
    if not isinstance(sub, dict) or not all(k in sub for k in khoa_can):
        raise CauHinhKhongHopLeError(f"Khoi 'tep.{nhom}' thieu khoa bat buoc: {khoa_can}")
    return {str(k): _chuoi(v, f"tep.{nhom}.{k}") for k, v in sub.items()}


@dataclass(frozen=True)
class CauHinh:
    """Doc, kiem tra va cung cap tham so cau hinh immutable tu cau_hinh.yaml"""

    # Quy định cứng cho kiểu dữ liệu của các khoá sẽ dùng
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
    cot_sjr_khong_toan_null: tuple[str, ...]
    cot_phan_tich_bat_buoc: tuple[str, ...]
    cot_quoc_gia_bat_buoc: tuple[str, ...]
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
    nhan_chu_de: dict[str, str]
    seed: int
    dpi: int
    nguon: Path | None = None