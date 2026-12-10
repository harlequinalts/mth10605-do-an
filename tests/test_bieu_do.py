from __future__ import annotations

import pytest
from pathlib import Path
import pandas as pd

from phan_tich_ai import bieu_do
from phan_tich_ai.bieu_do import BoVeBieuDo
from phan_tich_ai.bieu_do import ve_bieu_do
from phan_tich_ai.lop_co_so import LoiDuLieu

def test_tep_png_hop_le(duong_dan_thu: Path, du_lieu_sach) -> None:
    """kiem tra xem co sinh du it nhat 4 bieu do ung voi 4 bang sach, duong luong > 0 kb va hau to phai png khong"""
    cac_hinh = ve_bieu_do(du_lieu_sach, duong_dan_thu)
    assert len(cac_hinh) >= 4
    assert all(p.is_file() and p.suffix == ".png" and p.stat().st_size > 0 for p in cac_hinh)

def test_ve_bieu_do_bang_rong(tmp_path: Path) -> None:
    """neu bang rong sinh loi exceprion -> LoiDuLieu"""
    with pytest.raises(LoiDuLieu):
        ve_bieu_do(pd.DataFrame(), tmp_path)
