"""
Test Script: Stockfish-Driven Chess Scenarios

This script creates interesting chess positions (like all knights vs all bishops)
and lets Stockfish play out the best moves for both sides, generating complete games.

Usage:
    python StockfishGames/test_stockfish_games.py
"""

import chess
import chess.engine
import json
from typing import List, Dict, Tuple

# Stockfish configuration
STOCKFISH_PATH = "/opt/homebrew/bin/stockfish"
ANALYSIS_DEPTH = 18  # Deeper analysis for quality moves
MAX_MOVES_PER_GAME = 50  # Limit game length


def create_interesting_positions() -> List[Dict]:
    """
    Create a list of interesting chess positions to test.

    Returns:
        List of position dictionaries with FEN and description
    """
    positions = [
        {
            "name": "All Knights vs All Bishops",
            "fen": "rnnnknnr/pppppppp/8/8/8/8/PPPPPPPP/BBBBKBBB w - - 0 1",
            "description": "Material imbalance: Knights vs Bishops"
        },
        {
            "name": "Queen Hunt",
            "fen": "4k3/8/8/8/3nnn2/2nQnn2/3n3/4K3 w - - 0 1",
            "description": "Queen surrounded by knights"
        },
        {
            "name": "Rook Endgame Fortress",
            "fen": "6k1/5ppp/8/8/8/8/5PPP/R5K1 w - - 0 1",
            "description": "Classic rook endgame"
        },
        {
            "name": "Bishop vs Knight Endgame",
            "fen": "6k1/5ppp/8/3B4/8/8/3n1PPP/6K1 w - - 0 1",
            "description": "Bishop vs Knight in endgame"
        },
        {
            "name": "All Pawns Race",
            "fen": "4k3/pppppppp/8/8/8/8/PPPPPPPP/4K3 w - - 0 1",
            "description": "Pawn race to promotion"
        },
        {
            "name": "Queen vs Two Rooks",
            "fen": "4k3/8/8/3QQ3/8/8/8/rr2K3 w - - 0 1",
            "description": "Material imbalance: Queens vs Rooks"
        },
        {
            "name": "Four Knights Dance",
            "fen": "4k3/8/8/3nn3/3NN3/8/8/4K3 w - - 0 1",
            "description": "Knights vs Knights endgame"
        },
        {
            "name": "Bishops of Opposite Colors",
            "fen": "4k3/4b3/8/8/8/8/4B3/4K3 w - - 0 1",
            "description": "Opposite colored bishops"
        },
        {
            "name": "Doubled Rooks vs Queen",
            "fen": "4k3/8/8/3RR3/8/8/3q4/4K3 w - - 0 1",
            "description": "Doubled rooks vs queen"
        },
        {
            "name": "Minor Piece Chaos",
            "fen": "4k3/8/3nb3/3BN3/8/8/8/4K3 w - - 0 1",
            "description": "Mixed minor pieces"
        }
    ]

    return positions


def play_game_with_stockfish(fen: str, max_moves: int = MAX_MOVES_PER_GAME) -> Tuple[List[str], str]:
    """
    Let Stockfish play a game from the given position.

    Args:
        fen: Starting FEN position
        max_moves: Maximum number of moves to play

    Returns:
        Tuple of (move_list, result_description)
    """
    print("  Starting Stockfish engine...")
    engine = chess.engine.SimpleEngine.popen_uci(STOCKFISH_PATH)

    board = chess.Board(fen)
    moves = []

    print(f"  Playing game (max {max_moves} moves)...")

    move_count = 0
    while not board.is_game_over() and move_count < max_moves:
        # Get best move from Stockfish
        result = engine.analyse(board, chess.engine.Limit(depth=ANALYSIS_DEPTH))
        best_move = result.get("pv")[0] if "pv" in result else None

        if best_move is None:
            break

        # Get evaluation score
        score = result["score"].relative.score(mate_score=10000)

        # Make the move
        san_move = board.san(best_move)
        moves.append({
            "move_num": move_count + 1,
            "san": san_move,
            "uci": best_move.uci(),
            "eval": score / 100.0 if score is not None else None,  # Convert to pawns
            "turn": "White" if board.turn else "Black"
        })

        board.push(best_move)
        move_count += 1

        # Print progress every 5 moves
        if move_count % 5 == 0:
            print(f"    Move {move_count}: {san_move} (eval: {score / 100.0 if score else 'N/A'})")

    # Determine result
    if board.is_checkmate():
        result = "Checkmate"
    elif board.is_stalemate():
        result = "Stalemate"
    elif board.is_insufficient_material():
        result = "Insufficient Material"
    elif board.is_fifty_moves():
        result = "Fifty Move Rule"
    elif move_count >= max_moves:
        result = "Max Moves Reached"
    else:
        result = "Game Over"

    engine.quit()
    print(f"  Game ended: {result} after {move_count} moves")

    return moves, result


def main():
    """Run through 10 test positions and let Stockfish play them out."""

    print("=" * 70)
    print("Stockfish Chess Scenario Tester")
    print("=" * 70)
    print(f"Engine: {STOCKFISH_PATH}")
    print(f"Analysis Depth: {ANALYSIS_DEPTH}")
    print(f"Max Moves per Game: {MAX_MOVES_PER_GAME}\n")

    positions = create_interesting_positions()
    results = []

    for idx, position in enumerate(positions, 1):
        print(f"\n[{idx}/{len(positions)}] {position['name']}")
        print(f"Description: {position['description']}")
        print(f"FEN: {position['fen']}")

        try:
            # Validate FEN
            board = chess.Board(position['fen'])
            print(f"Starting position is valid")

            # Play the game
            moves, result = play_game_with_stockfish(position['fen'])

            # Store results
            game_data = {
                "position_name": position['name'],
                "description": position['description'],
                "starting_fen": position['fen'],
                "moves": moves,
                "result": result,
                "total_moves": len(moves)
            }
            results.append(game_data)

            print(f"  ✓ Success! {len(moves)} moves played")

        except Exception as e:
            print(f"  ✗ Error: {e}")
            continue

    # Save results to JSON
    output_file = "stockfish_games_results.json"
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)

    print("\n" + "=" * 70)
    print("TESTING COMPLETE!")
    print("=" * 70)
    print(f"Total positions tested: {len(results)}")
    print(f"Results saved to: {output_file}")
    print("\nGame Summaries:")
    for game in results:
        print(f"  • {game['position_name']}: {game['total_moves']} moves, {game['result']}")


if __name__ == "__main__":
    main()
