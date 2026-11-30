from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from collections.abc import Iterable

import pandas as pd

class LoiDuLieu(Exception):
    """Ngoai le goc cho moi loi lien quan den du lieu trong chuong trinh."""


class ThieuCotError(LoiDuLieu):
    """Nem ra khi bang du lieu thieu mot hoac nhieu cot bat buoc."""


class LoiKhopKhoaError(LoiDuLieu):
    """Nem ra khi ghep hai nguon du lieu that bai hoac khoa ghep khong hop le."""


class CauHinhKhongHopLeError(LoiDuLieu):
    """Nem ra khi tep cau_hinh.yaml thieu khoa hoac chua gia tri sai mien."""