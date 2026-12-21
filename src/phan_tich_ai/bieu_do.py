from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

from pathlib import Path

from .cau_hinh import CauHinhBieuDo
from .cau_hinh import CauHinh

class BoVeBieuDo:
    def __init__(self, cau_hinh: CauHinhBieuDo):
        self.cau_hinh = cau_hinh

    @staticmethod
    def dinh_dang_bieu_do(
        ax: plt.Axes,
        tieu_de: str,
        nhan_x: str,
        don_vi_x: str,
        nhan_y: str,
        don_vi_y: str,
        size_tieu_de: int = CauHinhBieuDo.co_chu_tieu_de,
        size_nhan: int = CauHinhBieuDo.co_chu_nhan
    ):
        ax.set_title(tieu_de, fontsize = size_tieu_de, fontweight = "bold", color = "black")

        if don_vi_x != "" and don_vi_x != None:                  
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

    def bieu_do_khu_nhieu_fwci_tong_the(self, b1: pd.DataFrame, duong_dan : Path):

        fig, ax = plt.subplots(figsize=(8, 4.5))


        self.dinh_dang_bieu_do(
            ax,
            tieu_de = "Mức vượt trội FWCI của bài hợp tác quốc tế so với bài nội địa trước và sau khi khử ảnh hưởng uy tín tạp chí (SJR)" ,
            nhan_x = "Phạm vi phân tích và kiểm chứng độ nhạy",
            don_vi_x = None,
            nhan_y = "Mức vượt trội FWCI trung bình",
            don_vi_y = "%"
        )

        return self.luu_hinh(fig, duong_dan)

    def bieu_do_fwci_theo_quartile_topic(self, b2: pd.DataFrame, duong_dan : Path):
        
            fig, ax = plt.subplots(figsize=(8, 4.5))
        
        
            self.dinh_dang_bieu_do(
                ax,
                tieu_de = "Phân hóa lợi thế trích dẫn FWCI (%) của hợp tác quốc tế trên ma trận Phân hạng tạp chí (Q1 - Q4) x  Nhánh chủ đề AI" ,
                nhan_x = "Nhánh chủ đề AI",
                don_vi_x = "OpenAlex Primary Topic",
                nhan_y = "Phân hạng tạp chí SCImagorJR",
                don_vi_y = "Quartile"
            )
        
            return self.luu_hinh(fig, duong_dan)

    def bieu_do_quoc_gia_hop_tac_va_fwci(self, b3: pd.DataFrame, duong_dan : Path):
        
            fig, ax = plt.subplots(figsize=(8, 4.5))
        
        
            self.dinh_dang_bieu_do(
                ax,
                tieu_de = "Top 15 quốc gia dẫn đầu: Tỷ lệ hợp tác quốc tế với Mức tăng FWCI sau khử nhiễu SJR" ,
                nhan_x = "Tỷ lệ bài hợp tác quốc tế",
                don_vi_x = "%",
                nhan_y = "Mức tăng FWCI sau khử nhiễu SJR",
                don_vi_y = "%"
            )
        
            return self.luu_hinh(fig, duong_dan)

    def bieu_do_co_cau_7_nhom_va_trung_vi_vuot_chuan(self, b4: pd.DataFrame, duong_dan : Path):
        
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
        
        
            self.dinh_dang_bieu_do(
                ax1,
                tieu_de = "Cơ cấu 7 nhóm kênh xuất bản AI theo năm (tổng = 100%)" ,
                nhan_x = "Năm xuất bản",
                don_vi_x = None,
                nhan_y = "Tỷ trọng bài báo",
                don_vi_y = "%"
            )

            self.dinh_dang_bieu_do(
                ax2,
                tieu_de = "Trung vị chỉ số vượt chuẩn tạp chí (JCR_Ratio) theo Quartile" ,
                nhan_x = "Phân hạng tạp chí SCImagoJR",
                don_vi_x = None,
                nhan_y = "JCR_Ratio trung vị",
                don_vi_y = "lần so với chuẩn 2 năm"
            )
        
            return self.luu_hinh(fig, duong_dan)

    def ve(self, df: pd.DataFrame, cac_bang: dict[str, pd.DataFrame], thu_muc_ra: str | Path) -> list[Path]:
        """ve 4 bieu do vao thu muc ra"""
        thu_muc = Path(thu_muc_ra)
        hinh = self._cau_hinh.tep_hinh
        return [
            self.bieu_do_khu_nhieu_fwci_tong_the(cac_bang["b1"], thu_muc / hinh["h1"]),
            self.bieu_do_fwci_theo_quartile_topic(cac_bang["b2"], thu_muc / hinh["h2"]),
            self.bieu_do_quoc_gia_hop_tac_va_fwci(cac_bang["b3"], thu_muc / hinh["h3"]),
            self.bieu_do_co_cau_7_nhom_va_trung_vi_vuot_chuan(cac_bang["b4"], thu_muc / hinh["h4"])
        ]


def ve_bieu_do(cac_bang: dict[str, pd.DataFrame], thu_muc_ra: str | Path) -> list[Path]:
     return BoVeBieuDo().ve(cac_bang, thu_muc_ra)
