from __future__ import annotations

import sys
from dataclasses import replace
from pathlib import Path

import pandas as pd
import pytest

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from phan_tich.cau_hinh import CauHinh
from phan_tich.lop_co_so import CauHinhKhongHopLeError, LoiDuLieu, ThieuCotError
from phan_tich.phan_tich import BoPhanTich, tong_hop, tra_loi_cau_hoi


def _du_lieu_mau() -> pd.DataFrame:
    return pd.DataFrame([
        {
            "work_id": "W1", "year": 2022, "giai_doan": "2022-2025",
            "primary_topic_id": "T1", "primary_topic_name": "NLP", "cited_by_count": 10,
            "citations_per_doc_2y": 5.0, "sjr_score": 1.0,
            "quartile": "Q2", "nhom_phan_hang": "Q2",
            "country_count_k": 1, "is_intl_collab": False,
        },
        {
            "work_id": "W2", "year": 2022, "giai_doan": "2022-2025",
            "primary_topic_id": "T1", "primary_topic_name": "NLP", "cited_by_count": 20,
            "citations_per_doc_2y": 5.0, "sjr_score": 1.0,
            "quartile": "Q2", "nhom_phan_hang": "Q2",
            "country_count_k": 2, "is_intl_collab": True,
        },
        {
            "work_id": "W3", "year": 2022, "giai_doan": "2022-2025",
            "primary_topic_id": "T1", "primary_topic_name": "NLP", "cited_by_count": 20,
            "citations_per_doc_2y": 10.0, "sjr_score": 4.0,
            "quartile": "Q1", "nhom_phan_hang": "Q1",
            "country_count_k": 1, "is_intl_collab": False,
        },
        {
            "work_id": "W4", "year": 2022, "giai_doan": "2022-2025",
            "primary_topic_id": "T1", "primary_topic_name": "NLP", "cited_by_count": 30,
            "citations_per_doc_2y": 10.0, "sjr_score": 4.0,
            "quartile": "Q1", "nhom_phan_hang": "Q1",
            "country_count_k": 2, "is_intl_collab": True,
        },
        {
            "work_id": "W5", "year": 2022, "giai_doan": "2022-2025",
            "primary_topic_id": "T1", "primary_topic_name": "NLP", "cited_by_count": 20,
            "citations_per_doc_2y": 0.0, "sjr_score": None,
            "quartile": None, "nhom_phan_hang": "No_Rank",
            "country_count_k": 1, "is_intl_collab": False,
        },
    ])


def _quoc_gia_mau() -> pd.DataFrame:
    return pd.DataFrame(
        [
            ("W1", "VN", 1.0), ("W2", "VN", 0.5), ("W2", "US", 0.5), ("W3", "VN", 1.0),
            ("W4", "VN", 0.5), ("W4", "US", 0.5), ("W5", "US", 1.0),
        ],
        columns=["work_id", "country_code", "weight"],
    )


def _hai_tang_lech_co_cau() -> pd.DataFrame:
    # Tang A: 3 ND (FWCI 1), 1 QT (FWCI 2); tang B: 1 ND (FWCI 3), 3 QT (FWCI 5).
    return pd.DataFrame({
        "tang": ["A"] * 4 + ["B"] * 4,
        "_intl_bool": [False, False, False, True, False, True, True, True],
        "FWCI": [1.0, 1.0, 1.0, 2.0, 3.0, 5.0, 5.0, 5.0],
    })


def test_tong_hop_khoi_tao_bang_rong_bao_loi() -> None:
    with pytest.raises(LoiDuLieu):
        BoPhanTich(pd.DataFrame())


def test_tong_hop_tinh_fwci_jcr_va_sjr_bin() -> None:
    df_kq = BoPhanTich(_du_lieu_mau()).tinh_fwci_va_jcr()
    assert df_kq["FWCI"].mean() == pytest.approx(1.0)
    assert df_kq.loc[df_kq["work_id"] == "W1", "JCR_Ratio"].iloc[0] == pytest.approx(2.0)
    assert pd.isna(df_kq.loc[df_kq["work_id"] == "W5", "JCR_Ratio"].iloc[0])
    assert df_kq.loc[df_kq["work_id"] == "W5", "sjr_bin"].iloc[0] == "No_SJR"
    assert set(df_kq.loc[df_kq["work_id"] != "W5", "sjr_bin"]) == {"SJR_2", "SJR_4"}


def test_tra_loi_cau_hoi_phan_ra_khu_nhieu_co_ban() -> None:
    b1 = BoPhanTich(_du_lieu_mau()).phan_ra_khu_nhieu()
    assert list(b1["pham_vi"]) == ["toan_giai_doan_2022_2022", "ky_sau_2022_2025"]
    d = b1.iloc[0]
    assert int(d["so_bai"]) == 5
    assert d["lift_raw_pct"] == pytest.approx(50.0, abs=1e-3)
    assert d["lift_adjusted_pct"] == pytest.approx(66.6667, abs=1e-3)
    assert pd.notna(d["ty_trong_mac_tap_chi_pct"])


def test_tong_hop_bang_xu_huong_nam_va_tra_loi() -> None:
    df = _du_lieu_mau()
    b4 = BoPhanTich(df).bang_xu_huong_nam()
    assert list(b4["year"]) == [2022]
    assert int(b4.iloc[0]["total_works"]) == 5

    th = tong_hop(df, ["nhom_phan_hang"])
    assert int(th["so_bai"].sum()) == 5

    tl = tra_loi_cau_hoi(df)
    assert tl["so_bai"] == 5
    assert tl["muc_vuot_troi_tho_pct"] == pytest.approx(50.0, abs=1e-3)


def test_tong_hop_bang_quartile_topic() -> None:
    b2 = BoPhanTich(_du_lieu_mau()).bang_quartile_topic()
    assert list(b2["quartile"]) == ["Q1", "Q2"]

    q1 = b2.loc[b2["quartile"] == "Q1"].iloc[0]
    assert q1["primary_topic_name"] == "NLP"
    assert int(q1["so_bai_domestic"]) == 1
    assert int(q1["so_bai_intl"]) == 1
    assert q1["fwci_domestic_median"] == pytest.approx(1.0)
    assert q1["fwci_intl_median"] == pytest.approx(1.5)
    assert q1["lift_pct"] == pytest.approx(50.0, abs=1e-3)
    assert q1["jcr_ratio_median"] == pytest.approx(2.5)

    q2 = b2.loc[b2["quartile"] == "Q2"].iloc[0]
    assert q2["lift_pct"] == pytest.approx(100.0, abs=1e-3)
    assert q2["jcr_ratio_median"] == pytest.approx(3.0)


def test_tong_hop_bang_quoc_gia() -> None:
    ch = replace(CauHinh.mac_dinh(), so_bai_toi_thieu=1)
    b3 = BoPhanTich(_du_lieu_mau(), _quoc_gia_mau(), ch).bang_quoc_gia()
    assert list(b3["country_code"]) == ["VN", "US"]
    assert list(b3["weighted_papers"]) == pytest.approx([3.0, 2.0])

    vn = b3.iloc[0]
    assert vn["intl_collab_pct"] == pytest.approx(50.0)
    assert vn["Q1_pct"] == pytest.approx(50.0)
    assert vn["sjr_median"] == pytest.approx(2.5)
    assert vn["sjr_iqr"] == pytest.approx(3.0)
    assert vn["fwci_domestic"] == pytest.approx(0.75)
    assert vn["fwci_intl"] == pytest.approx(1.25)
    assert vn["fwci_lift_adjusted_pct"] == pytest.approx(66.6667, abs=1e-3)

    # US khong co tang nao du ca hai nhom -> khong khu nhieu duoc.
    us = b3.iloc[1]
    assert us["fwci_lift_raw_pct"] == pytest.approx(25.0)
    assert pd.isna(us["fwci_lift_adjusted_pct"])


def test_tong_hop_bang_quoc_gia_loc_nguong_va_thieu_bang() -> None:
    ch = replace(CauHinh.mac_dinh(), so_bai_toi_thieu=3)
    b3 = BoPhanTich(_du_lieu_mau(), _quoc_gia_mau(), ch).bang_quoc_gia()
    assert list(b3["country_code"]) == ["VN"]
    with pytest.raises(LoiDuLieu):
        BoPhanTich(_du_lieu_mau()).bang_quoc_gia()


def test_tra_loi_cau_hoi_phan_ra_doi_xung_hai_tang() -> None:
    kq = BoPhanTich.phan_ra_tang(_hai_tang_lech_co_cau(), ["tang"])
    assert kq["lift_raw_pct"] == pytest.approx(183.3333, abs=1e-3)
    assert kq["lift_adjusted_pct"] == pytest.approx(75.0, abs=1e-3)
    assert kq["ty_trong_mac_tap_chi_pct"] == pytest.approx(1.25 / 2.75 * 100.0)


@pytest.mark.parametrize("seed", [True, 1.5, "1"])
def test_tra_loi_cau_hoi_seed_khong_phai_so_nguyen_bao_loi(seed: object) -> None:
    ch = replace(CauHinh.mac_dinh())
    # Bo qua kiem dinh cua CauHinh de kiem tra rieng BoPhanTich.
    object.__setattr__(ch, "seed", seed)
    with pytest.raises(CauHinhKhongHopLeError):
        BoPhanTich(_du_lieu_mau(), cau_hinh=ch)


def test_tong_hop_bang_rong_va_thieu_cot() -> None:
    with pytest.raises(LoiDuLieu):
        tong_hop(pd.DataFrame(), ["nhom_phan_hang"])
    with pytest.raises(ThieuCotError, match="cot_khong_ton_tai"):
        tong_hop(_du_lieu_mau(), ["cot_khong_ton_tai"])
    with pytest.raises(LoiDuLieu):
        tong_hop(_du_lieu_mau(), [])


def test_tra_loi_cau_hoi_bang_rong_va_thieu_cot() -> None:
    with pytest.raises(LoiDuLieu):
        tra_loi_cau_hoi(pd.DataFrame())
    df_thieu = _du_lieu_mau().drop(columns=["cited_by_count"])
    with pytest.raises(ThieuCotError, match="cited_by_count"):
        tra_loi_cau_hoi(df_thieu)
