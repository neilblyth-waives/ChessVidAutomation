# Brilliant Chess Moves - YouTube Shorts Automation

A comprehensive system for creating engaging, viral YouTube Shorts that showcase brilliant chess sacrifices and tactical masterpieces. This suite of Python scripts generates multiple formats optimized for maximum viewer retention and engagement.

## System Overview

This system includes **5 complete Python scripts**, each creating a different engagement-optimized format:

### 1. `brilliant_effects.py` - Shared Visual Effects Library
**Purpose**: Reusable visual effect functions used by all other scripts.

**Key Features**:
- Glowing highlights and borders
- Arrow animations showing move paths
- Explosion and star effects
- Text animations with outlines
- Pulsing and zoom effects
- Color tinting and vignettes
- Chess board rendering with highlighting

**Functions**:
- `add_glow_effect()` - Add glowing halos
- `draw_arrow()` - Animated move arrows
- `draw_star()` - Star burst effects
- `create_explosion_particles()` - Particle systems
- `render_chess_board()` - Highlighted board rendering
- `add_text_with_outline()` - Professional text rendering
- And 15+ more utility functions

### 2. `brilliant_with_hints.py` - Sequential Hint Reveals
**Format**: Build suspense with 2-3 contextual hints before revealing the move.

**Engagement Strategy**:
- Creates curiosity gap (viewers stay to see answer)
- Each hint appears for 1.5-2 seconds
- Hints adapt to puzzle themes (sacrifice, fork, pin, etc.)
- Builds anticipation before payoff

**Video Structure**:
- Phase 1 (1.5s): "Find the Brilliant Move!" introduction
- Phase 2 (2s): Hint 1 - Subtle clue with fade-in
- Phase 3 (2s): Hint 2 - More specific clue
- Phase 4 (2s): Hint 3 - Final clue before reveal
- Phase 5 (3s): "BRILLIANT!" - The move reveal with celebration

**Output**: `Brilliant/Shorts/hints_reveal/`

### 3. `brilliant_exaggerated.py` - Dramatic Visual Effects
**Format**: MAXIMUM drama with over-the-top visual effects.

**Engagement Strategy**:
- Makes brilliant moves feel EPIC and unmissable
- Uses every visual trick in the arsenal
- Timed to music drop for maximum impact
- Color psychology (red for sacrifice, gold for brilliance)

**Video Structure**:
- Phase 1 (1.5s): "WATCH THIS!" dramatic intro
- Phase 2 (2.5s): Pulsing glow on the piece that will move
- Phase 3 (1.5s): Animated arrow showing the move path
- Phase 4 (1s): EXPLOSION with radiating stars on target square
- Phase 5 (3s): Zoom + golden tint celebration

**Visual Effects Used**:
- Pulsing glows on pieces
- Animated arrows with thick lines
- Star burst explosions (8 stars radiating outward)
- Zoom effects on critical squares
- Color tinting (golden victory glow)
- Multiple simultaneous effects

**Output**: `Brilliant/Shorts/exaggerated_effects/`

### 4. `brilliant_multi_phase.py` - Comparison Format
**Format**: Educational comparison showing normal move vs brilliant move.

**Engagement Strategy**:
- Teaches while entertaining
- Creates "aha!" moment when brilliant move is revealed
- Relatable (shows what "most players" would do)
- Explains WHY the brilliant move wins

**Video Structure**:
- Phase 1 (1.5s): "What would YOU play?"
- Phase 2 (2.5s): Shows normal move ("Most players would play...")
- Phase 3 (1.5s): Transition - "But there's BETTER..."
- Phase 4 (2.5s): Brilliant move reveal with emphasis
- Phase 5 (3s): Explanation of why it wins (with continuation)

**Educational Value**:
- Finds realistic alternative moves (captures, checks)
- Shows both outcomes side-by-side
- Explains themes (checkmate, advantage, sacrifice payoff)
- Perfect for chess improvement content

**Output**: `Brilliant/Shorts/comparison_format/`

### 5. `brilliant_countdown_reveal.py` - Interactive Challenge
**Format**: Challenge viewers with 5-second countdown to find the move.

**Engagement Strategy**:
- Maximum interactivity and viewer participation
- Pulsing highlights on candidate pieces (keeps eyes moving)
- Dramatic countdown timer creates urgency
- Big payoff after countdown

**Video Structure**:
- Phase 1 (1.5s): "Can YOU find it?" challenge
- Phase 2 (5s): Countdown timer + pulsing piece highlights
- Phase 3 (0.5s): Dramatic pause ("...")
- Phase 4 (2.5s): Animated arrow + stars reveal
- Phase 5 (3s): Explanation of why it's brilliant

**Interactive Elements**:
- Circular countdown timer with pulse effect
- Rotating highlights on pieces that could move
- "Time's up!" dramatic pause
- Multi-stage reveal (arrow → stars → celebration)

**Output**: `Brilliant/Shorts/countdown_challenge/`

## Technical Specifications

### Video Format
- **Resolution**: 1080x1920 (9:16 vertical for Shorts/TikTok/Reels)
- **Frame Rate**: 30 FPS
- **Codec**: H.264 (libx264)
- **Audio**: AAC 128kbps
- **Quality**: CRF 23 (high quality, reasonable file size)

### Music Integration
- Automatically selects from 5+ music tracks
- Times music "drop" to hit at the critical reveal moment
- Each puzzle gets different track (based on puzzle ID hash)
- Supports custom music folder path

### Dependencies
```
pandas
python-chess
cairocffi
Pillow
cairosvg
opencv-python
ffmpeg-python
```

## Installation & Setup

### 1. Install Dependencies
```bash
# Activate your virtual environment
source venv/bin/activate  # or: venv\Scripts\activate on Windows

# Install required packages
pip install pandas python-chess cairocffi Pillow cairosvg opencv-python ffmpeg-python
```

### 2. Verify File Structure
```
ChessVidAutomation/
├── Brilliant/
│   ├── brilliant_effects.py           # Shared effects library
│   ├── brilliant_with_hints.py        # Hints format
│   ├── brilliant_exaggerated.py       # Visual effects format
│   ├── brilliant_multi_phase.py       # Comparison format
│   ├── brilliant_countdown_reveal.py  # Countdown format
│   ├── brilliant_sacrifice_puzzles.csv # Puzzle database
│   └── Shorts/                         # Output videos (auto-created)
│       ├── hints_reveal/
│       ├── exaggerated_effects/
│       ├── comparison_format/
│       └── countdown_challenge/
└── Music/                              # Music tracks
    ├── All In - Everet Almond.mp3
    ├── Club Love - Everet Almond.mp3
    └── ... (more tracks)
```

### 3. Verify Puzzle Data
The system uses `brilliant_sacrifice_puzzles.csv` with these columns:
- `PuzzleId` - Unique identifier
- `FEN` - Starting position
- `Moves` - UCI move sequence
- `Rating` - Difficulty (2800-3100 for brilliant moves)
- `Themes` - Tags like "sacrifice", "endgame", "crushing"

## Usage

### Run Individual Scripts

**Generate hint-based videos:**
```bash
cd /Users/neilblyth/Documents/ChessVidAutomation
python Brilliant/brilliant_with_hints.py
```

**Generate exaggerated effects videos:**
```bash
python Brilliant/brilliant_exaggerated.py
```

**Generate comparison format videos:**
```bash
python Brilliant/brilliant_multi_phase.py
```

**Generate countdown challenge videos:**
```bash
python Brilliant/brilliant_countdown_reveal.py
```

### Batch Processing
Each script processes the first 10 puzzles by default. Modify the line:
```python
num_to_process = min(10, len(df))
```
to process more puzzles.

### Output
Videos are saved to format-specific directories:
- `Brilliant/Shorts/hints_reveal/brilliant_hints_[PUZZLE_ID]_r[RATING].mp4`
- `Brilliant/Shorts/exaggerated_effects/brilliant_epic_[PUZZLE_ID]_r[RATING].mp4`
- `Brilliant/Shorts/comparison_format/brilliant_compare_[PUZZLE_ID]_r[RATING].mp4`
- `Brilliant/Shorts/countdown_challenge/brilliant_countdown_[PUZZLE_ID]_r[RATING].mp4`

## Customization Guide

### Adjust Video Timing
In each script, modify the phase durations:
```python
intro_duration = 1.5        # Seconds for introduction
hint1_duration = 2.0        # Seconds for first hint
solution_duration = 3.0     # Seconds showing solution
```

### Customize Visual Effects
Edit `brilliant_effects.py` to adjust:
- Glow intensity: `intensity` parameter (0-1)
- Arrow colors: `color` tuple (R, G, B)
- Star sizes: `size` parameter
- Pulse speed: `pulse_range` parameter

### Change Text and Fonts
Modify text in each script:
```python
title = "YOUR CUSTOM TEXT HERE"
fonts['title']  # 90pt
fonts['large']  # 80pt
fonts['medium'] # 50pt
```

### Customize Hints
Edit `generate_hints_for_puzzle()` in `brilliant_with_hints.py`:
```python
hint_sets.append([
    "Your custom hint 1...",
    "Your custom hint 2...",
    "Your custom hint 3!"
])
```

### Music Synchronization
Fine-tune music drop timing:
```python
MUSIC_TRACKS = [
    {"file": "path/to/track.mp3", "drop_time": 10.5},  # Seconds to drop
]
```

## Engagement Psychology & Best Practices

### Why These Formats Work

**1. Hints Format**
- **Curiosity Gap**: Viewers stay to see if hints lead to answer
- **Progressive Disclosure**: Information revealed gradually
- **Satisfaction**: "Aha!" moment when revealed

**2. Exaggerated Format**
- **Visual Novelty**: Eye-catching effects prevent scrolling
- **Dopamine Triggers**: Explosions and stars = reward
- **Spectacle**: Makes chess feel action-packed

**3. Comparison Format**
- **Relatability**: "I would have played that too!"
- **Learning**: Educational value keeps viewers engaged
- **Status**: "Now I know the brilliant move"

**4. Countdown Format**
- **Urgency**: Timer creates time pressure
- **Participation**: Viewers actively try to solve
- **Challenge**: Appeals to competitive nature
- **Payoff**: Big reveal after engagement

### Optimization Tips

**For Maximum Retention:**
- First 0.5 seconds must grab attention (big text, bright colors)
- Change visual element every 2-3 seconds
- Time music drop to critical moment
- End with satisfying payoff

**For Viral Potential:**
- Use exaggerated format for TikTok/Reels (visual-first)
- Use countdown format for YouTube Shorts (engagement metrics)
- Use comparison format for educational channels
- Use hints format for mystery/puzzle audiences

**For Batch Content Creation:**
- Run all 4 scripts on same puzzle set = 4x content from same data
- A/B test formats to see what resonates
- Analyze which themes work best with which formats

## Troubleshooting

### Common Issues

**"FFmpeg error" when rendering:**
- Ensure ffmpeg is installed: `ffmpeg -version`
- Check music file paths are correct
- Verify temp_frames directory has write permissions

**"Module not found: brilliant_effects":**
- Scripts must be run from project root directory
- Check sys.path.append() points to correct directory

**Board doesn't render:**
- Verify python-chess is installed
- Check FEN string is valid
- Ensure cairosvg dependencies are installed

**Music doesn't sync:**
- Adjust `drop_time` in MUSIC_TRACKS
- Test with different audio start times
- Verify audio file duration is sufficient

### Performance Notes

**Rendering Speed:**
- Each video takes ~30-60 seconds to render
- Adjust preset ('ultrafast', 'fast', 'medium', 'slow') for speed/quality tradeoff
- Lower FPS (24 instead of 30) for faster rendering

**Memory Usage:**
- Each frame uses ~3MB of memory
- Scripts clean up temp files automatically
- If running batch jobs, process in smaller chunks

## Content Strategy

### Upload Schedule Recommendations

**Daily Shorts Strategy:**
- Monday: Countdown challenge (engagement)
- Tuesday: Hints reveal (retention)
- Wednesday: Exaggerated effects (viral potential)
- Thursday: Comparison format (educational)
- Friday: Mix of best performers
- Weekend: Community favorites/requests

### Hashtag Strategy
```
#chess #chessmaster #brilliant #chessmove #sacrifice
#chesstok #chessshorts #chessgenius #tactical
#chessstrategy #brilliantmove #chesssacrifice
```

### Title Templates
- "Can you find this BRILLIANT move? ♟️ #chess"
- "99% of players miss this 🤯 #chesstok"
- "The most INSANE chess sacrifice 💥 #brilliant"
- "vs [Rating] difficulty - can YOU solve it? 🧩"
- "Watch THIS before you play chess 😱 #strategy"

## Advanced Usage

### Creating Custom Effects

Add to `brilliant_effects.py`:
```python
def my_custom_effect(draw, position, intensity):
    """Your custom visual effect."""
    # Your implementation here
    pass
```

Then import and use in your scripts:
```python
from brilliant_effects import my_custom_effect

my_custom_effect(draw, (x, y), 0.8)
```

### Integrating New Music

1. Add music file to `Music/` directory
2. Find the "drop" timestamp (best moment)
3. Add to MUSIC_TRACKS:
```python
{"file": "../Music/new_track.mp3", "drop_time": 12.3}
```

### Filtering Puzzles by Theme

Modify main() to filter specific themes:
```python
# Only process sacrifice puzzles
df = df[df['Themes'].str.contains('sacrifice', case=False)]

# Only high-rated puzzles
df = df[df['Rating'] >= 2900]

# Specific theme combinations
df = df[df['Themes'].str.contains('sacrifice.*endgame|endgame.*sacrifice', case=False)]
```

## Performance Metrics to Track

When uploading to YouTube/TikTok, monitor:
- **Average View Duration**: Target >70% for Shorts
- **Likes/Views Ratio**: Aim for >5%
- **Shares**: Indicator of viral potential
- **Comments**: Engagement quality metric

Best performing formats typically:
- Countdown: Highest engagement (comments, challenges)
- Exaggerated: Highest shares (visual spectacle)
- Comparison: Highest watch time (educational value)
- Hints: Highest retention (curiosity gap)

## Credits & License

Built with:
- python-chess for chess logic
- Pillow for image manipulation
- ffmpeg for video encoding
- cairosvg for SVG rendering

Puzzle data from Lichess Database (CC0 License)

---

## Quick Start

```bash
# 1. Navigate to project
cd /Users/neilblyth/Documents/ChessVidAutomation

# 2. Activate environment
source venv/bin/activate

# 3. Run your first format
python Brilliant/brilliant_countdown_reveal.py

# 4. Check output
ls Brilliant/Shorts/countdown_challenge/

# 5. Upload to YouTube Shorts and watch the views roll in! 🚀
```

**Remember**: Each format serves a different purpose. Test all four, analyze performance, and double down on what works for YOUR audience!
