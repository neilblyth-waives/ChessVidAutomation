"""
YouTube Shorts Generator: Brilliant Moves with Interactive Countdown

This script creates engaging chess shorts with an interactive countdown:
- "Can you find the brilliant move?" - 5 second countdown
- During countdown, pulse/highlight potential moving pieces
- After countdown: dramatic pause
- Then: BIG reveal with the move + explanation

Creates maximum viewer engagement through interactivity and challenge.

Usage:
    python Brilliant/brilliant_countdown_reveal.py
"""

import pandas as pd
import os
import sys
from PIL import Image, ImageDraw, ImageFont
import subprocess
import chess
import math
import random

# Add parent directory to path to import effects module
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from brilliant_effects import (
    load_fonts, render_chess_board, add_text_with_outline,
    draw_countdown_timer, create_pulsing_effect, get_square_center,
    draw_arrow, draw_star, VIDEO_WIDTH, VIDEO_HEIGHT, CHESS_BOARD_SIZE
)

# Video configuration
FPS = 30
BOARD_Y_OFFSET = (VIDEO_HEIGHT - CHESS_BOARD_SIZE) // 2 + 150

# Music tracks
MUSIC_TRACKS = [
    {"file": "../Music/All In - Everet Almond.mp3", "drop_time": 10.9},
    {"file": "../Music/Club Love - Everet Almond.mp3", "drop_time": 9.4},
    {"file": "../Music/Conspiracy Theory - Rod Kim.mp3", "drop_time": 10},
    {"file": "../Music/Drum Or Bass - Ryan Stasik.mp3", "drop_time": 23.3},
    {"file": "../Music/Glitcher - Dyalla.mp3", "drop_time": 10.4},
]


def get_candidate_pieces(board: chess.Board) -> list:
    """
    Get list of pieces that could potentially move (for highlighting).

    Args:
        board: Chess board position

    Returns:
        List of squares with pieces that can move
    """
    candidates = []
    turn = board.turn

    for square in chess.SQUARES:
        piece = board.piece_at(square)
        if piece and piece.color == turn:
            # Check if this piece has legal moves
            piece_moves = [m for m in board.legal_moves if m.from_square == square]
            if piece_moves:
                candidates.append(square)

    return candidates


def create_brilliant_countdown_video(fen: str, moves: str, puzzle_id: str,
                                    rating: int, themes: str, output_path: str):
    """
    Create a YouTube Short with interactive countdown challenge.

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

    # Load fonts
    fonts = load_fonts()

    # Get board positions
    board = chess.Board(fen)

    if first_move:
        board.push(chess.Move.from_uci(first_move))

    puzzle_fen = board.fen()
    puzzle_board = board.copy()

    # Get the brilliant move details
    if brilliant_move:
        move_obj = chess.Move.from_uci(brilliant_move)
        from_square = move_obj.from_square
        to_square = move_obj.to_square
        board.push(move_obj)
    else:
        from_square = None
        to_square = None

    solution_fen = board.fen()

    # Get candidate pieces to highlight during countdown
    candidate_squares = get_candidate_pieces(puzzle_board)

    # Render board images
    puzzle_img = render_chess_board(puzzle_fen, size=CHESS_BOARD_SIZE)
    solution_img = render_chess_board(solution_fen, move=brilliant_move, size=CHESS_BOARD_SIZE)

    # Setup temporary frame directory
    temp_dir = f"temp_frames_{puzzle_id}"
    os.makedirs(temp_dir, exist_ok=True)

    frame_num = 0

    # Phase durations
    intro_duration = 1.5
    countdown_duration = 5.0
    pause_duration = 0.5
    reveal_duration = 2.5
    explanation_duration = 3.0

    print(f"  Phase 1: Introduction with challenge...")

    # PHASE 1: Introduction (1.5 seconds)
    for i in range(int(intro_duration * FPS)):
        canvas = Image.new('RGB', (VIDEO_WIDTH, VIDEO_HEIGHT), color='#0f0f0f')
        canvas.paste(puzzle_img, (0, BOARD_Y_OFFSET))

        draw = ImageDraw.Draw(canvas)

        # Challenge text
        challenge = "Can YOU find it?"
        bbox = draw.textbbox((0, 0), challenge, font=fonts['title'])
        text_width = bbox[2] - bbox[0]

        add_text_with_outline(
            draw, ((VIDEO_WIDTH - text_width) // 2, 180),
            challenge, fonts['title'],
            fill_color=(255, 100, 100),
            outline_color=(0, 0, 0),
            outline_width=4
        )

        # Rating + difficulty indicator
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

    print(f"  Phase 2: Interactive countdown with piece highlights...")

    # PHASE 2: Countdown with pulsing candidate pieces (5 seconds)
    countdown_frames = int(countdown_duration * FPS)

    for i in range(countdown_frames):
        canvas = Image.new('RGB', (VIDEO_WIDTH, VIDEO_HEIGHT), color='#0f0f0f')

        # Create overlay for piece highlights
        board_img = puzzle_img.copy()
        overlay = Image.new('RGBA', board_img.size, (0, 0, 0, 0))
        overlay_draw = ImageDraw.Draw(overlay)

        # Calculate which pieces to pulse
        # Rotate through candidate pieces
        cycle_length = FPS  # 1 second per piece
        current_piece_idx = (i // cycle_length) % len(candidate_squares)

        for idx, square in enumerate(candidate_squares):
            if idx == current_piece_idx:
                # Pulse this piece
                square_size = CHESS_BOARD_SIZE / 8
                file = chess.square_file(square)
                rank = chess.square_rank(square)

                x = int(file * square_size)
                y = int((7 - rank) * square_size)

                # Pulsing glow
                pulse_progress = (i % cycle_length) / cycle_length
                pulse = 0.5 + 0.5 * math.sin(pulse_progress * 2 * math.pi)
                alpha = int(150 * pulse)

                # Draw glow
                for j in range(5, 0, -1):
                    offset = int(8 * j * pulse)
                    overlay_draw.rectangle(
                        [x - offset, y - offset,
                         x + square_size + offset, y + square_size + offset],
                        outline=(255, 215, 0, alpha // j),
                        width=3
                    )

        board_img = Image.alpha_composite(board_img.convert('RGBA'), overlay).convert('RGB')
        canvas.paste(board_img, (0, BOARD_Y_OFFSET))

        draw = ImageDraw.Draw(canvas)

        # Countdown timer
        seconds_left = int(countdown_duration - (i / FPS))
        if seconds_left < 0:
            seconds_left = 0

        # Timer with circular background
        timer_y = 180
        timer_text = str(seconds_left)
        bbox = draw.textbbox((0, 0), timer_text, font=fonts['huge'])
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        timer_x = (VIDEO_WIDTH - text_width) // 2

        # Circle background
        circle_radius = max(text_width, text_height) // 2 + 30
        circle_center = (VIDEO_WIDTH // 2, timer_y + text_height // 2)

        draw.ellipse(
            [circle_center[0] - circle_radius, circle_center[1] - circle_radius,
             circle_center[0] + circle_radius, circle_center[1] + circle_radius],
            fill=(0, 0, 0, 200),
            outline=(255, 107, 107),
            width=6
        )

        # Timer text
        add_text_with_outline(
            draw, (timer_x, timer_y),
            timer_text, fonts['huge'],
            fill_color=(255, 107, 107),
            outline_color=(0, 0, 0),
            outline_width=5
        )

        # Instructions
        instruction = "Find the brilliant move!"
        bbox = draw.textbbox((0, 0), instruction, font=fonts['small'])
        text_width = bbox[2] - bbox[0]
        draw.text(
            ((VIDEO_WIDTH - text_width) // 2, 120),
            instruction,
            fill=(200, 200, 200),
            font=fonts['small']
        )

        canvas.save(f"{temp_dir}/frame_{frame_num:05d}.png")
        frame_num += 1

    print(f"  Phase 3: Dramatic pause...")

    # PHASE 3: Dramatic pause (0.5 seconds)
    for i in range(int(pause_duration * FPS)):
        canvas = Image.new('RGB', (VIDEO_WIDTH, VIDEO_HEIGHT), color='#0f0f0f')
        canvas.paste(puzzle_img, (0, BOARD_Y_OFFSET))

        draw = ImageDraw.Draw(canvas)

        # "Time's up!" or suspense dots
        pause_text = "..." if i < pause_duration * FPS / 2 else "The answer is..."
        bbox = draw.textbbox((0, 0), pause_text, font=fonts['title'])
        text_width = bbox[2] - bbox[0]

        draw.text(
            ((VIDEO_WIDTH - text_width) // 2, 180),
            pause_text,
            fill=(200, 200, 200),
            font=fonts['title']
        )

        canvas.save(f"{temp_dir}/frame_{frame_num:05d}.png")
        frame_num += 1

    print(f"  Phase 4: BIG reveal with arrow and stars...")

    # PHASE 4: The reveal (2.5 seconds)
    reveal_frames = int(reveal_duration * FPS)

    for i in range(reveal_frames):
        canvas = Image.new('RGB', (VIDEO_WIDTH, VIDEO_HEIGHT), color='#0f0f0f')

        # Start with puzzle position, then transition to solution
        if i < reveal_frames // 3:
            # Show arrow being drawn
            board_img = puzzle_img.copy()
            overlay = Image.new('RGBA', board_img.size, (0, 0, 0, 0))
            overlay_draw = ImageDraw.Draw(overlay)

            if from_square is not None and to_square is not None:
                from_center = get_square_center(from_square, CHESS_BOARD_SIZE, (0, 0))
                to_center = get_square_center(to_square, CHESS_BOARD_SIZE, (0, 0))

                # Animate arrow drawing
                arrow_progress = (i / (reveal_frames // 3))
                current_x = from_center[0] + (to_center[0] - from_center[0]) * arrow_progress
                current_y = from_center[1] + (to_center[1] - from_center[1]) * arrow_progress

                draw_arrow(
                    overlay_draw, from_center, (int(current_x), int(current_y)),
                    color=(255, 215, 0),
                    width=30,
                    arrow_size=60
                )

            board_img = Image.alpha_composite(board_img.convert('RGBA'), overlay).convert('RGB')
        else:
            # Show solution with stars
            board_img = solution_img.copy()
            overlay = Image.new('RGBA', board_img.size, (0, 0, 0, 0))
            overlay_draw = ImageDraw.Draw(overlay)

            if to_square is not None:
                to_center = get_square_center(to_square, CHESS_BOARD_SIZE, (0, 0))

                # Draw stars around the target
                star_progress = (i - reveal_frames // 3) / (reveal_frames * 2 // 3)
                num_stars = 6

                for star_idx in range(num_stars):
                    angle = (2 * math.pi * star_idx) / num_stars
                    distance = 60 + 40 * math.sin(star_progress * math.pi)
                    star_x = to_center[0] + int(distance * math.cos(angle))
                    star_y = to_center[1] + int(distance * math.sin(angle))

                    draw_star(
                        overlay_draw, (star_x, star_y),
                        size=30,
                        color=(255, 215, 0)
                    )

            board_img = Image.alpha_composite(board_img.convert('RGBA'), overlay).convert('RGB')

        canvas.paste(board_img, (0, BOARD_Y_OFFSET))

        draw = ImageDraw.Draw(canvas)

        # BRILLIANT! text with pulse
        pulse = 1.0 + 0.1 * math.sin(i / FPS * math.pi * 4)

        reveal_text = "BRILLIANT!"
        bbox = draw.textbbox((0, 0), reveal_text, font=fonts['huge'])
        text_width = bbox[2] - bbox[0]

        add_text_with_outline(
            draw, ((VIDEO_WIDTH - text_width) // 2, 140),
            reveal_text, fonts['huge'],
            fill_color=(255, 215, 0),
            outline_color=(139, 69, 19),
            outline_width=6
        )

        # Move notation
        move_text = f"{brilliant_move}"
        bbox = draw.textbbox((0, 0), move_text, font=fonts['large'])
        text_width = bbox[2] - bbox[0]
        draw.text(
            ((VIDEO_WIDTH - text_width) // 2, BOARD_Y_OFFSET + CHESS_BOARD_SIZE + 40),
            move_text,
            fill=(144, 238, 144),
            font=fonts['large']
        )

        canvas.save(f"{temp_dir}/frame_{frame_num:05d}.png")
        frame_num += 1

    print(f"  Phase 5: Explanation of why it's brilliant...")

    # PHASE 5: Explanation (3 seconds)
    for i in range(int(explanation_duration * FPS)):
        canvas = Image.new('RGB', (VIDEO_WIDTH, VIDEO_HEIGHT), color='#0f0f0f')
        canvas.paste(solution_img, (0, BOARD_Y_OFFSET))

        draw = ImageDraw.Draw(canvas)

        # "Why it's brilliant" header
        header = "WHY IT'S BRILLIANT:"
        bbox = draw.textbbox((0, 0), header, font=fonts['medium'])
        text_width = bbox[2] - bbox[0]
        draw.text(
            ((VIDEO_WIDTH - text_width) // 2, 140),
            header,
            fill=(255, 215, 0),
            font=fonts['medium']
        )

        # Explanation based on themes
        themes_lower = themes.lower()
        explanations = []

        if 'sacrifice' in themes_lower:
            explanations.append("Brilliant sacrifice!")
        if 'crushing' in themes_lower:
            explanations.append("Completely winning!")
        if 'fork' in themes_lower:
            explanations.append("Double attack!")
        if 'pin' in themes_lower or 'skewer' in themes_lower:
            explanations.append("Geometric domination!")

        if not explanations:
            explanations = ["Unstoppable advantage!"]

        # Show explanations
        for idx, explanation in enumerate(explanations[:2]):  # Max 2 lines
            bbox = draw.textbbox((0, 0), explanation, font=fonts['large'])
            text_width = bbox[2] - bbox[0]

            add_text_with_outline(
                draw, ((VIDEO_WIDTH - text_width) // 2, 220 + idx * 80),
                explanation, fonts['large'],
                fill_color=(144, 238, 144),
                outline_color=(0, 100, 0),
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

    # Select music track
    track_index = hash(puzzle_id) % len(MUSIC_TRACKS)
    selected_track = MUSIC_TRACKS[track_index]

    script_dir = os.path.dirname(os.path.abspath(__file__))
    audio_file = os.path.join(script_dir, selected_track["file"])
    drop_time = selected_track["drop_time"]

    # Time the drop to hit at the reveal
    time_to_reveal = intro_duration + countdown_duration + pause_duration
    audio_start_time = max(0, drop_time - time_to_reveal)
    video_duration = time_to_reveal + reveal_duration + explanation_duration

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
    """Process brilliant sacrifice puzzles with interactive countdown."""

    script_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(script_dir, "brilliant_sacrifice_puzzles.csv")
    df = pd.read_csv(csv_path)

    print(f"\nLoaded {len(df)} brilliant sacrifice puzzles")
    print("=" * 60)

    # Create output directory
    output_dir = os.path.join(script_dir, "Shorts", "countdown_challenge")
    os.makedirs(output_dir, exist_ok=True)

    # Process first 10 puzzles
    # num_to_process = min(10, len(df))
    num_to_process = min(1, len(df))
    print(f"Processing {num_to_process} puzzles with COUNTDOWN CHALLENGE...\n")

    for idx, row in df.head(num_to_process).iterrows():
        puzzle_id = row['PuzzleId']
        fen = row['FEN']
        moves = row['Moves']
        rating = row['Rating']
        themes = row['Themes']

        output_path = os.path.join(output_dir, f"brilliant_countdown_{puzzle_id}_r{int(rating)}.mp4")

        if os.path.exists(output_path):
            print(f"[{idx + 1}/{num_to_process}] Skipping {puzzle_id} - already exists")
            continue

        print(f"[{idx + 1}/{num_to_process}] Creating countdown video for puzzle {puzzle_id} (rating: {int(rating)})")
        print(f"  Themes: {themes}")

        try:
            create_brilliant_countdown_video(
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
    print(f"COMPLETE! Countdown challenge videos saved to: {output_dir}/")
    print("\nThese videos maximize engagement by challenging viewers")
    print("with an interactive countdown - perfect for retention!")


if __name__ == "__main__":
    main()
