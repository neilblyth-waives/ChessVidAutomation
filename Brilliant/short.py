import chess
import chess.svg
import cairosvg
import cv2
import os
import pandas as pd

# --- Config ---
csv_file_path = "Brilliant/brilliant_sacrifice_puzzles.csv"  # Update this to your CSV file path
base_output_dir = "Brilliant/Shorts"
frame_duration_sec = 2

# --- Load puzzles from CSV ---
df_puzzles = pd.read_csv(csv_file_path , nrows=1)

# Create base output folder
os.makedirs(base_output_dir, exist_ok=True)

# --- Process each puzzle ---
for index, puzzle in df_puzzles.iterrows():
    puzzle_id = puzzle["PuzzleId"]
    fen = puzzle["FEN"]
    moves = puzzle["Moves"].split()
    
    print(f"Creating video for puzzle {puzzle_id}...")
    
    # Create puzzle-specific output directory
    output_dir = f"{base_output_dir}/{puzzle_id}_frames"
    video_file = f"{base_output_dir}/{puzzle_id}_short.mp4"
    
    os.makedirs(output_dir, exist_ok=True)
    
    # Initialize board
    board = chess.Board(fen)
    
    # Generate frames
    frame_files = []
    for i, move_uci in enumerate(moves):
        # Draw current board
        svg_board = chess.svg.board(board=board, size=600)
        png_file = f"{output_dir}/frame_{i:02d}.png"
        cairosvg.svg2png(bytestring=svg_board.encode('utf-8'), write_to=png_file)
        frame_files.append(png_file)
        
        # Make the move for next frame
        board.push(chess.Move.from_uci(move_uci))
    
    # --- Generate video using OpenCV ---
    # Get frame size
    frame = cv2.imread(frame_files[0])
    height, width, layers = frame.shape
    size = (width, height)
    
    out = cv2.VideoWriter(video_file, cv2.VideoWriter_fourcc(*'mp4v'), 1/frame_duration_sec, size)
    
    for f in frame_files:
        img = cv2.imread(f)
        out.write(img)
    
    out.release()
    print(f"Video saved: {video_file}")

print("All puzzle videos created!")