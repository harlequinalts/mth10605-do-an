from __future__ import annotations

import argparse
import json
import logging
import platform
import random
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

_COT_JSON_OA = ("issn", "authorships")


def _thiet_lap_nhat_ky(duong_dan_log: Path, che_do: str) -> logging.Logger:
    duong_dan_log.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("phan_tich_ai")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    bo_ghi = logging.FileHandler(duong_dan_log, mode=che_do, encoding="utf-8")
    bo_ghi.setFormatter(
        logging.Formatter("%(asctime)s | %(levelname)s | %(message)s", "%Y-%m-%d %H:%M:%S")
    )
    logger.addHandler(bo_ghi)
    return logger


def _doc_parquet(duong_dan: Path, buoc_truoc: str) -> pd.DataFrame:
    from phan_tich_ai.lop_co_so import LoiDuLieu

    if not duong_dan.is_file():
        raise LoiDuLieu(f"Chua co tep '{duong_dan}'. Hay chay '--giai-doan {buoc_truoc}' truoc.")
    return pd.read_parquet(duong_dan)


def _chay_nap(ch: Any, logger: logging.Logger) -> tuple[pd.DataFrame, pd.DataFrame]:
    from phan_tich_ai.nap import NapOpenAlex, NapSjr

    logger.info("Bat dau giai doan: nap | cau_hinh=%r", ch)
    ch.du_lieu_trung_gian.mkdir(parents=True, exist_ok=True)
    bo_oa = NapOpenAlex(ch.du_lieu_tho, mau_tep=ch.mau_tep_openalex, cau_hinh=ch)
    bo_sjr = NapSjr(ch.du_lieu_tho, mau_tep=ch.mau_tep_sjr, cau_hinh=ch)
    df_oa, df_sjr = bo_oa.nap(), bo_sjr.nap()

    json_cols = {
        c: [json.dumps(x, ensure_ascii=False) if isinstance(x, list) else None for x in df_oa[c]]
        for c in _COT_JSON_OA
        if c in df_oa.columns
    }
    df_oa.assign(**json_cols).to_parquet(
        ch.du_lieu_trung_gian / ch.tep_trung_gian["openalex"], index=False
    )
    df_sjr.to_parquet(ch.du_lieu_trung_gian / ch.tep_trung_gian["sjr"], index=False)
    logger.info(
        "Xong nap | vao=%d tep JSON OA, %d tep CSV SJR (%s) | ra=%d bai OA, %d dong SJR | loai=0",
        bo_oa.so_tep_da_nap, bo_sjr.so_tep_da_nap, ch.du_lieu_tho.as_posix(),
        len(df_oa), len(df_sjr),
    )
    print("[xong] nap")
    return df_oa, df_sjr


def _chay_lam_sach(
    ch: Any,
    logger: logging.Logger,
    df_oa: pd.DataFrame | None = None,
    df_sjr: pd.DataFrame | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, int], int]:
    from phan_tich_ai.lam_sach import BoLamSach

    logger.info("Bat dau giai doan: lam-sach")
    tep_oa = ch.du_lieu_trung_gian / ch.tep_trung_gian["openalex"]
    tep_sjr = ch.du_lieu_trung_gian / ch.tep_trung_gian["sjr"]
    if df_oa is None or df_sjr is None:
        df_oa = _doc_parquet(tep_oa, "nap")
        for col in _COT_JSON_OA:
            if col in df_oa.columns:
                df_oa[col] = [json.loads(x) if isinstance(x, str) else None for x in df_oa[col]]
        df_sjr = _doc_parquet(tep_sjr, "nap")

    so_tho = len(df_oa)
    ch.du_lieu_sach.mkdir(parents=True, exist_ok=True)
    bo_ls = BoLamSach(ch)
    works_sach, wc_sach = bo_ls.ghep_va_phan_nhom(
        df_oa, df_sjr, ten_tep_oa=tep_oa, ten_tep_sjr=tep_sjr
    )
    works_sach.to_parquet(ch.du_lieu_sach / ch.tep_sach["works"], index=False)
    wc_sach.to_parquet(ch.du_lieu_sach / ch.tep_sach["work_country"], index=False)

    meta = {
        "so_dong_tho": so_tho,
        "so_dong_sach": len(works_sach),
        "thong_ke_lam_sach": bo_ls.thong_ke,
    }
    (ch.du_lieu_sach / ch.tep_sach["thong_ke_lam_sach"]).write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    ct = bo_ls.chi_tiet_ghep
    logger.info(
        "Xong lam-sach | vao=%d bai OA (%d dong SJR -> %d khoa sau bung) | "
        "ra=%d bai sach, %d dong bai-quoc-gia | "
        "loai=%d bai (trung/nam loi), loai_trung_khoa_sjr=%d (giu sjr_score cao nhat), "
        "loai_khoi_work_country=%d bai (thieu quoc gia) | "
        "khop_v1=%d, khop_v2=%d, khong_khop=%d",
        ct["so_bai_vao"], ct["so_dong_sjr_tho"], ct["so_dong_sjr_sau_bung"],
        ct["so_bai_ra"], ct["so_dong_work_country"],
        ct["so_bai_vao"] - ct["so_bai_ra"], ct["so_trung_khoa_sjr"],
        int((works_sach["country_count_k"] == 0).sum()),
        ct["so_khop_vong_1"], ct["so_khop_vong_2"], ct["so_khong_khop"],
    )
    print("[xong] lam-sach")
    return works_sach, wc_sach, bo_ls.thong_ke, so_tho


def _chay_phan_tich(
    ch: Any,
    logger: logging.Logger,
    works: pd.DataFrame | None = None,
    wc: pd.DataFrame | None = None,
) -> tuple[dict[str, pd.DataFrame], dict[str, object]]:
    from phan_tich_ai.phan_tich import BoPhanTich

    logger.info("Bat dau giai doan: phan-tich")
    tep_works = ch.du_lieu_sach / ch.tep_sach["works"]
    tep_wc = ch.du_lieu_sach / ch.tep_sach["work_country"]
    if works is None or wc is None:
        works = _doc_parquet(tep_works, "lam-sach")
        wc = _doc_parquet(tep_wc, "lam-sach")

    ch.ket_qua_bang.mkdir(parents=True, exist_ok=True)
    bo_pt = BoPhanTich(works, wc, ch, ten_tep_works=tep_works, ten_tep_country=tep_wc)
    cac_bang, ket_qua = bo_pt.chay_tat_ca()
    for ma, df_bang in cac_bang.items():
        df_bang.to_csv(ch.ket_qua_bang / ch.tep_bang[ma], index=False, encoding="utf-8-sig")

    so_nuoc = wc["country_code"].nunique()
    logger.info(
        "Xong phan-tich | vao=%d bai | ra=b1:%d, b2:%d, b3:%d, b4:%d | "
        "loai=%d quoc gia (< %d bai quy doi)",
        len(bo_pt), len(bo_pt["b1"]), len(bo_pt["b2"]), len(bo_pt["b3"]), len(bo_pt["b4"]),
        so_nuoc - len(bo_pt["b3"]), ch.so_bai_toi_thieu,
    )
    print("[xong] phan-tich")
    return cac_bang, ket_qua


def _chay_bieu_do(
    ch: Any,
    logger: logging.Logger,
    cac_bang: dict[str, pd.DataFrame] | None = None,
) -> tuple[list[Path], dict[str, pd.DataFrame]]:
    from phan_tich_ai.bieu_do import BoVeBieuDo
    from phan_tich_ai.lop_co_so import LoiDuLieu

    logger.info("Bat dau giai doan: bieu-do")
    if cac_bang is None:
        cac_bang = {}
        for ma in ("b1", "b2", "b3", "b4"):
            tep = ch.ket_qua_bang / ch.tep_bang[ma]
            if not tep.is_file():
                raise LoiDuLieu(
                    f"Khong tim thay bang '{tep}'. Hay chay '--giai-doan phan-tich' truoc."
                )
            cac_bang[ma] = pd.read_csv(tep, encoding="utf-8-sig")
    cac_hinh = BoVeBieuDo(ch).ve_tat_ca(cac_bang, ch.ket_qua_hinh)
    logger.info("Xong bieu-do | vao=4 bang CSV | ra=%d hinh PNG | loai=0", len(cac_hinh))
    print("[xong] bieu-do")
    return cac_hinh, cac_bang


def _doc_meta_lam_sach(ch: Any) -> tuple[dict[str, int], int, int]:
    from phan_tich_ai.lop_co_so import LoiDuLieu

    meta_tep = ch.du_lieu_sach / ch.tep_sach["thong_ke_lam_sach"]
    if not meta_tep.is_file():
        raise LoiDuLieu(
            f"Khong tim thay tep thong ke lam sach '{meta_tep}'. "
            "Hay chay '--giai-doan lam-sach' truoc."
        )
    meta = json.loads(meta_tep.read_text(encoding="utf-8"))
    return meta["thong_ke_lam_sach"], int(meta["so_dong_tho"]), int(meta["so_dong_sach"])


def _ghi_tom_tat(
    ch: Any,
    ket_qua: dict[str, object],
    cac_hinh: list[Path],
    dt: float,
    tk: dict[str, int] | None = None,
    so_tho: int | None = None,
    so_sach: int | None = None,
) -> None:
    if tk is None or so_tho is None or so_sach is None:
        tk, so_tho, so_sach = _doc_meta_lam_sach(ch)

    tom_tat = {
        "nhom": ch.nhom,
        "thanh_vien": list(ch.thanh_vien),
        "cau_hoi": ch.cau_hoi,
        "nguon_du_lieu": ch.nguon_du_lieu_mo_ta,
        "so_dong_tho": so_tho,
        "so_dong_sach": so_sach,
        "thong_ke_lam_sach": tk,
        "ket_qua": ket_qua,
        "hinh": [p.as_posix() for p in cac_hinh],
        "bang": [(ch.ket_qua_bang / ch.tep_bang[k]).as_posix() for k in ("b1", "b2", "b3", "b4")],
        "seed": ch.seed,
        "phien_ban_python": platform.python_version(),
        "thoi_gian_chay_giay": round(dt, 2),
    }
    ch.tom_tat.parent.mkdir(parents=True, exist_ok=True)
    ch.tom_tat.write_text(json.dumps(tom_tat, ensure_ascii=False, indent=2), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    """Diem vao chinh cua chuong trinh CLI.

    Tham so:
        argv: Danh sach tham so dong lenh (None doc tu sys.argv).
    Tra ve:
        Ma thoat 0 neu thanh cong, 1 neu co loi.
    Ngoai le:
        Khong de tran traceback ra man hinh (bat gon LoiDuLieu va Exception).
    """
    src_dir = Path(__file__).resolve().parent / "src"
    if str(src_dir) not in sys.path:
        sys.path.insert(0, str(src_dir))

    from phan_tich_ai.cau_hinh import CauHinh
    from phan_tich_ai.lop_co_so import LoiDuLieu
    from phan_tich_ai.phan_tich import BoPhanTich

    parser = argparse.ArgumentParser(description="Phan tich cong bo AI (OpenAlex + SCImagoJR).")
    parser.add_argument(
        "--giai-doan", required=True, choices=["nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca"]
    )
    parser.add_argument("--cau-hinh", default="cau_hinh.yaml")
    args = parser.parse_args(argv)

    t0, logger = time.perf_counter(), None
    try:
        ch = CauHinh.tu_tep(args.cau_hinh)
        random.seed(ch.seed)
        np.random.seed(ch.seed)
        logger = _thiet_lap_nhat_ky(ch.nhat_ky, "w" if args.giai_doan in ("tat-ca", "nap") else "a")

        gd = args.giai_doan
        if gd == "nap":
            _chay_nap(ch, logger)
        elif gd == "lam-sach":
            _chay_lam_sach(ch, logger)
        elif gd == "phan-tich":
            _chay_phan_tich(ch, logger)
        elif gd == "bieu-do":
            tk, so_tho, so_sach = _doc_meta_lam_sach(ch)
            cac_hinh, cac_bang = _chay_bieu_do(ch, logger)
            kq = BoPhanTich.tom_tat_tu_b1(cac_bang["b1"], ch)
            _ghi_tom_tat(ch, kq, cac_hinh, time.perf_counter() - t0, tk, so_tho, so_sach)
        else:
            df_oa, df_sjr = _chay_nap(ch, logger)
            works, wc, tk, so_tho = _chay_lam_sach(ch, logger, df_oa, df_sjr)
            cac_bang, ket_qua = _chay_phan_tich(ch, logger, works, wc)
            cac_hinh, _ = _chay_bieu_do(ch, logger, cac_bang)
            _ghi_tom_tat(ch, ket_qua, cac_hinh, time.perf_counter() - t0, tk, so_tho, len(works))
            logger.info("Hoan tat tat-ca trong %.2f giay", time.perf_counter() - t0)
        return 0
    except LoiDuLieu as loi:
        if logger is not None:
            logger.error("Loi du lieu: %s", loi)
        print(f"[loi] {loi}", file=sys.stderr)
        return 1
    except Exception as loi:
        if logger is not None:
            logger.exception("Loi khong mong doi khi chay '%s'", args.giai_doan)
        print(f"[loi] Loi he thong khi chay '{args.giai_doan}': {loi}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
