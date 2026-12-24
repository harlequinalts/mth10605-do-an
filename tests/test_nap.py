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
    assert not hasattr(ch, "nam_bat_dau") and not hasattr(ch, "nam_ket_thuc")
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


def _ghi_yaml_tuy_chinh(tmp_path: Path, ten: str, sua) -> Path:
    tep_goc = Path(__file__).resolve().parents[1] / "cau_hinh.yaml"
    ban = yaml.safe_load(tep_goc.read_text(encoding="utf-8"))
    sua(ban)
    tep = tmp_path / f"{ten}.yaml"
    tep.write_text(yaml.safe_dump(ban, allow_unicode=True), encoding="utf-8")
    return tep


@pytest.mark.parametrize("khoa_sai", ["seed", "du_lieu_tho", "khong_ton_tai"])
def test_nap_du_lieu_cau_hinh_chan_khoa_mau_tep_ngoai_whitelist(
    tmp_path: Path, khoa_sai: str
) -> None:
    tep = _ghi_yaml_tuy_chinh(
        tmp_path,
        f"whitelist_{khoa_sai}",
        lambda d: d["du_an"]["nguon_du_lieu"][0].__setitem__("khoa_mau_tep", khoa_sai),
    )
    with pytest.raises(CauHinhKhongHopLeError):
        CauHinh.tu_tep(tep)

    ch = CauHinh.mac_dinh()
    nguon_sai = (
        {**dict(ch.nguon_du_lieu[0]), "khoa_mau_tep": khoa_sai},
        dict(ch.nguon_du_lieu[1]),
    )
    with pytest.raises(CauHinhKhongHopLeError):
        replace(ch, nguon_du_lieu=nguon_sai)


def test_nap_du_lieu_cau_hinh_bat_bien_sau_voi_mapping_proxy() -> None:
    ch = CauHinh.mac_dinh()
    with pytest.raises(TypeError):
        ch.mau_nhom["Q1"] = "#000"  # type: ignore[index]
    with pytest.raises(TypeError):
        ch.tep_bang["b1"] = "x.csv"  # type: ignore[index]
    with pytest.raises(TypeError):
        ch.giai_doan["moi"] = (2020, 2021)  # type: ignore[index]
    with pytest.raises(TypeError):
        ch.nguon_du_lieu[0]["ten"] = "x"  # type: ignore[index]

    ch_moi = replace(ch, giai_doan={"ky1": (2018, 2020)})
    with pytest.raises(TypeError):
        ch_moi.giai_doan["ky2"] = (2021, 2022)  # type: ignore[index]

    ch_list = replace(ch, giai_doan={"ky1": [2018, 2020]})  # type: ignore[dict-item]
    assert isinstance(ch_list.giai_doan["ky1"], tuple)
    assert ch_list.giai_doan["ky1"] == (2018, 2020)
    with pytest.raises(CauHinhKhongHopLeError):
        replace(ch, mau_nhom=["Q1"])  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("truong_con", "truong_cha"),
    [
        ("cot_openalex_khong_toan_null", "cot_openalex_bat_buoc"),
        ("cot_sjr_khong_toan_null", "cot_sjr_lam_sach"),
        ("cot_phan_tich_khong_toan_null", "cot_phan_tich_bat_buoc"),
        ("cot_quoc_gia_khong_toan_null", "cot_quoc_gia_bat_buoc"),
    ],
)
def test_nap_du_lieu_cau_hinh_chan_cot_khong_toan_null_ngoai_tap_cha(
    truong_con: str, truong_cha: str
) -> None:
    ch = CauHinh.mac_dinh()
    gia_tri_sai = (*getattr(ch, truong_con), "cot_khong_ton_tai")
    with pytest.raises(CauHinhKhongHopLeError, match=rf"{truong_cha}.*cot_khong_ton_tai"):
        replace(ch, **{truong_con: gia_tri_sai})


def test_nap_du_lieu_cau_hinh_chan_cot_phan_tang_rong_trung_va_giai_doan_chong_lap() -> None:
    ch = CauHinh.mac_dinh()
    with pytest.raises(CauHinhKhongHopLeError):
        replace(ch, cot_phan_tang=())
    with pytest.raises(CauHinhKhongHopLeError):
        replace(ch, cot_phan_tang=("nhom_phan_hang", "sjr_bin", "nhom_phan_hang"))
    with pytest.raises(CauHinhKhongHopLeError):
        replace(ch, giai_doan={"truoc": (2018, 2021), "sau": (2021, 2025)})


@pytest.mark.parametrize("khoa_sai", [None, 123])
@pytest.mark.parametrize(
    ("nhom", "khoa"),
    [
        ("bieu_do", "nhan_chu_de"),
        ("du_lieu", "giai_doan"),
        ("tep", "bang"),
    ],
)
def test_nap_du_lieu_cau_hinh_chan_khoa_dict_khong_phai_chuoi(
    tmp_path: Path, nhom: str, khoa: str, khoa_sai: object
) -> None:
    def _sua(d: dict) -> None:
        if khoa == "giai_doan":
            d[nhom][khoa][khoa_sai] = [2018, 2020]
        else:
            d[nhom][khoa][khoa_sai] = "hop_le"

    ten = f"khoa_{nhom}_{khoa}_{type(khoa_sai).__name__}"
    tep = _ghi_yaml_tuy_chinh(tmp_path, ten, _sua)
    with pytest.raises(CauHinhKhongHopLeError):
        CauHinh.tu_tep(tep)


def test_nap_du_lieu_cau_hinh_bien_nam_chu_so_va_cat_khoang_trang_ds_chuoi(tmp_path: Path) -> None:
    ch = CauHinh.mac_dinh()
    with pytest.raises(CauHinhKhongHopLeError):
        replace(ch, giai_doan={"ky1": (1899, 2020)})
    with pytest.raises(CauHinhKhongHopLeError):
        replace(ch, giai_doan={"ky1": (2020, 2101)})
    with pytest.raises(CauHinhKhongHopLeError):
        replace(ch, giai_doan={123: (2018, 2020)})  # type: ignore[dict-item]
    with pytest.raises(CauHinhKhongHopLeError):
        replace(ch, so_chu_so_thap_phan=11)
    with pytest.raises(CauHinhKhongHopLeError):
        replace(ch, so_chu_so_phan_tram=11)

    def _sua_strip(d: dict) -> None:
        d["chuan_hoa"]["nhom_quartile"] = [" Q1 ", " Q2 "]
        d["phan_tich"]["nhom_phan_hang"] = ["Q1", "Q2", "No_Rank", "Independence", "Unknown"]

    tep = _ghi_yaml_tuy_chinh(tmp_path, "strip_quartile", _sua_strip)
    ch_strip = CauHinh.tu_tep(tep)
    assert ch_strip.nhom_quartile == ("Q1", "Q2")


def test_nap_du_lieu_cau_hinh_chan_khoa_trung_sau_cat_khoang_trang(tmp_path: Path) -> None:
    ch = CauHinh.mac_dinh()
    with pytest.raises(CauHinhKhongHopLeError, match="truoc"):
        replace(ch, giai_doan={"truoc": (2018, 2020), " truoc ": (2019, 2022)})
    with pytest.raises(CauHinhKhongHopLeError, match="chu_de_a"):
        replace(ch, nhan_chu_de={"chu_de_a": "x", " chu_de_a ": "y"})

    tep_gd = _ghi_yaml_tuy_chinh(
        tmp_path,
        "dup_giai_doan",
        lambda d: d["du_lieu"]["giai_doan"].__setitem__(" truoc ", [2019, 2022]),
    )
    with pytest.raises(CauHinhKhongHopLeError, match="truoc"):
        CauHinh.tu_tep(tep_gd)

    def _sua_nhan_dup(d: dict) -> None:
        khoa_dau = next(iter(d["bieu_do"]["nhan_chu_de"]))
        d["bieu_do"]["nhan_chu_de"][f" {khoa_dau} "] = "Gia tri khac"

    tep_nhan = _ghi_yaml_tuy_chinh(tmp_path, "dup_nhan_chu_de", _sua_nhan_dup)
    with pytest.raises(CauHinhKhongHopLeError):
        CauHinh.tu_tep(tep_nhan)

    tep_bang = _ghi_yaml_tuy_chinh(
        tmp_path,
        "dup_tep_bang",
        lambda d: d["tep"]["bang"].__setitem__(" b1 ", "trung.csv"),
    )
    with pytest.raises(CauHinhKhongHopLeError, match="b1"):
        CauHinh.tu_tep(tep_bang)


def test_nap_du_lieu_cau_hinh_kiem_dinh_khoa_gia_tri_anh_xa_khi_replace(tmp_path: Path) -> None:
    ch = CauHinh.mac_dinh()
    with pytest.raises(CauHinhKhongHopLeError):
        replace(ch, tep_bang={123: "hop_le.csv"})  # type: ignore[dict-item]
    with pytest.raises(CauHinhKhongHopLeError):
        replace(ch, tep_bang={"b1": ""})
    with pytest.raises(CauHinhKhongHopLeError):
        replace(ch, mau_nhom={"Q1": "   "})
    with pytest.raises(CauHinhKhongHopLeError):
        replace(ch, nhan_ky={"": "Ky moi"})
    with pytest.raises(CauHinhKhongHopLeError):
        replace(ch, nhan_chu_de={"AI": 42})  # type: ignore[dict-item]

    def _sua_b1_strip(d: dict) -> None:
        b = d["tep"]["bang"]
        b[" b1 "] = b.pop("b1")

    tep_strip = _ghi_yaml_tuy_chinh(tmp_path, "strip_tep_bang_key", _sua_b1_strip)
    ch_strip = CauHinh.tu_tep(tep_strip)
    assert "b1" in ch_strip.tep_bang


def test_nap_du_lieu_cau_hinh_chan_nguon_du_lieu_khong_phai_sequence() -> None:
    ch = CauHinh.mac_dinh()
    with pytest.raises(CauHinhKhongHopLeError):
        replace(ch, nguon_du_lieu=123)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("khoa_phu", "khop"),
    [
        ({"mo_ta": "x", " mo_ta ": "y"}, "mo_ta"),
        ({123: "x"}, None),
        ({"mo_ta": ""}, None),
        ({"mo_ta": 99}, None),
    ],
)
def test_nap_du_lieu_cau_hinh_chan_nguon_du_lieu_khoa_gia_tri_phu_sai(
    khoa_phu: dict[object, object], khop: str | None
) -> None:
    ch = CauHinh.mac_dinh()
    muc_sai = {
        "ten": "OA",
        "loai": "json",
        "khoa_mau_tep": "mau_tep_openalex",
        **khoa_phu,
    }
    with pytest.raises(CauHinhKhongHopLeError, match=khop):
        replace(ch, nguon_du_lieu=(muc_sai, dict(ch.nguon_du_lieu[1])))  # type: ignore[arg-type]


def test_nap_du_lieu_cau_hinh_chuan_hoa_khoa_bat_buoc_nguon_du_lieu() -> None:
    ch = CauHinh.mac_dinh()
    muc_pad = {
        " ten ": " OA ",
        "loai": "json",
        "khoa_mau_tep": "mau_tep_openalex",
    }
    ch_pad = replace(ch, nguon_du_lieu=(muc_pad, dict(ch.nguon_du_lieu[1])))
    assert ch_pad.nguon_du_lieu[0]["ten"] == "OA"
    assert " ten " not in ch_pad.nguon_du_lieu[0]
