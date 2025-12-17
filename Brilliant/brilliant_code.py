import chess
import chess.engine

print('Starting engine...')

stockfish_path = "/opt/homebrew/bin/stockfish"  # or path from 'which stockfish'
engine = chess.engine.SimpleEngine.popen_uci(stockfish_path)

print('Engine started')

def is_brilliant(fen, san_move):
    board = chess.Board(fen)
    move = board.parse_san(san_move)

    # Eval before   
    score_before = engine.analyse(board, chess.engine.Limit(depth=14))["score"].pov(board.turn).score(mate_score=10000)

    # Make move
    board.push(move)
    score_after = engine.analyse(board, chess.engine.Limit(depth=14))["score"].pov(not board.turn).score(mate_score=10000)
    board.pop()

    # Brilliant if eval does not drop by more than 50 centipawns (tweakable)
    return score_after >= score_before - 50

print('function run')

engine.quit()

print('Engine quit')


