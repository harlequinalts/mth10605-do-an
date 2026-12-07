import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path

from cau_hinh import CauHinh

class BoVeBieuDo:
    def __init__(self, cau_hinh: CauHinh):
        self.cau_hinh = cau_hinh

    @staticmethod
    def dinh_dang_bieu_do(
        ax: plt.Axes,
        tieu_de: str,
        nhan_x: str,
        don_vi_x: str,
        nhan_y: str,
        don_vi_y: str,
        size_tieu_de: int = CauHinh.co_chu_tieu_de,
        size_nhan: int = CauHinh.co_chu_nhan
    ):
        """Dinh dang tieu de, nhan va co chu"""
        ax.set_title(tieu_de, fontsize = size_tieu_de, fontweight = "bold", color = "black")

        if don_vi_x != "":                  
            label_x = f"{nhan_x} ({don_vi_x})" 
        else:                             
            label_x = nhan_x

        if don_vi_y != "":                  
            label_y = f"{nhan_y} ({don_vi_y})" 
        else:                             
            label_y = nhan_y
       

        ax.set_xlabel(label_x, fontsize = size_nhan)
        ax.set_ylabel(label_y, fontsize = size_nhan)

        ax.grid(True, alpha = 0.5)

        ax.legend()

    def luu_hinh(self, fig: plt.Figure, duong_dan: Path) -> Path:
        fig.tight_layout()
        fig.savefig(duong_dan, dpi=self.cau_hinh.dpi, bbox_inches="tight", facecolor="white")
        plt.close(fig)
        return duong_dan

