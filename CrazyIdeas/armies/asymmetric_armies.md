# Asymmetric Armies Chess Variant

## Concept:
A chess game where the two sides have completely different sets of pieces. This creates a highly unbalanced and unpredictable game, perfect for analysis and video content.

### Idea 1: Knights vs. Bishops
- **White Team:** All pieces on ranks 1 and 2 are replaced with Knights.
- **Black Team:** All pieces on ranks 7 and 8 are replaced with Bishops.

This setup explores the classic battle of Knights vs. Bishops on an extreme scale. Which piece is truly better when it has overwhelming numbers and no other piece types to support it?

### FEN for Knights (White) vs. Bishops (Black)
You can use the following FEN string to set up this position in a chess engine like Stockfish or a tool like Lichess's board editor:

`bbbbkbbb/bbbbbbbb/8/8/8/8/NNNNNNNN/NNNNKNNN w - - 0 1`

**Setup:**
- **White:** 1 King (e1) + 15 Knights
- **Black:** 1 King (e8) + 15 Bishops

Note: Kings are required for checkmate conditions and are positioned on their traditional starting squares (e-file).
