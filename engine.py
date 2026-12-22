import time

chessboard = [
  7, 7, 7, 7, 7, 7, 7, 7, 7, 7,
  7, 7, 7, 7, 7, 7, 7, 7, 7, 7,
  7,-4,-2,-3,-5,-6,-3,-2,-4, 7,
  7,-1,-1,-1,-1,-1,-1,-1,-1, 7,
  7, 0, 0, 0, 0, 0, 0, 0, 0, 7,
  7, 0, 0, 0, 0, 0, 0, 0, 0, 7,
  7, 0, 0, 0, 0, 0, 0, 0, 0, 7,
  7, 0, 0, 0, 0, 0, 0, 0, 0, 7,
  7, 1, 1, 1, 1, 1, 1, 1, 1, 7,
  7, 4, 2, 3, 5, 6, 3, 2, 4, 7,
  7, 7, 7, 7, 7, 7, 7, 7, 7, 7,
  7, 7, 7, 7, 7, 7, 7, 7, 7, 7,
]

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

castlingRights = [True, True, True, True] # black QS, black KS, white QS, white KS
enPassant = 0 # what square can en-passant capture

def moveGen(square, board, castlingRights, enPassant, kingLocation = None, inCheck = None):
  moves = []
  piece = board[square]
  dir = 2 * (piece > 0) - 1
  oppDir = -dir
  pieceType = piece * dir

  moveAppend = moves.append

  # check if not empty
  if pieceType in [0, 7]: return []
  
  if kingLocation is None: kingLocation = square if pieceType == 6 else board.index(6 * dir)
  if inCheck is None: inCheck = isAttacked(kingLocation, board, -dir)

  if pieceType == 1:
    # pawn forward
    if board[dest := square - 10 * dir] == 0:
      # promotion
      moves.extend((2, 3, 4, 5) if dest // 10 == 9 - 7 * (piece > 0) else (dest,))
      if board[dest := square - 20 * dir] == 0 and square // 10 == 3 + 5 * (piece > 0): moveAppend(dest)

    # pawn captures
    if -7 < board[dest := square - 9 * dir] * dir < 0 or (board[dest] == 0 and square + dir == enPassant): moveAppend(dest)
    if -7 < board[dest := square - 11 * dir] * dir < 0 or (board[dest] == 0 and square - dir == enPassant): moveAppend(dest)
  elif pieceType == 2:
    for dest in KNIGHT_MOVES[square - 21]:
      if board[dest] * dir <= 0:
        moveAppend(dest)
  elif pieceType == 6:
    for dest in KING_MOVES[square - 21]:
      if board[dest] * dir <= 0 and not isAttacked(dest, board, -dir):
        moveAppend(dest)
    
    # castling
    if not inCheck:
      CRSide = 2 * (piece > 0)
      castlingQS, castlingKS = castlingRights[CRSide], castlingRights[CRSide + 1]
      if not any(board[square - 3:square]) and castlingQS:
        if not (isAttacked(square - 1, board, oppDir) or isAttacked(square - 2, board, oppDir)):
          moveAppend(square - 2)
      if not any(board[square + 1:square + 3]) and castlingKS:
        if not (isAttacked(square + 1, board, oppDir) or isAttacked(square + 2, board, oppDir)):
          moveAppend(square + 2)
  else:
    for offset in (9, 11, 1, 10)[2 * (pieceType == 4):2 * (pieceType > 3) + 2]:
      dest = square; pieceOn = 0
      while pieceOn == 0:
        pieceOn = board[dest := dest + offset]
        # if square attacked is not an allied piece
        if -7 < pieceOn * dir <= 0: moveAppend(dest)
        
      dest = square; pieceOn = 0
      while pieceOn == 0:
        pieceOn = board[dest := dest - offset]
        # if square attacked is not an allied piece
        if -7 < pieceOn * dir <= 0: moveAppend(dest)

  # filter legal moves
  if not moves: return []
  
  canEP = pinned = False
  if not inCheck:
    canEP = pieceType == 1 and abs(enPassant - square) == 1
    onDiag = abs(square // 10 - kingLocation // 10) == abs(square % 10 - kingLocation % 10)
    onOrth = square // 10 == kingLocation // 10 or square % 10 == kingLocation % 10
    if not canEP and (onDiag or onOrth):
      newBoard = board[:]; newBoard[square] = 0
      pinned = isAttacked(kingLocation, newBoard, oppDir)
  if pieceType != 6 and (inCheck or pinned or canEP):
    legalMoves = []
    legalAppend = legalMoves.append
    for dest in moves:
      capture = board[dest]
      movePiece(square, dest, board) 
      if not isAttacked(kingLocation, board, oppDir):
        legalAppend(dest)
      undoMove(square, dest, capture, board)
    return legalMoves
  return moves

def isAttacked(square, board, dir):
  KNIGHT = 2 * dir
  BISHOP = 3 * dir
  ROOK = 4 * dir
  QUEEN = 5 * dir
  KING = 6 * dir
  if board[square] == 7: return False
  if board[square + 9 * dir] == dir or board[square + 11 * dir] == dir: return True
  for dest in KNIGHT_MOVES[square - 21]:
    if board[dest] == KNIGHT: return True
  for dest in KING_MOVES[square - 21]:
    if board[dest] == KING: return True
  for offset in (9, 11):
    dest = square; pieceOn = 0
    while pieceOn == 0:
      pieceOn = board[dest := dest + offset]
      # if square attacked is not an allied piece
      if pieceOn == BISHOP or pieceOn == QUEEN: return True

    dest = square; pieceOn = 0
    while pieceOn == 0:
      pieceOn = board[dest := dest - offset]
      # if square attacked is not an allied piece
      if pieceOn == BISHOP or pieceOn == QUEEN: return True
  for offset in (1, 10):
    dest = square; pieceOn = 0
    while pieceOn == 0:
      pieceOn = board[dest := dest + offset]
      # if square attacked is not an allied piece
      if pieceOn == ROOK or pieceOn == QUEEN: return True

    dest = square; pieceOn = 0
    while pieceOn == 0:
      pieceOn = board[dest := dest - offset]
      # if square attacked is not an allied piece
      if pieceOn == ROOK or pieceOn == QUEEN: return True
  return False

def allMoves(turn, board, castlingRights, enPassant):
  moves = []
  moveAppend = moves.append
  dir = 2 * turn - 1
  kingLocation = board.index(6 * dir)
  inCheck = isAttacked(kingLocation, board, -dir)
  for square in LEGAL_SQUARES:
    pieceType = board[square] * dir
    if 7 > pieceType > 0:
      pieceVal = WEIGHTS[pieceType]
      for dest in moveGen(square, board, castlingRights, enPassant, kingLocation, inCheck):
        moveAppend((5000 + WEIGHTS[capture] * 1000 - pieceVal if (capture := -board[dest] * dir) > 0 else pieceVal, (square, dest)))
  moves.sort(key = lambda x: x[0], reverse = True)
  return [move[-1] for move in moves]

def movePiece(squareFrom, squareTo, board):
  piece = board[squareFrom]
  dir = 2 * (piece > 0) - 1
  pieceType = piece * dir
  distance = squareFrom - squareTo
  
  # castling
  if pieceType == 6 and abs(distance) == 2:
    if distance < 0: movePiece(squareFrom + 3, squareFrom + 1, board)
    else: movePiece(squareFrom - 4, squareFrom - 1, board)

  # en passant
  if pieceType == 1:
    if distance % 10 and board[squareTo] == 0: board[squareTo + dir * 10] = 0
    if squareTo < 6: 
      board[squareFrom] = squareTo * dir
      squareTo = squareFrom - 10 * dir
  
  board[squareFrom], board[squareTo] = 0, board[squareFrom]

def undoMove(squareFrom, squareTo, capture, board):
  piece = board[squareTo]
  dir = 2 * (piece > 0) - 1
  pieceType = piece * dir
  distance = squareFrom - squareTo
  
  # castling
  if pieceType == 6 and abs(distance) == 2:
    if distance < 0: movePiece(squareFrom + 1, squareFrom + 3, board)
    else: movePiece(squareFrom - 1, squareFrom - 4, board)

  # en passant
  if pieceType == 1:
    if distance % 10 and capture == 0: board[squareTo + dir * 10] = -dir
    # if squareTo < 6: 
    #   board[squareFrom] = squareTo * dir
    #   squareTo = squareFrom - 10 * dir
  
  board[squareTo], board[squareFrom] = capture, board[squareTo]

def evaluate(board, dir):
  score = 0
  for p in board[21:99]:
    if 0 < p < 7:
      score += WEIGHTS[p]
    elif -7 < p < 0:
      score -= WEIGHTS[-p]
  return score * dir

def findBestMove(depth, board, castlingRights, enPassant, turn, alpha = -1e9, beta = 1e9, root = True):
  dir = 2 * turn - 1
  if depth == 0: return evaluate(board, dir)

  best = -10**9
  bestMove = None
  hasMove = False
  oppTurn = not turn
  lowerDepth = depth - 1
  allMove = allMoves(turn, board, castlingRights, enPassant)
  for squareFrom, squareTo in allMove:
    piece = board[squareFrom] * dir
    capture = board[squareTo]
    captureType = capture * dir
    newEP = 0

    if piece == 6 or piece == 4 or captureType == -4:
      newCR = castlingRights[:]
      sideCR = 2 * turn
      if piece == 6:
        newCR[sideCR:][:2] = False, False
      if piece == 4:
        newCR[sideCR + (squareFrom % 10 > 1)] = False
      if captureType == -4:
        newCR[2 - sideCR + (squareTo % 10 > 1)] = False
    else:
      newCR = castlingRights

    movePiece(squareFrom, squareTo, board)
    if piece == 1 and abs(squareFrom - squareTo) == 20:
      newEP = squareTo
    value = -findBestMove(lowerDepth, board, newCR, newEP, oppTurn, -beta, -alpha, False)
    undoMove(squareFrom, squareTo, capture, board)
    
    if value > best: best, bestMove = value, (squareFrom, squareTo)
    if value > alpha: alpha = value
    if not root and alpha >= beta: return best

  if not allMove: return (-100000 - depth) * isAttacked(board.index(6 * dir), board, -dir)
  return bestMove if root else best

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

def demo():
  global castlingRights, chessboard, enPassant
  print(isAttacked(algebraic('C3'), chessboard, 1))
  turn = True # white to play
  while True:
    printBoard(chessboard)
    moves = input().upper().split()
    for move in moves:
      squareFrom = algebraic(move[:2])
      squareTo = algebraic(move[2:])
      dir = 2 * turn - 1
      piece = chessboard[squareFrom] * dir
      capture = chessboard[squareTo] * dir
      # start = time.perf_counter()
      legalMoves = moveGen(squareFrom, chessboard, castlingRights, enPassant)
      # end = time.perf_counter()
      # print(f"Elapsed: {end - start:.6f} seconds")
      if piece > 0 and squareTo in legalMoves:
        enPassant = 0
        movePiece(squareFrom, squareTo, chessboard)
        CRSide = 2 * turn
        if piece == 1 and abs(squareFrom - squareTo) == 20: enPassant = squareTo
        if piece == 6: castlingRights[CRSide:CRSide + 2] = False, False
        if piece == 4: castlingRights[CRSide + (squareFrom % 10 > 1)] = False
        if capture == -4: castlingRights[2 - CRSide + (squareTo % 10 > 1)] = False
        benchmark(chessboard, castlingRights, enPassant, not turn)
        turn = not turn

def benchmark(board, castlingRights, enPassant, turn=True):
  t0 = time.perf_counter()
  move = findBestMove(6, board[:], castlingRights[:], enPassant, turn)
  dt = (time.perf_counter() - t0) * 1000
  move_str = (
      f"{algebraic(move[0])}{algebraic(move[1])}" if move else "None"
  )
  print(f"move={move} ({move_str}) | time={dt:.2f} ms")

# benchmark(chessboard, castlingRights, enPassant)
demo()
printBoard(highlightMove([32] + moveGen(32, chessboard, castlingRights, 0), chessboard))