import random
from collections import OrderedDict
import pickle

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
DEPTH = 5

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

MG_VALUE = [0, 82, 337, 365, 477, 1025, 0]
EG_VALUE = [0, 94, 281, 297, 512, 936, 0]
PHASE = [0, 0, 1, 1, 2, 4, 0]

MG_PST = [
  [
      0,   0,   0,   0,   0,   0,  0,   0,
     98, 134,  61,  95,  68, 126, 34, -11,
     -6,   7,  26,  31,  65,  56, 25, -20,
    -14,  13,   6,  21,  23,  12, 17, -23,
    -27,  -2,  -5,  12,  17,   6, 10, -25,
    -26,  -4,  -4, -10,   3,   3, 33, -12,
    -35,  -1, -20, -23, -15,  24, 38, -22,
      0,   0,   0,   0,   0,   0,  0,   0,
  ],
  [
    -167, -89, -34, -49,  61, -97, -15, -107,
     -73, -41,  72,  36,  23,  62,   7,  -17,
     -47,  60,  37,  65,  84, 129,  73,   44,
      -9,  17,  19,  53,  37,  69,  18,   22,
     -13,   4,  16,  13,  28,  19,  21,   -8,
     -23,  -9,  12,  10,  19,  17,  25,  -16,
     -29, -53, -12,  -3,  -1,  18, -14,  -19,
    -105, -21, -58, -33, -17, -28, -19,  -23,
  ],
  [
    -29,   4, -82, -37, -25, -42,   7,  -8,
    -26,  16, -18, -13,  30,  59,  18, -47,
    -16,  37,  43,  40,  35,  50,  37,  -2,
     -4,   5,  19,  50,  37,  37,   7,  -2,
     -6,  13,  13,  26,  34,  12,  10,   4,
      0,  15,  15,  15,  14,  27,  18,  10,
      4,  15,  16,   0,   7,  21,  33,   1,
    -33,  -3, -14, -21, -13, -12, -39, -21,
  ],
  [
     32,  42,  32,  51,  63,   9,  31,  43,
     27,  32,  58,  62,  80,  67,  26,  44,
     -5,  19,  26,  36,  17,  45,  61,  16,
    -24, -11,   7,  26,  24,  35,  -8, -20,
    -36, -26, -12,  -1,   9,  -7,   6, -23,
    -45, -25, -16, -17,   3,   0,  -5, -33,
    -44, -16, -20,  -9,  -1,  11,  -6, -71,
    -19, -13,   1,  17,  16,   7, -37, -26,
  ],
  [
    -28,   0,  29,  12,  59,  44,  43,  45,
    -24, -39,  -5,   1, -16,  57,  28,  54,
    -13, -17,   7,   8,  29,  56,  47,  57,
    -27, -27, -16, -16,  -1,  17,  -2,   1,
     -9, -26,  -9, -10,  -2,  -4,   3,  -3,
    -14,   2, -11,  -2,  -5,   2,  14,   5,
    -35,  -8,  11,   2,   8,  15,  -3,   1,
     -1, -18,  -9,  10, -15, -25, -31, -50,
  ],
  [
    -65,  23,  16, -15, -56, -34,   2,  13,
     29,  -1, -20,  -7,  -8,  -4, -38, -29,
     -9,  24,   2, -16, -20,   6,  22, -22,
    -17, -20, -12, -27, -30, -25, -14, -36,
    -49,  -1, -27, -39, -46, -44, -33, -51,
    -14, -14, -22, -46, -44, -30, -15, -27,
      1,   7,  -8, -64, -43, -16,   9,   8,
    -15,  36,  12, -54,   8, -28,  24,  14,
  ]
]

EG_PST = [
  [
      0,   0,   0,   0,   0,   0,   0,   0,
    178, 173, 158, 134, 147, 132, 165, 187,
     94, 100,  85,  67,  56,  53,  82,  84,
     32,  24,  13,   5,  -2,   4,  17,  17,
     13,   9,  -3,  -7,  -7,  -8,   3,  -1,
      4,   7,  -6,   1,   0,  -5,  -1,  -8,
     13,   8,   8,  10,  13,   0,   2,  -7,
      0,   0,   0,   0,   0,   0,   0,   0,
  ],
  [
    -58, -38, -13, -28, -31, -27, -63, -99,
    -25,  -8, -25,  -2,  -9, -25, -24, -52,
    -24, -20,  10,   9,  -1,  -9, -19, -41,
    -17,   3,  22,  22,  22,  11,   8, -18,
    -18,  -6,  16,  25,  16,  17,   4, -18,
    -23,  -3,  -1,  15,  10,  -3, -20, -22,
    -42, -20, -10,  -5,  -2, -20, -23, -44,
    -29, -51, -23, -15, -22, -18, -50, -64,
  ],
  [
    -14, -21, -11,  -8,  -7,  -9, -17, -24,
     -8,  -4,   7, -12,  -3, -13,  -4, -14,
      2,  -8,   0,  -1,  -2,   6,   0,   4,
     -3,   9,  12,   9,  14,  10,   3,   2,
     -6,   3,  13,  19,   7,  10,  -3,  -9,
    -12,  -3,   8,  10,  13,   3,  -7, -15,
    -14, -18,  -7,  -1,   4,  -9, -15, -27,
    -23,  -9, -23,  -5,  -9, -16,  -5, -17,
  ],
  [
    13,  10,  18,  15,  12,  12,   8,   5,
    11,  13,  13,  11,  -3,   3,   8,   3,
     7,   7,   7,   5,   4,  -3,  -5,  -3,
     4,   3,  13,   1,   2,   1,  -1,   2,
     3,   5,   8,   4,  -5,  -6,  -8, -11,
    -4,   0,  -5,  -1,  -7, -12,  -8, -16,
    -6,  -6,   0,   2,  -9,  -9, -11,  -3,
    -9,   2,   3,  -1,  -5, -13,   4, -20,
  ],
  [
     -9,  22,  22,  27,  27,  19,  10,  20,
    -17,  20,  32,  41,  58,  25,  30,   0,
    -20,   6,   9,  49,  47,  35,  19,   9,
      3,  22,  24,  45,  57,  40,  57,  36,
    -18,  28,  19,  47,  31,  34,  39,  23,
    -16, -27,  15,   6,   9,  17,  10,   5,
    -22, -23, -30, -16, -16, -23, -36, -32,
    -33, -28, -22, -43,  -5, -32, -20, -41,
  ],
  [
    -74, -35, -18, -18, -11,  15,   4, -17,
    -12,  17,  14,  17,  17,  38,  23,  11,
     10,  17,  23,  15,  20,  45,  44,  13,
     -8,  22,  24,  27,  26,  33,  26,   3,
    -18,  -4,  21,  24,  27,  23,   9, -11,
    -19,  -3,  11,  21,  23,  16,   7,  -9,
    -27, -11,   4,  13,  14,   4,  -5, -17,
    -53, -34, -21, -11, -28, -14, -24, -43,
  ]
]


def buildTables(PSTList, baseValues):
  whiteTables = [[0] * 120 for _ in range(7)]
  blackTables = [[0] * 120 for _ in range(7)]
  for piece in range(6):
    table = PSTList[piece]
    value = baseValues[piece]
    for row in range(8):      # r=0 is rank 8 (mailbox row 20), r=7 is rank 1 (mailbox row 90)
      for col in range(8):    # c=0 is file a (+1), c=7 is file h (+8)
        square = (row + 2) * 10 + (col + 1)
        whiteTables[piece][square] = value + table[row * 8 + col]
        blackTables[piece][square] = value + table[(7 - row) * 8 + col]
  return whiteTables, blackTables

WHITE_MG, BLACK_MG = buildTables(MG_PST, MG_VALUE)
WHITE_EG, BLACK_EG = buildTables(EG_PST, EG_VALUE)
WK_SHIELD, WQ_SHIELD = (86, 87, 88), (82, 83, 84)
BK_SHIELD, BQ_SHIELD = (36, 37, 38), (32, 33, 34)
WK_HOME, BK_HOME = (95, 96, 85, 86), (25, 26, 35, 36)
WM_HOME, BM_HOME = (92, 93, 97, 98), (22, 23, 27, 28)

TT_FILE = "transpos.pkl"
TT_MAX_ENTRIES = 50_000
TRANS_TABLE = OrderedDict()

QT_FILE = "quiescence.pkl"
QT_MAX_ENTRIES = 50_000
QUIESCENCE_TABLE = OrderedDict()

def saveTT(transTable=TRANS_TABLE, file=TT_FILE, maxEntries=TT_MAX_ENTRIES):
  items = list(transTable.items())[-maxEntries:]
  with open(file, "wb") as f:
    pickle.dump(items, f, protocol=pickle.HIGHEST_PROTOCOL)

def loadTT(transTable=QUIESCENCE_TABLE, file=TT_FILE, maxEntries=TT_MAX_ENTRIES):
  try:
    with open(file, "rb") as f:
      items = pickle.load(f)
      assert type(items) is list
  except:
    return
  transTable.clear()
  for key, entry in items[-maxEntries:]:
    transTable[key] = entry

def getTT(key, transTable=QUIESCENCE_TABLE):
  entry = transTable.get(key)
  if entry is not None:
    transTable.move_to_end(key)
  return entry
  
def putTT(key, depth, score, flag, bestMove, transTable=QUIESCENCE_TABLE, maxEntries=TT_MAX_ENTRIES):
  existing = transTable.get(key)
  if existing is not None:
    exDepth, _, _, exMove = existing
    if exDepth > depth and flag != "E":
      transTable.move_to_end(key)
      return
    if bestMove is None:
      bestMove = exMove

  transTable[key] = (depth, score, flag, bestMove)
  transTable.move_to_end(key)

  while len(transTable) > maxEntries:
    transTable.popitem(last=False)

def saveQT(quiescenceTable=QUIESCENCE_TABLE, file=QT_FILE, maxEntries=QT_MAX_ENTRIES):
  items = list(quiescenceTable.items())[-maxEntries:]
  with open(file, "wb") as f:
    pickle.dump(items, f, protocol=pickle.HIGHEST_PROTOCOL)

def loadQT(quiescenceTable=QUIESCENCE_TABLE, file=QT_FILE, maxEntries=TT_MAX_ENTRIES):
  try:
    with open(file, "rb") as f:
      items = pickle.load(f)
      assert type(items) is list
  except:
    return
  quiescenceTable.clear()
  for key, entry in items[-maxEntries:]:
    quiescenceTable[key] = entry

def getQT(key, quiescenceTable=QUIESCENCE_TABLE):
  entry = quiescenceTable.get(key)
  if entry is not None:
    quiescenceTable.move_to_end(key)
  return entry
  
def putQT(key, depth, score, flag, quiescenceTable=QUIESCENCE_TABLE, maxEntries=QT_MAX_ENTRIES):
  existing = quiescenceTable.get(key)
  if existing is not None:
    exDepth, _, _ = existing
    if exDepth > depth and flag != "E":
      quiescenceTable.move_to_end(key)
      return

  quiescenceTable[key] = (depth, score, flag)
  quiescenceTable.move_to_end(key)

  while len(quiescenceTable) > maxEntries:
    quiescenceTable.popitem(last=False)

loadTT()
loadQT()

def printBoard(board):
  board = ['-PNBRQK~@kqrbnp'[piece] for piece in board]
  for row in range(20, 100, 10): print(' '.join(board[row + 1:row + 9]))

def highlightMove(squares, board):
  newBoard = board[:]
  for square in squares: newBoard[square] = 8
  return newBoard

def algebraic(square):
  if type(square) is int: return ' abcdefgh'[square % 10] + str(10 - square // 10)
  else: return ord(square[0]) + 36 - int(square[1]) * 10
