from dataclasses import dataclass

@dataclass
class CauHinhBieuDo:
    """Lớp lưu trữ cấu hình chung cho việc vẽ biểu đồ."""
    dpi: int = 150
    kich_thuoc_hinh: tuple[int, int] = (10, 6)
    co_chu_tieu_de: int = 14
    co_chu_nhan: int = 11
    mau_chinh: str = "#1f77b4"
    mau_phu: str = "#ff7f0e"
    luoi: bool = True