import json
import chess
import chess.svg
import cairosvg
import os
import subprocess
from PIL import Image, ImageDraw, ImageFont

# --- Config ---
game_json = "game_knights_vs_bishops.json"
output_folder = "game_frames"
output_video = "knights_vs_bishops_game.mp4"
board_size = 1080
frame_duration = 0.1  # seconds per move
video_height = 1920
video_width = 1080

def load_game_data(filename):
    """Load game data from JSON file"""
    with open(filename, 'r') as f:
        return json.load(f)

def generate_board_image(fen, last_move_uci=None, output_path="board.png", move_number=None, player=None, evaluation=None):
    """Generate a chess board image from FEN with annotations"""
    board = chess.Board(fen)

    # Parse last move if provided
    last_move = None
    if last_move_uci:
        try:
            last_move = chess.Move.from_uci(last_move_uci)
        except:
            pass

    # Generate SVG of board
    check_square = board.king(board.turn) if board.is_check() else None
    svg = chess.svg.board(board, size=board_size, lastmove=last_move, check=check_square)

    # Convert SVG to PNG
    png_bytes = cairosvg.svg2png(bytestring=svg.encode('utf-8'))

    # Save the board image temporarily
    temp_board = "temp_board.png"
    with open(temp_board, 'wb') as f:
        f.write(png_bytes)

    # Create full video frame with text annotations
    frame = Image.new('RGB', (video_width, video_height), color='#1a1a1a')
    board_img = Image.open(temp_board)

    # Position board in center (slightly higher to make room for text)
    board_y_offset = 200
    frame.paste(board_img, (0, board_y_offset))

    # Add text annotations
    draw = ImageDraw.Draw(frame)

    try:
        title_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 60)
        info_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 40)
        eval_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 50)
    except:
        title_font = ImageFont.load_default()
        info_font = ImageFont.load_default()
        eval_font = ImageFont.load_default()

    # Title
    title = "KNIGHTS vs BISHOPS"
    title_bbox = draw.textbbox((0, 0), title, font=title_font)
    title_width = title_bbox[2] - title_bbox[0]
    draw.text(((video_width - title_width) // 2, 50), title, fill='white', font=title_font)

    # Move number and player
    if move_number and player:
        move_text = f"Move {move_number}: {player}"
        move_bbox = draw.textbbox((0, 0), move_text, font=info_font)
        move_width = move_bbox[2] - move_bbox[0]
        draw.text(((video_width - move_width) // 2, 130), move_text, fill='#aaaaaa', font=info_font)

    # Evaluation at bottom
    if evaluation:
        # Parse evaluation
        eval_text = f"Eval: {evaluation}"
        if evaluation.startswith('#'):
            # Mate score
            eval_text = f"Mate in {evaluation[2:]}" if evaluation.startswith('#-') else f"Mate in {evaluation[1:]}"
            eval_color = '#ff6b6b' if evaluation.startswith('#-') else '#51cf66'
        else:
            # Centipawn score
            try:
                score = int(evaluation)
                eval_color = '#51cf66' if score > 0 else '#ff6b6b' if score < 0 else '#aaaaaa'
            except:
                eval_color = '#aaaaaa'

        eval_bbox = draw.textbbox((0, 0), eval_text, font=eval_font)
        eval_width = eval_bbox[2] - eval_bbox[0]
        draw.text(((video_width - eval_width) // 2, 1400), eval_text, fill=eval_color, font=eval_font)

    # Save final frame
    frame.save(output_path)

    # Clean up temp file
    if os.path.exists(temp_board):
        os.remove(temp_board)

def create_video_from_frames(frame_folder, output_file, fps=10):
    """Create video from frame images using ffmpeg"""
    # fps = 10 means 0.1 seconds per frame
    cmd = [
        'ffmpeg',
        '-y',  # Overwrite output file
        '-framerate', str(fps),
        '-pattern_type', 'glob',
        '-i', f'{frame_folder}/frame_*.png',
        '-c:v', 'libx264',
        '-preset', 'medium',
        '-crf', '23',
        '-pix_fmt', 'yuv420p',
        output_file
    ]

    subprocess.run(cmd, check=True)

def main():
    print("=" * 70)
    print("KNIGHTS VS BISHOPS - VIDEO GENERATION")
    print("=" * 70)

    # Load game data
    print(f"\nLoading game data from {game_json}...")
    game_data = load_game_data(game_json)
    total_moves = len(game_data['moves'])
    print(f"✓ Loaded game with {total_moves} moves")

    # Create output folder
    os.makedirs(output_folder, exist_ok=True)
    print(f"✓ Created output folder: {output_folder}/")

    # Generate initial position frame
    print(f"\nGenerating frames ({board_size}x{board_size} board)...")
    print("=" * 70)

    frame_path = f"{output_folder}/frame_0000.png"
    generate_board_image(
        game_data['starting_fen'],
        output_path=frame_path,
        move_number=0,
        player="Starting Position",
        evaluation="-1168"
    )
    print(f"  ✓ Frame 0: Starting position")

    # Generate frame for each move
    for i, move in enumerate(game_data['moves'], 1):
        frame_number = i
        frame_path = f"{output_folder}/frame_{frame_number:04d}.png"

        generate_board_image(
            move['fen_after'],
            last_move_uci=move['move_uci'],
            output_path=frame_path,
            move_number=move['move_number'],
            player=move['player'],
            evaluation=move['evaluation']
        )

        if i % 10 == 0 or i == total_moves:
            progress = (i / total_moves) * 100
            print(f"  Progress: {i}/{total_moves} frames ({progress:.1f}%)")

    print("=" * 70)
    print(f"\n✓ Generated {total_moves + 1} frames")

    # Create video
    print(f"\nCreating video with ffmpeg...")
    print(f"  Duration per frame: {frame_duration}s")
    print(f"  FPS: {1/frame_duration}")
    print(f"  Total video duration: ~{(total_moves + 1) * frame_duration:.1f}s")

    create_video_from_frames(output_folder, output_video, fps=int(1/frame_duration))

    print(f"✓ Video created: {output_video}")

    # Clean up frames (optional)
    print(f"\nKeeping frames in {output_folder}/ for reference")

    print("\n" + "=" * 70)
    print("VIDEO GENERATION COMPLETE")
    print("=" * 70)
    print(f"Output file: {output_video}")
    print(f"Total moves: {total_moves}")
    print(f"Video duration: ~{(total_moves + 1) * frame_duration:.1f} seconds")
    print(f"Result: {game_data['final_result']}")
    print("=" * 70)

if __name__ == "__main__":
    main()
