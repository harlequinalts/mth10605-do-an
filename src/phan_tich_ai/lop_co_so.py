from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterable
from pathlib import Path

import pandas as pd


# -- Class ve cac loai loi du lieu

# Lop me (ke thua Exception co san trong Python)
class LoiDuLieu(Exception):
    """Lop me cho moi loai loi lien quan den du lieu"""


# Cac lop con ke thua
class ThieuCotError(LoiDuLieu):
    """Loi xay ra khi du lieu thieu cot bat buoc

    Phat sinh khi:
    - Bang du lieu thieu mot hoac nhieu cot bat buoc
    """


class LoiKhopKhoaError(LoiDuLieu):
    """Loi xay ra khi khong the ghep hai nguon du lieu

    Phat sinh khi:
    1. Viec ghep nguon du lieu bang khoa that bai (vi du: lam no so dong).
    2. Khoa dung de ghep khong hop le hoac bi trung lap.
    """


class CauHinhKhongHopLeError(LoiDuLieu):
    """Loi xay ra khi tep cau_hinh.yaml khong hop le.

    Phat sinh khi:
    1. Tep cau_hinh.yaml thieu khoa bat buoc hoac sai cau truc.
    2. Ton tai gia tri sai kieu hoac nam ngoai mien cho phep.
    """


# -- Class ve nap du lieu

# Lop co so truu tuong dai dien
class BoNapDuLieu(ABC):
    """Lop truu tuong dinh nghia giao dien chung cho cac bo nap du lieu.

    BAT BUOC cac lop con CAI DE @abstractmethod nap() de doc tung dinh dang nguon du lieu, tra ve bang pandas
    """

    def __init__(
            self,
            duong_dan: Path | str
        ) -> None:
        """Khoi tao bo nap va kiem tra su ton tai cua duong dan dau vao

        Tham so:
            duong_dan: duong dan toi tep hoac thu muc chua du lieu tho
        Tra ve:
            Khong tra ve gia tri
        Ngoai le:
            LoiDuLieu: khi duong dan khong ton tai
        """
        path = Path(duong_dan)
        if not path.exists():
            raise LoiDuLieu(f"Khong tim thay duong dan du lieu: {path}")
        self._duong_dan: Path = path

    @property
    def duong_dan(self) -> Path:
        """Tra ve duong dan du lieu chi doc cua bo nap

        Tham so:
            Khong co tham so
        Tra ve:
            Doi tuong Path tro toi tep hoac thu muc du lieu
        Ngoai le:
            Khong phat sinh ngoai le
        """
        return self._duong_dan

    @abstractmethod
    def nap(self) -> pd.DataFrame:
        """Doc du lieu tu nguon va tra ve bang pandas

        Tham so:
            Khong co tham so
        Tra ve:
            Bang pandas chua du lieu tho da chuan hoa so bo theo nguon
        Ngoai le:
            LoiDuLieu: khi tep rong hoac khong doc duoc
            ThieuCotError: khi du lieu thieu cot bat buoc
        """

    @staticmethod
    def kiem_tra_cot_bat_buoc(
        df: pd.DataFrame,
        cot_bat_buoc: Iterable[str],
    ) -> None:
        """Kiem tra bang du lieu co du cac cot bat buoc hay khong.

        Tham so:
            df: bang du lieu can kiem tra.
            cot_bat_buoc: tap ten cot bat buoc phai ton tai trong df.
        Tra ve:
            Khong tra ve gia tri.
        Ngoai le:
            ThieuCotError: khi co it nhat mot cot bat buoc bi thieu.
        """
        cot_thieu = [cot for cot in cot_bat_buoc if cot not in df.columns]
        if cot_thieu:
            danh_sach = ", ".join(cot_thieu)
            raise ThieuCotError(f"Bang du lieu thieu cac cot bat buoc: {danh_sach}")

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien bo nap phuc vu ghi nhat ky va kiem thu.

        Tham so:
            Khong co tham so.
        Tra ve:
            Chuoi mo ta ten lop va duong dan du lieu.
        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return f"{self.__class__.__name__}(duong_dan={self._duong_dan.as_posix()!r})"