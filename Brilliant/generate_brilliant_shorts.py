import duckdb
import pandas as pd

# Input CSV (your raw Lichess puzzle dump)
input_csv = "/Users/neilblyth/Documents/ChessVidAutomation/lichess_db_puzzle.csv"

# Output CSV (your brilliant sacrifices)
output_csv = "/Users/neilblyth/Documents/ChessVidAutomation/Brilliant/brilliant_sacrifice_puzzles.csv"

# Connect to DuckDB
con = duckdb.connect()

# Query to select extremely difficult brilliant sacrifices
# query = f"""
#     SELECT PuzzleId, FEN, Moves, Rating, Themes
#     FROM read_csv_auto('{input_csv}')
#     WHERE 1=1
#     -- AND Rating >= 2000                     -- Only VERY difficult puzzles
#       AND lower(Themes) LIKE '%brilliant%'   -- Must be brilliant
#       AND (
#             lower(Themes) LIKE '%sacrifice%' 
#          OR lower(Themes) LIKE '%queen%'
#          OR lower(Themes) LIKE '%knight%'
#          OR lower(Themes) LIKE '%rook%'
#          OR lower(Themes) LIKE '%bishop%'
#       )
# """

query = f"""
    SELECT PuzzleId, FEN, Moves, Rating, Themes
    FROM read_csv_auto('{input_csv}')
    WHERE 1=1
    and lower(Themes) LIKE '%sacrifice%'
    and lower(Themes) LIKE '%endgame%'
    AND Rating >= 2800     
"""

# Run query and load into pandas
df = con.execute(query).df()

# # Randomly sample 10 puzzles
# examples = df.sample(10, random_state=42)

# Save to CSV
df.to_csv(output_csv, index=False)

print(f"Saved brilliant sacrifice puzzles to: {output_csv}")
# print(examples)
