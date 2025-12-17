import pandas as pd
import chess
import chess.svg
import cairosvg
import os

# Load the puzzle data
print("Loading puzzle data from mate_in_1_all.csv...")
df = pd.read_csv("mate_in_1_all.csv")
print(f"✓ Loaded {len(df):,} total puzzles\n")

# Define rating categories and sample 1000 from each
print("Sampling puzzles by rating category:")
categories = [
    (1200, 1399, "1200-1399"),
    (1400, 1599, "1400-1599"),
    (1600, 1799, "1600-1799"),
    (1800, 1999, "1800-1999"),
    (2000, 9999, "2000+")
]

samples = []
for min_rating, max_rating, label in categories:
    category_df = df[(df["Rating"] >= min_rating) & (df["Rating"] <= max_rating)]
    
    # Sample 1000 for lower categories, take all for 2000+
    if label == "2000+":
        n_sample = len(category_df)
        sample = category_df
        print(f"  ✓ {label}: Taking ALL {n_sample} puzzles (available: {len(category_df)})")
    else:
        n_sample = min(1000, len(category_df))
        sample = category_df.sample(n=n_sample, random_state=42)
        print(f"  ✓ {label}: Sampled {n_sample} puzzles (available: {len(category_df)})")
    
    # Add category label to each row
    sample = sample.copy()
    sample['category_label'] = label
    samples.append(sample)

# Combine all samples
print("\nCombining all samples...")
df_selected = pd.concat(samples, ignore_index=False)
print(f"✓ Total puzzles selected: {len(df_selected):,}\n")

# Save the selected dataframe
output_csv = "mate_in_1_selected.csv"
print(f"Saving selected puzzles to {output_csv}...")
df_selected.to_csv(output_csv, index=True)
print(f"✓ Saved {len(df_selected):,} puzzles to {output_csv}\n")

# Create output folders for each category
base_dir = "mate_in_1_images_filtered"
print("Creating output folders...")
for _, _, label in categories:
    folder_path = f"{base_dir}/{label}"
    os.makedirs(folder_path, exist_ok=True)
    print(f"  ✓ Created: {folder_path}/")
print()

# Generate PNG images for selected puzzles
print("Generating images (900x900 px) for all puzzles...")
print("=" * 60)
processed_count = 0
for i, row in df_selected.iterrows():
    board = chess.Board(row["FEN"])
    moves = row["Moves"].split()
    category = row["category_label"]
    output_dir = f"{base_dir}/{category}"
    
    # Save the initial position (from FEN)
    svg = chess.svg.board(board, size=900)
    cairosvg.svg2png(bytestring=svg.encode('utf-8'), write_to=f"{output_dir}/mate_{i}_initial.png")
    
    # Apply the first move (opponent's move) to get the puzzle position
    move1 = chess.Move.from_uci(moves[0].replace("#", ""))
    board.push(move1)
    
    # Save the puzzle position (after first move)
    svg = chess.svg.board(board, size=900, lastmove=move1)
    cairosvg.svg2png(bytestring=svg.encode('utf-8'), write_to=f"{output_dir}/mate_{i}_first.png")
    
    # Apply the second move (the mating move)
    move2 = chess.Move.from_uci(moves[1].replace("#", ""))
    board.push(move2)
    
    # Save the solution position (after mating move)
    svg = chess.svg.board(board, size=900, lastmove=move2, check=board.king(board.turn))
    cairosvg.svg2png(bytestring=svg.encode('utf-8'), write_to=f"{output_dir}/mate_{i}_solution.png")
    
    processed_count += 1
    if processed_count % 100 == 0:
        progress = (processed_count / len(df_selected)) * 100
        print(f"Progress: {processed_count:,}/{len(df_selected):,} puzzles ({progress:.1f}%)")

print("=" * 60)
print(f"\n✓ COMPLETED SUCCESSFULLY!")
print(f"  Total puzzles processed: {len(df_selected):,}")
print(f"  Total images generated: {len(df_selected) * 3:,} (3 per puzzle)")
print(f"  Image size: 900x900 px")
print(f"  Output directory: {base_dir}/")
print()
print("Image types:")
print("  - mate_{i}_initial.png: Initial position (from FEN)")
print("  - mate_{i}_first.png: After first move (puzzle position)")
print("  - mate_{i}_solution.png: After mate move (solution)")
print()
print("Folders by category:")
for _, _, label in categories:
    category_count = len(df_selected[df_selected['category_label'] == label])
    print(f"  - {base_dir}/{label}/ ({category_count:,} puzzles, {category_count*3:,} images)")
print()
print(f"Selected puzzles saved to: {output_csv}")
