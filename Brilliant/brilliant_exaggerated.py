"""
YouTube Shorts Generator: Brilliant Moves with Exaggerated Visual Effects

This script creates DRAMATIC chess shorts with over-the-top visual effects:
- Glowing highlights on the moving piece
- Arrow paths showing the move
- Explosion/star effects on the target square
- Zoom-in on critical squares
- Color changes (red for sacrifice, gold for brilliance)

Creative approach:
- Build maximum visual excitement
- Make brilliant moves feel EPIC
- Use every effect in the arsenal

Usage:
    python Brilliant/brilliant_exaggerated.py
"""

import pandas as pd
import os
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import subprocess
import chess
import math

# Add parent directory to path to import effects module
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from brilliant_effects import (
    load_fonts, render_chess_board, add_text_with_outline, get_square_center,
    draw_arrow, draw_star, create_pulsing_effect, create_zoom_effect,
    apply_color_tint, apply_screen_shake, add_flash_overlay, draw_massive_explosion,
    VIDEO_WIDTH, VIDEO_HEIGHT, CHESS_BOARD_SIZE
)

# Video configuration
FPS = 30
BOARD_Y_OFFSET = (VIDEO_HEIGHT - CHESS_BOARD_SIZE) // 2 + 150

def scan_music_directory(music_dir: str):
    """Scans a directory for audio files and returns a list of tracks."""
    supported_formats = ('.mp3', '.wav', '.aac', '.m4a')
    tracks = []
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    full_music_dir = os.path.join(script_dir, music_dir)

    if not os.path.isdir(full_music_dir):
        print(f"Warning: Music directory not found at {full_music_dir}")
        return []

    for filename in os.listdir(full_music_dir):
        if filename.lower().endswith(supported_formats):
            tracks.append({
                "file": os.path.join(music_dir, filename),
                "drop_time": 10.0  # Default drop time, can be configured later
            })
    return tracks

# Music tracks (now scanned automatically)
MUSIC_TRACKS = scan_music_directory("../Music/")


def draw_glowing_square(draw: ImageDraw.Draw, square: chess.Square, board_offset: tuple,
                       frame: int, total_frames: int, color: tuple = (255, 215, 0)):
    """Draw a pulsing glow effect on a chess square."""
    square_size = CHESS_BOARD_SIZE / 8
    file = chess.square_file(square)
    rank = chess.square_rank(square)

    # Calculate exact square boundaries (matching the board rendering)
    x = int(board_offset[0] + file * square_size)
    y = int(board_offset[1] + (7 - rank) * square_size)

    # Square boundaries
    x2 = int(x + square_size)
    y2 = int(y + square_size)

    # Pulsing effect
    pulse = create_pulsing_effect(1.0, frame, total_frames, pulse_range=0.3)

    # Draw multiple glow layers that perfectly align with the square
    for i in range(5, 0, -1):
        alpha = int(120 * pulse * (i / 5))  # Increased from 100 for brighter glow
        glow_color = (*color, alpha)
        offset = int(12 * i * pulse)  # Increased from 10 for more prominent glow

        # Draw thick outline that fully encompasses the square
        draw.rectangle(
            [x - offset, y - offset, x2 + offset, y2 + offset],
            outline=glow_color,
            width=6  # Increased from 3 for more visibility
        )


def create_brilliant_exaggerated_video(fen: str, moves: str, puzzle_id: str,
                                      rating: int, themes: str, output_path: str):
    """
    Create a YouTube Short with MAXIMUM visual drama and effects.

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

    # Determine whose turn it is
    player_to_move = "WHITE" if board.turn == chess.WHITE else "BLACK"

    # Generate dynamic title based on pieces on the board
    def get_dynamic_title(board_obj):
        """Generate an engaging title based on the position."""
        # Count major pieces
        white_knights = len(board_obj.pieces(chess.KNIGHT, chess.WHITE))
        black_knights = len(board_obj.pieces(chess.KNIGHT, chess.BLACK))
        white_bishops = len(board_obj.pieces(chess.BISHOP, chess.WHITE))
        black_bishops = len(board_obj.pieces(chess.BISHOP, chess.BLACK))
        white_rooks = len(board_obj.pieces(chess.ROOK, chess.WHITE))
        black_rooks = len(board_obj.pieces(chess.ROOK, chess.BLACK))
        white_queens = len(board_obj.pieces(chess.QUEEN, chess.WHITE))
        black_queens = len(board_obj.pieces(chess.QUEEN, chess.BLACK))

        # Generate title based on material
        if white_knights + black_knights >= 2 and white_bishops + black_bishops >= 2:
            return "KNIGHTS VS BISHOPS"
        elif white_queens > 0 or black_queens > 0:
            return "QUEEN ENDGAME"
        elif white_rooks + black_rooks >= 2:
            return "ROOK ENDGAME"
        elif white_bishops + black_bishops >= 2:
            return "BISHOP ENDGAME"
        elif white_knights + black_knights >= 2:
            return "KNIGHT ENDGAME"
        else:
            return "WHO WILL WIN?"

    dynamic_title = get_dynamic_title(board)

    # Get brilliant move details
    if brilliant_move:
        move_obj = chess.Move.from_uci(brilliant_move)
        from_square = move_obj.from_square
        to_square = move_obj.to_square

        # Get the piece that's moving (BEFORE the move is made)
        moving_piece = board.piece_at(from_square)
        piece_name = ""
        if moving_piece:
            piece_type = moving_piece.piece_type
            piece_names = {
                chess.PAWN: "THE PAWN",
                chess.KNIGHT: "THE KNIGHT",
                chess.BISHOP: "THE BISHOP",
                chess.ROOK: "THE ROOK",
                chess.QUEEN: "THE QUEEN",
                chess.KING: "THE KING"
            }
            piece_name = piece_names.get(piece_type, "THE PIECE")

        board.push(move_obj)
    else:
        from_square = None
        to_square = None
        piece_name = "THE PIECE"

    solution_fen = board.fen()

    # Determine if it's a sacrifice based on themes
    is_sacrifice = 'sacrifice' in themes.lower()

    # Setup temporary frame directory
    temp_dir = f"temp_frames_{puzzle_id}"
    os.makedirs(temp_dir, exist_ok=True)

    frame_num = 0

    # Phase durations
    intro_duration = 8.0  # Give viewers MORE time to think (longer countdown)
    anticipation_duration = 2.5  # Build up with glowing pieces (HINT phase)
    move_animation_duration = 1.5  # Arrow + piece movement
    explosion_duration = 1.0  # Explosion/stars on landing
    celebration_duration = 3.0  # Final celebration

    print(f"  Phase 1: Static position with countdown...")

    # PHASE 1: Static board with countdown (8 seconds)
    puzzle_img = render_chess_board(puzzle_fen, size=CHESS_BOARD_SIZE)

    for i in range(int(intro_duration * FPS)):
        canvas = Image.new('RGB', (VIDEO_WIDTH, VIDEO_HEIGHT), color='#0a0a0a')
        canvas.paste(puzzle_img, (0, BOARD_Y_OFFSET))

        draw = ImageDraw.Draw(canvas)

        # Top: Dynamic title (e.g., "KNIGHTS VS BISHOPS")
        bbox = draw.textbbox((0, 0), dynamic_title, font=fonts['title'])
        text_width = bbox[2] - bbox[0]

        add_text_with_outline(
            draw, ((VIDEO_WIDTH - text_width) // 2, 100),
            dynamic_title, fonts['title'],
            fill_color=(255, 215, 0),  # Golden text
            outline_color=(0, 0, 0),
            outline_width=4
        )

        # Countdown Timer in middle (between top and board)
        seconds_remaining = int(intro_duration - (i / FPS))
        if seconds_remaining > 0:
            countdown_text = f"{seconds_remaining}"
            bbox = draw.textbbox((0, 0), countdown_text, font=fonts['huge'])
            text_width = bbox[2] - bbox[0]

            add_text_with_outline(
                draw, ((VIDEO_WIDTH - text_width) // 2, 250),
                countdown_text, fonts['huge'],
                fill_color=(255, 100, 100),  # Red for urgency
                outline_color=(0, 0, 0),
                outline_width=5
            )

        # Below board: "Make your guess!"
        guess_text = "MAKE YOUR GUESS!"
        bbox = draw.textbbox((0, 0), guess_text, font=fonts['large'])
        text_width = bbox[2] - bbox[0]

        add_text_with_outline(
            draw, ((VIDEO_WIDTH - text_width) // 2, BOARD_Y_OFFSET + CHESS_BOARD_SIZE + 60),
            guess_text, fonts['large'],
            fill_color=(255, 255, 255),
            outline_color=(0, 0, 0),
            outline_width=4
        )

        canvas.save(f"{temp_dir}/frame_{frame_num:05d}.png")
        frame_num += 1

    print(f"  Phase 2: Building anticipation with glowing piece...")

    # PHASE 2: Anticipation with glowing moving piece (2.5 seconds)
    for i in range(int(anticipation_duration * FPS)):
        canvas = Image.new('RGB', (VIDEO_WIDTH, VIDEO_HEIGHT), color='#0a0a0a')

        # Base board
        board_img = puzzle_img.copy()

        # Add glow to the piece that will move
        if from_square is not None:
            overlay = Image.new('RGBA', board_img.size, (0, 0, 0, 0))
            overlay_draw = ImageDraw.Draw(overlay)

            # Pulsing glow effect
            draw_glowing_square(
                overlay_draw, from_square, (0, 0), i,
                int(anticipation_duration * FPS),
                color=(255, 215, 0) if not is_sacrifice else (255, 50, 50)
            )

            board_img = Image.alpha_composite(board_img.convert('RGBA'), overlay).convert('RGB')

        canvas.paste(board_img, (0, BOARD_Y_OFFSET))

        draw = ImageDraw.Draw(canvas)

        # Suspense text
        suspense_text = "Something BRILLIANT..." if not is_sacrifice else "A SACRIFICE?!"
        bbox = draw.textbbox((0, 0), suspense_text, font=fonts['large'])
        text_width = bbox[2] - bbox[0]

        add_text_with_outline(
            draw, ((VIDEO_WIDTH - text_width) // 2, 200),
            suspense_text, fonts['large'],
            fill_color=(255, 255, 100),
            outline_color=(0, 0, 0),
            outline_width=3
        )

        canvas.save(f"{temp_dir}/frame_{frame_num:05d}.png")
        frame_num += 1

    print(f"  Phase 3: Animating the move with arrow...")

    # PHASE 3: Move animation with arrow (1.5 seconds)
    for i in range(int(move_animation_duration * FPS)):
        canvas = Image.new('RGB', (VIDEO_WIDTH, VIDEO_HEIGHT), color='#0a0a0a')

        board_img = puzzle_img.copy()

        # Draw arrow showing the move
        if from_square is not None and to_square is not None:
            overlay = Image.new('RGBA', board_img.size, (0, 0, 0, 0))
            overlay_draw = ImageDraw.Draw(overlay)

            # Get square centers (perfectly centered in each square)
            from_center = get_square_center(from_square, CHESS_BOARD_SIZE)
            to_center = get_square_center(to_square, CHESS_BOARD_SIZE)

            # Animate arrow drawing
            progress = i / (move_animation_duration * FPS)

            # Interpolate arrow endpoint
            current_x = from_center[0] + (to_center[0] - from_center[0]) * progress
            current_y = from_center[1] + (to_center[1] - from_center[1]) * progress

            draw_arrow(
                overlay_draw, from_center, (int(current_x), int(current_y)),
                color=(255, 50, 50) if is_sacrifice else (255, 215, 0),
                width=40,  # Increased from 25 for better visibility
                arrow_size=70  # Increased from 50 for clearer direction
            )

            board_img = Image.alpha_composite(board_img.convert('RGBA'), overlay).convert('RGB')

        canvas.paste(board_img, (0, BOARD_Y_OFFSET))

        draw = ImageDraw.Draw(canvas)

        # GOTHAMCHESS-STYLE piece-specific text!
        if is_sacrifice:
            # Different text based on piece type
            if "ROOK" in piece_name:
                move_text = "THE ROOOOK!"
            elif "QUEEN" in piece_name:
                move_text = "QUEEN SACRIFICE!"
            elif "KNIGHT" in piece_name:
                move_text = "THE KNIGHT!"
            elif "BISHOP" in piece_name:
                move_text = "BISHOP SACRIFICE!"
            else:
                move_text = f"{piece_name}!!!"
        else:
            move_text = f"{brilliant_move.upper()}!"

        bbox = draw.textbbox((0, 0), move_text, font=fonts['huge'])
        text_width = bbox[2] - bbox[0]

        add_text_with_outline(
            draw, ((VIDEO_WIDTH - text_width) // 2, 160),
            move_text, fonts['huge'],
            fill_color=(255, 50, 50) if is_sacrifice else (255, 215, 0),
            outline_color=(0, 0, 0),
            outline_width=5
        )

        canvas.save(f"{temp_dir}/frame_{frame_num:05d}.png")
        frame_num += 1

    print(f"  Phase 4: MASSIVE EXPLOSION on target square...")

    # PHASE 4: MASSIVE Explosion with screen shake and flash! (1 second)
    solution_img = render_chess_board(solution_fen, move=brilliant_move, size=CHESS_BOARD_SIZE)

    for i in range(int(explosion_duration * FPS)):
        canvas = Image.new('RGB', (VIDEO_WIDTH, VIDEO_HEIGHT), color='#0a0a0a')

        board_img = solution_img.copy()

        # Add MASSIVE explosion effects
        if to_square is not None:
            overlay = Image.new('RGBA', board_img.size, (0, 0, 0, 0))
            overlay_draw = ImageDraw.Draw(overlay)

            to_center = get_square_center(to_square, CHESS_BOARD_SIZE, (0, 0))
            progress = i / (explosion_duration * FPS)

            # MASSIVE EXPLOSION at destination square (30+ particles!)
            explosion_color = (255, 100, 0) if is_sacrifice else (255, 215, 0)
            secondary_color = (255, 0, 0) if is_sacrifice else (255, 255, 100)

            draw_massive_explosion(
                overlay_draw, to_center, i, int(explosion_duration * FPS),
                num_particles=40,  # WAY more particles!
                max_distance=180,
                color=explosion_color,
                secondary_color=secondary_color
            )

            # Add traditional stars for extra effect
            num_stars = 12
            for star_idx in range(num_stars):
                angle = (2 * math.pi * star_idx) / num_stars
                distance = 100 * progress
                star_x = to_center[0] + int(distance * math.cos(angle))
                star_y = to_center[1] + int(distance * math.sin(angle))
                star_size = int(50 * (1 - progress))

                if star_size > 5:
                    draw_star(
                        overlay_draw, (star_x, star_y),
                        size=star_size,
                        color=(255, 215, 0) if not is_sacrifice else (255, 100, 0)
                    )

            # SACRIFICE: Additional explosion at origin!
            if is_sacrifice and from_square is not None:
                from_center = get_square_center(from_square, CHESS_BOARD_SIZE, (0, 0))

                draw_massive_explosion(
                    overlay_draw, from_center, i, int(explosion_duration * FPS),
                    num_particles=30,
                    max_distance=140,
                    color=(255, 0, 0),
                    secondary_color=(255, 100, 50)
                )

            board_img = Image.alpha_composite(board_img.convert('RGBA'), overlay).convert('RGB')

        canvas.paste(board_img, (0, BOARD_Y_OFFSET))

        # SCREEN SHAKE for first half of explosion!
        if i < (explosion_duration * FPS) // 2:
            shake_intensity = 20 if is_sacrifice else 12
            canvas = apply_screen_shake(canvas, intensity=shake_intensity)

        # FLASH EFFECT at the very beginning
        if i < 3:
            flash_color = (255, 50, 50) if is_sacrifice else (255, 255, 255)
            flash_intensity = 0.7 - (i * 0.2)  # Fade out quickly
            canvas = add_flash_overlay(canvas, color=flash_color, intensity=flash_intensity)

        draw = ImageDraw.Draw(canvas)

        # Impact text - piece-specific!
        if is_sacrifice:
            if "ROOK" in piece_name:
                impact_text = "BOOOOOM!"
            elif "QUEEN" in piece_name:
                impact_text = "UNBELIEVABLE!"
            else:
                impact_text = "BOOM!"
        else:
            impact_text = "BRILLIANT!"

        bbox = draw.textbbox((0, 0), impact_text, font=fonts['huge'])
        text_width = bbox[2] - bbox[0]

        add_text_with_outline(
            draw, ((VIDEO_WIDTH - text_width) // 2, 140),
            impact_text, fonts['huge'],
            fill_color=(255, 50, 50) if is_sacrifice else (255, 215, 0),
            outline_color=(0, 0, 0),
            outline_width=6
        )

        canvas.save(f"{temp_dir}/frame_{frame_num:05d}.png")
        frame_num += 1

    print(f"  Phase 5: Celebration with zoom and color tint...")

    # PHASE 5: Celebration with zoom effect (3 seconds)
    for i in range(int(celebration_duration * FPS)):
        # Zoom into where the piece finishes (destination square)
        zoom_factor = 1.0 + 0.25 * (i / (celebration_duration * FPS))  # Increased zoom from 0.15 to 0.25

        if to_square is not None:
            # Get zoom center with NO offset (solution_img is just the board, not the full canvas)
            zoom_center = get_square_center(to_square, CHESS_BOARD_SIZE, (0, 0))
            board_img = create_zoom_effect(solution_img, zoom_factor, zoom_center)
        else:
            board_img = solution_img

        # Apply golden tint (red tint for sacrifices)
        tint_color = (255, 100, 100) if is_sacrifice else (255, 215, 0)
        board_img = apply_color_tint(board_img, tint_color, intensity=0.15)

        canvas = Image.new('RGB', (VIDEO_WIDTH, VIDEO_HEIGHT), color='#0a0a0a')
        canvas.paste(board_img, (0, BOARD_Y_OFFSET))

        draw = ImageDraw.Draw(canvas)

        # Victory text with pulse
        pulse = 1.0 + 0.1 * math.sin(i / FPS * math.pi * 2)

        # Simple victory message
        victory_text = "UNSTOPPABLE!"

        bbox = draw.textbbox((0, 0), victory_text, font=fonts['title'])
        text_width = bbox[2] - bbox[0]

        add_text_with_outline(
            draw, ((VIDEO_WIDTH - text_width) // 2, 150),
            victory_text, fonts['title'],
            fill_color=(144, 238, 144),
            outline_color=(0, 100, 0),
            outline_width=4
        )

        # Themes
        theme_text = themes.replace(' ', ' | ').upper()[:40]
        bbox = draw.textbbox((0, 0), theme_text, font=fonts['small'])
        text_width = bbox[2] - bbox[0]
        draw.text(
            ((VIDEO_WIDTH - text_width) // 2, BOARD_Y_OFFSET + CHESS_BOARD_SIZE + 40),
            theme_text,
            fill=(200, 200, 200),
            font=fonts['small']
        )

        canvas.save(f"{temp_dir}/frame_{frame_num:05d}.png")
        frame_num += 1

    # --- Audio and Video Rendering ---
    video_duration = intro_duration + anticipation_duration + move_animation_duration + explosion_duration + celebration_duration
    script_dir = os.path.dirname(os.path.abspath(__file__))

    print(f"  Rendering video with ffmpeg...")

    # --- Base ffmpeg command ---
    ffmpeg_cmd = [
        'ffmpeg', '-y',
        '-framerate', str(FPS),
        '-i', f'{temp_dir}/frame_%05d.png',
    ]

    # --- Prepare Audio Inputs and Filters ---
    filter_complex_parts = []
    audio_mix_inputs = ""
    audio_stream_index = 1  # 0 is video

    # 1. Main Music Track
    if MUSIC_TRACKS:
        track_index = hash(puzzle_id) % len(MUSIC_TRACKS)
        selected_track = MUSIC_TRACKS[track_index]
        audio_file = os.path.join(script_dir, selected_track["file"])
        
        if os.path.exists(audio_file):
            time_to_explosion = intro_duration + anticipation_duration + move_animation_duration
            audio_start_time = max(0, selected_track["drop_time"] - time_to_explosion)
            
            ffmpeg_cmd.extend(['-ss', str(audio_start_time), '-i', audio_file])
            filter_complex_parts.append(f"[{audio_stream_index}:a]volume=0.8[a{audio_stream_index}]")
            audio_mix_inputs += f"[a{audio_stream_index}]"
            audio_stream_index += 1
        else:
            print(f"  Warning: Music file not found: {audio_file}")

    # 2. Sound Effects
    sfx_dir = os.path.join(script_dir, "SFX")
    sfx_files = {
        "whoosh": {"file": "whoosh.wav", "time": intro_duration + anticipation_duration},
        "explosion": {"file": "explosion.wav", "time": intro_duration + anticipation_duration + move_animation_duration}
        # Sparkle sound removed - not needed
    }

    for sfx_name, sfx_info in sfx_files.items():
        sfx_path = os.path.join(sfx_dir, sfx_info["file"])
        if os.path.exists(sfx_path):
            ffmpeg_cmd.extend(['-i', sfx_path])
            delay_ms = int(sfx_info["time"] * 1000)
            filter_complex_parts.append(f"[{audio_stream_index}:a]adelay={delay_ms}|{delay_ms}[a{audio_stream_index}]")
            audio_mix_inputs += f"[a{audio_stream_index}]"
            audio_stream_index += 1
        else:
            print(f"  Warning: Sound effect not found: {sfx_path}")

    # --- Build Final Command ---
    if audio_mix_inputs:
        num_audio_inputs = audio_stream_index - 1
        filter_complex_parts.append(f"{audio_mix_inputs}amix=inputs={num_audio_inputs}:duration=first:dropout_transition=3[a]")
        
        final_filter_complex = ";".join(filter_complex_parts)

        ffmpeg_cmd.extend([
            '-filter_complex', final_filter_complex,
            '-map', '0:v',
            '-map', '[a]',
            '-c:a', 'aac',
            '-b:a', '192k',
        ])
    else:
        print("  Warning: No audio sources found. Creating video without audio.")
        ffmpeg_cmd.append('-an')

    # Add remaining video settings and output path
    ffmpeg_cmd.extend([
        '-t', str(video_duration),
        '-c:v', 'libx264',
        '-preset', 'medium',
        '-pix_fmt', 'yuv420p',
        '-crf', '23',
        output_path
    ])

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
    """Process brilliant sacrifice puzzles with MAXIMUM DRAMA."""

    script_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(script_dir, "brilliant_sacrifice_puzzles.csv")
    df = pd.read_csv(csv_path)

    print(f"\nLoaded {len(df)} brilliant sacrifice puzzles")
    print("=" * 60)

    # Create output directory
    output_dir = os.path.join(script_dir, "Shorts", "exaggerated_effects")
    os.makedirs(output_dir, exist_ok=True)

    # Process first 1 puzzle per run
    num_to_process = min(1, len(df))
    print(f"Processing {num_to_process} puzzles with EXAGGERATED EFFECTS...\n")

    for idx, row in df.head(num_to_process).iterrows():
        puzzle_id = row['PuzzleId']
        fen = row['FEN']
        moves = row['Moves']
        rating = row['Rating']
        themes = row['Themes']

        output_path = os.path.join(output_dir, f"brilliant_epic_{puzzle_id}_r{int(rating)}.mp4")

        if os.path.exists(output_path):
            print(f"[{idx + 1}/{num_to_process}] Skipping {puzzle_id} - already exists")
            continue

        print(f"[{idx + 1}/{num_to_process}] Creating EPIC video for puzzle {puzzle_id} (rating: {int(rating)})")
        print(f"  Themes: {themes}")

        try:
            create_brilliant_exaggerated_video(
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
    print(f"COMPLETE! EPIC videos saved to: {output_dir}/")
    print("\nThese videos use MAXIMUM visual effects to make brilliant")
    print("moves feel absolutely UNSTOPPABLE!")


if __name__ == "__main__":
    main()
