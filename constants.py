import random, json

IN_BOARD = lambda x: 21 <= x <= 98 and 1 <= (x % 10) <= 8

KNIGHT_MOVES = [
  [square + offset for offset in (-21, -19, -12, -8, 8, 12, 19, 21) if IN_BOARD(square + offset)] * IN_BOARD(square)
  for square in range(21, 99)
]

KING_MOVES = [
  [square + offset for offset in (-11, -10, -9, -1, 1, 9, 10, 11) if IN_BOARD(square + offset)] * IN_BOARD(square)
  for square in range(21, 99)
]

WEIGHTS = (0, 100, 320, 330, 500, 900, 0, 0)

LEGAL_SQUARES = (
  21, 22, 23, 24, 25, 26, 27, 28,
  31, 32, 33, 34, 35, 36, 37, 38,
  41, 42, 43, 44, 45, 46, 47, 48,
  51, 52, 53, 54, 55, 56, 57, 58,
  61, 62, 63, 64, 65, 66, 67, 68,
  71, 72, 73, 74, 75, 76, 77, 78,
  81, 82, 83, 84, 85, 86, 87, 88,
  91, 92, 93, 94, 95, 96, 97, 98,
)

_rng = random.Random(2026)
Z_PIECES = [[_rng.getrandbits(64) for _ in range(13)] for _ in range(120)]
Z_SIDE = _rng.getrandbits(64)
Z_CASTLING = [_rng.getrandbits(64) for _ in range(4)]
Z_EP = [_rng.getrandbits(64) for _ in range(100)]

TRANS_TABLE = {}
# TT_MAX_SIZE = 200_000

PST = [
  (  # Pawn: center control & advancement
     0,   0,   0,   0,   0,   0,   0,   0,
    50,  50,  50,  50,  50,  50,  50,  50,
    15,  15,  25,  35,  35,  25,  15,  15,
     8,   8,  15,  30,  30,  15,   8,   8,
     5,   5,  10,  30,  30,  10,   5,   5,
     5,  -5, -10,   5,   5, -10,  -5,   5,
     5,  10,  10, -25, -25,  10,  10,   5,
     0,   0,   0,   0,   0,   0,   0,   0,
  ),
  (  # Knight: central squares & outposts, penalize edges/corners
    -50, -40, -30, -30, -30, -30, -40, -50,
    -40, -20,   0,   5,   5,   0, -20, -40,
    -30,   5,  15,  20,  20,  15,   5, -30,
    -30,  10,  20,  25,  25,  20,  10, -30,
    -30,   5,  20,  25,  25,  20,   5, -30,
    -30,  10,  20,  15,  15,  20,  10, -30,
    -40, -20,   5,   5,   5,   5, -20, -40,
    -50, -40, -30, -30, -30, -30, -40, -50,
  ),
  (  # Bishop: active diagonals & center, slight back-rank penalty
    -25, -15, -15, -15, -15, -15, -15, -25,
    -15,   5,   5,   5,   5,   5,   5, -15,
    -15,  10,  10,  15,  15,  10,  10, -15,
    -15,   5,  15,  15,  15,  15,   5, -15,
    -15,   0,  15,  15,  15,  15,   0, -15,
    -15,  15,  15,  10,  10,  15,  15, -15,
    -15,  10,   0,   5,   5,   0,  10, -15,
    -25, -15, -15, -15, -15, -15, -15, -25,
  ),
  (  # Rook: 7th-rank pressure, slight edge penalty
     0,   0,   0,   0,   0,   0,   0,   0,
     5,  10,  10,  10,  10,  10,  10,   5,
    -5,   0,   0,   0,   0,   0,   0,  -5,
    -5,   0,   0,   0,   0,   0,   0,  -5,
    -5,   0,   0,   0,   0,   0,   0,  -5,
    -5,   0,   0,   0,   0,   0,   0,  -5,
    -5,   0,   0,   0,   0,   0,   0,  -5,
     0,   0,   0,   5,   5,   0,   0,   0,
  ),
  (  # Queen: mild central bonus, discourage early wandering
    -30, -20, -20, -15, -15, -20, -20, -30,
    -20, -10, -10, -10, -10, -10, -10, -20,
    -20, -10, -10, -10, -10, -10, -10, -20,
    -15, -10, -10,  -5,  -5, -10, -10, -15,
    -10, -10, -10,  -5,  -5, -10, -10, -10,
    -15, -10, -10, -10, -10, -10, -10, -15,
    -20, -15, -15, -10, -10, -15, -15, -20,
    -25, -15, -15, -10, -10, -15, -15, -25,
  ),
  (  # King: middlegame king-safety tuck near castled squares
    -35, -45, -45, -55, -55, -45, -45, -35,
    -35, -45, -45, -55, -55, -45, -45, -35,
    -35, -45, -45, -55, -55, -45, -45, -35,
    -35, -45, -45, -55, -55, -45, -45, -35,
    -25, -35, -35, -45, -45, -35, -35, -25,
    -15, -25, -25, -25, -25, -25, -25, -15,
     15,  15,  -5, -10, -10,  -5,  15,  15,
     20,  35,  15,  -5,  -5,  15,  35,  20,
  ),
]

WHITE_PST = [[0] * 120 for _ in range(7)]
BLACK_PST = [[0] * 120 for _ in range(7)]

for pieceType, table in enumerate(PST):
  for row in range(8):
    for col in range(8):
      square = 20 + row * 10 + (col + 1)
      WHITE_PST[pieceType][square] = table[row * 8 + col]
      BLACK_PST[pieceType][square] = table[(7 - row) * 8 + col]

TT_FILE = "transpos.json"
TT_MAX_ENTRIES = 150_000

def saveTT(tt=TRANS_TABLE, filepath=TT_FILE, max_entries=TT_MAX_ENTRIES):
  # Keep the most recently used entries up to max_entries
  items = list(tt.items())[-max_entries:]
  payload = [
    [
      str(key),
      entry[0],
      entry[1],
      entry[2],
      list(entry[3]) if entry[3] is not None else None,
    ]
    for key, entry in items
  ]
  with open(filepath, "w", encoding="utf-8") as f:
    json.dump(payload, f, separators=(",", ":"))


def loadTT(tt=TRANS_TABLE, filepath=TT_FILE, max_entries=TT_MAX_ENTRIES):
  try:
    with open(filepath, "r", encoding="utf-8") as f:
      payload = json.load(f)
  except FileNotFoundError:
    return

  tt.clear()
  for row in payload[-max_entries:]:
    key = int(row[0])
    depth = int(row[1])
    score = row[2]
    flag = row[3]
    best_move = tuple(row[4]) if row[4] is not None else None
    tt[key] = (depth, score, flag, best_move)

loadTT()
