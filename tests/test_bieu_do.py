from __future__ import annotations

import subprocess
import sys
from dataclasses import replace
from pathlib import Path
from typing import Any

import pandas as pd
import pytest

from phan_tich.bieu_do import BoVeBieuDo, ve_bieu_do
from phan_tich.cau_hinh import CauHinh
from phan_tich.lop_co_so import LoiDuLieu, ThieuCotError
from phan_tich.phan_tich import BoPhanTich


def test_ve_bieu_do_tao_tep_png_hop_le(tmp_path: Path, du_lieu_sach_mau: Any) -> None:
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


def test_ve_bieu_do_truyen_mot_dataframe(tmp_path: Path, du_lieu_sach_mau: Any) -> None:
    """Kiem tra goi ham cong khai ve_bieu_do(df, thu_muc_ra) voi mot DataFrame don."""
    works, _ = du_lieu_sach_mau
    cac_hinh = ve_bieu_do(works, tmp_path)
    assert len(cac_hinh) >= 2
    assert all(p.is_file() and p.suffix == ".png" and p.stat().st_size > 0 for p in cac_hinh)


def test_ve_bieu_do_khong_nap_matplotlib_khi_import() -> None:
    """Kiem tra import phan_tich khong gay tac dung phu nap matplotlib."""
    goc = Path(__file__).resolve().parents[1]
    kq = subprocess.run(
        [
            sys.executable,
            "-c",
            "import sys; sys.path.insert(0, 'src'); import phan_tich; "
            "assert 'matplotlib' not in sys.modules",
        ],
        cwd=str(goc),
        capture_output=True,
        text=True,
        check=False,
    )
    assert kq.returncode == 0, kq.stderr


def test_ve_bieu_do_thieu_cot_bat_buoc(tmp_path: Path, du_lieu_sach_mau: Any) -> None:
    """Kiem tra ve_bieu_do nem ThieuCotError khi thieu cot bat buoc."""
    works, _ = du_lieu_sach_mau
    works_thieu = works.drop(columns=["cited_by_count"])
    with pytest.raises(ThieuCotError, match="cited_by_count"):
        ve_bieu_do(works_thieu, tmp_path)