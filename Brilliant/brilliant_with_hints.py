"""
YouTube Shorts Generator: Brilliant Moves with Sequential Hints

This script creates engaging chess shorts that build suspense by showing 2-3 hints
before revealing the brilliant move. Each hint appears sequentially, guiding viewers
to the solution while maintaining curiosity and engagement.

Creative approach:
- Phase 1: Show position with mysterious text
- Phase 2: Hint 1 (2 seconds) - Subtle clue
- Phase 3: Hint 2 (2 seconds) - More specific clue
- Phase 4: Hint 3 (2 seconds) - Final clue
- Phase 5: The brilliant move reveal (3 seconds)

Usage:
    python Brilliant/brilliant_with_hints.py
"""

import pandas as pd
import os
import sys
from PIL import Image, ImageDraw, ImageFont
import subprocess
import chess
import random

# Add parent directory to path to import effects module
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from brilliant_effects import (
    load_fonts, render_chess_board, add_text_with_outline,
    VIDEO_WIDTH, VIDEO_HEIGHT, CHESS_BOARD_SIZE, create_fade_effect
)

# Video configuration
FPS = 30
BOARD_Y_OFFSET = (VIDEO_HEIGHT - CHESS_BOARD_SIZE) // 2 + 150

# Music tracks from main project
MUSIC_TRACKS = [
    {"file": "../Music/All In - Everet Almond.mp3", "drop_time": 10.9},
    {"file": "../Music/Club Love - Everet Almond.mp3", "drop_time": 9.4},
    {"file": "../Music/Conspiracy Theory - Rod Kim.mp3", "drop_time": 10},
    {"file": "../Music/Drum Or Bass - Ryan Stasik.mp3", "drop_time": 23.3},
    {"file": "../Music/Glitcher - Dyalla.mp3", "drop_time": 10.4},
    {"file": "../Music/Just Surrender - Dyalla.mp3", "drop_time": 21},
    {"file": "../Music/Only Little - Dyalla.mp3", "drop_time": 15.8},
    {"file": "../Music/Revive The Light - Ryan Stasik, Kanika Moore.mp3", "drop_time": 8.7},
]


def generate_hints_for_puzzle(themes: str, moves: str, rating: int) -> list:
    """
    Generate contextual hints based on puzzle themes and moves.

    Args:
        themes: Puzzle themes (e.g., "sacrifice endgame crushing")
        moves: Move sequence
        rating: Puzzle difficulty rating

    Returns:
        List of 3 hint strings
    """
    themes_lower = themes.lower()

    # Hint templates based on common themes
    hint_sets = []

    if 'sacrifice' in themes_lower:
        hint_sets.append([
            "Sometimes you must give...",
            "To take everything.",
            "The ultimate sacrifice!"
        ])
        hint_sets.append([
            "Look at what you can give up...",
            "Material doesn't matter here.",
            "A piece for victory!"
        ])
        hint_sets.append([
            "What piece seems safe?",
            "Give it away!",
            "Brilliant sacrifice ahead!"
        ])

    if 'endgame' in themes_lower:
        hint_sets.append([
            "The king can't hide...",
            "Find the breakthrough!",
            "Precision is everything!"
        ])
        hint_sets.append([
            "Count the squares...",
            "Where can the king go?",
            "Cut off all escapes!"
        ])

    if 'crushing' in themes_lower:
        hint_sets.append([
            "There's a forced win here...",
            "Your opponent has no defense.",
            "Unstoppable force!"
        ])

    if 'queen' in themes_lower or 'rook' in themes_lower:
        hint_sets.append([
            "Your most powerful piece...",
            "Can do the unthinkable.",
            "Give it up for glory!"
        ])

    if 'fork' in themes_lower:
        hint_sets.append([
            "Two birds, one stone...",
            "Multiple targets!",
            "The royal fork!"
        ])

    if 'pin' in themes_lower or 'skewer' in themes_lower:
        hint_sets.append([
            "They're lined up perfectly...",
            "One move hits both!",
            "Geometric perfection!"
        ])

    # Default hints if no specific themes match
    if not hint_sets:
        hint_sets.append([
            "Look carefully...",
            "The answer is there!",
            "Can you see it?"
        ])

    # Select random hint set
    return random.choice(hint_sets)


def create_brilliant_hints_video(fen: str, moves: str, puzzle_id: str, rating: int,
                                 themes: str, output_path: str):
    """
    Create a YouTube Short with sequential hints building to brilliant move reveal.

    Args:
        fen: Starting position FEN
        moves: Move sequence (UCI format)
        puzzle_id: Unique puzzle identifier
        rating: Puzzle difficulty rating
        themes: Puzzle themes
        output_path: Where to save the video
    """
    # Parse moves
    move_list = moves.split()
    first_move = move_list[0] if len(move_list) > 0 else None
    brilliant_move = move_list[1] if len(move_list) > 1 else first_move

    # Generate contextual hints
    hints = generate_hints_for_puzzle(themes, moves, rating)

    # Load fonts
    fonts = load_fonts()

    # Get board from FEN
    board = chess.Board(fen)

    # Make first move to get puzzle position
    if first_move:
        board.push(chess.Move.from_uci(first_move))

    puzzle_fen = board.fen()

    # Make brilliant move for solution position
    if brilliant_move:
        board.push(chess.Move.from_uci(brilliant_move))

    solution_fen = board.fen()

    # Render board images
    puzzle_img = render_chess_board(puzzle_fen, size=CHESS_BOARD_SIZE)
    solution_img = render_chess_board(solution_fen, move=brilliant_move, size=CHESS_BOARD_SIZE)

    # Setup temporary frame directory
    temp_dir = f"temp_frames_{puzzle_id}"
    os.makedirs(temp_dir, exist_ok=True)

    frame_num = 0

    # Phase durations (in seconds)
    intro_duration = 1.5
    hint1_duration = 2.0
    hint2_duration = 2.0
    hint3_duration = 2.0
    solution_duration = 3.0

    # PHASE 1: Introduction with mystery (1.5 seconds)
    print(f"  Generating intro phase...")
    for i in range(int(intro_duration * FPS)):
        canvas = Image.new('RGB', (VIDEO_WIDTH, VIDEO_HEIGHT), color='#1a1a1a')
        canvas.paste(puzzle_img.resize((CHESS_BOARD_SIZE, CHESS_BOARD_SIZE)), (0, BOARD_Y_OFFSET))

        draw = ImageDraw.Draw(canvas)

        # Fade in effect for intro text
        progress = i / (intro_duration * FPS)
        alpha = create_fade_effect(progress)

        # Title
        title = "Find the Brilliant Move!"
        bbox = draw.textbbox((0, 0), title, font=fonts['title'])
        text_width = bbox[2] - bbox[0]
        title_y = 180

        add_text_with_outline(
            draw, ((VIDEO_WIDTH - text_width) // 2, title_y),
            title, fonts['title'],
            fill_color=(255, 255, 255, alpha),
            outline_color=(0, 0, 0, alpha)
        )

        # Rating below board
        rating_text = f"Rating: {int(rating)}"
        bbox = draw.textbbox((0, 0), rating_text, font=fonts['medium'])
        text_width = bbox[2] - bbox[0]
        draw.text(
            ((VIDEO_WIDTH - text_width) // 2, BOARD_Y_OFFSET + CHESS_BOARD_SIZE + 40),
            rating_text,
            fill=(255, 215, 0, alpha),
            font=fonts['medium']
        )

        canvas.save(f"{temp_dir}/frame_{frame_num:05d}.png")
        frame_num += 1

    # PHASE 2-4: Show hints sequentially
    hint_durations = [hint1_duration, hint2_duration, hint3_duration]
    hint_colors = [(100, 200, 255), (150, 200, 100), (255, 200, 100)]

    for hint_idx, (hint, duration, color) in enumerate(zip(hints, hint_durations, hint_colors)):
        print(f"  Generating hint {hint_idx + 1}: '{hint}'")

        for i in range(int(duration * FPS)):
            canvas = Image.new('RGB', (VIDEO_WIDTH, VIDEO_HEIGHT), color='#1a1a1a')
            canvas.paste(puzzle_img.resize((CHESS_BOARD_SIZE, CHESS_BOARD_SIZE)), (0, BOARD_Y_OFFSET))

            draw = ImageDraw.Draw(canvas)

            # Fade in hint text
            progress = i / (duration * FPS)
            alpha = create_fade_effect(min(progress * 2, 1.0))  # Faster fade in

            # Hint number label
            hint_label = f"Hint {hint_idx + 1}/3"
            bbox = draw.textbbox((0, 0), hint_label, font=fonts['small'])
            text_width = bbox[2] - bbox[0]
            draw.text(
                ((VIDEO_WIDTH - text_width) // 2, 160),
                hint_label,
                fill=(150, 150, 150, alpha),
                font=fonts['small']
            )

            # Hint text
            bbox = draw.textbbox((0, 0), hint, font=fonts['large'])
            text_width = bbox[2] - bbox[0]
            hint_y = 250

            add_text_with_outline(
                draw, ((VIDEO_WIDTH - text_width) // 2, hint_y),
                hint, fonts['large'],
                fill_color=(*color, alpha),
                outline_color=(0, 0, 0, alpha),
                outline_width=3
            )

            # Rating
            rating_text = f"Rating: {int(rating)}"
            bbox = draw.textbbox((0, 0), rating_text, font=fonts['medium'])
            text_width = bbox[2] - bbox[0]
            draw.text(
                ((VIDEO_WIDTH - text_width) // 2, BOARD_Y_OFFSET + CHESS_BOARD_SIZE + 40),
                rating_text,
                fill=(255, 215, 0),
                font=fonts['medium']
            )

            canvas.save(f"{temp_dir}/frame_{frame_num:05d}.png")
            frame_num += 1

    # PHASE 5: The brilliant move reveal (3 seconds)
    print(f"  Generating solution reveal...")
    for i in range(int(solution_duration * FPS)):
        canvas = Image.new('RGB', (VIDEO_WIDTH, VIDEO_HEIGHT), color='#1a1a1a')
        canvas.paste(solution_img.resize((CHESS_BOARD_SIZE, CHESS_BOARD_SIZE)), (0, BOARD_Y_OFFSET))

        draw = ImageDraw.Draw(canvas)

        # Pulsing "Brilliant!" text
        progress = i / (solution_duration * FPS)
        pulse = 1.0 + 0.1 * abs(progress * 4 % 2 - 1)  # Pulse effect

        # Brilliant! text
        brilliant_text = "BRILLIANT!"
        bbox = draw.textbbox((0, 0), brilliant_text, font=fonts['huge'])
        text_width = bbox[2] - bbox[0]
        brilliant_y = 160

        add_text_with_outline(
            draw, ((VIDEO_WIDTH - text_width) // 2, brilliant_y),
            brilliant_text, fonts['huge'],
            fill_color=(255, 215, 0),
            outline_color=(139, 69, 19),
            outline_width=5
        )

        # Move notation
        move_text = f"Move: {brilliant_move}"
        bbox = draw.textbbox((0, 0), move_text, font=fonts['medium'])
        text_width = bbox[2] - bbox[0]
        draw.text(
            ((VIDEO_WIDTH - text_width) // 2, BOARD_Y_OFFSET + CHESS_BOARD_SIZE + 40),
            move_text,
            fill=(144, 238, 144),
            font=fonts['medium']
        )

        canvas.save(f"{temp_dir}/frame_{frame_num:05d}.png")
        frame_num += 1

    # Select music track
    track_index = hash(puzzle_id) % len(MUSIC_TRACKS)
    selected_track = MUSIC_TRACKS[track_index]

    # Construct absolute path for music
    script_dir = os.path.dirname(os.path.abspath(__file__))
    audio_file = os.path.join(script_dir, selected_track["file"])
    drop_time = selected_track["drop_time"]

    # Calculate timing to hit the drop on reveal
    time_to_solution = intro_duration + hint1_duration + hint2_duration + hint3_duration
    audio_start_time = max(0, drop_time - time_to_solution)
    video_duration = time_to_solution + solution_duration

    print(f"  Rendering video with ffmpeg...")

    # Create video with ffmpeg
    ffmpeg_cmd = [
        'ffmpeg', '-y',
        '-framerate', str(FPS),
        '-i', f'{temp_dir}/frame_%05d.png',
        '-ss', str(audio_start_time),
        '-i', audio_file,
        '-t', str(video_duration),
        '-c:v', 'libx264',
        '-c:a', 'aac',
        '-b:a', '128k',
        '-preset', 'medium',
        '-pix_fmt', 'yuv420p',
        '-crf', '23',
        '-shortest',
        output_path
    ]

    result = subprocess.run(ffmpeg_cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print(f"FFmpeg error: {result.stderr}")
        raise Exception("FFmpeg failed to create video")

    # Cleanup
    for file in os.listdir(temp_dir):
        os.remove(os.path.join(temp_dir, file))
    os.rmdir(temp_dir)

    print(f"  Video created: {output_path}")


def main():
    """Process brilliant sacrifice puzzles and create hint-based videos."""

    # Get script directory for relative paths
    script_dir = os.path.dirname(os.path.abspath(__file__))

    # Load puzzles
    csv_path = os.path.join(script_dir, "brilliant_sacrifice_puzzles.csv")
    df = pd.read_csv(csv_path)

    print(f"\nLoaded {len(df)} brilliant sacrifice puzzles")
    print("=" * 60)

    # Create output directory
    output_dir = os.path.join(script_dir, "Shorts", "hints_reveal")
    os.makedirs(output_dir, exist_ok=True)

    # Process first 10 puzzles (or all if less than 10)
    num_to_process = min(10, len(df))
    print(f"Processing {num_to_process} puzzles...\n")

    for idx, row in df.head(num_to_process).iterrows():
        puzzle_id = row['PuzzleId']
        fen = row['FEN']
        moves = row['Moves']
        rating = row['Rating']
        themes = row['Themes']

        output_path = os.path.join(output_dir, f"brilliant_hints_{puzzle_id}_r{int(rating)}.mp4")

        # Skip if already exists
        if os.path.exists(output_path):
            print(f"[{idx + 1}/{num_to_process}] Skipping {puzzle_id} - already exists")
            continue

        print(f"[{idx + 1}/{num_to_process}] Creating video for puzzle {puzzle_id} (rating: {int(rating)})")
        print(f"  Themes: {themes}")

        try:
            create_brilliant_hints_video(
                fen=fen,
                moves=moves,
                puzzle_id=puzzle_id,
                rating=rating,
                themes=themes,
                output_path=output_path
            )
            print(f"  Success!\n")

        except Exception as e:
            print(f"  Error: {e}\n")
            continue

    print("=" * 60)
    print(f"COMPLETE! Videos saved to: {output_dir}/")
    print("\nThese videos use sequential hints to build suspense before")
    print("revealing the brilliant move - perfect for viewer retention!")


if __name__ == "__main__":
    main()
