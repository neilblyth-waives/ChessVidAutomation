# Quick Start: Generate YouTube Content

## Step 1: Create Metadata for Your Video

After generating a video with `brilliant_exaggerated.py`, create a metadata file:

```bash
# Copy the example and edit for your puzzle
cp 023Uk_metadata.json YOUR_PUZZLE_ID_metadata.json
```

Edit the JSON with your puzzle details (rating, moves, themes, etc.)

## Step 2: Generate AI Prompt

Run the script to generate a prompt for AI:

```bash
python3 generate_content_prompts.py YOUR_PUZZLE_ID
```

This outputs a prompt to your terminal AND saves it to a `.txt` file.

## Step 3: Feed to AI

Copy the prompt and paste into:
- **ChatGPT** (GPT-4 recommended)
- **Claude** (Sonnet or Opus)
- **Any AI** that can generate creative content

Example prompt you'll get:

```
Generate engaging YouTube content for this chess puzzle video:

**Puzzle Details:**
- ID: 023Uk
- Rating: 2970 (Master level 2900+)
- Themes: crushing, endgame, long, sacrifice
- Player to move: White
- Brilliant move: Rg6+ (Rook)
- Sacrifice: Yes
...
```

## Step 4: Upload to YouTube

The AI will generate:

1. **Title**: `Can YOU Find This INSANE Rook Sacrifice? (2970) ♟️`

2. **Description**: Full 200-word engaging description with hooks and CTAs

3. **Pinned Comment**: Solution breakdown for engagement

Copy these into YouTube Studio when uploading your video!

## Batch Processing

Generate prompts for all videos at once:

```bash
python3 generate_content_prompts.py --batch
```

This creates AI prompts for every metadata file you have.

## Example Workflow

```bash
# 1. Generate video
cd /Users/neilblyth/Documents/ChessVidAutomation
python3 Brilliant/brilliant_exaggerated.py

# 2. Create metadata (you only need to do this once per puzzle)
cd Brilliant/youtube_content
nano 023Uk_metadata.json  # Edit with puzzle details

# 3. Generate AI prompt
python3 generate_content_prompts.py 023Uk

# 4. Copy prompt from terminal or from the .txt file
# 5. Paste into ChatGPT/Claude
# 6. Copy AI-generated title/description/comment
# 7. Upload video to YouTube with that content!
```

## Tips for Best Results

### Make Your Metadata Rich

The more detail you provide, the better the AI output:

```json
{
  "why_brilliant": "Most players would never sacrifice material in an endgame, but this forces Black's hand and creates an unstoppable mating attack.",
  "tactical_motif": "Deflection sacrifice - draws the h-pawn away from defense"
}
```

### Customize the Prompt Template

Edit `generate_content_prompts.py` to match your channel's style:

```python
**Tone:** Exciting and educational  # Change this!
**Target Audience:** Chess enthusiasts (1200-2000 rating)  # Change this!
```

### Track What Works

Keep notes on which AI-generated titles get the most clicks:
- "Can YOU find..." vs "Only 5% of players..."
- Including rating vs not including
- Question format vs statement format

Then refine your prompt template based on results!

## Pro Tip: Automate Even More

Want to automatically create metadata when generating videos? Add this to the end of `brilliant_exaggerated.py`:

```python
import json

# After video is created
metadata = {
    "puzzle_id": puzzle_id,
    "rating": rating,
    "themes": themes.split(),
    # ... etc
}

metadata_path = f"youtube_content/{puzzle_id}_metadata.json"
with open(metadata_path, 'w') as f:
    json.dump(metadata, f, indent=2)
```

Then your workflow becomes:
1. Generate video → metadata auto-created
2. Run prompt generator
3. Feed to AI
4. Upload!

---

**Questions?** Check the main README.md or the comments in `generate_content_prompts.py`
