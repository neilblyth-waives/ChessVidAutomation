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
output_video = "knights_vs_bishops_EPIC.mp4"
board_size = 1080
frame_duration = 0.1  # seconds per move (normal speed)
slowmo_duration = 0.5  # seconds for last 3 moves
video_height = 1920
video_width = 1080

# Music sync - checkmate should hit at exactly 17 seconds
TARGET_CHECKMATE_TIME = 17.0  # seconds into the music

# Music settings
music_file = "/Users/neilblyth/Documents/ChessVidAutomation/Music/Pawn - The Grey Room _ Golden Palms.mp3"
# Alternative music options:
# music_file = "/Users/neilblyth/Documents/ChessVidAutomation/Music/Push Thru - The Grey Room _ Golden Palms.mp3"
# music_file = "/Users/neilblyth/Documents/ChessVidAutomation/Music/Glitcher - Dyalla.mp3"
# music_file = "/Users/neilblyth/Documents/ChessVidAutomation/Music/Drum Or Bass - Ryan Stasik.mp3"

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

    # Position board lower (same as intro for smooth transition)
    board_y_offset = 520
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
    draw.text(((video_width - title_width) // 2, 230), title, fill='white', font=title_font)

    # Move number and player
    if move_number and player:
        move_text = f"Move {move_number}: {player}"
        move_bbox = draw.textbbox((0, 0), move_text, font=info_font)
        move_width = move_bbox[2] - move_bbox[0]
        draw.text(((video_width - move_width) // 2, 360), move_text, fill='#aaaaaa', font=info_font)

    # Evaluation at bottom (below board which ends at 520+1080=1600)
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
        draw.text(((video_width - eval_width) // 2, 1660), eval_text, fill=eval_color, font=eval_font)

    # Save final frame
    frame.save(output_path)

    # Clean up temp file
    if os.path.exists(temp_board):
        os.remove(temp_board)

def generate_intro_screen(countdown_number, starting_fen, output_path="intro.png"):
    """Generate intro screen with countdown timer and board preview"""
    frame = Image.new('RGB', (video_width, video_height), color='#1a1a1a')

    # Generate and add the chess board in SAME position as gameplay
    board = chess.Board(starting_fen)
    svg = chess.svg.board(board, size=board_size)
    png_bytes = cairosvg.svg2png(bytestring=svg.encode('utf-8'))

    temp_board = "temp_intro_board.png"
    with open(temp_board, 'wb') as f:
        f.write(png_bytes)

    board_img = Image.open(temp_board)
    # Position board in SAME spot as during gameplay for smooth transition
    board_y_offset = 520  # Same as in generate_board_image()
    frame.paste(board_img, (0, board_y_offset))

    if os.path.exists(temp_board):
        os.remove(temp_board)

    # Add text overlay
    draw = ImageDraw.Draw(frame)

    try:
        mega_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 70)
        big_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 55)
        countdown_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 120)
        subtitle_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 38)
    except:
        mega_font = ImageFont.load_default()
        big_font = ImageFont.load_default()
        countdown_font = ImageFont.load_default()
        subtitle_font = ImageFont.load_default()

    # Top section - above the board
    # Main question
    question_text = "WHO WILL WIN?"
    question_bbox = draw.textbbox((0, 0), question_text, font=mega_font)
    question_width = question_bbox[2] - question_bbox[0]
    draw.text(
        ((video_width - question_width) // 2, 230),
        question_text,
        fill='#FFD700',  # Gold color
        font=mega_font
    )

    # Contestants on one line with piece counts
    full_text = "15 KNIGHTS  VS  15 BISHOPS"
    full_bbox = draw.textbbox((0, 0), full_text, font=big_font)
    full_width = full_bbox[2] - full_bbox[0]

    # Calculate positions for colored text
    knights_text = "15 KNIGHTS"
    vs_text = "  VS  "
    bishops_text = "15 BISHOPS"

    knights_bbox = draw.textbbox((0, 0), knights_text, font=big_font)
    knights_width = knights_bbox[2] - knights_bbox[0]
    vs_bbox = draw.textbbox((0, 0), vs_text, font=big_font)
    vs_width = vs_bbox[2] - vs_bbox[0]

    start_x = (video_width - full_width) // 2

    draw.text((start_x, 360), knights_text, fill='#ff6b6b', font=big_font)
    draw.text((start_x + knights_width, 360), vs_text, fill='#888888', font=big_font)
    draw.text((start_x + knights_width + vs_width, 360), bishops_text, fill='#51cf66', font=big_font)

    # Bottom section - below the board (starts at y=520+1080=1600)
    # Countdown timer or GO
    if countdown_number > 0:
        countdown_text = str(countdown_number)
        countdown_bbox = draw.textbbox((0, 0), countdown_text, font=countdown_font)
        countdown_width = countdown_bbox[2] - countdown_bbox[0]
        draw.text(
            ((video_width - countdown_width) // 2, 1680),
            countdown_text,
            fill='#FFD700',
            font=countdown_font
        )

        guess_text = "MAKE YOUR GUESS!"
        guess_bbox = draw.textbbox((0, 0), guess_text, font=subtitle_font)
        guess_width = guess_bbox[2] - guess_bbox[0]
        draw.text(
            ((video_width - guess_width) // 2, 1850),
            guess_text,
            fill='#aaaaaa',
            font=subtitle_font
        )
    else:
        # "GO!" screen
        go_text = "GO!"
        go_bbox = draw.textbbox((0, 0), go_text, font=countdown_font)
        go_width = go_bbox[2] - go_bbox[0]
        draw.text(
            ((video_width - go_width) // 2, 1730),
            go_text,
            fill='#51cf66',
            font=countdown_font
        )

    frame.save(output_path)

def generate_victory_overlay(board_image_path, winner, output_path="victory.png"):
    """Generate victory overlay on top of the chess board - board stays in same position"""
    # Load the existing board frame (which is already 1080x1920 with board at y=520)
    # This frame already has all elements positioned correctly
    frame = Image.open(board_image_path)

    # Verify dimensions
    if frame.size != (video_width, video_height):
        raise ValueError(f"Frame size mismatch: expected {video_width}x{video_height}, got {frame.size}")

    print(f"  ✓ Loaded frame: {board_image_path}")
    print(f"  ✓ Frame size: {frame.size}")

    try:
        mega_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 120)
        big_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 90)
        follow_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 50)
    except:
        mega_font = ImageFont.load_default()
        big_font = ImageFont.load_default()
        follow_font = ImageFont.load_default()

    # Make a copy to avoid any potential issues
    final_frame = frame.copy()

    # Create semi-transparent dark overlay
    overlay = Image.new('RGBA', (video_width, video_height), (0, 0, 0, 120))

    # Composite the overlay on top of the frame copy
    final_frame = final_frame.convert('RGBA')
    final_frame = Image.alpha_composite(final_frame, overlay)
    final_frame = final_frame.convert('RGB')

    draw = ImageDraw.Draw(final_frame)

    # Checkmate text (centered on board area: board is at y=520, height=1080)
    # Board center is at y = 520 + 540 = 1060
    checkmate_text = "CHECKMATE!!"
    checkmate_bbox = draw.textbbox((0, 0), checkmate_text, font=mega_font)
    checkmate_width = checkmate_bbox[2] - checkmate_bbox[0]
    draw.text(
        ((video_width - checkmate_width) // 2, 900),
        checkmate_text,
        fill='#FFD700',  # Gold color
        font=mega_font
    )

    # Winner text
    winner_text = f"{winner} WIN!!!!"
    winner_bbox = draw.textbbox((0, 0), winner_text, font=big_font)
    winner_width = winner_bbox[2] - winner_bbox[0]

    # Determine winner color
    winner_color = '#51cf66' if "Bishops" in winner else '#ff6b6b'

    draw.text(
        ((video_width - winner_width) // 2, 1100),
        winner_text,
        fill=winner_color,
        font=big_font
    )

    # Follow for more text
    follow_text = "Follow for more!"
    follow_bbox = draw.textbbox((0, 0), follow_text, font=follow_font)
    follow_width = follow_bbox[2] - follow_bbox[0]
    draw.text(
        ((video_width - follow_width) // 2, 1250),
        follow_text,
        fill='#FFD700',  # Gold color
        font=follow_font
    )

    final_frame.save(output_path)

def create_video_with_music(frame_folder, output_file, music_path, fps=10):
    """Create video from frame images with music using ffmpeg"""
    # First create video without audio
    temp_video = "temp_video_no_audio.mp4"

    # Use sequential frame pattern instead of glob to preserve order
    cmd_video = [
        'ffmpeg',
        '-y',
        '-framerate', str(fps),
        '-i', f'{frame_folder}/frame_%05d.png',  # Sequential: frame_00000.png, frame_00001.png, etc.
        '-c:v', 'libx264',
        '-preset', 'medium',
        '-crf', '23',
        '-pix_fmt', 'yuv420p',
        temp_video
    ]

    print("  Creating video from frames...")
    subprocess.run(cmd_video, check=True, capture_output=True)

    # Add music to video - loop the audio if needed to match video length
    cmd_music = [
        'ffmpeg',
        '-y',
        '-i', temp_video,
        '-stream_loop', '-1',  # Loop audio indefinitely
        '-i', music_path,
        '-c:v', 'copy',
        '-c:a', 'aac',
        '-b:a', '192k',
        '-map', '0:v',  # Take video from first input (the video)
        '-map', '1:a',  # Take audio from second input (the music)
        '-shortest',    # End when video ends (shortest will be video now)
        output_file
    ]

    print("  Adding music...")
    result = subprocess.run(cmd_music, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"  FFmpeg error: {result.stderr}")
        raise Exception("FFmpeg music addition failed")

    # Clean up temp file
    if os.path.exists(temp_video):
        os.remove(temp_video)

def main():
    print("=" * 70)
    print("KNIGHTS VS BISHOPS - EPIC VIDEO GENERATION")
    print("=" * 70)

    # Load game data
    print(f"\nLoading game data from {game_json}...")
    game_data = load_game_data(game_json)
    total_moves = len(game_data['moves'])
    print(f"✓ Loaded game with {total_moves} moves")

    # Create output folder and clean up old frames
    if os.path.exists(output_folder):
        # Remove all old frame files
        import glob
        old_frames = glob.glob(f"{output_folder}/frame_*.png")
        for frame_file in old_frames:
            os.remove(frame_file)
        print(f"✓ Cleaned up {len(old_frames)} old frames")

    os.makedirs(output_folder, exist_ok=True)
    print(f"✓ Created output folder: {output_folder}/")

    # Calculate frame numbers
    # Normal moves: 1 frame each
    # Last 5 moves: 8 frames each (for slow-mo at 0.8 seconds each)
    # Checkmate pause: 5 frames (0.5 seconds)
    # Victory overlay: 30 frames (3 seconds)
    slowmo_start = total_moves - 4  # Last 5 moves (54, 55, 56, 57, 58)

    print(f"\n✓ Slow-motion starts at move {slowmo_start}")
    print(f"✓ Regular speed: 0.1s per move")
    print(f"✓ Slow-motion: 0.8s per move (last 5 moves)")
    print(f"✓ Checkmate pause: 0.5s")
    print(f"✓ Victory overlay: 3.0s")

    # Generate intro countdown frames (3 seconds = 30 frames at 10fps)
    print(f"\nGenerating intro countdown...")
    print("=" * 70)

    frame_counter = 0

    # Generate countdown: 3, 2, 1
    # Each number shows for 10 frames (1 second)
    for countdown in [3, 2, 1]:
        temp_intro = f"{output_folder}/temp_intro.png"
        generate_intro_screen(countdown, game_data['starting_fen'], temp_intro)

        for i in range(10):  # 10 frames = 1 second
            frame_path = f"{output_folder}/frame_{frame_counter:05d}.png"
            os.system(f"cp '{temp_intro}' '{frame_path}'")
            frame_counter += 1

        if os.path.exists(temp_intro):
            os.remove(temp_intro)

        print(f"  ✓ Countdown: {countdown}")

    print(f"  ✓ Generated {frame_counter} intro frames (3 seconds)")

    # Generate initial position frame
    print(f"\nGenerating game frames ({board_size}x{board_size} board)...")
    print("=" * 70)

    frame_path = f"{output_folder}/frame_{frame_counter:05d}.png"
    generate_board_image(
        game_data['starting_fen'],
        output_path=frame_path,
        move_number=0,
        player="Starting Position",
        evaluation="-1168"
    )
    print(f"  ✓ Frame {frame_counter}: Starting position")
    frame_counter += 1

    # Generate frames for each move
    for i, move in enumerate(game_data['moves'], 1):
        move_number = move['move_number']

        # Generate the move frame
        temp_frame = f"{output_folder}/temp_move.png"
        generate_board_image(
            move['fen_after'],
            last_move_uci=move['move_uci'],
            output_path=temp_frame,
            move_number=move_number,
            player=move['player'],
            evaluation=move['evaluation']
        )

        # Determine number of frames for this move
        is_slowmo = move_number >= slowmo_start
        num_frames = 8 if is_slowmo else 1  # 8 frames = 0.8 seconds at 10fps

        # Create frame(s)
        for j in range(num_frames):
            frame_path = f"{output_folder}/frame_{frame_counter:05d}.png"
            # Copy the temp frame
            os.system(f"cp '{temp_frame}' '{frame_path}'")
            frame_counter += 1

        # Clean up temp frame
        if os.path.exists(temp_frame):
            os.remove(temp_frame)

        if i % 10 == 0 or i == total_moves:
            progress = (i / total_moves) * 100
            print(f"  Progress: {i}/{total_moves} moves ({progress:.1f}%) - {frame_counter} frames")

    # Hold on checkmate position for 0.5 seconds (5 frames at 10fps)
    print("\n  Adding checkmate pause (0.5 seconds)...")
    # Use the LAST frame that was already generated (the final move)
    # This ensures the board position is EXACTLY the same
    last_frame_number = frame_counter - 1
    last_move_frame = f"{output_folder}/frame_{last_frame_number:05d}.png"

    for i in range(5):  # 5 frames = 0.5 seconds
        frame_path = f"{output_folder}/frame_{frame_counter:05d}.png"
        os.system(f"cp '{last_move_frame}' '{frame_path}'")
        frame_counter += 1

    # Generate victory overlay on the board (hold for 3 seconds = 30 frames at 10fps)
    print("\n  Creating victory overlay...")
    print(f"  Using last move frame: {last_move_frame}")
    print(f"  Frame exists: {os.path.exists(last_move_frame)}")
    winner = "BISHOPS"  # Just the piece name
    temp_victory = f"{output_folder}/temp_victory.png"
    # Use the EXACT last frame as the base for the overlay
    generate_victory_overlay(last_move_frame, winner, temp_victory)

    for i in range(30):  # 30 frames = 3 seconds
        frame_path = f"{output_folder}/frame_{frame_counter:05d}.png"
        os.system(f"cp '{temp_victory}' '{frame_path}'")
        frame_counter += 1

    # Clean up temp victory file only (last_move_frame is an actual numbered frame we need to keep!)
    if os.path.exists(temp_victory):
        os.remove(temp_victory)

    print("=" * 70)
    print(f"\n✓ Generated {frame_counter} total frames")

    # Calculate video duration
    video_duration = frame_counter * frame_duration
    print(f"✓ Total video duration: ~{video_duration:.1f}s")

    # Create video with music
    print(f"\nCreating video with music...")
    print(f"  Music: {os.path.basename(music_file)}")
    print(f"  FPS: {1/frame_duration}")

    create_video_with_music(output_folder, output_video, music_file, fps=int(1/frame_duration))

    print(f"✓ Video created: {output_video}")

    # Clean up frames (optional)
    print(f"\nKeeping frames in {output_folder}/ for reference")

    print("\n" + "=" * 70)
    print("EPIC VIDEO GENERATION COMPLETE!")
    print("=" * 70)
    print(f"Output file: {output_video}")
    print(f"Total moves: {total_moves}")
    print(f"Total frames: {frame_counter}")
    print(f"Video duration: ~{video_duration:.1f} seconds")
    print(f"Result: {game_data['final_result']}")
    print(f"Music: {os.path.basename(music_file)}")
    print("=" * 70)

if __name__ == "__main__":
    main()
