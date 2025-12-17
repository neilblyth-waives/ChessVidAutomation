"""
YouTube Shorts Generator: Brilliant Moves with Multi-Phase Comparison

This script creates educational chess shorts that show:
1. Phase 1: "Normal move" - what an average player might do
2. Phase 2: "But there's something better..." - transition
3. Phase 3: "The brilliant move!" - show the actual brilliant move
4. Phase 4: Show why it's winning (continuation)

Creates a comparison/educational angle that teaches while entertaining.

Usage:
    python Brilliant/brilliant_multi_phase.py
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

# Music tracks
MUSIC_TRACKS = [
    {"file": "../Music/All In - Everet Almond.mp3", "drop_time": 10.9},
    {"file": "../Music/Club Love - Everet Almond.mp3", "drop_time": 9.4},
    {"file": "../Music/Conspiracy Theory - Rod Kim.mp3", "drop_time": 10},
    {"file": "../Music/Glitcher - Dyalla.mp3", "drop_time": 10.4},
    {"file": "../Music/Just Surrender - Dyalla.mp3", "drop_time": 21},
]


def find_normal_move(board: chess.Board) -> str:
    """
    Find a "normal" legal move that's not the brilliant one.
    Prefer captures or checks, but avoid obviously bad moves.

    Args:
        board: Chess board position

    Returns:
        UCI move string
    """
    legal_moves = list(board.legal_moves)

    if not legal_moves:
        return None

    # Prioritize: captures > checks > other moves
    captures = [m for m in legal_moves if board.is_capture(m)]
    checks = [m for m in legal_moves if board.gives_check(m)]

    if captures:
        return random.choice(captures).uci()
    elif checks:
        return random.choice(checks).uci()
    else:
        # Pick a development or pawn move
        candidate_moves = []
        for move in legal_moves:
            piece = board.piece_at(move.from_square)
            # Prefer knight/bishop/queen moves, or pawn pushes
            if piece and piece.piece_type in [chess.KNIGHT, chess.BISHOP, chess.QUEEN, chess.PAWN]:
                candidate_moves.append(move)

        if candidate_moves:
            return random.choice(candidate_moves).uci()
        else:
            return random.choice(legal_moves).uci()


def create_brilliant_comparison_video(fen: str, moves: str, puzzle_id: str,
                                     rating: int, themes: str, output_path: str):
    """
    Create a YouTube Short comparing normal vs brilliant moves.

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
    continuation_move = move_list[2] if len(move_list) > 2 else None

    # Load fonts
    fonts = load_fonts()

    # Get board positions
    board = chess.Board(fen)

    if first_move:
        board.push(chess.Move.from_uci(first_move))

    puzzle_fen = board.fen()

    # Find a "normal" alternative move
    normal_move = find_normal_move(board.copy())

    # Calculate normal move outcome
    normal_board = board.copy()
    if normal_move:
        normal_board.push(chess.Move.from_uci(normal_move))
    normal_outcome_fen = normal_board.fen()

    # Calculate brilliant move outcome
    brilliant_board = board.copy()
    if brilliant_move:
        brilliant_board.push(chess.Move.from_uci(brilliant_move))
    brilliant_outcome_fen = brilliant_board.fen()

    # Calculate continuation after brilliant move
    continuation_fen = brilliant_outcome_fen
    if continuation_move:
        brilliant_board.push(chess.Move.from_uci(continuation_move))
        continuation_fen = brilliant_board.fen()

    # Setup temporary frame directory
    temp_dir = f"temp_frames_{puzzle_id}"
    os.makedirs(temp_dir, exist_ok=True)

    frame_num = 0

    # Phase durations
    intro_duration = 1.5
    normal_move_duration = 2.5
    transition_duration = 1.5
    brilliant_move_duration = 2.5
    continuation_duration = 3.0

    print(f"  Phase 1: Introduction...")

    # Render board images
    puzzle_img = render_chess_board(puzzle_fen, size=CHESS_BOARD_SIZE)
    normal_img = render_chess_board(normal_outcome_fen, move=normal_move, size=CHESS_BOARD_SIZE)
    brilliant_img = render_chess_board(brilliant_outcome_fen, move=brilliant_move, size=CHESS_BOARD_SIZE)
    continuation_img = render_chess_board(continuation_fen, size=CHESS_BOARD_SIZE)

    # PHASE 1: Introduction (1.5 seconds)
    for i in range(int(intro_duration * FPS)):
        canvas = Image.new('RGB', (VIDEO_WIDTH, VIDEO_HEIGHT), color='#1a1a1a')
        canvas.paste(puzzle_img, (0, BOARD_Y_OFFSET))

        draw = ImageDraw.Draw(canvas)

        # Fade in
        progress = i / (intro_duration * FPS)
        alpha = create_fade_effect(progress)

        title = "What would YOU play?"
        bbox = draw.textbbox((0, 0), title, font=fonts['title'])
        text_width = bbox[2] - bbox[0]

        add_text_with_outline(
            draw, ((VIDEO_WIDTH - text_width) // 2, 180),
            title, fonts['title'],
            fill_color=(255, 255, 255, alpha),
            outline_color=(0, 0, 0, alpha)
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

    print(f"  Phase 2: Showing 'normal' move: {normal_move}")

    # PHASE 2: Normal move (2.5 seconds)
    for i in range(int(normal_move_duration * FPS)):
        canvas = Image.new('RGB', (VIDEO_WIDTH, VIDEO_HEIGHT), color='#1a1a1a')
        canvas.paste(normal_img, (0, BOARD_Y_OFFSET))

        draw = ImageDraw.Draw(canvas)

        # Label
        label = "Most players would play:"
        bbox = draw.textbbox((0, 0), label, font=fonts['small'])
        text_width = bbox[2] - bbox[0]
        draw.text(
            ((VIDEO_WIDTH - text_width) // 2, 160),
            label,
            fill=(200, 200, 200),
            font=fonts['small']
        )

        # Move
        move_text = f"{normal_move}"
        bbox = draw.textbbox((0, 0), move_text, font=fonts['large'])
        text_width = bbox[2] - bbox[0]

        add_text_with_outline(
            draw, ((VIDEO_WIDTH - text_width) // 2, 230),
            move_text, fonts['large'],
            fill_color=(150, 150, 200),
            outline_color=(0, 0, 0)
        )

        # Comment
        comment = "Decent, but..."
        bbox = draw.textbbox((0, 0), comment, font=fonts['medium'])
        text_width = bbox[2] - bbox[0]
        draw.text(
            ((VIDEO_WIDTH - text_width) // 2, BOARD_Y_OFFSET + CHESS_BOARD_SIZE + 40),
            comment,
            fill=(180, 180, 180),
            font=fonts['medium']
        )

        canvas.save(f"{temp_dir}/frame_{frame_num:05d}.png")
        frame_num += 1

    print(f"  Phase 3: Transition...")

    # PHASE 3: Transition (1.5 seconds)
    for i in range(int(transition_duration * FPS)):
        # Fade from normal to brilliant position
        progress = i / (transition_duration * FPS)

        # Blend images
        blended = Image.blend(normal_img, brilliant_img, progress)

        canvas = Image.new('RGB', (VIDEO_WIDTH, VIDEO_HEIGHT), color='#1a1a1a')
        canvas.paste(blended, (0, BOARD_Y_OFFSET))

        draw = ImageDraw.Draw(canvas)

        # Fade in new text
        alpha = create_fade_effect(progress)

        transition_text = "But there's BETTER..."
        bbox = draw.textbbox((0, 0), transition_text, font=fonts['title'])
        text_width = bbox[2] - bbox[0]

        add_text_with_outline(
            draw, ((VIDEO_WIDTH - text_width) // 2, 180),
            transition_text, fonts['title'],
            fill_color=(255, 200, 0, alpha),
            outline_color=(0, 0, 0, alpha),
            outline_width=4
        )

        canvas.save(f"{temp_dir}/frame_{frame_num:05d}.png")
        frame_num += 1

    print(f"  Phase 4: Revealing brilliant move: {brilliant_move}")

    # PHASE 4: Brilliant move (2.5 seconds)
    for i in range(int(brilliant_move_duration * FPS)):
        canvas = Image.new('RGB', (VIDEO_WIDTH, VIDEO_HEIGHT), color='#1a1a1a')
        canvas.paste(brilliant_img, (0, BOARD_Y_OFFSET))

        draw = ImageDraw.Draw(canvas)

        # Brilliant label
        label = "THE BRILLIANT MOVE!"
        bbox = draw.textbbox((0, 0), label, font=fonts['title'])
        text_width = bbox[2] - bbox[0]

        add_text_with_outline(
            draw, ((VIDEO_WIDTH - text_width) // 2, 160),
            label, fonts['title'],
            fill_color=(255, 215, 0),
            outline_color=(139, 69, 19),
            outline_width=5
        )

        # Move
        move_text = f"{brilliant_move}"
        bbox = draw.textbbox((0, 0), move_text, font=fonts['huge'])
        text_width = bbox[2] - bbox[0]

        # Pulsing effect
        pulse = 1.0 + 0.05 * (i % 10) / 10

        add_text_with_outline(
            draw, ((VIDEO_WIDTH - text_width) // 2, 280),
            move_text, fonts['huge'],
            fill_color=(144, 238, 144),
            outline_color=(0, 100, 0),
            outline_width=4
        )

        canvas.save(f"{temp_dir}/frame_{frame_num:05d}.png")
        frame_num += 1

    print(f"  Phase 5: Showing why it wins...")

    # PHASE 5: Continuation showing why it wins (3 seconds)
    for i in range(int(continuation_duration * FPS)):
        canvas = Image.new('RGB', (VIDEO_WIDTH, VIDEO_HEIGHT), color='#1a1a1a')
        canvas.paste(continuation_img, (0, BOARD_Y_OFFSET))

        draw = ImageDraw.Draw(canvas)

        # Why it wins
        why_text = "WHY IT WINS:"
        bbox = draw.textbbox((0, 0), why_text, font=fonts['medium'])
        text_width = bbox[2] - bbox[0]
        draw.text(
            ((VIDEO_WIDTH - text_width) // 2, 160),
            why_text,
            fill=(255, 215, 0),
            font=fonts['medium']
        )

        # Explanation based on themes
        themes_lower = themes.lower()
        if 'mate' in themes_lower or 'mating' in themes_lower:
            explanation = "Forced checkmate!"
        elif 'crushing' in themes_lower:
            explanation = "Completely winning!"
        elif 'advantage' in themes_lower:
            explanation = "Decisive advantage!"
        elif 'sacrifice' in themes_lower:
            explanation = "Worth the sacrifice!"
        else:
            explanation = "Unstoppable attack!"

        bbox = draw.textbbox((0, 0), explanation, font=fonts['large'])
        text_width = bbox[2] - bbox[0]

        add_text_with_outline(
            draw, ((VIDEO_WIDTH - text_width) // 2, 240),
            explanation, fonts['large'],
            fill_color=(144, 238, 144),
            outline_color=(0, 100, 0),
            outline_width=3
        )

        # Show themes
        theme_display = themes.replace(' ', ' | ').upper()[:50]
        bbox = draw.textbbox((0, 0), theme_display, font=fonts['small'])
        text_width = bbox[2] - bbox[0]
        draw.text(
            ((VIDEO_WIDTH - text_width) // 2, BOARD_Y_OFFSET + CHESS_BOARD_SIZE + 40),
            theme_display,
            fill=(200, 200, 200),
            font=fonts['small']
        )

        canvas.save(f"{temp_dir}/frame_{frame_num:05d}.png")
        frame_num += 1

    # Select music track
    track_index = hash(puzzle_id) % len(MUSIC_TRACKS)
    selected_track = MUSIC_TRACKS[track_index]

    script_dir = os.path.dirname(os.path.abspath(__file__))
    audio_file = os.path.join(script_dir, selected_track["file"])
    drop_time = selected_track["drop_time"]

    # Time the drop to hit at brilliant move reveal
    time_to_brilliant = intro_duration + normal_move_duration + transition_duration
    audio_start_time = max(0, drop_time - time_to_brilliant)
    video_duration = time_to_brilliant + brilliant_move_duration + continuation_duration

    print(f"  Rendering video with ffmpeg...")

    # Create video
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
    """Process brilliant sacrifice puzzles with comparison format."""

    script_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(script_dir, "brilliant_sacrifice_puzzles.csv")
    df = pd.read_csv(csv_path)

    print(f"\nLoaded {len(df)} brilliant sacrifice puzzles")
    print("=" * 60)

    # Create output directory
    output_dir = os.path.join(script_dir, "Shorts", "comparison_format")
    os.makedirs(output_dir, exist_ok=True)

    # Process first 10 puzzles
    # num_to_process = min(10, len(df))
    num_to_process = min(1, len(df))
    print(f"Processing {num_to_process} puzzles with COMPARISON FORMAT...\n")

    for idx, row in df.head(num_to_process).iterrows():
        puzzle_id = row['PuzzleId']
        fen = row['FEN']
        moves = row['Moves']
        rating = row['Rating']
        themes = row['Themes']

        output_path = os.path.join(output_dir, f"brilliant_compare_{puzzle_id}_r{int(rating)}.mp4")

        if os.path.exists(output_path):
            print(f"[{idx + 1}/{num_to_process}] Skipping {puzzle_id} - already exists")
            continue

        print(f"[{idx + 1}/{num_to_process}] Creating comparison video for puzzle {puzzle_id} (rating: {int(rating)})")
        print(f"  Themes: {themes}")

        try:
            create_brilliant_comparison_video(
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
    print(f"COMPLETE! Comparison videos saved to: {output_dir}/")
    print("\nThese videos teach by showing normal vs brilliant moves,")
    print("creating an educational and engaging format!")


if __name__ == "__main__":
    main()
