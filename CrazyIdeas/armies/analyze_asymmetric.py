import chess
import chess.engine

# --- Config ---
stockfish_path = "/opt/homebrew/bin/stockfish"  # Update if needed
analysis_time = 5.0  # seconds to analyze each position

# --- Asymmetric Army Positions ---
positions = {
    "Knights vs Bishops": "bbbbkbbb/bbbbbbbb/8/8/8/8/NNNNNNNN/NNNNKNNN w - - 0 1"
}

def analyze_position(fen, time_limit=analysis_time):
    """
    Analyzes a chess position using Stockfish for a specified time.

    Args:
        fen: FEN string of the position
        time_limit: Time in seconds for Stockfish to analyze

    Returns:
        Dictionary with analysis results
    """
    board = chess.Board(fen)
    engine = chess.engine.SimpleEngine.popen_uci(stockfish_path)

    print(f"\nAnalyzing position: {fen}")
    print(f"Board state:\n{board}\n")
    print(f"Analyzing for {time_limit} seconds...")

    # Analyze with time limit
    info = engine.analyse(board, chess.engine.Limit(time=time_limit))

    best_move = info["pv"][0] if "pv" in info else None
    score = info["score"].white()
    depth = info.get("depth", "N/A")

    engine.quit()

    return {
        "fen": fen,
        "best_move": best_move,
        "best_move_san": board.san(best_move) if best_move else None,
        "score": score,
        "depth_reached": depth,
        "evaluation": str(score)
    }

def main():
    print("=" * 60)
    print("ASYMMETRIC ARMIES STOCKFISH ANALYSIS")
    print("=" * 60)

    results = []

    for name, fen in positions.items():
        print(f"\n{'='*60}")
        print(f"Position: {name}")
        print(f"{'='*60}")

        result = analyze_position(fen)
        result["name"] = name
        results.append(result)

        # Display results
        print(f"\n--- Results ---")
        print(f"Best Move: {result['best_move_san']} ({result['best_move']})")
        print(f"Evaluation: {result['evaluation']}")
        print(f"Depth Reached: {result['depth_reached']}")
        print(f"{'='*60}\n")

    return results

if __name__ == "__main__":
    results = main()
