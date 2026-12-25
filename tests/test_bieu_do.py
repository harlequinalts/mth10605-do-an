from __future__ import annotations

import pytest
from pathlib import Path
import pandas as pd

from phan_tich_ai import bieu_do
from phan_tich_ai.bieu_do import BoVeBieuDo
from phan_tich_ai.bieu_do import ve_bieu_do
from phan_tich_ai.lop_co_so import LoiDuLieu
from dataclasses import replace
from phan_tich_ai.cau_hinh import CauHinh
from phan_tich_ai.phan_tich import BoPhanTich

def test_tep_png_hop_le(tmp_path: Path, du_lieu_sach_mau) -> None:
    """Kiem tra sinh du 4 bieu do PNG hop le, dung luong > 0."""
    works, wc = du_lieu_sach_mau
    ch_nho = replace(CauHinh.mac_dinh(), so_bai_toi_thieu=1)
    cac_bang, _ = BoPhanTich(works, wc, ch_nho).chay_tat_ca()
    cac_hinh = BoVeBieuDo(ch_nho).ve_tat_ca(cac_bang, tmp_path)
    assert len(cac_hinh) == 4
    assert all(p.is_file() and p.suffix == ".png" and p.stat().st_size > 0 for p in cac_hinh)

def test_ve_bieu_do_bang_rong(tmp_path: Path) -> None:
    """neu bang rong sinh loi exceprion -> LoiDuLieu"""
    with pytest.raises(LoiDuLieu):
        ve_bieu_do(pd.DataFrame(), tmp_path)
