import chess
import chess.engine
import json
from datetime import datetime

# --- Config ---
stockfish_path = "/opt/homebrew/bin/stockfish"
analysis_time = 5.0  # seconds per move
max_moves = 200  # safety limit to prevent infinite games

# Starting position: Knights vs Bishops
starting_fen = "bbbbkbbb/bbbbbbbb/8/8/8/8/NNNNNNNN/NNNNKNNN w - - 0 1"

def play_game(starting_position, time_per_move=analysis_time):
    """
    Plays a complete game with Stockfish analyzing each position.

    Args:
        starting_position: FEN string of starting position
        time_per_move: Time in seconds for analysis per move

    Returns:
        Dictionary containing full game data
    """
    board = chess.Board(starting_position)
    engine = chess.engine.SimpleEngine.popen_uci(stockfish_path)

    game_data = {
        "starting_fen": starting_position,
        "variant": "Knights vs Bishops",
        "time_per_move": time_per_move,
        "moves": [],
        "final_result": None,
        "total_moves": 0,
        "timestamp": datetime.now().isoformat()
    }

    move_number = 0

    print("=" * 70)
    print("KNIGHTS VS BISHOPS - FULL GAME SIMULATION")
    print("=" * 70)
    print(f"Starting position:\n{board}\n")
    print(f"Stockfish analysis time: {time_per_move} seconds per move")
    print("=" * 70)

    while not board.is_game_over() and move_number < max_moves:
        move_number += 1
        current_player = "White (Knights)" if board.turn else "Black (Bishops)"

        print(f"\nMove {move_number} - {current_player} to move")
        print(f"Analyzing...")

        # Analyze position
        info = engine.analyse(board, chess.engine.Limit(time=time_per_move))

        best_move = info["pv"][0] if "pv" in info else None
        if not best_move:
            print("No legal moves found!")
            break

        score = info["score"].white()
        depth = info.get("depth", "N/A")

        # Record move data
        move_data = {
            "move_number": move_number,
            "player": current_player,
            "move_uci": str(best_move),
            "move_san": board.san(best_move),
            "fen_before": board.fen(),
            "evaluation": str(score),
            "depth": depth,
            "turn": "white" if board.turn else "black"
        }

        # Make the move
        board.push(best_move)
        move_data["fen_after"] = board.fen()

        game_data["moves"].append(move_data)

        # Display move
        print(f"  Best move: {move_data['move_san']} ({move_data['move_uci']})")
        print(f"  Evaluation: {move_data['evaluation']}")
        print(f"  Depth: {depth}")

        # Check game status
        if board.is_checkmate():
            winner = "Black (Bishops)" if board.turn else "White (Knights)"
            game_data["final_result"] = f"Checkmate - {winner} wins!"
            print(f"\n{'='*70}")
            print(f"CHECKMATE! {winner} wins!")
            print(f"{'='*70}")
            break
        elif board.is_stalemate():
            game_data["final_result"] = "Stalemate - Draw"
            print(f"\n{'='*70}")
            print("STALEMATE - Game drawn!")
            print(f"{'='*70}")
            break
        elif board.is_insufficient_material():
            game_data["final_result"] = "Insufficient material - Draw"
            print(f"\n{'='*70}")
            print("INSUFFICIENT MATERIAL - Game drawn!")
            print(f"{'='*70}")
            break
        elif board.can_claim_draw():
            game_data["final_result"] = "Draw (50-move rule or repetition)"
            print(f"\n{'='*70}")
            print("DRAW claimed (50-move rule or repetition)")
            print(f"{'='*70}")
            break

    if move_number >= max_moves:
        game_data["final_result"] = f"Game stopped at move limit ({max_moves})"
        print(f"\n{'='*70}")
        print(f"Game stopped at move limit ({max_moves})")
        print(f"{'='*70}")

    game_data["total_moves"] = move_number

    engine.quit()

    # Print final board
    print(f"\nFinal position:\n{board}\n")

    return game_data

def save_game_data(game_data, filename="game_knights_vs_bishops.json"):
    """Save game data to JSON file"""
    filepath = f"/Users/neilblyth/Documents/ChessVidAutomation/CrazyIdeas/{filename}"
    with open(filepath, 'w') as f:
        json.dump(game_data, f, indent=2)
    print(f"\nGame data saved to: {filepath}")
    return filepath

def generate_pgn(game_data):
    """Generate PGN notation of the game"""
    pgn_lines = [
        '[Event "Asymmetric Armies: Knights vs Bishops"]',
        '[Site "Stockfish Analysis"]',
        f'[Date "{datetime.now().strftime("%Y.%m.%d")}"]',
        '[Round "1"]',
        '[White "Knights (15N + K)"]',
        '[Black "Bishops (15B + K)"]',
        f'[Result "{game_data.get("final_result", "*")}"]',
        f'[FEN "{game_data["starting_fen"]}"]',
        '[SetUp "1"]',
        ''
    ]

    # Add moves
    move_text = []
    for i, move in enumerate(game_data["moves"]):
        if move["turn"] == "white":
            move_text.append(f"{move['move_number']}. {move['move_san']}")
        else:
            move_text.append(move['move_san'])

    # Format moves in lines of ~8 moves
    moves_per_line = 8
    for i in range(0, len(move_text), moves_per_line):
        pgn_lines.append(' '.join(move_text[i:i+moves_per_line]))

    pgn_content = '\n'.join(pgn_lines)

    # Save PGN file
    pgn_filepath = "/Users/neilblyth/Documents/ChessVidAutomation/CrazyIdeas/game_knights_vs_bishops.pgn"
    with open(pgn_filepath, 'w') as f:
        f.write(pgn_content)

    print(f"PGN saved to: {pgn_filepath}")
    return pgn_content

def main():
    # Play the game
    game_data = play_game(starting_fen)

    # Save results
    json_path = save_game_data(game_data)
    pgn_content = generate_pgn(game_data)

    # Print summary
    print("\n" + "=" * 70)
    print("GAME SUMMARY")
    print("=" * 70)
    print(f"Total moves: {game_data['total_moves']}")
    print(f"Result: {game_data['final_result']}")
    print(f"Data saved to JSON and PGN format")
    print("=" * 70)

    return game_data

if __name__ == "__main__":
    game_data = main()
