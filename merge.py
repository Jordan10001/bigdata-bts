import polars as pl
from pathlib import Path
import time

# Folder input dan output
DATA_DIR = Path(r"D:\CODING\ABD\bigdata\data")
OUTPUT_DIR = Path(r"D:\CODING\ABD\bigdata\dataset")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "bts_2010_2026.parquet"

start = time.perf_counter()

# Ambil file tahun 2010-2026
files = [
    DATA_DIR / f"bts_{year}.parquet"
    for year in range(2010, 2027)
    if (DATA_DIR / f"bts_{year}.parquet").exists()
]

print(f"Total files found: {len(files)}")

if not files:
    raise FileNotFoundError("Tidak ada file Parquet yang ditemukan!")

# Scan seluruh file
lazy_frames = [
    pl.scan_parquet(file)
    for file in files
]

# Gabungkan seluruh data
combined_df = pl.concat(
    lazy_frames,
    how="diagonal_relaxed"
)

# Simpan ke Parquet
combined_df.sink_parquet(
    OUTPUT_FILE,
    compression="zstd"
)

# Hitung waktu
elapsed = time.perf_counter() - start

# Output informasi
print("\n========== RESULT ==========")
print(f"Files merged  : {len(files)}")
print(f"Output file   : {OUTPUT_FILE}")
print(f"Output size   : {OUTPUT_FILE.stat().st_size / (1024**3):.2f} GB")
print(f"Execution time: {int(elapsed // 60)} minutes {elapsed % 60:.2f} seconds")
print("============================")