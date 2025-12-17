# Asymmetric Armies Chess Project

## Overview
This project analyzes and visualizes asymmetric chess variants where each side has completely different piece sets. The first variant implemented is **Knights vs Bishops** - exploring the classic tactical debate at an extreme scale.

## Project Components

### 1. Concept Documentation
**File:** `asymmetric_armies.md`

Defines the asymmetric armies concept with the Knights vs Bishops variant:
- **White:** 1 King + 15 Knights
- **Black:** 1 King + 15 Bishops
- **Starting FEN:** `bbbbkbbb/bbbbbbbb/8/8/8/8/NNNNNNNN/NNNNKNNN w - - 0 1`

### 2. Position Analysis
**File:** `analyze_asymmetric.py`

Quick Stockfish analysis tool for evaluating asymmetric positions:
- Analyzes positions for 5 seconds each using Stockfish
- Outputs best move, evaluation, and depth
- **Result:** Bishops have ~11 pawn advantage (+1168 centipawns)

**Usage:**
```bash
python3 analyze_asymmetric.py
```

### 3. Full Game Simulation
**File:** `play_full_game.py`

Plays out complete game with Stockfish making all moves:
- 5 seconds of analysis per move
- Tracks all moves, evaluations, and FENs
- Saves game data in JSON and PGN formats
- **Result:** Black (Bishops) wins by checkmate in 58 moves

**Outputs:**
- `game_knights_vs_bishops.json` - Complete move-by-move data
- `game_knights_vs_bishops.pgn` - Standard chess notation

**Usage:**
```bash
python3 play_full_game.py
```

### 4. Video Generation
**File:** `create_game_video_enhanced.py`

Creates YouTube Shorts format video (1080x1920) of the complete game:

#### Video Structure
- **Intro (5 seconds)**
  - "WHO WILL WIN?" countdown
  - Shows Knights vs Bishops matchup
  - Board preview with 5-4-3-2-1 countdown
  - "MAKE YOUR GUESS!" call-to-action

- **Gameplay (~9.4 seconds)**
  - Starting position: 0.1s
  - Moves 1-53: 5.3s (0.1s per move, normal speed)
  - Moves 54-58: 4.0s (0.8s per move, slow-motion finale)

- **Ending (3.5 seconds)**
  - Checkmate pause: 0.5s (board visible)
  - Victory overlay: 3.0s
    - "CHECKMATE!!" (gold)
    - "BISHOPS WIN!!!!" (green)
    - "Follow for more!" (gold)

**Total Duration:** ~17.9 seconds

#### Technical Features
- **Music:** "Pawn" by The Grey Room & Golden Palms (looped)
- **Frame Rate:** 10 FPS
- **Board Position:** y=520 (locked throughout - no shifting)
- **Clean Frame Management:** Deletes old frames before generation
- **Victory Overlay:** Semi-transparent dark overlay with text

**Usage:**
```bash
python3 create_game_video_enhanced.py
```

**Output:**
- `knights_vs_bishops_EPIC.mp4` - Final video
- `game_frames/` - Individual PNG frames (auto-cleaned between runs)

## Game Results

### Final Analysis
- **Winner:** Black (Bishops)
- **Result:** Checkmate in 58 moves
- **Evaluation Trajectory:**
  - Opening: -1168 cp (Bishops advantage)
  - Midgame: ~-850 cp (Bishops maintain dominance)
  - Endgame: Forced mate detected at move 42 (#-18)
  - Checkmate: Move 58

### Key Insights
The Bishops completely dominate Knights in this asymmetric setup:
1. **Range Advantage:** Bishops control long diagonals from back rank
2. **Coordination:** 16 bishops can coordinate squares simultaneously
3. **Mobility:** Knights struggle with short-range, slow movement
4. **Final Position:** White king trapped on c1, mated by coordinated bishops

## Video Layout Specifications

### Vertical Positioning (1080x1920)
```
y=150-360:  Title and info section
y=520:      Chess board (1080x1080)
y=1660:     Evaluation display
y=1680+:    Countdown/Victory text
```

### Frame Timing
- **Intro countdown:** 1 second per number (5, 4, 3, 2, 1)
- **Normal moves:** 0.1 seconds each
- **Slow-mo (last 5):** 0.8 seconds each
- **Checkmate pause:** 0.5 seconds
- **Victory display:** 3.0 seconds

### Color Scheme
- **Knights:** Red (#ff6b6b)
- **Bishops:** Green (#51cf66)
- **Highlights:** Gold (#FFD700)
- **Background:** Dark gray (#1a1a1a)
- **Victory overlay:** Semi-transparent black (alpha=120)

## Future Expansions

Potential asymmetric army variants to explore:
- **Queens vs Rooks** - Material vs mobility
- **Bishops vs Knights** (reversed colors)
- **Pawns vs Pieces** - Overwhelming numbers vs power
- **Mixed Armies** - Custom piece combinations

## Files Generated

### Analysis Files
- `asymmetric_armies.md` - Variant documentation
- `game_knights_vs_bishops.json` - Complete game data (58 moves)
- `game_knights_vs_bishops.pgn` - PGN format for chess viewers

### Video Files
- `knights_vs_bishops_EPIC.mp4` - Final YouTube Short
- `game_frames/` - Temporary frame storage (189+ frames)

### Source Code
- `analyze_asymmetric.py` - Position analyzer
- `play_full_game.py` - Game simulator
- `create_game_video_enhanced.py` - Video generator

## Requirements

### System Dependencies
- **Stockfish:** `/opt/homebrew/bin/stockfish`
- **FFmpeg:** For video encoding
- **Cairo:** For SVG to PNG conversion

### Python Packages
```bash
pip install chess
pip install python-chess
pip install cairosvg
pip install pillow
```

## Project Evolution

### Version History
1. **Initial Concept** - Defined Knights vs Bishops variant
2. **Position Analysis** - 5-second Stockfish evaluation
3. **Game Simulation** - Full 58-move game with JSON/PGN output
4. **Video Generation** - YouTube Shorts format
5. **Enhanced Video** - Added intro countdown, slow-mo, music
6. **Final Polish** - Victory overlay, follow CTA, frame cleanup

### Key Challenges Solved
- **Board Positioning:** Locked at y=520 throughout video
- **Frame Sequencing:** FFmpeg reading old frames - solved with cleanup
- **Victory Overlay:** Board shift issue - solved by using exact frame copy
- **Music Looping:** Audio shorter than video - solved with `-stream_loop -1`
- **Smooth Transitions:** Board stays stationary during overlay

## Conclusion

The Knights vs Bishops asymmetric army demonstrates a decisive advantage for Bishops in this extreme variant. The video format makes this complex 58-move game accessible and engaging for YouTube Shorts audiences, with dramatic slow-motion finale and clear call-to-action.

**Bishops win decisively - proving that range and coordination triumph over tactical knights when numbers are equal.**
