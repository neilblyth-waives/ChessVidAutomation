#!/usr/bin/env python3
"""
Generate AI prompts for YouTube content creation.

This script reads puzzle metadata and generates prompts that can be fed to AI
(ChatGPT, Claude, etc.) to create engaging YouTube titles, descriptions, and comments.

Usage:
    python generate_content_prompts.py 023Uk
    python generate_content_prompts.py --batch  # Generate for all videos
"""

import json
import os
import sys
import argparse


def load_metadata(puzzle_id: str) -> dict:
    """Load metadata JSON for a puzzle."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    metadata_path = os.path.join(script_dir, f"{puzzle_id}_metadata.json")

    if not os.path.exists(metadata_path):
        raise FileNotFoundError(f"Metadata not found: {metadata_path}")

    with open(metadata_path, 'r') as f:
        return json.load(f)


def generate_ai_prompt(metadata: dict) -> str:
    """Generate an AI prompt for content creation."""

    themes_str = ", ".join(metadata['themes'])

    prompt = f"""Generate engaging YouTube content for this chess puzzle video:

**Puzzle Details:**
- ID: {metadata['puzzle_id']}
- Rating: {metadata['rating']} ({metadata['difficulty']})
- Themes: {themes_str}
- Player to move: {metadata['player_color']}
- Brilliant move: {metadata['brilliant_move']} ({metadata['piece_moved']})
- Sacrifice: {"Yes" if metadata['is_sacrifice'] else "No"}
- Key moment: {metadata['key_moment']}
- Tactical motif: {metadata.get('tactical_motif', 'Advanced tactic')}

**What Makes It Brilliant:**
{metadata.get('why_brilliant', 'An exceptional move that turns the position completely.')}

**Video Details:**
- Format: Dramatic effects with explosions, arrows, and zoom
- Duration: {metadata['video_duration']}
- Style: High-energy, attention-grabbing visuals

**Please Generate:**

1. **Title** (under 60 characters, includes rating, engaging but not clickbait)
   - Must include: chess puzzle element, difficulty/rating hint, urgency/challenge

2. **Description** (200-300 words):
   - Opening hook (first 2 lines visible before "show more")
   - Brief explanation of the position
   - What makes this move brilliant
   - Challenge to viewers to solve before reveal
   - Call to action (like/subscribe/comment)
   - Relevant hashtags (10-15)

3. **Pinned Comment** (Solution breakdown):
   - The brilliant move in notation
   - Step-by-step explanation of why it works
   - The tactical theme/motif
   - Engagement hook (ask if they found it)

**Tone:** Exciting and educational. Make viewers feel smart for solving it, but don't spoil in title/thumbnail area.

**Target Audience:** Chess enthusiasts (1200-2000 rating) who enjoy tactical puzzles and want to improve.
"""

    return prompt


def save_prompt(puzzle_id: str, prompt: str):
    """Save the generated prompt to a text file."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_path = os.path.join(script_dir, f"{puzzle_id}_ai_prompt.txt")

    with open(output_path, 'w') as f:
        f.write(prompt)

    print(f"✓ Prompt saved to: {output_path}")


def main():
    parser = argparse.ArgumentParser(description="Generate AI prompts for YouTube content")
    parser.add_argument('puzzle_id', nargs='?', help='Puzzle ID (e.g., 023Uk)')
    parser.add_argument('--batch', action='store_true', help='Generate for all metadata files')

    args = parser.parse_args()

    if args.batch:
        # Find all metadata files
        script_dir = os.path.dirname(os.path.abspath(__file__))
        metadata_files = [f for f in os.listdir(script_dir) if f.endswith('_metadata.json')]

        if not metadata_files:
            print("No metadata files found!")
            return

        print(f"Found {len(metadata_files)} metadata files\n")

        for filename in metadata_files:
            puzzle_id = filename.replace('_metadata.json', '')
            try:
                metadata = load_metadata(puzzle_id)
                prompt = generate_ai_prompt(metadata)
                save_prompt(puzzle_id, prompt)
            except Exception as e:
                print(f"✗ Error processing {puzzle_id}: {e}")

        print(f"\n✓ Generated {len(metadata_files)} AI prompts!")

    elif args.puzzle_id:
        try:
            metadata = load_metadata(args.puzzle_id)
            prompt = generate_ai_prompt(metadata)

            # Print to console
            print("=" * 70)
            print("AI PROMPT FOR CONTENT GENERATION")
            print("=" * 70)
            print(prompt)
            print("=" * 70)

            # Save to file
            save_prompt(args.puzzle_id, prompt)

            print("\n📋 Copy the above prompt and paste into ChatGPT, Claude, or your AI of choice!")
            print("💡 The AI will generate title, description, and pinned comment for your video.")

        except FileNotFoundError as e:
            print(f"✗ Error: {e}")
            print(f"\n💡 First create metadata file: Brilliant/youtube_content/{args.puzzle_id}_metadata.json")

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
