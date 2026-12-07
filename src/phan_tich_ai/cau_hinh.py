from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from .lop_co_so import CauHinhKhongHopLeError

KHOI_BAT_BUOC: tuple[str, ...] = (
    "du_an",
    "duoong_dan",
    "tep",
    "du_lieu",
    "cot",
    "chuan_hoa",
    "phan_tich",
    "bieu_do",
    "he_thong",
)

KHOA_THEO_KHOI: dict[str, tuple[str,...]] = {
    "du_an": ("nhom", "thanh-vien", "cau_hoi", "nguon_du_lieu"),
    "duong_dan": (
        "du_lieu_tho",
        "du_lieu_trung_gian",
        "du_lieu_sach",
        "ket_qua_bang",
        "ket_qua_hinh",
        "tom_tat",
        "nhat_ky",
    ),
    "tep": (
        "trung_gian",
        "sach",
        "bang",
        "hinh",
    ),
    "du_lieu": (
        "mau_tep_openalex",
        "mau_tep_sjr",
        "ky_tu_phan_cach_sjr",
        "ma_hoa_sjr",
        "nam_bat_dau",
        "nam_ket_thuc",
        "giai_doan",
    ),
    "cot": (
        "openalex_bat_buoc",
        "openalex_khong_toan_null",
        "openalex_cot_json",
        "sjr_bat_buoc",
        "sjr_lam_sach_bat_buoc",
        "sjr_khong_toan_null",
        "works_sach",
        "phan_tich_bat_buoc",
        "quoc_gia_bat_buoc",
    ),
    "chuan_hoa": (
        "nhom_quartile",
        "nguon_journal",
        "nguon_independence",
        "nhan_khong_xep_hang",
        "nhan_doc_lap",
        "nhan_khong_ro",
        "nhan_giai_doan_khac",
        "ky_hieu_thieu",
        "ky_hieu_quartile_thieu",
        "gia_tri_dung_oa",
        "sjr_cot_trung_loai_bo",
        "sjr_mau_cot_tong_bai",
        "sjr_ten_cot_tong_bai_chuan",
        "nguong_hop_tac_quoc_te",
    ),
    "phan_tich": (
        "so_bai_toi_thieu",
        "top_n",
        "so_phan_vi_sjr",
        "tien_to_phan_vi_sjr",
        "nhan_khong_sjr",
        "loai_nam_cuoi_khi_kiem_chung",
        "nhom_phan_hang",
        "cot_phan_tang",
        "so_chu_so_lam_tron",
        "so_chu_so_lam_tron_pct",
    ),
    "bieu_do": (
        "dpi_toi_thieu",
        "mau_mac_dinh",
        "mau_nhom_phan_hang",
        "nhan_chu_de",
    ),
    "he_thong": (
        "seed",
        "dpi"
    ),
}

KHOA_TEP_CON: dict[str, tuple[str, ...]] = {
    "trung_gian": (
        "openalex",
        "sjr"
    ),
    "sach": (
        "works",
        "works_country",
        "thong_ke_lam_sach",
    ),
    "bang": ("b1", "b2", "b3", "b4"),
    "hinh": ("h1", "h2", "h3", "h4")
}

_TEP_CAU_HINH_MAC_DINH = Path(__file__).resolve().parents[2] / 'cau_hinh.yaml'