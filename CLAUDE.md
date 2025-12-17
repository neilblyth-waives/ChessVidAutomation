# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Chess video automation system that creates YouTube Shorts from Lichess puzzle databases. The project processes chess puzzles, generates visual boards, and produces vertical videos (1080x1920) with synchronized music and countdown timers.

## Common Commands

### Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Ensure ffmpeg is available
which ffmpeg

# Ensure Stockfish is installed (for Brilliant/ analysis)
which stockfish
```

### Main Pipeline (in order)
```bash
# 1. Extract and filter mate-in-1 puzzles from Lichess database
python clean_data.py

# 2. Sample puzzles by rating category and generate images
python visualise.py

# 3a. Generate sample videos (20 per category for testing)
python create_shorts_sample.py

# 3b. Generate all videos (production)
python create_shorts.py

# 4. Check for new videos not yet uploaded
python checkfornew.py
```

### Brilliant Puzzle Analysis
```bash
cd Brilliant/

# 1. Query puzzles with specific themes (sacrifice + endgame, rating 2800+)
python generate_brilliant_shorts.py

# 2. Analyze moves with Stockfish to verify brilliance
python code.py

# 3. Generate video shorts from analyzed puzzles
python short.py
```

## Architecture

### Data Processing Pipeline

The system follows a 4-stage pipeline:

1. **Data Extraction** (`clean_data.py`)
   - Decompresses `lichess_db_puzzle.csv.zst` (995MB compressed)
   - Filters for "mateIn1" theme puzzles (~133K puzzles)
   - Outputs: `mate_in_1_all.csv`, sample images in `mate_in_1_images/`

2. **Puzzle Sampling & Image Generation** (`visualise.py`)
   - Samples 1000 puzzles from each rating category:
     - 1200-1399 (Easy)
     - 1400-1599 (Medium)
     - 1600-1799 (Hard)
     - 1800-1999 (Expert)
     - 2000+ (Master) - takes all available
   - Generates 3 images per puzzle (900x900px):
     - `mate_{id}_initial.png` - position from FEN
     - `mate_{id}_first.png` - after opponent's move (puzzle state)
     - `mate_{id}_solution.png` - after checkmate move
   - Images organized in `mate_in_1_images_filtered/{category}/`
   - Outputs: `mate_in_1_selected.csv` with category labels

3. **Video Creation** (`create_shorts.py` / `create_shorts_sample.py`)
   - Creates YouTube Shorts with 3-phase structure:
     - Phase 1: Initial position (1 second)
     - Phase 2: Puzzle + countdown (3-7 seconds, rating-dependent)
     - Phase 3: Solution reveal (3 seconds)
   - Video layout (1080x1920):
     - Top: Title text (difficulty + "Find Mate in 1")
     - Middle: Chess board (1080x1080, offset +150px)
     - Bottom: Rating display
   - Music synchronization: Tracks rotate via `puzzle_id % 10`, "drop" timed to hit solution reveal
   - Outputs: `youtube_shorts/chess_puzzle_{id}_r{rating}_{difficulty}.mp4`

4. **Upload Management** (`checkfornew.py`)
   - Compares `youtube_shorts/` folder against `Existing.csv`
   - Identifies videos not yet uploaded to YouTube

### Video Generation Details

**Rating-Based Countdown:**
- < 1400: 3 seconds (Easy)
- 1400-1599: 4 seconds (Medium)
- 1600-1799: 5 seconds (Hard)
- 1800-1999: 6 seconds (Expert)
- 2000+: 7 seconds (Master)

**Music Synchronization:**
Each track in `MUSIC_TRACKS` has a `drop_time` (when the beat drops). The audio is offset so the drop hits exactly when solution reveals:
```python
audio_start_time = drop_time - (initial_duration + countdown_duration)
```

**Frame Generation:**
- 30 FPS using PIL to generate individual PNG frames in `temp_frames/`
- ffmpeg combines frames with audio: `-c:v libx264 -c:a aac -preset medium -crf 23`
- Temporary frames deleted after video creation

### Brilliant Puzzle Subsystem

The `Brilliant/` folder contains experimental analysis for advanced puzzles:

1. **Query System** (`generate_brilliant_shorts.py`)
   - Uses DuckDB to efficiently query the full Lichess database
   - Filters by themes (e.g., sacrifice + endgame) and rating (2800+)
   - Outputs: `brilliant_sacrifice_puzzles.csv`

2. **Stockfish Validation** (`code.py`, `brilliant_code.py`)
   - Validates "brilliant" moves using Stockfish depth-14 analysis
   - Criteria: Evaluation drop ≤ 50 centipawns after move
   - Requires Stockfish at `/opt/homebrew/bin/stockfish`
   - Outputs: `puzzle_analysis_results.csv`

3. **Video Generation** (`short.py`)
   - Creates frame-by-frame videos showing move sequence
   - Uses OpenCV for video encoding (600x600px boards)
   - 2 seconds per frame

## Important Files

- `mate_in_1_selected.csv` - Source of truth for video generation (indexed by puzzle ID)
- `Existing.csv` - Tracks uploaded videos (columns: LIVE with filenames)
- `Music/` - 10 background tracks with manually-calibrated drop times
- `requirements.txt` - ffmpeg-python requires system ffmpeg installation

## Key Implementation Notes

### FEN Color Inversion
Lichess puzzle FENs show the position from opponent's perspective:
```python
fen_turn = fen.split()[1]  # 'w' or 'b'
# Invert for player's color
player_color = "White" if fen_turn == 'b' else "Black"
```

### Font Handling
Fonts default to macOS system fonts with fallback:
```python
font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", size)
```
For cross-platform use, update font paths or use `ImageFont.load_default()`.

### Video Skipping Logic
Both video generation scripts skip existing videos to allow resuming batch processing:
```python
if os.path.exists(output_video):
    print(f"Skipping - video already exists")
    continue
```

### UCI Move Notation
Moves may have `#` suffix for checkmate:
```python
move = chess.Move.from_uci(moves[0].replace("#", ""))
```

## Data Flow Summary

```
lichess_db_puzzle.csv.zst (995MB)
    ↓ clean_data.py
mate_in_1_all.csv (133K puzzles)
    ↓ visualise.py
mate_in_1_selected.csv (4000-5000 puzzles, categorized)
mate_in_1_images_filtered/{category}/*.png (12K-15K images)
    ↓ create_shorts.py
youtube_shorts/*.mp4 (1772 videos)
    ↓ checkfornew.py
[Compare with Existing.csv to find uploads]
```
