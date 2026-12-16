from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from phan_tich_ai.lop_co_so import LoiDuLieu
from phan_tich_ai.phan_tich import BoPhanTich, tong_hop, tra_loi_cau_hoi


def _du_lieu_mau() -> pd.DataFrame:
    return pd.DataFrame([
        {
            "work_id": "W1", "year": 2022, "primary_topic_id": "T1",
            "primary_topic_name": "NLP", "cited_by_count": 10,
            "citations_per_doc_2y": 5.0, "sjr_score": 1.0,
            "quartile": "Q2", "nhom_phan_hang": "Q2",
            "country_count_k": 1, "is_intl_collab": False,
        },
        {
            "work_id": "W2", "year": 2022, "primary_topic_id": "T1",
            "primary_topic_name": "NLP", "cited_by_count": 20,
            "citations_per_doc_2y": 5.0, "sjr_score": 1.0,
            "quartile": "Q2", "nhom_phan_hang": "Q2",
            "country_count_k": 2, "is_intl_collab": True,
        },
        {
            "work_id": "W3", "year": 2022, "primary_topic_id": "T1",
            "primary_topic_name": "NLP", "cited_by_count": 20,
            "citations_per_doc_2y": 10.0, "sjr_score": 4.0,
            "quartile": "Q1", "nhom_phan_hang": "Q1",
            "country_count_k": 1, "is_intl_collab": False,
        },
        {
            "work_id": "W4", "year": 2022, "primary_topic_id": "T1",
            "primary_topic_name": "NLP", "cited_by_count": 30,
            "citations_per_doc_2y": 10.0, "sjr_score": 4.0,
            "quartile": "Q1", "nhom_phan_hang": "Q1",
            "country_count_k": 2, "is_intl_collab": True,
        },
        {
            "work_id": "W5", "year": 2022, "primary_topic_id": "T1",
            "primary_topic_name": "NLP", "cited_by_count": 20,
            "citations_per_doc_2y": 0.0, "sjr_score": None,
            "quartile": None, "nhom_phan_hang": "No_Rank",
            "country_count_k": 1, "is_intl_collab": False,
        },
    ])


def test_khoi_tao_bang_rong_bao_loi() -> None:
    with pytest.raises(LoiDuLieu):
        BoPhanTich(pd.DataFrame())


def test_tinh_fwci_jcr_va_sjr_bin() -> None:
    df_kq = BoPhanTich(_du_lieu_mau()).tinh_fwci_va_jcr()
    assert df_kq["FWCI"].mean() == pytest.approx(1.0)
    assert df_kq.loc[df_kq["work_id"] == "W1", "JCR_Ratio"].iloc[0] == pytest.approx(2.0)
    assert pd.isna(df_kq.loc[df_kq["work_id"] == "W5", "JCR_Ratio"].iloc[0])
    assert df_kq.loc[df_kq["work_id"] == "W5", "sjr_bin"].iloc[0] == "No_SJR"
    assert set(df_kq.loc[df_kq["work_id"] != "W5", "sjr_bin"]) == {"SJR_1", "SJR_2"}


def test_phan_ra_khu_nhieu_co_ban() -> None:
    b1 = BoPhanTich(_du_lieu_mau()).phan_ra_khu_nhieu()
    assert len(b1) == 1
    d = b1.iloc[0]
    assert int(d["so_bai"]) == 5
    assert d["lift_raw_pct"] == pytest.approx(50.0, abs=1e-3)
    assert d["lift_adjusted_pct"] == pytest.approx(66.6667, abs=1e-3)
    assert pd.notna(d["ty_trong_mac_tap_chi_pct"])


def test_bang_xu_huong_nam_tong_hop_va_tra_loi() -> None:
    df = _du_lieu_mau()
    b4 = BoPhanTich(df).bang_xu_huong_nam()
    assert list(b4["year"]) == [2022]
    assert int(b4.iloc[0]["total_works"]) == 5

    th = tong_hop(df, ["nhom_phan_hang"])
    assert int(th["so_bai"].sum()) == 5

    tl = tra_loi_cau_hoi(df)
    assert tl["so_bai"] == 5
    assert tl["muc_vuot_troi_tho_pct"] == pytest.approx(50.0, abs=1e-3)


def test_bang_quartile_topic() -> None:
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


# TODO: bo sung test cho bang_quoc_gia (b3)
