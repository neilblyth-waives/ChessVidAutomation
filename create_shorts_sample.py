import pandas as pd
import os
from PIL import Image, ImageDraw, ImageFont
import subprocess
import random

# Configuration for YouTube Shorts
VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
CHESS_BOARD_SIZE = 1080  # Will fill the width
FPS = 30

# Music tracks configuration - rotates evenly across all puzzles
# Adjust drop_time for each track after testing
MUSIC_TRACKS = [
    {"file": "music/All In - Everet Almond.mp3", "drop_time": 10.9},              # Track 0
    {"file": "music/Club Love - Everet Almond.mp3", "drop_time": 9.4},            # Track 1
    {"file": "music/Conspiracy Theory - Rod Kim.mp3", "drop_time": 10},           # Track 2
    {"file": "music/Drum Or Bass - Ryan Stasik.mp3", "drop_time": 23.3},          # Track 3
    {"file": "music/Glitcher - Dyalla.mp3", "drop_time": 10.4},                   # Track 4
    {"file": "music/Just Surrender - Dyalla.mp3", "drop_time": 21},               # Track 5
    {"file": "music/Only Little - Dyalla.mp3", "drop_time": 15.8},                # Track 6
    {"file": "music/Push Thru - The Grey Room _ Golden Palms.mp3", "drop_time": 43.6},  # Track 7
    {"file": "music/When You're Alone - Dyalla.mp3", "drop_time": 16},            # Track 8
    {"file": "music/Revive The Light - Ryan Stasik, Kanika Moore.mp3", "drop_time": 8.7},  # Track 9
]

def get_countdown_duration(rating):
    """
    Returns countdown duration in seconds based on puzzle rating.
    Higher rated puzzles get more time to solve.
    """
    if rating < 1400:
        return 3
    elif rating < 1600:
        return 4
    elif rating < 1800:
        return 5
    elif rating < 2000:
        return 6
    else:
        return 7

def get_difficulty_label(rating):
    """
    Returns difficulty label based on puzzle rating.
    """
    if rating < 1400:
        return "Easy"
    elif rating < 1600:
        return "Medium"
    elif rating < 1800:
        return "Hard"
    elif rating < 2000:
        return "Expert"
    else:
        return "Master"

def create_puzzle_video(initial_image_path, puzzle_image_path, solution_image_path, puzzle_id, rating, player_color, output_path, 
                       initial_duration=1, solution_duration=3):
    """
    Create a YouTube Short from a chess puzzle.
    
    Args:
        initial_image_path: Path to the initial position image (before first move)
        puzzle_image_path: Path to the puzzle position image (after first move)
        solution_image_path: Path to the solution image
        puzzle_id: ID of the puzzle
        rating: Rating of the puzzle
        player_color: Color to play ("White" or "Black")
        output_path: Where to save the video
        initial_duration: How long to show initial position (seconds) - default 1
        solution_duration: How long to show the solution (seconds) - default 3
    
    Note: Countdown duration is automatically determined by puzzle rating
    """
    
    # Get countdown duration and difficulty based on rating
    countdown_duration = get_countdown_duration(rating)
    difficulty_label = get_difficulty_label(rating)
    
    # Load images
    initial_img = Image.open(initial_image_path)
    puzzle_img = Image.open(puzzle_image_path)
    solution_img = Image.open(solution_image_path)
    
    # Calculate position to center the chess board
    board_y_offset = (VIDEO_HEIGHT - CHESS_BOARD_SIZE) // 2 + 150
    
    # Load fonts
    try:
        font_title = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 90)  # Increased from 80
        font_subtitle = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 50)
        font_countdown = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 100)  # Decreased from 120
    except:
        font_title = ImageFont.load_default()
        font_subtitle = ImageFont.load_default()
        font_countdown = ImageFont.load_default()
    
    # Save temporary frames
    temp_dir = "temp_frames"
    os.makedirs(temp_dir, exist_ok=True)
    
    frame_num = 0
    
    # 1. Generate INITIAL position frames
    canvas_initial = Image.new('RGB', (VIDEO_WIDTH, VIDEO_HEIGHT), color='#312e2b')
    canvas_initial.paste(initial_img.resize((CHESS_BOARD_SIZE, CHESS_BOARD_SIZE)), (0, board_y_offset))
    
    draw = ImageDraw.Draw(canvas_initial)
    
    # "{Difficulty}: Find Mate in 1" at the same position as stage 2
    title_text = f"{difficulty_label}: Find Mate in 1"
    bbox = draw.textbbox((0, 0), title_text, font=font_title)
    text_width = bbox[2] - bbox[0]
    draw.text(((VIDEO_WIDTH - text_width) // 2, 220), title_text, fill='white', font=font_title)
    
    # Note: No "X to play" text in initial position - only appears after first move
    
    # Add rating below the board
    text_y_below = board_y_offset + CHESS_BOARD_SIZE + 40
    rating_text = f"Rating: {int(rating)}"
    bbox = draw.textbbox((0, 0), rating_text, font=font_subtitle)
    text_width = bbox[2] - bbox[0]
    draw.text(((VIDEO_WIDTH - text_width) // 2, text_y_below), rating_text, fill='#FFD700', font=font_subtitle)
    
    for i in range(initial_duration * FPS):
        canvas_initial.save(f"{temp_dir}/frame_{frame_num:05d}.png")
        frame_num += 1
    
    # 2. Generate PUZZLE frames with COUNTDOWN
    for i in range(countdown_duration * FPS):
        canvas_countdown = Image.new('RGB', (VIDEO_WIDTH, VIDEO_HEIGHT), color='#312e2b')
        canvas_countdown.paste(puzzle_img.resize((CHESS_BOARD_SIZE, CHESS_BOARD_SIZE)), (0, board_y_offset))
        
        draw = ImageDraw.Draw(canvas_countdown)
        
        # Add text at the top
        top_y = 220  # Shifted down 150px
        
        # 1. "{Difficulty}: Find Mate in 1" at the top (bigger)
        title_text = f"{difficulty_label}: Find Mate in 1"
        bbox = draw.textbbox((0, 0), title_text, font=font_title)
        text_width = bbox[2] - bbox[0]
        draw.text(((VIDEO_WIDTH - text_width) // 2, top_y), title_text, fill='white', font=font_title)
        
        # 2. "White to play" below that
        move_text = f"{player_color} to play"
        bbox = draw.textbbox((0, 0), move_text, font=font_subtitle)
        text_width = bbox[2] - bbox[0]
        draw.text(((VIDEO_WIDTH - text_width) // 2, top_y + 110), move_text, fill='white', font=font_subtitle)
        
        # 3. "Solution in X" countdown below that (smaller, lower)
        countdown_num = countdown_duration - (i // FPS)
        if countdown_num > 0:
            countdown_text = f"Solution in {countdown_num}"
            bbox = draw.textbbox((0, 0), countdown_text, font=font_countdown)
            text_width = bbox[2] - bbox[0]
            draw.text(((VIDEO_WIDTH - text_width) // 2, top_y + 200), 
                     countdown_text, fill='#FF6B6B', font=font_countdown)
        
        # Add rating below the board
        text_y_below = board_y_offset + CHESS_BOARD_SIZE + 40
        rating_text = f"Rating: {int(rating)}"
        bbox = draw.textbbox((0, 0), rating_text, font=font_subtitle)
        text_width = bbox[2] - bbox[0]
        draw.text(((VIDEO_WIDTH - text_width) // 2, text_y_below), rating_text, fill='#FFD700', font=font_subtitle)
        
        canvas_countdown.save(f"{temp_dir}/frame_{frame_num:05d}.png")
        frame_num += 1
    
    # 3. Generate SOLUTION frames
    canvas_solution = Image.new('RGB', (VIDEO_WIDTH, VIDEO_HEIGHT), color='#312e2b')
    canvas_solution.paste(solution_img.resize((CHESS_BOARD_SIZE, CHESS_BOARD_SIZE)), (0, board_y_offset))
    
    draw_sol = ImageDraw.Draw(canvas_solution)
    
    # "Solution!" centered between top and chess board
    text = "Solution!"
    bbox = draw_sol.textbbox((0, 0), text, font=font_countdown)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    # Center vertically in the space above the board
    solution_y = (board_y_offset - text_height) // 2
    draw_sol.text(((VIDEO_WIDTH - text_width) // 2, solution_y), text, fill='#90EE90', font=font_countdown)
    
    # Add rating below the board
    text_y_below = board_y_offset + CHESS_BOARD_SIZE + 40
    rating_text = f"Rating: {int(rating)}"
    bbox = draw_sol.textbbox((0, 0), rating_text, font=font_subtitle)
    text_width = bbox[2] - bbox[0]
    draw_sol.text(((VIDEO_WIDTH - text_width) // 2, text_y_below), rating_text, fill='#FFD700', font=font_subtitle)
    
    for i in range(solution_duration * FPS):
        canvas_solution.save(f"{temp_dir}/frame_{frame_num:05d}.png")
        frame_num += 1
    
    # Select music track based on puzzle ID (ensures even distribution)
    track_index = puzzle_id % len(MUSIC_TRACKS)
    selected_track = MUSIC_TRACKS[track_index]
    audio_file = selected_track["file"]
    drop_time = selected_track["drop_time"]
    
    # Calculate audio start time so drop hits at solution phase
    time_to_solution = initial_duration + countdown_duration
    audio_start_time = drop_time - time_to_solution
    video_duration = initial_duration + countdown_duration + solution_duration
    
    # Use ffmpeg to create video from frames with audio
    ffmpeg_cmd = [
        'ffmpeg',
        '-y',  # Overwrite output file
        '-framerate', str(FPS),
        '-i', f'{temp_dir}/frame_%05d.png',
        '-ss', str(audio_start_time),  # Start audio at calculated time
        '-i', audio_file,
        '-t', str(video_duration),  # Trim to video duration
        '-c:v', 'libx264',
        '-c:a', 'aac',
        '-b:a', '128k',
        '-preset', 'medium',
        '-pix_fmt', 'yuv420p',
        '-crf', '23',
        '-shortest',  # End when shortest input ends
        output_path
    ]
    
    result = subprocess.run(ffmpeg_cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"FFmpeg error: {result.stderr}")
        raise Exception("FFmpeg failed to create video")
    
    # Clean up temporary files
    for file in os.listdir(temp_dir):
        os.remove(os.path.join(temp_dir, file))
    os.rmdir(temp_dir)
    
    print(f"✓ Created video: {output_path}")


def main():
    """Generate YouTube Short videos - SAMPLE MODE: 2 per category."""
    
    # === SAMPLE MODE CONFIGURATION ===
    VIDEOS_PER_CATEGORY = 2  # Create 2 videos from each category for testing
    VIDEOS_PER_CATEGORY = 20  # Create 20 videos from each category for testing
    # ===================================
    
    # Load the selected puzzles
    df = pd.read_csv("mate_in_1_selected.csv", index_col=0)
    print(f"Loaded {len(df):,} puzzles\n")
    print(f"⚠️  SAMPLE MODE: Creating {VIDEOS_PER_CATEGORY} videos per category (10 total)\n")
    
    # Create output directory for videos
    output_dir = "youtube_shorts"
    os.makedirs(output_dir, exist_ok=True)
    print(f"Output directory: {output_dir}/\n")
    
    base_dir = "mate_in_1_images_filtered"
    
    # Counters for tracking progress
    total_puzzles = len(df)
    videos_created = 0
    videos_skipped = 0
    errors = 0
    category_video_counts = {}  # Track how many videos created per category
    
    print(f"Starting video generation for {total_puzzles} puzzles...")
    print("=" * 60)
    
    # Process all puzzles
    for idx, (puzzle_index, puzzle) in enumerate(df.iterrows(), 1):
        category = puzzle['category_label']
        rating = puzzle['Rating']
        
        # Initialize category counter if needed
        if category not in category_video_counts:
            category_video_counts[category] = 0
        
        # Skip if we've already created enough videos for this category
        if category_video_counts[category] >= VIDEOS_PER_CATEGORY:
            continue
        
        # Extract player color from FEN
        fen = puzzle['FEN']
        fen_parts = fen.split()
        fen_turn = fen_parts[1] if len(fen_parts) > 1 else 'w'
        # In puzzles, the FEN shows opponent's turn, so we invert it
        player_color = "White" if fen_turn == 'b' else "Black"
        
        # Get difficulty label for filename
        difficulty_label = get_difficulty_label(rating)
        
        # Paths to images
        initial_image = f"{base_dir}/{category}/mate_{puzzle_index}_initial.png"
        puzzle_image = f"{base_dir}/{category}/mate_{puzzle_index}_first.png"
        solution_image = f"{base_dir}/{category}/mate_{puzzle_index}_solution.png"
        
        # Output video path
        output_video = f"{output_dir}/chess_puzzle_{puzzle_index}_r{int(rating)}_{difficulty_label}.mp4"
        
        # Skip if video already exists
        if os.path.exists(output_video):
            print(f"[{idx}/{total_puzzles}] Skipping puzzle #{puzzle_index} - video already exists")
            videos_skipped += 1
            continue
        
        # Check if all images exist
        if not os.path.exists(initial_image):
            print(f"[{idx}/{total_puzzles}] ✗ Skipping puzzle #{puzzle_index} - initial image not found")
            videos_skipped += 1
            continue
        if not os.path.exists(puzzle_image):
            print(f"[{idx}/{total_puzzles}] ✗ Skipping puzzle #{puzzle_index} - puzzle image not found")
            videos_skipped += 1
            continue
        if not os.path.exists(solution_image):
            print(f"[{idx}/{total_puzzles}] ✗ Skipping puzzle #{puzzle_index} - solution image not found")
            videos_skipped += 1
            continue
        
        # Get countdown duration for this puzzle's rating
        countdown_duration = get_countdown_duration(rating)
        initial_duration = 1
        solution_duration = 3
        
        # Select music track for this puzzle
        track_index = puzzle_index % len(MUSIC_TRACKS)
        track_name = MUSIC_TRACKS[track_index]["file"].split('/')[-1].split('.')[0]
        
        print(f"[{idx}/{total_puzzles}] Creating video for puzzle #{puzzle_index} (rating: {int(rating)}, {difficulty_label}, countdown: {countdown_duration}s, track: {track_name})")
        
        try:
            # Create the video
            create_puzzle_video(
                initial_image_path=initial_image,
                puzzle_image_path=puzzle_image,
                solution_image_path=solution_image,
                puzzle_id=puzzle_index,
                rating=rating,
                player_color=player_color,
                output_path=output_video,
                initial_duration=initial_duration,
                solution_duration=solution_duration
            )
            videos_created += 1
            category_video_counts[category] += 1  # Increment category counter
            
        except Exception as e:
            print(f"  ✗ Error creating video for puzzle #{puzzle_index}: {e}")
            errors += 1
            continue
    
    # Final summary
    print("\n" + "=" * 60)
    print("VIDEO GENERATION COMPLETE!")
    print("=" * 60)
    print(f"Total puzzles processed: {total_puzzles}")
    print(f"Videos created: {videos_created}")
    print(f"Videos skipped: {videos_skipped}")
    print(f"Errors: {errors}")
    
    print(f"\nVideos created per category:")
    for cat in sorted(category_video_counts.keys()):
        print(f"  {cat}: {category_video_counts[cat]}")
    
    print(f"\nAll videos saved to: {output_dir}/")
    print("\n✓ Sample videos ready for review!")
    print("  Run create_shorts.py for full batch when ready.")


if __name__ == "__main__":
    main()

