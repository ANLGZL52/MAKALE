# -*- coding: utf-8 -*-
"""
Web sitesi için GeoJSON verilerini üretir.
Excel raporundan (IL_METRICS, IL_IMPORTANCES/IL_IMPORTANCES_STAB, IL_CLASSIFICATION)
ve il sınırları shapefile'dan web/data/*.geojson dosyalarını oluşturur.

Kullanım:
  python export_geojson_for_web.py

Önce il-il-summary.py veya il_ilce_6algoritma_LOG_YOK_excel_aynen.py ile Excel raporu
üretin; ardından bu script'i çalıştırın. Son olarak web klasöründe sunucuyu başlatın:
  cd web && python -m http.server 8888
  Tarayıcıda: http://localhost:8888
"""

from pathlib import Path
import json
import pandas as pd

try:
    import geopandas as gpd
except ImportError:
    raise SystemExit("geopandas gerekli: pip install geopandas")

# ============== AYARLAR ==============
import sys
SCRIPT_DIR = Path(__file__).resolve().parent
# Excel: komut satirindan verilebilir veya otomatik aranir
EXCEL_PATH = None
DEFAULT_EXCEL_USER = Path.home() / "Downloads" / "Ilce_GDP_6Algoritma_Rapor_20260309_1715 (1).xlsx"
SHP_ADM1 = SCRIPT_DIR / "tur_polbnda_adm1.shp"
COL_ADM1 = "adm1_en"
# Ilce (adm2) shapefile: proje veya ust klasorde aranir
SHP_ADM2_CANDIDATES = [
    SCRIPT_DIR / "tur_polbna_adm2.shp",
    SCRIPT_DIR / "tur_polbnda_adm2.shp",
    SCRIPT_DIR.parent / "tur_admin2.shp",
]
COL_ADM1_ADM2 = "adm1_en"   # il adi adm2 shp'de
COL_ADM2_ADM2 = "adm2_en"   # ilce adi adm2 shp'de
# Haritada kullanilacak model (makalede "Selected model: Random Forest")
SELECTED_MODEL = "RF"
WEB_DATA = SCRIPT_DIR / "web" / "data"
WEB_DATA.mkdir(parents=True, exist_ok=True)
# GDP degeri web'de x10^3 gosterim icin (legend 0, 0.4, 0.8, 1.2, 1.5, 1.9)
GDP_DIVISOR = 1000.0

# Excel'deki ozellik adlarini web'de kullanilan kisaltmalara esle
FEATURE_RENAME = {
    "2022_MODIS_NDVI_mean": "NDVI",
    "2022_NTL_average_masked_mean": "NTL",
    "2022_NUFUS": "POPULATION",
    "2022_YUZEY": "SURFACE",
    "2022_sentinel1_mean": "SENT1",
    "Sentinel5pno2": "SENT5",
}
FEATURE_ORDER = ["NDVI", "NTL", "SENT1", "SENT5", "POPULATION", "SURFACE"]


def normalize_name(s, use_lower=False):
    if pd.isna(s):
        return s
    s = str(s).strip()
    for a, b in [("İ","I"),("ı","i"),("Ş","S"),("ş","s"),("Ğ","G"),("ğ","g"),("Ü","U"),("ü","u"),("Ö","O"),("ö","o"),("Ç","C"),("ç","c")]:
        s = s.replace(a, b)
    s = " ".join(s.split())
    return s.lower() if use_lower else s.upper()


def find_excel():
    global EXCEL_PATH
    if EXCEL_PATH is not None and EXCEL_PATH.exists():
        print("Excel kullaniliyor:", EXCEL_PATH.name)
        return EXCEL_PATH
    if DEFAULT_EXCEL_USER.exists():
        EXCEL_PATH = DEFAULT_EXCEL_USER
        print("Excel kullaniliyor:", EXCEL_PATH.name)
        return EXCEL_PATH
    candidates = list(SCRIPT_DIR.glob("ilce_gdp_rapor_PLUS_*.xlsx")) + \
                 list(SCRIPT_DIR.glob("Ilce_GDP_6Algoritma_Rapor_*.xlsx")) + \
                 list(SCRIPT_DIR.glob("il_il_model_performanslari.xlsx"))
    if not candidates:
        raise FileNotFoundError(
            "Excel raporu bulunamadi. Yol verin: python export_geojson_for_web.py <excel.xlsx>"
        )
    EXCEL_PATH = max(candidates, key=lambda p: p.stat().st_mtime)
    print("Excel kullaniliyor:", EXCEL_PATH.name)
    return EXCEL_PATH


def load_sheets():
    xl = pd.ExcelFile(EXCEL_PATH)
    sheets = xl.sheet_names
    il_metrics = pd.read_excel(xl, "IL_METRICS") if "IL_METRICS" in sheets else None
    il_class = pd.read_excel(xl, "IL_CLASSIFICATION") if "IL_CLASSIFICATION" in sheets else None
    imp_stab = pd.read_excel(xl, "IL_IMPORTANCES_STAB") if "IL_IMPORTANCES_STAB" in sheets else None
    imp = pd.read_excel(xl, "IL_IMPORTANCES") if "IL_IMPORTANCES" in sheets else None
    il_imps = imp_stab if imp_stab is not None else imp
    # Secili modele gore filtrele (RF)
    if il_metrics is not None and "Model" in il_metrics.columns:
        il_metrics = il_metrics[il_metrics["Model"] == SELECTED_MODEL].drop(columns=["Model"], errors="ignore")
    if il_class is not None and "Model" in il_class.columns:
        il_class = il_class[il_class["Model"] == SELECTED_MODEL].drop(columns=["Model"], errors="ignore")
    if il_imps is not None and "Model" in il_imps.columns:
        il_imps = il_imps[il_imps["Model"] == SELECTED_MODEL].drop(columns=["Model"], errors="ignore")
    return il_metrics, il_class, il_imps


def load_district_gdp():
    """Excel'den DISTRICT_GDP_STAB veya DISTRICT_GDP sayfasini okur; IL, ILCE, GDP sutunu dondurur."""
    xl = pd.ExcelFile(EXCEL_PATH)
    sheets = xl.sheet_names
    df = None
    gdp_col = None
    if "DISTRICT_GDP_STAB" in sheets:
        df = pd.read_excel(xl, "DISTRICT_GDP_STAB")
        if "GDP_ILCE_EST_STAB" in df.columns:
            gdp_col = "GDP_ILCE_EST_STAB"
    if df is None and "DISTRICT_GDP" in sheets:
        df = pd.read_excel(xl, "DISTRICT_GDP")
        if "GDP_ILCE_EST" in df.columns:
            gdp_col = "GDP_ILCE_EST"
    if df is None or gdp_col is None or "IL" not in df.columns or "ILCE" not in df.columns:
        return None, None
    df = df[["IL", "ILCE", gdp_col]].copy()
    df["IL"] = df["IL"].astype(str).map(lambda x: normalize_name(x, use_lower=False))
    df["ILCE"] = df["ILCE"].astype(str).map(lambda x: normalize_name(x, use_lower=False))
    df["GDP"] = pd.to_numeric(df[gdp_col], errors="coerce")
    df = df.dropna(subset=["GDP"])
    return df[["IL", "ILCE", "GDP"]], "GDP"


def find_adm2_shapefile():
    """Ilce shapefile yolunu ve il/ilce kolon adlarini dondurur."""
    for shp_path in SHP_ADM2_CANDIDATES:
        if not shp_path.exists():
            continue
        try:
            g = gpd.read_file(shp_path, rows=1)
            cols = list(g.columns)
            c1 = COL_ADM1_ADM2 if COL_ADM1_ADM2 in cols else (cols[0] if "adm1" in cols[0].lower() else None)
            c2 = COL_ADM2_ADM2 if COL_ADM2_ADM2 in cols else (cols[1] if "adm2" in cols[1].lower() else None)
            if c1 and c2:
                return shp_path, c1, c2
            if len(cols) >= 2:
                return shp_path, cols[0], cols[1]
        except Exception:
            continue
    return None, None, None


def build_geojson(gdf_merged, properties_keys):
    """GeoDataFrame'dan GeoJSON FeatureCollection üretir (WGS84)."""
    if gdf_merged.crs is None:
        gdf_merged = gdf_merged.set_crs("EPSG:4326")
    if gdf_merged.crs != "EPSG:4326":
        gdf_merged = gdf_merged.to_crs("EPSG:4326")
    features = []
    for _, row in gdf_merged.iterrows():
        geom = row.geometry
        if geom is None or geom.is_empty:
            continue
        prop = {k: (row[k] if pd.notna(row.get(k)) else None) for k in properties_keys if k in row.index}
        try:
            features.append({
                "type": "Feature",
                "properties": prop,
                "geometry": geom.__geo_interface__
            })
        except Exception:
            continue
    return {"type": "FeatureCollection", "features": features}


def main():
    find_excel()
    if not SHP_ADM1.exists():
        raise FileNotFoundError(f"İl shapefile bulunamadı: {SHP_ADM1}")

    g = gpd.read_file(SHP_ADM1)
    if g.crs is None:
        g = g.set_crs("EPSG:4326")
    g = g.to_crs("EPSG:4326")
    g["IL"] = g[COL_ADM1].astype(str).map(lambda x: normalize_name(x, use_lower=False))
    # Haritada eşleşme için hem IL (büyük harf) hem adm1_name (orijinal) kullanıyoruz
    g["adm1_name"] = g[COL_ADM1].astype(str)

    il_metrics, il_class, il_imps = load_sheets()

    # ----- IL OOF (OOF_R2) -----
    if il_metrics is not None and "IL" in il_metrics.columns and "OOF_R2" in il_metrics.columns:
        il_metrics = il_metrics.copy()
        il_metrics["IL"] = il_metrics["IL"].astype(str).map(lambda x: normalize_name(x, use_lower=False))
        merged = g.merge(il_metrics[["IL", "OOF_R2"]], on="IL", how="left")
        geojson = build_geojson(merged, ["adm1_name", "IL", "OOF_R2"])
        out = WEB_DATA / "il_oof.geojson"
        with open(out, "w", encoding="utf-8") as f:
            json.dump(geojson, f, ensure_ascii=False, indent=0)
        print(f"[OK] {out.name}")
    else:
        print("[Atlandi] IL_METRICS/OOF_R2 yok -> il_oof.geojson guncellenmedi")

    # ----- IL CLASS (A/B/C) -----
    if il_class is not None and "IL" in il_class.columns:
        if "CLASS" not in il_class.columns and "Class" in il_class.columns:
            il_class = il_class.rename(columns={"Class": "CLASS"})
        if "CLASS" in il_class.columns:
            il_class = il_class.copy()
            il_class["IL"] = il_class["IL"].astype(str).map(lambda x: normalize_name(x, use_lower=False))
            il_class["CLASS"] = il_class["CLASS"].astype(str).str.strip().replace("", pd.NA)
            merged = g.merge(il_class[["IL", "CLASS"]], on="IL", how="left")
            merged["CLASS"] = merged["CLASS"].fillna("").astype(str).str.strip()
            merged["CLASS"] = merged["CLASS"].apply(lambda x: x[0] if x and x[0].upper() in "ABC" else x)
            geojson = build_geojson(merged, ["adm1_name", "IL", "CLASS"])
            out = WEB_DATA / "il_class.geojson"
            with open(out, "w", encoding="utf-8") as f:
                json.dump(geojson, f, ensure_ascii=False, indent=0)
            print(f"[OK] {out.name}")
        else:
            print("[Atlandi] IL_CLASSIFICATION'da CLASS/Class sutunu yok")
    else:
        print("[Atlandi] IL_CLASSIFICATION yok -> il_class.geojson guncellenmedi")

    # ----- IL IMPORTANCE (ozellik paylari, kisaltilmis adlarla) -----
    if il_imps is not None and "IL" in il_imps.columns and "Feature" in il_imps.columns:
        imp_col = "Importance_Stab" if "Importance_Stab" in il_imps.columns else "Importance"
        il_imps = il_imps.copy()
        il_imps["IL"] = il_imps["IL"].astype(str).map(lambda x: normalize_name(x, use_lower=False))
        il_imps["Feature_short"] = il_imps["Feature"].astype(str).str.strip().map(
            lambda x: FEATURE_RENAME.get(x, x)
        )
        pivot = il_imps.pivot(index="IL", columns="Feature_short", values=imp_col).fillna(0.0)
        # Sadece web'de kullanilan kolonlari tut; siralama sabit
        cols_web = [c for c in FEATURE_ORDER if c in pivot.columns]
        if not cols_web:
            cols_web = list(pivot.columns)
        pivot = pivot.reindex(columns=cols_web).fillna(0.0)
        merged = g.merge(pivot.reset_index(), on="IL", how="left")
        prop_keys = ["adm1_name", "IL"] + list(pivot.columns)
        geojson = build_geojson(merged, prop_keys)
        out = WEB_DATA / "il_importance.geojson"
        with open(out, "w", encoding="utf-8") as f:
            json.dump(geojson, f, ensure_ascii=False, indent=0)
        print(f"[OK] {out.name}")
    else:
        print("[Atlandi] IL_IMPORTANCES / IL_IMPORTANCES_STAB yok -> il_importance.geojson guncellenmedi")

    # ----- ILCE GDP (ilce sinirlari + DISTRICT_GDP_STAB / DISTRICT_GDP) -----
    district_df, _ = load_district_gdp()
    shp_adm2, col_il, col_ilce = find_adm2_shapefile()
    if district_df is not None and shp_adm2 is not None and col_il and col_ilce:
        g2 = gpd.read_file(shp_adm2)
        if g2.crs is None:
            g2 = g2.set_crs("EPSG:4326")
        g2 = g2.to_crs("EPSG:4326")
        g2["IL"] = g2[col_il].astype(str).map(lambda x: normalize_name(x, use_lower=False))
        g2["ILCE"] = g2[col_ilce].astype(str).map(lambda x: normalize_name(x, use_lower=False))
        g2["adm1_name"] = g2[col_il].astype(str)
        g2["adm2_name"] = g2[col_ilce].astype(str)
        merged = g2.merge(district_df, on=["IL", "ILCE"], how="inner")
        merged["GDP_x1000"] = (merged["GDP"] / GDP_DIVISOR).round(4)
        prop_keys = ["adm1_name", "adm2_name", "IL", "ILCE", "GDP", "GDP_x1000"]
        geojson = build_geojson(merged, prop_keys)
        out = WEB_DATA / "ilce_gdp.geojson"
        with open(out, "w", encoding="utf-8") as f:
            json.dump(geojson, f, ensure_ascii=False, indent=0)
        print(f"[OK] {out.name} (ilce GDP)")
    else:
        if district_df is None:
            print("[Atlandi] DISTRICT_GDP_STAB / DISTRICT_GDP yok -> ilce_gdp.geojson atlandi")
        else:
            print("[Atlandi] Ilce shapefile bulunamadi -> ilce_gdp.geojson atlandi")

    print("\nWeb verileri hazir. Sunucuyu baslatmak icin:")
    print("  cd web")
    print("  python -m http.server 8888")
    print("  Tarayicida: http://localhost:8888")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        p = Path(sys.argv[1])
        if p.exists():
            EXCEL_PATH = p
        else:
            EXCEL_PATH = Path.home() / "Downloads" / sys.argv[1]
            if not EXCEL_PATH.exists():
                EXCEL_PATH = SCRIPT_DIR / sys.argv[1]
    main()
