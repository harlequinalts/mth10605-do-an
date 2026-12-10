from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from .lop_co_so import CauHinhKhongHopLeError

# lấy đường dẫn chính xác của cau_hinh.yaml
_TEP_CAU_HINH_MAC_DINH = Path(__file__).resolve().parents[2] / "cau_hinh.yaml"


# Các hàm public, maybe có thể dùng cho các tệp sau này
# Hàm này chủ yếu dùng cho __post_init__ không thông qua các giá trị không nguyên
def _la_int(v: Any) -> bool:
    """Kiem tra so nguyen

    Tham so:
        v: data object bat ky
    Tra ve:
        True: Neu la int
        False: Neu khong la int
    Ngoai le:
        Khong co
    """
    return isinstance(v, int) and not isinstance(v, bool)
    # tránh nó là bool do bool 0, bool 1 vẫn tính là int


def _ds_chuoi(
    ds: Any,                # phải là list để return
    ten: str,
    toi_thieu: int = 1      # số lượng element tối thiểu
) -> tuple[str, ...]:
    """Kiem tra tinh hop le cua danh sach va tra ve danh sach dang tuple

    Tham so:
        ds: mot danh sach cac chuoi str
        ten: ten cua danh sach
        toi_thieu: so dong toi thieu cua danh sach
    Tra ve:
        tuple cua danh sach (bien danh sach thanh immutable)
    Ngoai le:
        CauHinhKhongHopLeError:
            1. ds khong la list
            2. so dong khong dat toi thieu
            3. ton tai phan tu cua ds khong phai str
            4. ton tai phan tu cua ds la rong
    """
    if not isinstance(ds, list) or len(ds) < toi_thieu or not all(isinstance(x, str) and x.strip() for x in ds):
        raise CauHinhKhongHopLeError(
            f"'{ten}' phai la danh sach co toi thieu {toi_thieu} chuoi."
        )
    return tuple(ds)        # trả lại danh sách dưới dạng tuple để KHOÁ lại các khoá

def _chuoi(
    v: Any,             # phải là true str để return, và là parent của ten
    ten: str            # tên file
) -> str:
    """Kiem tra gia tri la chuoi khong rong va cat khoang trang thua
    
    Tham so:
        v: object bat ky
        ten: ten cua object
    Tra ve:
        chuoi duoc cat khoang thua
    Ngoai le:
        CauHinhKhongHopLeError:
            1. neu v khong phai str
            2. v la chuoi rong/chi chua khoang trang
    """
    if not isinstance(v, str) or not v.strip():
        raise CauHinhKhongHopLeError(
            f"'{ten}' phai la chuoi khong rong"
        )
    return v.strip()

def _lay_anh_xa_tep(
    tep_raw: dict[str, Any],        # tep trong cau_hinh.yaml
    nhom: str,                      # tên nhóm con cụ thể
    khoa_can: tuple[str, ...]       # các khoá cần có của nhóm
) -> dict[str, str]:
    """Kiem tra va trich xuat danh sach ten tep trong mot nhom cua khoi 'tep'
    
    Tham so:
        tep_raw: tu dien chua du lieu khoi 'tep' doc tu YAML
        nhom: ten nhom tep can lay (vd: 'trung_gian', 'sach', 'bang')
        khoa_con: tuple cac khoa bat buoc phai co trong nhom
    Tra ve:
        dict[str, str] anh xa khoa sang ten tep da duoc cat khoang trang
    Ngoai le:
        CauHinhKhongHopLeError:
            1. sub khong phai la dict
            2. thieu it nhat mot khoa trong khoa_can
            3. ton tai gia tri tep khong phai str/la chuoi rong
    """
    sub = tep_raw[nhom]
    if not isinstance(sub, dict) or not all(k in sub for k in khoa_can):
        raise CauHinhKhongHopLeError(
            f"Khoi 'tep.{nhom}' thieu khoa bat buoc: {khoa_can}"
        )   # k = key, v = value
    return {str(k): _chuoi(v, f"tep.{nhom}.{k}") for k, v in sub.items()}


@dataclass(frozen=True)     # chống overwrite giá trị thuộc tính để không hỏng dự án
class CauHinh:
    """Doc, kiem tra va cung cap tham so cau hinh immutable tu cau_hinh.yaml"""

    # Quy định cứng cho kiểu dữ liệu của các khoá sẽ dùng
    nhom: str
    thanh_vien: tuple[str, ...]
    cau_hoi: str
    nguon_du_lieu: tuple[dict[str, str], ...]
    du_lieu_tho: Path
    du_lieu_trung_gian: Path
    du_lieu_sach: Path
    ket_qua_bang: Path
    ket_qua_hinh: Path
    tom_tat: Path
    nhat_ky: Path
    tep_trung_gian: dict[str, str]
    tep_sach: dict[str, str]
    tep_bang: dict[str, str]
    tep_hinh: dict[str, str]
    mau_tep_openalex: str
    mau_tep_sjr: str
    ky_tu_phan_cach_sjr: str
    ma_hoa_sjr: str
    giai_doan: dict[str, tuple[int, int]]
    cot_openalex_bat_buoc: tuple[str, ...]
    cot_openalex_khong_toan_null: tuple[str, ...]
    cot_sjr_bat_buoc: tuple[str, ...]
    cot_sjr_khong_toan_null: tuple[str, ...]
    cot_phan_tich_bat_buoc: tuple[str, ...]
    cot_quoc_gia_bat_buoc: tuple[str, ...]
    nhom_quartile: tuple[str, ...]
    nguon_journal: str
    nguon_independence: frozenset[str]
    ky_hieu_thieu: frozenset[str]
    gia_tri_dung_oa: frozenset[str]
    nguong_hop_tac_quoc_te: int
    so_bai_toi_thieu: int
    top_n: int
    so_phan_vi_sjr: int
    loai_nam_cuoi: bool
    nhom_phan_hang: tuple[str, ...]
    cot_phan_tang: tuple[str, ...]
    nhan_chu_de: dict[str, str]
    seed: int
    dpi: int
    nguon: Path | None = None

    # hook cho @dataclass
    def __post_init__(self) -> None:
        if len(self.nguon_du_lieu) < 2:
            raise CauHinhKhongHopLeError(
                "du_an.nguon_du_lieu phai co it nhat 2 nguon"
            )

        for muc in self.nguon_du_lieu:
            if not isinstance(muc, dict) or not all(
                isinstance(muc.get(k), str) and str(muc[k]).strip()
                for k in ("ten", "loai", "khoa_mau_tep")
            ):
                raise CauHinhKhongHopLeError(
                    "Moi muc du_an.nguon_du_lieu phai co ten, loai, khoa_mau_tep khong rong."
                )

        if not self.giai_doan:
            raise CauHinhKhongHopLeError(
                "du_lieu.giai_doan khong duoc rong."
            )

        for ten, cap in self.giai_doan.items():
            if (
                not isinstance(cap, (list, tuple))
                or len(cap) != 2
                or not (_la_int(cap[0]) and _la_int(cap[1]))
                or cap[0] > cap[1]
            ):
                raise CauHinhKhongHopLeError(
                    f"Giai doan '{ten}' khong hop le."
                )

        if not isinstance(self.loai_nam_cuoi, bool):
            raise CauHinhKhongHopLeError(
                "loai_nam_cuoi_khi_kiem_chung phai la bool."
            )

        if not (_la_int(self.nguong_hop_tac_quoc_te) and self.nguong_hop_tac_quoc_te >= 2):
            raise CauHinhKhongHopLeError(
                "nguong_hop_tac_quoc_te phai la so nguyen >= 2"
            )

        if not (_la_int(self.so_phan_vi_sjr) and self.so_phan_vi_sjr >= 2):
            raise CauHinhKhongHopLeError(
                "so_phan_vi_sjr phai la so nguyen >= 2"
            )

        if not (_la_int(self.so_bai_toi_thieu) and self.so_bai_toi_thieu > 0):
            raise CauHinhKhongHopLeError(
                "so_bai_toi_thieu phai la so nguyen > 0"
            )

        if not (_la_int(self.top_n) and self.top_n > 0):
            raise CauHinhKhongHopLeError(
                "top_n phai la so nguyen > 0"
            )

        nhom = self.nhom_phan_hang
        if len(nhom) < 2 or len(set(nhom)) != len(nhom):
            raise CauHinhKhongHopLeError(
                "nhom_phan_hang phai co >= 2 nhan khong trung."
            )

        if not _la_int(self.seed) or not _la_int(self.dpi) or self.dpi < 150:
            raise CauHinhKhongHopLeError(
                "seed phai la so nguyen va dpi >= 150."
            )

    @classmethod
    def tu_tep(
        cls,
        duong_dan: Path | str
    ) -> CauHinh:
        """Doc va kiem tra cau hinh tu tep YAML

        Tham so:
            duong_dan: duong dan toi cau_hinh.yaml
        Tra ve:
            CauHinh chua thong tin cau hinh chinh xac
        Ngoai le:
            CauHinhKhongHopLe:
                1. tep thieu
                2. loi cu phap
                3. sai mien
        """
        path  = Path(duong_dan)
        if not path.is_file():
            raise CauHinhKhongHopLeError(
                f"Khong tim thay tep cau hinh: {path}"
            )
        # Không phải là file thì báo lỗi
        # Thiếu path thì báo lỗi

        try:
            raw = yaml.safe_load(path.read_text(encoding='utf-8'))
        except (OSError, yaml.YAMLError) as loi:
            raise CauHinhKhongHopLeError(
                f"Khong doc duoc {path}: {loi}"
            ) from loi
        # OSError tức là quyền đọc không được cấp phép
        # yaml.YAMLERROR tức là cú pháp nội tệp .yaml sai
        # from loi là để báo chính xác lỗi gây ra tại đâu (do hai lỗi trên dừng chương trình luôn, nếu có from loi thì chương trình sẽ biết rõ rằng lỗi này được gọi bởi CauHinhKhongHopLeError + nguồn chính xác)

        if not isinstance(raw, dict):
            raise CauHinhKhongHopLeError(
                "Noi dung cau_hinh.yaml phai la dict."
            )
        # raw đảm bảo phải là các key:value ứng với khối:khoá của .yaml

        try:
            da, dd, tep = raw["du_an"], raw["duong_dan"], raw["tep"]
            dl, cot, ch = raw["du_lieu"], raw["cot"], raw["chuan_hoa"]
            pt, bd, ht = raw["phan_tich"], raw["bieu_do"], raw["he_thong"]

            if not isinstance(dl["giai_doan"], dict):
                raise CauHinhKhongHopLeError(
                    "du_lieu.giai_doan phai la dict."
                )
            # đảm bảo rằng giai_doan là một bảng thông tin {giai_doan: [start, end]}

            gd: dict[str, tuple[int, int]] = {}
            for k, v in dl["giai_doan"].items():
                if not isinstance(v, (list, tuple)) or len(v) != 2:
                    raise CauHinhKhongHopLeError(
                        f"Giai doan '{k}' phai gom dung 2 nam."
                    )
                # đảm bảo rằng với giai_doan, chỉ có đúng năm đầu + năm cuối (start, end)
                gd[str(k)] = (v[0], v[1])

            ind = _ds_chuoi(ch["nguon_independence"], "chuan_hoa.nguon_independence")
            thieu = _ds_chuoi(ch["ky_hieu_thieu"], "chuan_hoa.ky_hieu_thieu")
            oa_ok = _ds_chuoi(ch["gia_tri_dung_oa"], "chuan_hoa.gia_tri_dung_oa")
            """
            return cls(
                nhom=_chuoi(da["nhom"], "du_an.nhom")
                ...
            )
            """
            return "Dai vcl"
        
        except (KeyError, TypeError, ValueError, IndexError,AttributeError) as loi:
            raise CauHinhKhongHopLeError(
                f"Cau hinh thieu khoa hoac sai kieu: {loi}"
            ) from loi
        # KeyError: thiếu một trong 9 khối bắt buộc
        # TypeError: đảm bảo rằng giá trị của khối là iterable
        # AttributeError: bắt buộc bd phải là một dict
        # ValueError/IndexError: ép kiểu thất bại (i dunno if there will be anything cause these errors)

    # classmethod để trực tiếp cấu hình được cài đặt gốc của dự án nếu không có cấu hình riêng
    @classmethod
    def mac_dinh(cls) -> CauHinh:
        """Doc cac cau hinh mac dinh tu cau_hinh.yaml o thu muc goc

        Tham so:
            Khong co
        Tra ve:
            CauHinh
        Ngoai le:
            CauHinhKhongHopLe: khi tep cau hinh mac dinh loi    (xuat hien thong qua tu_tep())
        """
        return cls.tu_tep(_TEP_CAU_HINH_MAC_DINH)
        # Coi đường dẫn tệp gốc như duong_dan, truyền thẳng vô tu_tep giống như một cấu hình riêng

    @property
    def nguon_du_lieu_mo_ta(self) -> list[dict[str, str]]:
        """Tra ve mo ta nguon du lieu cho tom_tat.json

        Tham so:
            Khong co
        Tra ve:
            list: cac dict gom ten, loai, duong_dan cua tung doi tuong
        Ngoai le:
            Khong phat sinh
        """

        mau = {
            "mau_ten_openalex": self.mau_tep_openalex,
            "mau_tep_sjr": self.mau_tep_sjr
        }
        return [
            {
                "ten": str(m["ten"]),
                "loai": str(m["loai"]),
                "duong_dan": (self.du_lieu_tho / mau.get(str(m["khoa_mau_tep"]), "")).as_posix(),
            }
            for m in self.nguon_du_lieu
        ]
    # kiểm tra 4 property .nguon_du_lieu, .du_lieu_tho, .mau_tep_openalex, .mau_tep_sjr

    def __repr__(self) -> str:
        """Tra ve chuoi tom tat CauHinh

        Tham so:
            Khong co
        Tra ve:
            str: chuoi mo ta ten tep va seed
        Ngoai le:
            Khong phat sinh
        """
        src = self.nguon.as_posix() if self.nguon else "dict"
        return f"CauHinh(nguon={src!r}, seed={self.seed})"
