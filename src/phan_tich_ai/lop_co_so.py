from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable, Iterable
from pathlib import Path

import pandas as pd


# -- Class ve cac loai loi du lieu

# Lop me (ke thua Exception co san trong Python)
class LoiDuLieu(Exception):
    """Lop me cho moi loai loi lien quan den du lieu"""


# Cac lop con ke thua

# chống thiếu cột
class ThieuCotError(LoiDuLieu):
    """Loi xay ra khi du lieu thieu cot bat buoc

    Phat sinh khi:
        Bang du lieu thieu mot hoac nhieu cot bat buoc
    """


# chống ghép miễn cưỡng
class LoiKhopKhoaError(LoiDuLieu):
    """Loi xay ra khi khong the ghep hai nguon du lieu

    Phat sinh khi:
        Viec ghep nguon du lieu bang khoa that bai (vi du: lam no so dong)
        Khoa dung de ghep khong hop le hoac bi trung lap
    """


# chống táy máy sửa cau_hinh.yaml hoặc chống data có trường không khớp các key cần có
class CauHinhKhongHopLeError(LoiDuLieu):
    """Loi xay ra khi tep cau_hinh.yaml khong hop le

    Phat sinh khi:
        Tep cau_hinh.yaml thieu khoa bat buoc hoac sai cau truc.
        Ton tai gia tri sai kieu hoac nam ngoai mien cho phep.
    """


# -- Class ve nap du lieu

# Lop co so truu tuong dai dien
class BoNapDuLieu(ABC):
    """Lop truu tuong dinh nghia giao dien chung cho cac bo nap du lieu.

    BAT BUOC cac lop con CAI DE nap() de doc tung dinh dang nguon du lieu, tra ve bang pandas
    """

    # Kế thừa lớp cha ABC để dùng @abstractmethod, đứa nào kế thừa lớp này thì bắt buộc định nghĩa lại hàm được gán nhãn, không thì thủng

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
        """Tra ve duong dan du lieu CHI DOC cua bo nap

        Tham so:
            Khong co tham so
        Tra ve:
            Doi tuong Path tro toi tep hoac thu muc du lieu
        Ngoai le:
            Khong phat sinh
        """
        return self._duong_dan

    # Dùng @abstractmethod vì dữ liệu có nhiều kiểu, lớp con nạp riêng tự định nghĩa các nạp của mình.
    @abstractmethod
    def nap(self) -> pd.DataFrame:
        """Doc du lieu tu nguon va tra ve pd.DataFrame

        Tham so:
            Khong co
        Tra ve:
            pd.DataFrame chua du lieu tho da chuan hoa tam thoi theo nguon
        Ngoai le:
            LoiDuLieu: khi tep rong/khong doc duoc
            ThieuCotError: khi du lieu thieu cot bat buoc
        """

    def _nap_cac_tep(
        self,
        mau_tep: str,
        ten_nguon: str,
        doc_mot_tep: Callable[[Path], pd.DataFrame],
    ) -> pd.DataFrame:
        duong_dan = self.duong_dan
        cac_tep = (
            [duong_dan]
            if duong_dan.is_file()
            else sorted(duong_dan.glob(mau_tep))
        )
        if not cac_tep:
            raise LoiDuLieu(
                f"Khong tim thay tep {ten_nguon} khop '{mau_tep}' trong {duong_dan}"
            )
        return pd.concat([doc_mot_tep(t) for t in cac_tep], ignore_index=True)

    # Thiếu cột thì cho lủng
    @staticmethod
    def kiem_tra_cot_bat_buoc(
        df: pd.DataFrame,
        cot_bat_buoc: Iterable[str],
        ten_tep: Path | str = "",
    ) -> None:
        """Kiem tra bang du lieu co du cac cot bat buoc hay khong

        Tham so:
            df: bang du lieu can kiem tra.
            cot_bat_buoc: tap ten cot bat buoc phai ton tai trong df
        Tra ve:
            Khong co
        Ngoai le:
            ThieuCotError: thieu it nhat mot cot bat buoc
        """
        cot_thieu = [cot for cot in cot_bat_buoc if cot not in df.columns]
        if cot_thieu:
            thong_bao_thieu = f"Tep '{ten_tep}'" if ten_tep else "Bang du lieu"
            raise ThieuCotError(f"{thong_bao_thieu} thieu cac cot bat buoc: {', '.join(cot_thieu)}")

    # Bảng thiếu cột bắt buộc, cột full null, hoặc bảng rỗng thì raise lỗi theo loại
    @staticmethod
    def kiem_tra_bang(
        df: pd.DataFrame,
        cot_bat_buoc: Iterable[str],
        cot_khong_null: Iterable[str] = (),
    ) -> None:
        """Kiem tra bang khong rong, du cot bat buoc/khong toan null o cot loi
        
        Tham so:
            df: bang pandas
            cot_bat_buoc: cac cot phai co
            cot_khong_null: cac cot khong duoc trong hoan toan
        Tra ve:
            Khong co
        Ngoai le:
            LoiDuLieu: khi cot rong/toan null
            ThieuCotError: thieu cot
        """
        if df is None or df.empty:
            raise LoiDuLieu("Bang du lieu dau vao rong")    # bảng trống
        
        BoNapDuLieu.kiem_tra_cot_bat_buoc(df, cot_bat_buoc) # ThieuCotError
        for cot in cot_khong_null:
            if df[cot].isna().all():                        # toàn bộ cột đều là Nullra lỗi này
                raise LoiDuLieu(f"Cot bat buoc '{cot}' toan gia tri thieu (null)")

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien bo nap phuc vu ghi nhat ky va kiem thu

        Tham so:
            Khong co
        Tra ve:
            Chuoi mo ta ten lop, duong dan du lieu
        Ngoai le:
            Khong phat sinh
        """
        return f"{self.__class__.__name__}(duong_dan={self._duong_dan.as_posix()!r})"
