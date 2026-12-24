from __future__ import annotations

import json
from dataclasses import FrozenInstanceError, is_dataclass, replace
from pathlib import Path

import pandas as pd
import pytest
import yaml

from phan_tich_ai import nap_du_lieu
from phan_tich_ai.cau_hinh import CauHinh
from phan_tich_ai.lop_co_so import (
    BoNapDuLieu,
    CauHinhKhongHopLeError,
    LoiDuLieu,
    ThieuCotError,
)
from phan_tich_ai.nap import NapOpenAlex, NapSjr
from tests.conftest import THU_MUC_MAU, tao_ban_ghi_oa


def _tao_csv_sjr_mau(tep: Path, nam: int = 2025) -> Path:
    header = (
        "Rank;Sourceid;Title;Type;Issn;Publisher;Open Access;Open Access Diamond;"
        f"SJR;SJR Best Quartile;H index;Total Docs. ({nam});"
        "Citations / Doc. (2years);Publisher\n"
    )
    row = (
        '1;28773;"Test Journal";journal;"00079235, 15424863";"Test Pub";'
        'No;No;10,500;Q1;100;48;12,34;"Test Pub"\n'
    )
    tep.write_text(header + row, encoding="utf-8-sig")
    return tep


def test_nap_du_lieu_openalex_hop_le() -> None:
    df = nap_du_lieu(THU_MUC_MAU / "mau_oa_tho.json")
    assert len(df) == 16
    assert {"authorships", "cited_by_count"}.issubset(df.columns)


def test_nap_du_lieu_sjr_hop_le(tmp_path: Path) -> None:
    df = nap_du_lieu(_tao_csv_sjr_mau(tmp_path / "scimagojr_2025.csv", 2025))
    assert len(df) == 1
    assert "Publisher.1" not in df.columns
    assert "total_docs_year" in df.columns
    assert df.loc[0, "year"] == 2025
    assert df.loc[0, "Issn"] == "00079235, 15424863"


def test_nap_du_lieu_tep_rong(tmp_path: Path) -> None:
    tep_json, tep_csv = tmp_path / "oa.json", tmp_path / "sjr.csv"
    tep_json.write_text("[]", encoding="utf-8")
    tep_csv.write_text("", encoding="utf-8")
    with pytest.raises(LoiDuLieu):
        nap_du_lieu(tep_json)
    with pytest.raises(LoiDuLieu):
        nap_du_lieu(tep_csv)


def test_nap_du_lieu_thieu_cot_bat_buoc(tmp_path: Path) -> None:
    bg = tao_ban_ghi_oa()
    del bg["cited_by_count"]
    tep = tmp_path / "oa_thieu.json"
    tep.write_text(json.dumps([bg]), encoding="utf-8")
    with pytest.raises(ThieuCotError, match=r"oa_thieu\.json.*cited_by_count"):
        nap_du_lieu(tep)


def test_nap_du_lieu_duong_dan_khong_ton_tai(tmp_path: Path) -> None:
    with pytest.raises(LoiDuLieu):
        nap_du_lieu(tmp_path / "khong_ton_tai.json")
    tep_la = tmp_path / "ghi_chu.txt"
    tep_la.write_text("hello", encoding="utf-8")
    with pytest.raises(LoiDuLieu):
        nap_du_lieu(tep_la)


def test_nap_du_lieu_sjr_thu_muc_va_trich_nam(tmp_path: Path) -> None:
    assert NapSjr.trich_nam_tu_ten_tep("scimagojr_2023.csv") == 2023
    with pytest.raises(LoiDuLieu):
        NapSjr.trich_nam_tu_ten_tep("khong_co_nam.csv")
    _tao_csv_sjr_mau(tmp_path / "scimagojr_2024.csv", 2024)
    _tao_csv_sjr_mau(tmp_path / "scimagojr_2025.csv", 2025)
    bo = NapSjr(tmp_path)
    assert list(bo.nap()["year"]) == [2024, 2025]
    assert bo.so_tep_da_nap == 2
    assert "NapSjr(" in repr(bo)


def test_nap_du_lieu_lop_co_so_abc_va_kiem_tra_bang(tmp_path: Path) -> None:
    with pytest.raises(TypeError):
        BoNapDuLieu(tmp_path)  # type: ignore[abstract]
    with pytest.raises(LoiDuLieu, match="mau.parquet"):
        BoNapDuLieu.kiem_tra_bang(pd.DataFrame(), ("a",), ten_tep="mau.parquet")
    with pytest.raises(ThieuCotError, match=r"mau\.parquet.*b"):
        BoNapDuLieu.kiem_tra_bang(pd.DataFrame({"a": [1]}), ("a", "b"), ten_tep="mau.parquet")
    with pytest.raises(LoiDuLieu, match=r"mau\.parquet.*a"):
        BoNapDuLieu.kiem_tra_bang(
            pd.DataFrame({"a": [None]}), ("a",), ("a",), ten_tep="mau.parquet"
        )


def test_nap_du_lieu_cau_hinh_dataclass_va_doi_nguong_yaml(tmp_path: Path) -> None:
    tep_goc = Path(__file__).resolve().parents[1] / "cau_hinh.yaml"
    ch = CauHinh.tu_tep(tep_goc)
    assert is_dataclass(ch)
    assert (ch.so_bai_toi_thieu, ch.so_phan_vi_sjr, len(ch.nhom_phan_hang)) == (50, 4, 7)
    assert (ch.nhan_no_rank, ch.nhan_independence, ch.nhan_unknown) == (
        "No_Rank", "Independence", "Unknown"
    )
    assert ch.nguon_du_lieu_mo_ta[0]["ten"] == "OpenAlex AI Works (2018-2025)"
    assert "CauHinh(" in repr(ch)

    with pytest.raises(FrozenInstanceError):
        ch.top_n = 99  # type: ignore[misc]
    with pytest.raises(CauHinhKhongHopLeError):
        replace(ch, dpi=100)
    with pytest.raises(CauHinhKhongHopLeError):
        replace(ch, nhom_phan_hang=("Q1", "Q2"))
    with pytest.raises(CauHinhKhongHopLeError):
        replace(ch, giai_doan={"truoc": (2018, 2021), "sau": (2021, 2025)})

    tep_loi = tmp_path / "loi.yaml"
    tep_loi.write_text("duong_dan: {}\n", encoding="utf-8")
    with pytest.raises(CauHinhKhongHopLeError):
        CauHinh.tu_tep(tep_loi)

    raw = yaml.safe_load(tep_goc.read_text(encoding="utf-8"))
    raw["phan_tich"]["so_bai_toi_thieu"] = 25
    raw["he_thong"]["dpi"] = 200
    tep_moi = tmp_path / "custom.yaml"
    tep_moi.write_text(yaml.safe_dump(raw, allow_unicode=True), encoding="utf-8")
    ch_moi = CauHinh.tu_tep(tep_moi)
    assert (ch_moi.so_bai_toi_thieu, ch_moi.dpi) == (25, 200)


def test_nap_du_lieu_cau_hinh_chan_kieu_va_cau_truc_sai(tmp_path: Path) -> None:
    tep_goc = Path(__file__).resolve().parents[1] / "cau_hinh.yaml"
    goc = yaml.safe_load(tep_goc.read_text(encoding="utf-8"))
    cac_ca = [
        ("bool_chuoi", lambda d: d["phan_tich"].update(loai_nam_cuoi_khi_kiem_chung="false")),
        ("gd_3_pt", lambda d: d["du_lieu"]["giai_doan"].update(truoc=[2018, 2020, 2022])),
        ("thieu_khoa_nguon", lambda d: d["du_an"]["nguon_du_lieu"][0].pop("khoa_mau_tep")),
        ("khoa_mau_la", lambda d: d["du_an"]["nguon_du_lieu"][0].update(khoa_mau_tep="seed")),
        ("duong_dan_rong", lambda d: d["duong_dan"].update(tom_tat="")),
        ("nhom_sai_cau_truc", lambda d: d["phan_tich"].update(nhom_phan_hang=["X", "Y"])),
    ]
    for ten, sua in cac_ca:
        ban = yaml.safe_load(yaml.safe_dump(goc, allow_unicode=True))
        sua(ban)
        tep = tmp_path / f"{ten}.yaml"
        tep.write_text(yaml.safe_dump(ban, allow_unicode=True), encoding="utf-8")
        with pytest.raises(CauHinhKhongHopLeError):
            CauHinh.tu_tep(tep)


def test_nap_du_lieu_loi_ma_hoa_utf8_va_duong_dan(tmp_path: Path) -> None:
    tep_sai = tmp_path / "loi_utf8.json"
    tep_sai.write_bytes(b"\xff\xfe\x00\x00")
    assert NapOpenAlex(tep_sai).duong_dan == tep_sai
    with pytest.raises(LoiDuLieu):
        nap_du_lieu(tep_sai)
