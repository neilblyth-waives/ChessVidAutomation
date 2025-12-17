# Stockfish-Driven Chess Games

This folder contains code for generating interesting chess scenarios where **Stockfish plays both sides** with best moves.

## Concept

Instead of puzzles, create engaging scenarios like:
- All Knights vs All Bishops
- Queen vs Multiple Rooks
- Pawn races
- Minor piece endgames

Stockfish calculates the best move for **both players** at depth 18, creating high-quality instructional games.

## Test Results (10 Scenarios)

### ✅ Successful Games (8/10)

1. **All Knights vs All Bishops** - 50 moves
   - Bishops held a consistent +2 pawn advantage
   - Complex strategic battle

2. **Rook Endgame Fortress** - 1 move (Checkmate!)
   - White's rook delivered immediate mate
   - Great for "can you spot it?" content

3. **Bishop vs Knight Endgame** - 50 moves
   - Near-equal evaluation throughout
   - Classic minor piece battle

4. **All Pawns Race** - 45 moves
   - Pure pawn endgame
   - Instructive promotion tactics

5. **Four Knights Dance** - 46 moves (Insufficient Material)
   - Knights traded down to draw
   - Shows knight endgame principles

6. **Bishops of Opposite Colors** - 50 moves
   - Classic drawing tendency
   - Demonstrates opposite-colored bishop draws

7. **Doubled Rooks vs Queen** - 13 moves (Checkmate)
   - Rooks coordinated for decisive attack
   - Exciting tactical finish

8. **Minor Piece Chaos** - 50 moves
   - Mixed pieces creating complex play
   - Balanced throughout

### ❌ Failed Tests (2/10)

- **Queen Hunt** - Invalid FEN format (too many pieces per rank)
- **Queen vs Two Rooks** - Engine crash (position may be illegal)

## Data Format

Each game is saved to `stockfish_games_results.json` with:

```json
{
  "position_name": "All Knights vs All Bishops",
  "starting_fen": "rnnnknnr/pppppppp/8/8/8/8/PPPPPPPP/BBBBKBBB w - - 0 1",
  "moves": [
    {
      "move_num": 1,
      "san": "b4",           // Human-readable notation
      "uci": "b2b4",         // For video generation
      "eval": 1.75,          // Stockfish evaluation (pawns)
      "turn": "White"
    }
  ],
  "result": "Max Moves Reached",
  "total_moves": 50
}
```

## Next Steps

This data can be used to generate YouTube Shorts showing:
- Move-by-move progression with Stockfish's best play
- Evaluation bar showing advantage
- Commentary on key moves
- Educational content about material imbalances

## Configuration

- **Stockfish Path**: `/opt/homebrew/bin/stockfish`
- **Analysis Depth**: 18 (very strong play)
- **Max Moves**: 50 per game (prevents infinite games)

## Usage

```bash
cd StockfishGames
source ../venv/bin/activate
python test_stockfish_games.py
```
