from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

_ROOT = Path(__file__).resolve().parents[1]
_SRC = _ROOT / "src"
for _p in (_ROOT, _SRC):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

THU_MUC_MAU = Path(__file__).resolve().parent / "du_lieu_mau"


def tao_ban_ghi_oa(**cap_nhat: object) -> dict[str, object]:
    """Tao 1 ban ghi OpenAlex mau hop le."""
    ban_ghi: dict[str, object] = {
        "id": "https://openalex.org/W4409357579",
        "publication_year": 2025,
        "publication_date": "2025-06-24",
        "primary_topic_id": "https://openalex.org/T10181",
        "primary_topic_name": "Natural Language Processing Techniques",
        "source_type": "journal",
        "source_name": "Computational Linguistics",
        "issn_l": "0891-2017",
        "issn": ["0891-2017", "1530-9312"],
        "cited_by_count": 12,
        "authorships": [{"countries": ["VN"]}, {"countries": ["US"]}],
    }
    ban_ghi.update(cap_nhat)
    return ban_ghi


def tao_df_sjr_mau(rows: list[dict[str, object]] | None = None) -> pd.DataFrame:
    """Tao DataFrame SCImagoJR mau toi thieu."""
    if rows is not None:
        return pd.DataFrame(rows)
    return pd.DataFrame(
        [
            {
                "Issn": "08912017",
                "Open Access": "No",
                "Open Access Diamond": "No",
                "SJR": "3,500",
                "SJR Best Quartile": "Q1",
                "Citations / Doc. (2years)": "8,50",
                "year": 2020,
            }
        ]
    )


@pytest.fixture(scope="session")
def du_lieu_sach_mau() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Nap va lam sach 2 tep mau tho trong tests/du_lieu_mau/."""
    from phan_tich_ai import nap_du_lieu
    from phan_tich_ai.lam_sach import BoLamSach

    df_oa = nap_du_lieu(THU_MUC_MAU / "mau_oa_tho.json")
    df_sjr = nap_du_lieu(THU_MUC_MAU / "mau_sjr_tho.csv")
    return BoLamSach().ghep_va_phan_nhom(df_oa, df_sjr)
