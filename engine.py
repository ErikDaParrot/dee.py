import time
import readline
from constants import *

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
      if dest // 10 == 9 - 7 * (piece > 0):
        for i in range(2, 6):
          moveAppend(i * 1000 + dest)
      else:
        moveAppend(dest)
      if board[dest := square - 20 * dir] == 0 and square // 10 == 3 + 5 * (piece > 0): moveAppend(dest)

    # pawn captures
    if -7 < board[dest := square - 9 * dir] * dir < 0 or (board[dest] == 0 and square + dir == enPassant):
      if dest // 10 == 9 - 7 * (piece > 0):
        for i in range(2, 6):
          moveAppend(i * 1000 + dest)
      else:
        moveAppend(dest)
    if -7 < board[dest := square - 11 * dir] * dir < 0 or (board[dest] == 0 and square - dir == enPassant):
      if dest // 10 == 9 - 7 * (piece > 0):
        for i in range(2, 6):
          moveAppend(i * 1000 + dest)
      else:
        moveAppend(dest)
  elif pieceType == 2:
    for dest in KNIGHT_MOVES[square - 21]:
      if board[dest] * dir <= 0:
        moveAppend(dest)
  elif pieceType == 6:
    board[square] = 0
    for dest in KING_MOVES[square - 21]:
      if board[dest] * dir <= 0 and not isAttacked(dest, board, oppDir):
        moveAppend(dest)
    board[square] = 6 * dir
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

  canEP = pieceType == 1 and abs(enPassant - square) == 1
  onDiag = abs(square // 10 - kingLocation // 10) == abs(square % 10 - kingLocation % 10)
  onOrth = square // 10 == kingLocation // 10 or square % 10 == kingLocation % 10
  if pieceType != 6 and (inCheck or canEP or onDiag or onOrth):
    legalMoves = []
    legalAppend = legalMoves.append
    for dest in moves:
      capture = board[dest % 1000]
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
  if 6 * dir not in board:
    print("Missing king:", 6 * dir, "turn:", turn, "dir:", dir)
    printBoard(board)
    print(board)
    raise ValueError(f"King {6 * dir} missing from board")
  kingLocation = board.index(6 * dir)
  inCheck = isAttacked(kingLocation, board, -dir)
  for square in LEGAL_SQUARES:
    pieceType = board[square] * dir
    if 7 > pieceType > 0:
      pieceVal = WEIGHTS[pieceType]
      for dest in moveGen(square, board, castlingRights, enPassant, kingLocation, inCheck):
        moveAppend((5000 + WEIGHTS[capture] * 1000 - pieceVal if (capture := -board[dest % 1000] * dir) > 0 else pieceVal, (square, dest)))
  moves.sort(key = lambda x: x[0], reverse = True)
  return [move[-1] for move in moves]

def movePiece(squareFrom, squareTo, board):
  piece = board[squareFrom]
  dir = 2 * (piece > 0) - 1
  pieceType = piece * dir
  
  if squareTo >= 1000:
    board[squareFrom] = squareTo // 1000 * dir
    squareTo %= 1000
  
  distance = squareFrom - squareTo
  
  # castling
  if pieceType == 6 and abs(distance) == 2:
    if distance < 0: movePiece(squareFrom + 3, squareFrom + 1, board)
    else: movePiece(squareFrom - 4, squareFrom - 1, board)

  # en passant
  if pieceType == 1:
    if distance % 10 and board[squareTo] == 0: board[squareTo + dir * 10] = 0
  
  board[squareFrom], board[squareTo] = 0, board[squareFrom]

def undoMove(squareFrom, squareTo, capture, board):
  # printBoard(board)
  # print("undo ", capture, squareFrom, squareTo)
  promote = squareTo // 1000
  if squareTo >= 1000:
    squareTo %= 1000
  piece = board[squareTo]
  dir = 2 * (piece > 0) - 1
  pieceType = piece * dir
  distance = squareFrom - squareTo
  
  # castling
  if pieceType == 6 and abs(distance) == 2:
    if distance < 0:
      board[squareFrom + 3] = board[squareFrom + 1]
      board[squareFrom + 1] = 0
    else:
      board[squareFrom - 4] = board[squareFrom - 1]
      board[squareFrom - 1] = 0

  # en passant
  if pieceType == 1 and distance % 10 and capture == 0: board[squareTo + dir * 10] = -dir
  # print("undo2 ", capture, board[squareFrom], board[squareTo])
  if promote:
    board[squareFrom] = dir
    board[squareTo] = capture
  else:
    board[squareFrom], board[squareTo] = piece, capture

def evaluate(board, dir, castlingRights):
  midgame = 0
  endgame = 0
  phase = 0
  whiteMG, blackMG = WHITE_MG, BLACK_MG
  whiteEG, blackEG = WHITE_EG, BLACK_EG
  gamePhase = PHASE

  for square in LEGAL_SQUARES:
    piece = board[square]
    if 0 < piece < 7:
      piece -= 1
      midgame += whiteMG[piece][square]
      endgame += whiteEG[piece][square]
      phase += gamePhase[piece]
    elif -7 < piece < 0:
      piece = -piece - 1
      midgame -= blackMG[piece][square]
      endgame -= blackEG[piece][square]
      phase += gamePhase[piece]

  if phase > 14:
    if not (castlingRights[2] or castlingRights[3]):
      if board.index(6) in WK_HOME:
        midgame -= 25
    if not (castlingRights[0] or castlingRights[1]):
      if board.index(-6) in BK_HOME:
        midgame += 25
    if board[97] == 6:
      for square in WK_SHIELD:
        if board[square] != 1:
          midgame -= 12
    elif board[93] == 6:
      for square in WQ_SHIELD:
        if board[square] != 1:
          midgame -= 12
    if board[27] == -6:
      for square in BK_SHIELD:
        if board[square] != -1:
          midgame += 12
    elif board[23] == -6:
      for square in BQ_SHIELD:
        if board[square] != -1:
          midgame += 12
  
  if phase > 16:
    for square in WM_HOME:
      if board[square] in (2, 3):
        midgame -= 15
    for square in BM_HOME:
      if board[square] in (-2, -3):
        midgame += 15

  
  MGPhase = 24 if phase > 24 else phase
  EGPhase = 24 - MGPhase
  score = (midgame * MGPhase + endgame * EGPhase) // 24
  return score * dir

def computeHash(board, turn, castlingRights, enPassant):
  hash = 0
  for square in LEGAL_SQUARES:
    piece = board[square]
    if 0 < abs(piece) < 7:
      hash ^= Z_PIECES[square][piece + 6]
  if turn:
    hash ^= Z_SIDE
  for i in range(4):
    if castlingRights[i]:
      hash ^= Z_CASTLING[i]
  if enPassant:
    hash ^= Z_EP[enPassant]
  return hash

def findBestMove(board, castlingRights, enPassant, turn, depth = DEPTH, alpha = -1e9, beta = 1e9, root = True):
  dir = 2 * turn - 1
  if depth == 0: return quiescence(board, castlingRights, enPassant, turn, alpha, beta, DEPTH)

  origAlpha = alpha
  transKey = computeHash(board, turn, castlingRights, enPassant)
  transEntry = getTT(transKey)
  transMove = None

  if transEntry is not None:
    transDepth, transScore, transFlag, transMove = transEntry
    if not root and transDepth >= depth:
      if transFlag == "E":
        return transScore
      if transFlag == "L" and transScore > alpha:
        alpha = transScore
      elif transFlag == "U" and transScore < beta:
        beta = transScore
      if alpha >= beta:
        return transScore

  best = -1e9
  bestMove = None
  oppTurn = not turn
  # printBoard(board)
  # print(depth)
  allMove = allMoves(turn, board, castlingRights, enPassant)

  if transMove in allMove:
    allMove.remove(transMove)
    allMove.insert(0, transMove)
  
  for squareFrom, squareTo in allMove:
    piece = board[squareFrom] * dir
    capture = board[squareTo % 1000]
    captureType = capture * dir
    newEP = 0

    if piece == 6 or piece == 4 or captureType == -4:
      newCR = castlingRights[:]
      sideCR = 2 * turn
      if piece == 6:
        newCR[sideCR] = False
        newCR[sideCR + 1] = False
      if piece == 4:
        newCR[sideCR + (squareFrom % 10 > 1)] = False
      if captureType == -4:
        newCR[2 - sideCR + (squareTo % 10 > 1)] = False
    else:
      newCR = castlingRights

    # if squareTo < 10:
    #   print("promote")
    # newBoard = board[:]
    movePiece(squareFrom, squareTo, board)
    # secondBoard = board[:]
    if piece == 1 and abs(squareFrom - squareTo) == 20:
      newEP = squareTo
    # printBoard(board)
    value = -findBestMove(board, newCR, newEP, oppTurn, depth - 1, -beta, -alpha, False)
    undoMove(squareFrom, squareTo, capture, board)

    # if any(board[sq] not in range(-6, 7) for sq in LEGAL_SQUARES):
    #   # printBoard(newBoard)
    #   # print(algebraic(squareFrom) + algebraic(squareTo))
    #   print(secondBoard)
    #   print("Corrupted square:", [
    #       (sq, board[sq]) for sq in LEGAL_SQUARES if board[sq] not in range(-6, 7)
    #   ])
    #   printBoard(board)
    #   print(squareFrom, squareTo, capture)
    #   raise RuntimeError("Invalid piece/sentinel on playable square")
    
    if value > best: best, bestMove = value, (squareFrom, squareTo)
    if value > alpha: alpha = value
    if not root and alpha >= beta: return best

  if not allMove: return (-100000 - depth) if isAttacked(board.index(6 * dir), board, -dir) else 0

  # if len(TRANS_TABLE) >= TT_MAX_ENTRIES:
  #   TRANS_TABLE.clear()

  if best <= origAlpha: flag = "U"
  elif best >= beta: flag = "L"
  else: flag = "E"
  putTT(transKey, depth, best, flag, bestMove)
  
  return bestMove if root else best

def quiescence(board, castlingRights, enPassant, turn, alpha, beta, depth = DEPTH, checkExtLeft = 2):
  dir = 2 * turn - 1
  oppDir = -dir
  standPat = evaluate(board, dir, castlingRights)
  kingLocation = board.index(6 * dir)
  inCheck = isAttacked(kingLocation, board, oppDir)

  if not inCheck:
    if depth <= 0:
      return standPat
    if standPat >= beta:
      return beta
    if standPat > alpha:
      alpha = standPat
  else:
    if checkExtLeft > 0:
      depth += 1
      checkExtLeft -= 1

  # if 6 * dir not in board:
  #   print("Missing king:", 6 * dir, "turn:", turn, "dir:", dir)
  #   printBoard(board)
  #   print(board)
  #   raise ValueError(f"King {6 * dir} missing from board")
  
  weights = WEIGHTS
  captures = []
  hasLegal = False
  appendCapture = captures.append

  for square in LEGAL_SQUARES:
    piece = board[square]
    pieceType = piece * dir
    if 0 < pieceType < 7:
      attackerVal = weights[pieceType]
      for dest in moveGen(square, board, castlingRights, enPassant, kingLocation, inCheck):
        hasLegal = True
        score = 0
        if dest >= 1000:
          capType = -board[dest % 1000] * dir
          capVal = weights[capType] if capType > 0 else 0
          score = 8000 + capVal * 1000 + (weights[dest // 1000] - weights[1])
        else:
          capType = -board[dest] * dir
          if capType > 0:
            score = 5000 + weights[capType] * 1000 - attackerVal
          elif capType == 0 and pieceType == 1 and abs(square - dest) in (9, 11):
            score = 5000 + weights[1] * 1000 - attackerVal
          elif inCheck:
            score = 100
        if score > 0: appendCapture((score, (square, dest)))

  if inCheck and not hasLegal:
    return -100000
  if depth <= 0 and not inCheck:
    return evaluate(board, dir, castlingRights)

  if captures: captures.sort(key=lambda x: x[0], reverse=True)
  oppTurn = not turn

  for _, (squareFrom, squareTo) in captures:
    piece = board[squareFrom] * dir
    capture = board[squareTo % 1000]
    captureType = capture * dir
    newEP = 0

    if piece == 6 or piece == 4 or captureType == -4:
      newCR = castlingRights[:]
      sideCR = 2 * turn
      if piece == 6:
        newCR[sideCR] = False
        newCR[sideCR + 1] = False
      if piece == 4:
        newCR[sideCR + (squareFrom % 10 > 1)] = False
      if captureType == -4:
        newCR[2 - sideCR + (squareTo % 10 > 1)] = False
    else:
      newCR = castlingRights

    movePiece(squareFrom, squareTo, board)
    if piece == 1 and abs(squareFrom - squareTo) == 20:
      newEP = squareTo
    score = -quiescence(board, newCR, newEP, oppTurn, -beta, -alpha, depth - 1, checkExtLeft)
    undoMove(squareFrom, squareTo, capture, board)

    if score >= beta: return beta
    if score > alpha: alpha = score

  return alpha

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
  # print(isAttacked(algebraic('C3'), chessboard, 1))
  turn = True # white to play
  while True:
    benchmark(chessboard, castlingRights, enPassant, turn)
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
        turn = not turn

# def iterativeDeepening(board, castlingRights, enPassant, turn, maxDepth = DEPTH, timeLimit = 3000):
#   startTime = time.perf_counter()
#   deadline = startTime + (timeLimit / 1000.0)
#   bestMove = None
#   completedDepth = 0
# 
#   for currentDepth in range(1, maxDepth + 1):
#     # Always finish depth 1 so we have at least one legal move
#     if currentDepth > 1 and time.perf_counter() >= deadline: break
# 
#     candidateMove = findBestMove(board[:], castlingRights[:], enPassant, turn, currentDepth)
#     if candidateMove is not None:
#       bestMove = candidateMove
#       completedDepth = currentDepth
# 
#     if time.perf_counter() >= deadline:
#       break
# 
#   elapsedMs = (time.perf_counter() - startTime) * 1000.0
#   return bestMove, completedDepth, elapsedMs

def benchmark(board, castlingRights, enPassant, turn=True):
  t0 = time.perf_counter()
  move = findBestMove(board[:], castlingRights[:], enPassant, turn)
  dt = (time.perf_counter() - t0) * 1000
  move_str = (
    f"{algebraic(move[0])}{algebraic(move[1])}" if move else "None"
  )
  print(f"move={move} ({move_str}) | time={dt:.2f} ms")
  saveTT()

demo()