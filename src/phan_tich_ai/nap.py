from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import BoNapDuLieu, LoiDuLieu

_RE_NAM = re.compile(r"(?<!\d)((?:19|20)\d{2})(?!\d)")
_RE_TONG_BAI_SJR = re.compile(r"^Total Docs\.\s*\(((?:19|20)\d{2})\)$")


class NapOpenAlex(BoNapDuLieu):
    """Bo nap du lieu bai bao AI tu tep JSON hoac thu muc OpenAlex.

    Tham so:
        duong_dan: Duong dan toi tep JSON hoac thu muc chua cac tep OpenAlex.
        mau_tep: Mau glob tim tep tuy chon (mac dinh lay tu cau_hinh.yaml).
        cau_hinh: Doi tuong CauHinh tuy chon (quan he chua has-a).
    Tra ve:
        Doi tuong NapOpenAlex ke thua BoNapDuLieu.
    Ngoai le:
        LoiDuLieu khi duong dan khong ton tai.
    """

    def __init__(
        self,
        duong_dan: Path | str,
        mau_tep: str | None = None,
        cau_hinh: CauHinh | None = None,
    ) -> None:
        """Khoi tao bo nap OpenAlex (quan he chua voi CauHinh).

        Tham so:
            duong_dan: Duong dan tep hoac thu muc du lieu OpenAlex.
            mau_tep: Mau glob tim tep tuy chon.
            cau_hinh: Doi tuong CauHinh tuy chon.
        Tra ve:
            Khong.
        Ngoai le:
            LoiDuLieu khi duong dan khong ton tai.
        """
        super().__init__(duong_dan)
        self._cau_hinh = cau_hinh if cau_hinh is not None else CauHinh.mac_dinh()
        self._mau_tep = mau_tep if mau_tep is not None else self._cau_hinh.mau_tep_openalex

    @staticmethod
    def chuan_hoa_ban_ghi(ban_ghi: dict[str, Any]) -> dict[str, Any]:
        """Cat khoang trang thua cho gia tri chuoi trong ban ghi OpenAlex.

        Tham so:
            ban_ghi: Tu dien JSON dai dien 1 bai bao OpenAlex.
        Tra ve:
            Tu dien moi da cat khoang trang va doi chuoi rong thanh None.
        Ngoai le:
            LoiDuLieu khi ban ghi khong phai dict.
        """
        if not isinstance(ban_ghi, dict):
            raise LoiDuLieu("Moi ban ghi OpenAlex phai la doi tuong JSON (dict).")
        return {
            k: (v.strip() or None) if isinstance(v, str) else v
            for k, v in ban_ghi.items()
        }

    def _doc_mot_tep(self, tep: Path) -> pd.DataFrame:
        """Doc va kiem tra 1 tep JSON OpenAlex."""
        try:
            noi_dung = tep.read_text(encoding="utf-8").strip()
        except (OSError, UnicodeDecodeError) as loi:
            raise LoiDuLieu(f"Khong doc duoc tep {tep}: {loi}") from loi
        if not noi_dung:
            raise LoiDuLieu(f"Tep OpenAlex rong: {tep}")
        try:
            du_lieu_tho = json.loads(noi_dung)
        except json.JSONDecodeError as loi:
            raise LoiDuLieu(f"Tep JSON OpenAlex loi cu phap ({tep}): {loi}") from loi
        if not isinstance(du_lieu_tho, list) or not du_lieu_tho:
            raise LoiDuLieu(f"Tep OpenAlex phai chua mang JSON khong rong: {tep}")

        df = pd.DataFrame([self.chuan_hoa_ban_ghi(m) for m in du_lieu_tho])
        self.kiem_tra_cot_bat_buoc(df, self._cau_hinh.cot_openalex_bat_buoc, tep)
        return df

    def nap(self) -> pd.DataFrame:
        """Nap toan bo du lieu OpenAlex tu tep hoac thu muc da khai bao.

        Tham so:
            Khong.
        Tra ve:
            Bang pandas gop du cac cot bat buoc cua nguon OpenAlex.
        Ngoai le:
            LoiDuLieu khi tep rong/loi
            ThieuCotError khi thieu cot bat buoc.
        """
        return self._nap_cac_tep(self._mau_tep, "OpenAlex", self._doc_mot_tep)


class NapSjr(BoNapDuLieu):
    """Bo nap du lieu xep hang tap chi tu tep CSV hoac thu muc SCImagoJR.

    Tham so:
        duong_dan: Duong dan toi tep CSV hoac thu muc chua cac tep SCImagoJR.
        mau_tep: Mau glob tim tep tuy chon (mac dinh lay tu cau_hinh.yaml).
        cau_hinh: Doi tuong CauHinh tuy chon (quan he chua has-a).
    Tra ve:
        Doi tuong NapSjr ke thua BoNapDuLieu.
    Ngoai le:
        LoiDuLieu khi duong dan khong ton tai.
    """

    def __init__(
        self,
        duong_dan: Path | str,
        mau_tep: str | None = None,
        cau_hinh: CauHinh | None = None,
    ) -> None:
        """Khoi tao bo nap SCImagoJR (quan he chua voi CauHinh).

        Tham so:
            duong_dan: Duong dan tep hoac thu muc du lieu SCImagoJR.
            mau_tep: Mau glob tim tep tuy chon.
            cau_hinh: Doi tuong CauHinh tuy chon.
        Tra ve:
            Khong.
        Ngoai le:
            LoiDuLieu khi duong dan khong ton tai.
        """
        super().__init__(duong_dan)
        self._cau_hinh = cau_hinh if cau_hinh is not None else CauHinh.mac_dinh()
        self._mau_tep = mau_tep if mau_tep is not None else self._cau_hinh.mau_tep_sjr

    @staticmethod
    def trich_nam_tu_ten_tep(ten_tep: str) -> int:
        """Trich so nam 4 chu so tu ten tep SCImagoJR.

        Tham so:
            ten_tep: Ten tep hoac duong dan tep CSV SCImagoJR.
        Tra ve:
            So nguyen nam gom 4 chu so.
        Ngoai le:
            LoiDuLieu khi khong tim thay nam hop le trong ten tep.
        """
        khop = _RE_NAM.search(Path(ten_tep).name)
        if khop is None:
            raise LoiDuLieu(f"Khong trich duoc nam 4 chu so tu ten tep: {ten_tep}")
        return int(khop.group(1))

    def _doc_mot_tep(self, tep: Path) -> pd.DataFrame:
        """Doc, bo cot Publisher.1 va chuan hoa cot tong bai cho 1 tep CSV SJR."""
        try:
            df = pd.read_csv(
                tep,
                sep=self._cau_hinh.ky_tu_phan_cach_sjr,
                encoding=self._cau_hinh.ma_hoa_sjr,
                dtype={"Issn": "object"},
                low_memory=False,
            )
        except pd.errors.EmptyDataError as loi:
            raise LoiDuLieu(f"Tep SCImagoJR rong: {tep}") from loi
        except (OSError, UnicodeDecodeError, pd.errors.ParserError) as loi:
            raise LoiDuLieu(f"Khong doc duoc tep SCImagoJR {tep}: {loi}") from loi

        if df.empty:
            raise LoiDuLieu(f"Tep SCImagoJR khong co dong du lieu: {tep}")
        if "Publisher.1" in df.columns:
            df = df.drop(columns=["Publisher.1"])
        self.kiem_tra_cot_bat_buoc(df, self._cau_hinh.cot_sjr_bat_buoc, tep)

        nam_tu_cot: int | None = None
        for cot in df.columns:
            khop = _RE_TONG_BAI_SJR.match(cot)
            if khop is not None:
                nam_tu_cot = int(khop.group(1))
                df = df.rename(columns={cot: "total_docs_year"})
                break

        if "year" not in df.columns:
            try:
                nam = self.trich_nam_tu_ten_tep(tep.name)
            except LoiDuLieu:
                if nam_tu_cot is None:
                    raise
                nam = nam_tu_cot
            df["year"] = nam
        return df

    def nap(self) -> pd.DataFrame:
        """Nap toan bo du lieu SCImagoJR tu tep hoac thu muc da khai bao.

        Tham so:
            Khong.
        Tra ve:
            Bang pandas da loai cot Publisher.1 va bo sung cot year.
        Ngoai le:
            LoiDuLieu khi tep rong/loi
            ThieuCotError khi thieu cot bat buoc.
        """
        return self._nap_cac_tep(self._mau_tep, "SCImagoJR", self._doc_mot_tep)


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Ham vo mong nap du lieu OpenAlex (.json) hoac SCImagoJR (.csv).

    Tham so:
        duong_dan: Duong dan toi tep hoac thu muc chua duy nhat 1 loai nguon.
    Tra ve:
        Bang pandas chua du lieu tho da kiem tra cot bat buoc.
    Ngoai le:
        LoiDuLieu khi duong dan/dinh dang khong hop le;
        ThieuCotError khi thieu cot.
    """
    return BoNapDuLieu.nap_tu_duong_dan(duong_dan)
