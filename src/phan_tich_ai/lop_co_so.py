from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import TYPE_CHECKING

import pandas as pd

if TYPE_CHECKING:
    from .cau_hinh import CauHinh


class LoiDuLieu(Exception):
    """Ngoai le goc cho moi loi lien quan den du lieu va quy trinh phan tich.

    Tham so:
        args: Thong diep mo ta loi du lieu can hien thi.
    Tra ve:
        Khong (khoi tao doi tuong ngoai le ke thua Exception).
    Ngoai le:
        Khong.
    """


class ThieuCotError(LoiDuLieu):
    """Nem ra khi bang du lieu thieu mot hoac nhieu cot bat buoc.

    Tham so:
        args: Thong diep neu ro ngu canh tep va cac cot bi thieu.
    Tra ve:
        Khong (khoi tao doi tuong ngoai le ke thua LoiDuLieu).
    Ngoai le:
        Khong.
    """


class LoiKhopKhoaError(LoiDuLieu):
    """Nem ra khi ghep hai nguon that bai hoac khoa ghep bi trung lap.

    Tham so:
        args: Thong diep mo ta nguyen nhan loi khop khoa.
    Tra ve:
        Khong (khoi tao doi tuong ngoai le ke thua LoiDuLieu).
    Ngoai le:
        Khong.
    """


class CauHinhKhongHopLeError(LoiDuLieu):
    """Nem ra khi tep cau_hinh.yaml thieu khoa hoac sai mien gia tri.

    Tham so:
        args: Thong diep chi ro khoa hoac mien gia tri cau hinh sai.
    Tra ve:
        Khong (khoi tao doi tuong ngoai le ke thua LoiDuLieu).
    Ngoai le:
        Khong.
    """


class KhongTimThayBangError(LoiDuLieu, KeyError):
    """Nem ra khi truy xuat ma bang ket qua chua ton tai trong BoPhanTich.

    Tham so:
        args: Thong diep chi ro ma bang khong tim thay va danh sach bang co san.
    Tra ve:
        Khong (khoi tao ngoai le ke thua LoiDuLieu va KeyError).
    Ngoai le:
        Khong.
    """


class BoNapDuLieu(ABC):
    """Lop truu tuong dinh nghia giao dien va tien ich dung chung cho bo nap.

    Tham so:
        duong_dan: Duong dan toi tep hoac thu muc chua du lieu tho.
    Tra ve:
        Khong (lop co so truu tuong, khong khoi tao truc tiep).
    Ngoai le:
        LoiDuLieu khi duong dan dau vao khong ton tai.
    """

    def __init__(self, duong_dan: Path | str) -> None:
        """Khoi tao bo nap va kiem tra duong dan dau vao ton tai.

        Tham so:
            duong_dan: Duong dan toi tep hoac thu muc du lieu tho.
        Tra ve:
            Khong.
        Ngoai le:
            LoiDuLieu khi duong dan khong ton tai.
        """
        path = Path(duong_dan)
        if not path.exists():
            raise LoiDuLieu(f"Khong tim thay duong dan du lieu: {path}")
        self._duong_dan: Path = path
        self._so_tep_da_nap: int = 0

    @property
    def duong_dan(self) -> Path:
        """Tra ve duong dan du lieu chi doc cua bo nap.

        Tham so:
            Khong.
        Tra ve:
            Doi tuong Path toi tep hoac thu muc du lieu.
        Ngoai le:
            Khong.
        """
        return self._duong_dan

    @property
    def so_tep_da_nap(self) -> int:
        """Tra ve so luong tep da doc trong lan goi nap() gan nhat.

        Tham so:
            Khong.
        Tra ve:
            So nguyen khong am bieu thi so tep da nap.
        Ngoai le:
            Khong.
        """
        return self._so_tep_da_nap

    @abstractmethod
    def nap(self) -> pd.DataFrame:
        """Doc du lieu tu nguon va tra ve bang pandas.

        Tham so:
            Khong.
        Tra ve:
            Bang pandas chua du lieu tho cua nguon.
        Ngoai le:
            LoiDuLieu khi tep rong/loi; ThieuCotError khi thieu cot bat buoc.
        """

    @classmethod
    def nap_tu_duong_dan(
        cls,
        duong_dan: Path | str,
        cau_hinh: CauHinh | None = None,
    ) -> pd.DataFrame:
        """Phan giai duong dan tep/thu muc, chon bo nap phu hop va doc du lieu.

        Tham so:
            duong_dan: Duong dan toi 1 tep (.json/.csv) hoac thu muc chua 1 loai nguon.
            cau_hinh: Doi tuong CauHinh tuy chon (mac dinh doc tu cau_hinh.yaml).
        Tra ve:
            Bang pandas chua du lieu tho da kiem tra cot bat buoc.
        Ngoai le:
            LoiDuLieu khi duong dan/dinh dang khong hop le; ThieuCotError khi thieu cot.
        """
        from .cau_hinh import CauHinh
        from .nap import NapOpenAlex, NapSjr

        path = Path(duong_dan)
        if not path.exists():
            raise LoiDuLieu(f"Khong tim thay duong dan du lieu: {path}")
        ch = cau_hinh if cau_hinh is not None else CauHinh.mac_dinh()
        if path.is_file():
            hau_to = path.suffix.lower()
            if hau_to == ".json":
                return NapOpenAlex(path, cau_hinh=ch).nap()
            if hau_to == ".csv":
                return NapSjr(path, cau_hinh=ch).nap()
            raise LoiDuLieu(f"Khong ho tro dinh dang tep '{hau_to}' tai: {path}")

        co_json, co_csv = any(path.glob("*.json")), any(path.glob("*.csv"))
        if co_json and not co_csv:
            return NapOpenAlex(path, mau_tep="*.json", cau_hinh=ch).nap()
        if co_csv and not co_json:
            return NapSjr(path, mau_tep="*.csv", cau_hinh=ch).nap()
        raise LoiDuLieu(
            f"Thu muc '{path}' phai chua duy nhat 1 loai tep (.json hoac .csv)."
        )

    def _nap_cac_tep(
        self,
        mau_tep: str,
        ten_nguon: str,
        doc_mot_tep: Callable[[Path], pd.DataFrame],
    ) -> pd.DataFrame:
        """Doc va gop doc mot tep hoac tat ca tep khop mau trong thu muc."""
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
        self._so_tep_da_nap = len(cac_tep)
        return pd.concat([doc_mot_tep(t) for t in cac_tep], ignore_index=True)

    @staticmethod
    def kiem_tra_cot_bat_buoc(
        df: pd.DataFrame,
        cot_bat_buoc: Iterable[str],
        ten_tep: Path | str = "",
    ) -> None:
        """Kiem tra bang du lieu co du cac cot bat buoc hay khong.

        Tham so:
            df: Bang du lieu pandas can kiem tra.
            cot_bat_buoc: Danh sach ten cot phai co trong bang.
            ten_tep: Ten hoac duong dan tep ngu canh de bao loi ro rang.
        Tra ve:
            Khong.
        Ngoai le:
            ThieuCotError khi co it nhat mot cot bi thieu.
        """
        thieu = [c for c in cot_bat_buoc if c not in df.columns]
        if thieu:
            ngu_canh = f"Tep '{ten_tep}' " if ten_tep else "Bang du lieu "
            raise ThieuCotError(f"{ngu_canh}thieu cac cot bat buoc: {', '.join(thieu)}")

    @staticmethod
    def kiem_tra_bang(
        df: pd.DataFrame,
        cot_bat_buoc: Iterable[str],
        cot_khong_null: Iterable[str] = (),
        ten_tep: Path | str = "",
    ) -> None:
        """Kiem tra bang khong rong, du cot bat buoc va khong toan null o cot loi.

        Tham so:
            df: Bang du lieu pandas can kiem tra.
            cot_bat_buoc: Danh sach ten cot bat buoc phai ton tai.
            cot_khong_null: Danh sach ten cot khong duoc phep toan gia tri null.
            ten_tep: Ten hoac duong dan tep ngu canh de bao loi ro rang.
        Tra ve:
            Khong.
        Ngoai le:
            LoiDuLieu khi bang rong hoac cot loi toan null
            ThieuCotError khi thieu cot.
        """
        ngu_canh = f"Tep '{ten_tep}': " if ten_tep else ""
        if df is None or df.empty:
            raise LoiDuLieu(f"{ngu_canh}Bang du lieu dau vao rong.")
        BoNapDuLieu.kiem_tra_cot_bat_buoc(df, cot_bat_buoc, ten_tep)
        for cot in cot_khong_null:
            if df[cot].isna().all():
                raise LoiDuLieu(f"{ngu_canh}Cot bat buoc '{cot}' toan gia tri thieu (null).")

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien bo nap.

        Tham so:
            Khong.
        Tra ve:
            Chuoi ten lop va duong dan du lieu.
        Ngoai le:
            Khong.
        """
        return f"{self.__class__.__name__}(duong_dan={self._duong_dan.as_posix()!r})"
