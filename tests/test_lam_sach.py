"""Bo kiem thu tu dong (pytest) cho mo-dun `src/phan_tich_ai/lam_sach.py`.

Cac nhom ca kiem thu duoc bao phu day du theo muc 5.5 va Phu luc A cua de bai:
    1. Ca thuong cho `lam_sach` (OpenAlex va SCImagoJR), tinh bat bien dau vao
       (khong sua `df` goc), tinh luy dang (goi 2 lan ket qua giong nhau) va khong ghi tep.
    2. Du 3 ca bien bat buoc voi `pytest.raises`:
       - Bang rong (`LoiDuLieu`).
       - Bang thieu cot bat buoc (`ThieuCotError`).
       - Cot loi toan gia tri thieu (`LoiDuLieu`).
    3. Kiem thu bat bien (`thong_ke_lam_sach`): doi chieu dung tung con so voi dap an
       tinh tay tren tep mau `mau_oa_tho.json`, `mau_sjr_tho.csv` va bo du lieu tu tao.
    4. Kiem thu ghep 2 nguon 2 vong (`BoLamSach.ghep_va_phan_nhom`), chong nhan ban dong
       (`LoiKhopKhoaError`), phan 7 nhom kenh tong 100%, tach `work_country_sach`
       voi trong so `1/k`, doi nguong dong qua `CauHinh` va tich hop truc tiep voi `BoPhanTich`.

Moi ca kiem thu chay hoan toan offline, khong can mang va khong dung tep trong `data/`.
"""

from __future__ import annotations

import copy
from dataclasses import replace
from pathlib import Path

import pandas as pd
import pytest

from phan_tich_ai import lam_sach, nap_du_lieu, thong_ke_lam_sach
from phan_tich_ai.cau_hinh import CauHinh
from phan_tich_ai.lam_sach import BoLamSach
from phan_tich_ai.lop_co_so import LoiDuLieu, LoiKhopKhoaError, ThieuCotError
from phan_tich_ai.phan_tich import BoPhanTich
from tests.conftest import THU_MUC_MAU, tao_ban_ghi_oa, tao_df_sjr_mau


# ----------------------------------------------------------------------
# 1. KIEM THU CA THUONG, KHONG SUA DF GOC VA TINH LUY DANG CHO lam_sach
# ----------------------------------------------------------------------


def test_lam_sach_openalex_hop_le_va_bat_bien_dau_vao() -> None:
    """Kiem tra lam_sach(df_oa) sach du lieu, khong sua df goc va goi 2 lan bang nhau."""
    df_oa = nap_du_lieu(THU_MUC_MAU / "mau_oa_tho.json")
    # Luu ban sao sau (deepcopy) de kiem chung df_oa khong bi sua ke ca list/dict ben trong
    ban_sao_goc = copy.deepcopy(df_oa.to_dict(orient="records"))

    kq_lan_1 = lam_sach(df_oa)
    kq_lan_2 = lam_sach(df_oa)

    # 1. df_oa goc phai giu nguyen 100% tung gia tri va danh sach long nhau
    assert df_oa.to_dict(orient="records") == ban_sao_goc
    # 2. Goi lam_sach hai lan tren cung 1 df cho hai bang giong nhau tung o
    assert kq_lan_1.equals(kq_lan_2)
    # 3. Kiem tra kieu du lieu va gia tri chuan hoa chinh
    assert len(kq_lan_1) == 16
    assert pd.api.types.is_datetime64_any_dtype(kq_lan_1["publication_date"])
    assert kq_lan_1.loc[kq_lan_1["work_id"] == "W1001", "issn_l_key"].iloc[0] == "08912017"
    # W1001 co 2 tac gia cung "US" -> khu trung con k = 1, la bai noi dia (False)
    w1001 = kq_lan_1.loc[kq_lan_1["work_id"] == "W1001"].iloc[0]
    assert int(w1001["country_count_k"]) == 1
    assert bool(w1001["is_intl_collab"]) is False
    # W1002 co "US" va "GB" -> k = 2, la bai hop tac quoc te (True)
    w1002 = kq_lan_1.loc[kq_lan_1["work_id"] == "W1002"].iloc[0]
    assert int(w1002["country_count_k"]) == 2
    assert bool(w1002["is_intl_collab"]) is True
    # W2006 thieu quoc gia (authorships=[]) -> k = 0 va is_intl_collab = pd.NA
    w2006 = kq_lan_1.loc[kq_lan_1["work_id"] == "W2006"].iloc[0]
    assert int(w2006["country_count_k"]) == 0
    assert pd.isna(w2006["is_intl_collab"])


def test_lam_sach_sjr_hop_le_bung_da_issn_va_khu_trung_khoa() -> None:
    """Kiem tra lam_sach(df_sjr) doi dau phay chau Au, bung da ISSN va giu SJR cao nhat."""
    df_sjr = nap_du_lieu(THU_MUC_MAU / "mau_sjr_tho.csv")
    ban_sao_goc = df_sjr.copy(deep=True)

    kq_lan_1 = lam_sach(df_sjr)
    kq_lan_2 = lam_sach(df_sjr)

    assert df_sjr.equals(ban_sao_goc)
    assert kq_lan_1.equals(kq_lan_2)
    # 8 dong tho -> dong 1 co 2 ISSN (thanh 9 dong) -> khu 1 dong trung (08912017, 2020) -> 8 dong
    assert len(kq_lan_1) == 8
    assert not kq_lan_1.duplicated(subset=["issn_key", "year"]).any()
    # Khoa trung ("08912017", 2020) phai giu ban ghi SJR cao hon (3.500 thay vi 2.100)
    dong_q1_2020 = kq_lan_1.loc[
        (kq_lan_1["issn_key"] == "08912017") & (kq_lan_1["year"] == 2020)
    ].iloc[0]
    assert dong_q1_2020["sjr_score"] == pytest.approx(3.5)
    assert dong_q1_2020["citations_per_doc_2y"] == pytest.approx(8.5)
    assert int(dong_q1_2020["sjr_source_id"]) == 101
    # Ma ISSN phu "15309312" tu dong 1 phai duoc bung thanh mot dong rieng trong bang tra cuu
    assert "15309312" in set(kq_lan_1["issn_key"])
    # Dong Journal Dash (55556666, 2024) co SJR rong va quartile "-" -> NaN va None
    dong_dash = kq_lan_1.loc[kq_lan_1["issn_key"] == "55556666"].iloc[0]
    assert pd.isna(dong_dash["sjr_score"])
    assert pd.isna(dong_dash["quartile"])
    # Cot Open Access / Diamond da chuyen sang kieu pandas boolean
    assert str(kq_lan_1["is_open_access"].dtype) == "boolean"
    assert str(kq_lan_1["is_oa_diamond"].dtype) == "boolean"


def test_lam_sach_khong_ghi_tep_ra_dia(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Kiem tra lam_sach(df) tuyet doi khong tao bat ky tep nao trong thu muc lam viec."""
    df_oa = nap_du_lieu(THU_MUC_MAU / "mau_oa_tho.json")
    monkeypatch.chdir(tmp_path)

    _ = lam_sach(df_oa)

    # Thu muc tam tmp_path van phai trong rong sau khi goi lam_sach
    assert list(tmp_path.iterdir()) == []


# ----------------------------------------------------------------------
# 2. KIEM THU DU 3 CA BIEN BAT BUOC VOI pytest.raises (MUC 5.5 DE BAI)
# ----------------------------------------------------------------------


def test_lam_sach_bang_rong() -> None:
    """Ca bien 1: bang rong phai nem ra LoiDuLieu o ca lam_sach va thong_ke_lam_sach."""
    bang_rong = pd.DataFrame()
    with pytest.raises(LoiDuLieu):
        lam_sach(bang_rong)
    with pytest.raises(LoiDuLieu):
        thong_ke_lam_sach(bang_rong, bang_rong)
    with pytest.raises(LoiDuLieu):
        BoLamSach().ghep_va_phan_nhom(bang_rong, tao_df_sjr_mau())


def test_lam_sach_thieu_cot_bat_buoc() -> None:
    """Ca bien 2: thieu mot cot bat buoc phai nem ra ThieuCotError (ca OA va SJR)."""
    df_oa_thieu = pd.DataFrame([tao_ban_ghi_oa()]).drop(columns=["cited_by_count"])
    with pytest.raises(ThieuCotError, match="cited_by_count"):
        lam_sach(df_oa_thieu)

    df_sjr_thieu = tao_df_sjr_mau().drop(columns=["SJR Best Quartile"])
    with pytest.raises(ThieuCotError, match="SJR Best Quartile"):
        lam_sach(df_sjr_thieu)

    with pytest.raises(ThieuCotError, match="cited_by_count"):
        thong_ke_lam_sach(df_oa_thieu, df_oa_thieu)


def test_lam_sach_cot_toan_gia_tri_thieu() -> None:
    """Ca bien 3: cot bat buoc toan null (hoac Issn toan '-') phai nem ra LoiDuLieu."""
    # OpenAlex: cot loi `cited_by_count` toan None
    df_oa_null = pd.DataFrame(
        [tao_ban_ghi_oa(cited_by_count=None), tao_ban_ghi_oa(id="W2", cited_by_count=None)]
    )
    with pytest.raises(LoiDuLieu, match="cited_by_count"):
        lam_sach(df_oa_null)

    # SCImagoJR: cot loi `Issn` toan None
    df_sjr_null = tao_df_sjr_mau(
        [
            {
                "Issn": None,
                "Open Access": "No",
                "Open Access Diamond": "No",
                "SJR": "1,000",
                "SJR Best Quartile": "Q1",
                "Citations / Doc. (2years)": "2,00",
                "year": 2020,
            }
        ]
    )
    with pytest.raises(LoiDuLieu, match="Issn"):
        lam_sach(df_sjr_null)

    # SCImagoJR: cot `Issn` toan ky hieu thieu "-" -> khong con ma ISSN hop le nao
    df_sjr_dash = tao_df_sjr_mau(
        [
            {
                "Issn": "-",
                "Open Access": "No",
                "Open Access Diamond": "No",
                "SJR": "1,000",
                "SJR Best Quartile": "Q1",
                "Citations / Doc. (2years)": "2,00",
                "year": 2020,
            }
        ]
    )
    with pytest.raises(LoiDuLieu, match="Issn"):
        lam_sach(df_sjr_dash)


# ----------------------------------------------------------------------
# 3. KIEM THU BAT BIEN: DOI CHIEU thong_ke_lam_sach VOI SO LIEU TINH TAY
# ----------------------------------------------------------------------


def test_thong_ke_lam_sach_bat_bien_tinh_tay_tren_tep_mau() -> None:
    """Kiem thu bat bien: so sanh thong_ke_lam_sach voi dap so tinh tay tren 2 tep mau."""
    # --- Phan A: OpenAlex mau (tests/du_lieu_mau/mau_oa_tho.json - 16 ban ghi) ---
    # Dap so tinh tay:
    #   - gia_tri_thieu = 4: W2006 thieu source_type (1) + W2005, W2006 thieu issn_l (2)
    #                        + W2006 thieu quoc gia k=0 (1) = 4
    #   - ban_ghi_trung = 1: W1001 co 2 tac gia cung "US" -> loai 1 luot trung = 1
    #   - kieu_sai = 16: 16 o `publication_date` o dang chuoi can ep sang datetime64 = 16
    #   - danh_muc_chuan_hoa = 14: 14 o `issn_l` hop le co dau '-' can bo '-' = 14
    df_oa = nap_du_lieu(THU_MUC_MAU / "mau_oa_tho.json")
    oa_sach = lam_sach(df_oa)
    tk_oa = thong_ke_lam_sach(df_oa, oa_sach)

    assert set(tk_oa.keys()) == {
        "gia_tri_thieu",
        "ban_ghi_trung",
        "kieu_sai",
        "danh_muc_chuan_hoa",
    }
    assert all(isinstance(v, int) and not isinstance(v, bool) for v in tk_oa.values())
    assert tk_oa == {
        "gia_tri_thieu": 4,
        "ban_ghi_trung": 1,
        "kieu_sai": 16,
        "danh_muc_chuan_hoa": 14,
    }

    # --- Phan B: SCImagoJR mau (tests/du_lieu_mau/mau_sjr_tho.csv - 8 dong) ---
    # Dap so tinh tay:
    #   - gia_tri_thieu = 2: dong 7 (Journal Dash) thieu SJR (1) va Quartile "-" (1) = 2
    #   - ban_ghi_trung = 1: dong 1 & 2 trung khoa ("08912017", 2020) -> loai 1 dong = 1
    #   - kieu_sai = 15: 7 o SJR + 8 o Citations / Doc. (2years) dung dau phay ',' = 15
    #   - danh_muc_chuan_hoa = 17: 8 o Open Access + 8 o OA Diamond + 1 o da Issn dong 1 = 17
    df_sjr = nap_du_lieu(THU_MUC_MAU / "mau_sjr_tho.csv")
    sjr_sach = lam_sach(df_sjr)
    tk_sjr = thong_ke_lam_sach(df_sjr, sjr_sach)

    assert tk_sjr == {
        "gia_tri_thieu": 2,
        "ban_ghi_trung": 1,
        "kieu_sai": 15,
        "danh_muc_chuan_hoa": 17,
    }


def test_thong_ke_lam_sach_bat_bien_tinh_tay_du_lieu_ban_nhieu_loi() -> None:
    """Kiem thu bat bien tinh tay voi trung work_id, so am, chuoi so va chu hoa/thuong."""
    # Tao 3 dong tho (trong do dong 2 trung work_id voi dong 1):
    #   - Dong 1 (W1): publication_date chuoi (+1 kieu_sai), cited_by_count="-5" -> chuoi (+1)
    #     va am (+1 kieu_sai), source_type=" Journal " (+1 chuan hoa), issn_l="1111-2222"
    #     (+1 chuan hoa), authorships=[{"countries": ["us", " US "]}] (+2 chuan hoa ma nuoc,
    #     +1 trung quoc gia).
    #   - Dong 2 (W1 trung): bi loai (+1 ban_ghi_trung).
    #   - Dong 3 (W2): publication_date chuoi (+1 kieu_sai), cited_by_count="10" (+1 kieu_sai),
    #     source_type=None (+1 thieu), issn_l=None (+1 thieu), authorships=[] (+1 thieu).
    # Tong dap so tinh tay:
    #   gia_tri_thieu = 3, ban_ghi_trung = 2, kieu_sai = 5, danh_muc_chuan_hoa = 4.
    df_ban = pd.DataFrame(
        [
            tao_ban_ghi_oa(
                id="https://openalex.org/W1",
                publication_year=2021,
                publication_date="2021-01-01",
                source_type=" Journal ",
                issn_l="1111-2222",
                cited_by_count="-5",
                authorships=[{"countries": ["us", " US "]}],
            ),
            tao_ban_ghi_oa(
                id="https://openalex.org/W1",
                publication_year=2021,
                publication_date="2021-01-01",
                source_type="journal",
                issn_l="1111-2222",
                cited_by_count="12",
                authorships=[{"countries": ["US"]}],
            ),
            tao_ban_ghi_oa(
                id="https://openalex.org/W2",
                publication_year=2022,
                publication_date="2022-05-05",
                source_type=None,
                issn_l=None,
                cited_by_count="10",
                authorships=[],
            ),
        ]
    )
    sach = lam_sach(df_ban)
    tk = thong_ke_lam_sach(df_ban, sach)

    assert len(sach) == 2
    assert int(sach.loc[sach["work_id"] == "W1", "cited_by_count"].iloc[0]) == 0
    assert tk == {
        "gia_tri_thieu": 3,
        "ban_ghi_trung": 2,
        "kieu_sai": 5,
        "danh_muc_chuan_hoa": 4,
    }


def test_thong_ke_lam_sach_tham_so_sau_khong_hop_le() -> None:
    """Ca bien: truyen tham so `sau` khong phai DataFrame phai nem ra LoiDuLieu."""
    df_oa = pd.DataFrame([tao_ban_ghi_oa()])
    with pytest.raises(LoiDuLieu):
        thong_ke_lam_sach(df_oa, None)  # type: ignore[arg-type]


# ----------------------------------------------------------------------
# 4. KIEM THU GHEP 2 VONG, PHAN 7 NHOM, WORK_COUNTRY VA CHONG NHAN BAN
# ----------------------------------------------------------------------


def test_lam_sach_ghep_hai_vong_phan_7_nhom_va_work_country() -> None:
    """Kiem tra tron goi BoLamSach.ghep_va_phan_nhom tren 2 tep mau tho."""
    df_oa = nap_du_lieu(THU_MUC_MAU / "mau_oa_tho.json")
    df_sjr = nap_du_lieu(THU_MUC_MAU / "mau_sjr_tho.csv")

    bo = BoLamSach()
    works, wc = bo.ghep_va_phan_nhom(df_oa, df_sjr)

    # 1. Bat bien khong nhan ban dong sau phep ghep
    assert len(works) == len(df_oa) == 16
    assert len(bo) == 16
    assert "BoLamSach(" in repr(bo)

    # 2. Chi tiet ghep 2 vong dung tuyet doi (W1003 duoc cuu o Vong 2 nho mang issn)
    ct = bo.chi_tiet_ghep
    assert ct["so_bai_vao"] == 16
    assert ct["so_bai_ra"] == 16
    assert ct["so_dong_sjr_tho"] == 8
    assert ct["so_dong_sjr_sau_bung"] == 8
    assert ct["so_trung_khoa_sjr"] == 1
    assert ct["so_khop_vong_1"] == 13
    assert ct["so_khop_vong_2"] == 1
    assert ct["so_khong_khop"] == 2
    assert ct["so_dong_work_country"] == 22

    # Kiem tra rieng bai W1003 duoc cuu Vong 2: khop Journal Q2 (22223333, 2020)
    w1003 = works.loc[works["work_id"] == "W1003"].iloc[0]
    assert int(w1003["match_round"]) == 2
    assert w1003["matched_issn_key"] == "22223333"
    assert w1003["quartile"] == "Q2"
    assert w1003["sjr_score"] == pytest.approx(1.2)

    # 3. Co du ca 7 nhom kenh doc lap va khong co bai nao bi NA nhom_phan_hang
    assert works["nhom_phan_hang"].notna().all()
    assert set(works["nhom_phan_hang"]) == set(CauHinh.mac_dinh().nhom_phan_hang)
    assert works.loc[works["work_id"] == "W2003", "nhom_phan_hang"].iloc[0] == "No_Rank"
    assert works.loc[works["work_id"] == "W2005", "nhom_phan_hang"].iloc[0] == "Independence"
    assert works.loc[works["work_id"] == "W2006", "nhom_phan_hang"].iloc[0] == "Unknown"

    # 4. Kiem tra gan giai_doan tu cau_hinh.yaml (2020 -> truoc, 2024/2025 -> sau)
    assert works.loc[works["work_id"] == "W1001", "giai_doan"].iloc[0] == "truoc"
    assert works.loc[works["work_id"] == "W2001", "giai_doan"].iloc[0] == "sau"
    assert works.loc[works["work_id"] == "W3001", "giai_doan"].iloc[0] == "sau"

    # 5. Kiem tra bang work_country_sach: tong trong so moi bai = 1.0, tong chung = 15.0
    assert list(wc.columns) == ["work_id", "country_code", "weight"]
    assert not wc.duplicated(subset=["work_id", "country_code"]).any()
    assert "W2006" not in set(wc["work_id"])
    tong_theo_bai = wc.groupby("work_id")["weight"].sum()
    assert (tong_theo_bai.round(10) == 1.0).all()
    assert wc["weight"].sum() == pytest.approx(15.0)

    # 6. Tong thong ke cua BoLamSach = tong thong ke OA + thong ke SJR
    assert bo.thong_ke == {
        "gia_tri_thieu": 6,
        "ban_ghi_trung": 2,
        "kieu_sai": 31,
        "danh_muc_chuan_hoa": 31,
    }


def test_lam_sach_chan_trung_khoa_sjr_khi_ghep_truc_tiep() -> None:
    """Kiem tra ghep_hai_vong phat ra LoiKhopKhoaError neu bang phai chua khu trung khoa."""
    bo = BoLamSach()
    df_oa = pd.DataFrame([tao_ban_ghi_oa(id="W1", publication_year=2020)])
    df_oa_sach, _, _ = bo.lam_sach_openalex(df_oa)

    # Co tinh tao bang SJR bi trung khoa ("08912017", 2020)
    df_sjr_trung = pd.DataFrame(
        [
            {
                "issn_key": "08912017",
                "year": 2020,
                "sjr_score": 3.5,
                "quartile": "Q1",
                "citations_per_doc_2y": 8.5,
                "is_open_access": False,
                "is_oa_diamond": False,
            },
            {
                "issn_key": "08912017",
                "year": 2020,
                "sjr_score": 2.1,
                "quartile": "Q1",
                "citations_per_doc_2y": 5.0,
                "is_open_access": False,
                "is_oa_diamond": False,
            },
        ]
    )
    with pytest.raises(LoiKhopKhoaError):
        bo.ghep_hai_vong(df_oa_sach, df_sjr_trung)


def test_lam_sach_thay_doi_nguong_tu_cau_hinh_khong_hardcode() -> None:
    """Doi nguong_hop_tac_quoc_te va giai_doan qua CauHinh phai doi ket qua ngay lap tuc."""
    ch_tuy_chinh = replace(
        CauHinh.mac_dinh(),
        nguong_hop_tac_quoc_te=3,
        giai_doan={"ky_moi": (2018, 2025)},
    )
    # Bai co 2 quoc gia ("US", "VN") -> voi nguong=3 se la Noi dia (False), khong phai True
    df_oa = pd.DataFrame(
        [
            tao_ban_ghi_oa(
                id="W_CUSTOM",
                publication_year=2020,
                authorships=[{"countries": ["US"]}, {"countries": ["VN"]}],
            )
        ]
    )
    df_sjr = tao_df_sjr_mau()
    bo = BoLamSach(ch_tuy_chinh)
    works, _ = bo.ghep_va_phan_nhom(df_oa, df_sjr)

    assert bool(works.loc[0, "is_intl_collab"]) is False
    assert works.loc[0, "giai_doan"] == "ky_moi"


def test_lam_sach_tich_hop_truc_tiep_voi_bo_phan_tich(
    du_lieu_sach_mau: tuple[pd.DataFrame, pd.DataFrame],
) -> None:
    """Kiem tra du lieu sach (works_sach, work_country_sach) chay tron tru qua BoPhanTich."""
    works_sach, wc_sach = du_lieu_sach_mau
    ch = CauHinh.mac_dinh()

    bo_pt = BoPhanTich(works_sach, wc_sach, ch)
    cac_bang, ket_qua = bo_pt.chay_tat_ca()

    # BoPhanTich tinh duoc FWCI, bang b1, b2, b4 va tra_loi_cau_hoi khong loi
    assert not cac_bang["b1"].empty
    assert not cac_bang["b2"].empty
    assert not cac_bang["b4"].empty
    # 15 bai co quoc gia (W2006 k=0 bi loai khoi phan tich noi dia vs quoc te)
    assert int(ket_qua["so_bai"]) == 15
    assert pd.notna(ket_qua["muc_vuot_troi_tho_pct"])
