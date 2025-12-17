import chess
import chess.engine
import pandas as pd

# --- Config ---
stockfish_path = "/opt/homebrew/bin/stockfish"  # Replace with 'which stockfish' path
depth = 14
eval_threshold = 50  # centipawns allowed drop
csv_file_path = "/Users/neilblyth/Documents/ChessVidAutomation/Brilliant/brilliant_sacrifice_puzzles.csv"  # Update this to your CSV file path

# --- Load puzzles from CSV ---
# df_puzzles = pd.read_csv(csv_file_path)
df_puzzles = pd.read_csv(csv_file_path , nrows=1)

# --- Initialize Stockfish ---
engine = chess.engine.SimpleEngine.popen_uci(stockfish_path)

# --- Function to check brilliance ---
def move_is_brilliant(board, move_uci, depth=depth, threshold=eval_threshold):
    move = chess.Move.from_uci(move_uci)
    score_before = engine.analyse(board, chess.engine.Limit(depth=depth))["score"].pov(board.turn).score(mate_score=10000)
    board.push(move)
    score_after = engine.analyse(board, chess.engine.Limit(depth=depth))["score"].pov(not board.turn).score(mate_score=10000)
    board.pop()
    return score_after >= score_before - threshold

# --- Analyze all puzzles ---
all_results = []

for index, puzzle in df_puzzles.iterrows():
    puzzle_id = puzzle["PuzzleId"]
    fen = puzzle["FEN"]
    moves = puzzle["Moves"].split()
    
    print(f"Analyzing puzzle {puzzle_id}...")
    
    board = chess.Board(fen)
    puzzle_results = []
    
    for move_uci in moves:
        brilliant = move_is_brilliant(board, move_uci)
        puzzle_results.append({
            "PuzzleId": puzzle_id,
            "Move": move_uci,
            "Brilliant": brilliant
        })
        # Make the move on the board for next evaluation
        board.push(chess.Move.from_uci(move_uci))
    
    all_results.extend(puzzle_results)

engine.quit()

# --- Show results ---
df_results = pd.DataFrame(all_results)
print(df_results)

# --- Optional: Save results to CSV ---
df_results.to_csv("Brilliant/puzzle_analysis_results.csv", index=False)
print("Results saved to Brilliant/puzzle_analysis_results.csv")