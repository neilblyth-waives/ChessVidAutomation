import pandas as pd
import chess
import chess.svg
import cairosvg
import os
from zstandard import ZstdDecompressor

# ---- SETTINGS ----
PUZZLE_ZST = "lichess_db_puzzle.csv.zst"
OUT_CSV = "mate_in_1_all.csv"
OUT_IMG_DIR = "mate_in_1_images"
# ------------------

# ---- STEP 1: DECOMPRESS (stream to CSV) ----
CSV_PATH = PUZZLE_ZST.replace(".zst", "")
if not os.path.exists(CSV_PATH):
    print("Decompressing Lichess puzzle file...")   
    with open(PUZZLE_ZST, "rb") as compressed, open(CSV_PATH, "wb") as out:
        dctx = ZstdDecompressor()
        dctx.copy_stream(compressed, out)
    print("✓ Done decompressing!")
else:
    print("✓ Decompressed file already exists, skipping decompression.")

# ---- STEP 2: FILTER MATE-IN-1 PUZZLES ----
print("\nLoading puzzle data...")
df = pd.read_csv(CSV_PATH, sep=",")
print(f"✓ Loaded {len(df):,} total puzzles")

print("\nFiltering for mate-in-1 puzzles...")
mate1 = df[df["Themes"].str.contains("mateIn1", na=False)]
print(f"✓ Found {len(mate1):,} mate-in-1 puzzles")

# ---- STEP 3: SAVE ALL MATE-IN-1 PUZZLES ----
print(f"\nSaving all {len(mate1):,} mate-in-1 puzzles to {OUT_CSV}...")
mate1.to_csv(OUT_CSV, index=False)
print(f"✓ Saved {OUT_CSV}")

# ---- STEP 4: OPTIONAL - RENDER SAMPLE CHESSBOARD IMAGES ----
os.makedirs(OUT_IMG_DIR, exist_ok=True)
print(f"\nRendering first 50 example boards to {OUT_IMG_DIR}/...")
for i, row in mate1.head(50).iterrows():
    board = chess.Board(row["FEN"])
    svg = chess.svg.board(board, size=900)
    cairosvg.svg2png(bytestring=svg.encode("utf-8"), write_to=f"{OUT_IMG_DIR}/mate_{i}.png")
    if (i + 1) % 10 == 0:
        print(f"  Rendered {i + 1}/50...")
        
print(f"✓ Rendered {min(50, len(mate1))} example boards in {OUT_IMG_DIR}/")

print("\n" + "=" * 60)
print("✓ COMPLETED SUCCESSFULLY!")
print(f"  Total mate-in-1 puzzles: {len(mate1):,}")
print(f"  Output file: {OUT_CSV}")
print(f"  Sample images: {OUT_IMG_DIR}/")
