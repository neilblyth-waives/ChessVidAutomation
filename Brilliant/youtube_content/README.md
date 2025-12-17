# YouTube Content Generation Guide

This folder contains puzzle metadata and templates for generating engaging YouTube descriptions, titles, and comments using AI.

## Purpose

Each video gets a corresponding JSON file with puzzle details that can be fed to an AI (ChatGPT, Claude, etc.) to generate:
- Engaging video titles
- SEO-optimized descriptions
- Attention-grabbing comments
- Hashtag suggestions

## File Format

For each puzzle video, create a JSON file named `{puzzle_id}_metadata.json` containing:

```json
{
  "puzzle_id": "023Uk",
  "rating": 2970,
  "themes": ["crushing", "endgame", "long", "sacrifice"],
  "fen": "4r1k1/7p/pR4p1/2p5/2qrppQ1/P6P/2P2PP1/1R4K1 b - - 1 33",
  "moves": "e4e3 b6g6 g8h8 g4f5 h7g6 f5f6",
  "brilliant_move": "b6g6",
  "piece_moved": "Rook",
  "is_sacrifice": true,
  "player_color": "White",
  "video_format": "exaggerated_effects",
  "video_duration": "13s",
  "key_moment": "Rook sacrifice on g6 leading to unstoppable checkmate",
  "difficulty": "Master level (2900+)"
}
```

## AI Prompt Template

Use this template when asking AI to generate content:

```
Generate an engaging YouTube description for this chess puzzle video:

**Puzzle Details:**
- ID: {puzzle_id}
- Rating: {rating}
- Themes: {themes}
- Player to move: {player_color}
- Brilliant move: {brilliant_move}
- Key moment: {key_moment}
- Difficulty: {difficulty}

**Video Format:**
- Type: {video_format}
- Duration: {video_duration}
- Visual style: Dramatic effects with explosions, arrows, and zoom

**Requirements:**
1. Eye-catching title (under 60 characters)
2. Engaging description (150-300 words) with:
   - Hook in first line
   - Explanation of what makes this move brilliant
   - Challenge to viewers
   - Call to action
3. 10-15 relevant hashtags
4. Suggested pinned comment for engagement

**Tone:** Exciting, educational, but not clickbait. Make viewers feel smart for solving it.
```

## Example Output Format

### Title:
```
Can YOU Find This INSANE Rook Sacrifice? (Rating 2970) ♟️
```

### Description:
```
White to play. Can you spot the brilliant rook sacrifice that leads to unstoppable checkmate?

This master-level puzzle (rated 2970) features one of the most beautiful sacrifices you'll ever see. Most players would never even consider this move - but once you see it, you'll understand why it's absolutely crushing.

⏱️ Take 5 seconds to find it before the reveal!

The key is understanding how the sacrifice opens up devastating attacking lines that Black cannot defend against. Even with material down, White's position becomes completely winning.

Think you found it? Drop your answer in the comments!

Like this puzzle? Subscribe for daily chess brilliancies that will sharpen your tactical vision!

#chess #chessmove #brilliant #sacrifice #tactics #puzzle #checkmate #master #strategy #chesstok
```

### Pinned Comment:
```
🧠 SOLUTION BREAKDOWN:

The brilliant move is Rg6+!

Here's why it works:
1. Forces the King to h8 (only legal move)
2. Qf5 threatens unstoppable checkmate on f6
3. Even if Black takes the rook with hxg6, Qf6# is immediate mate!

This is what we call a "deflection sacrifice" - the rook draws the h-pawn away, opening the h-file for our queen.

Rating: 2970 (Master level) ⭐

Did you find it? Drop a 🔥 if you did!
```

## Usage Workflow

1. **After generating video:** Create metadata JSON for the puzzle
2. **Feed to AI:** Use the template above with puzzle details
3. **Copy output:** Use AI-generated title, description, and comment
4. **Upload to YouTube:** Paste into video metadata
5. **Pin comment:** Add the solution breakdown as pinned comment
6. **Track performance:** Note which styles get best engagement

## Tips for Better AI Output

- **Be specific** about the tactical theme (fork, pin, deflection, etc.)
- **Include the "why"** - what makes this move brilliant vs. just good
- **Mention difficulty** - helps set expectations and filters audience
- **Add personality** - let AI know your channel's tone/style
- **Request variations** - ask for 3 title options to A/B test

## Hashtag Strategy

**Primary (Always use):**
- #chess
- #brilliant
- #chesstok

**Secondary (Rotate based on theme):**
- #sacrifice (for sacrifice puzzles)
- #checkmate (for mating attacks)
- #endgame (for endgame puzzles)
- #tactics (for tactical shots)

**Trending (Check current trends):**
- #fyp
- #viral
- #mindblown
- #genius

## Performance Tracking

Keep notes on what works:
- Which titles get most clicks
- Which descriptions get best retention
- Which hashtags drive most views
- Which pinned comments get most engagement

Use this data to refine your AI prompts over time!
