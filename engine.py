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
        for i in range(2, 6): moveAppend(i * 1000 + dest)
      else: moveAppend(dest)
      if board[dest := square - 20 * dir] == 0 and square // 10 == 3 + 5 * (piece > 0): moveAppend(dest)

    # pawn captures
    if -7 < board[dest := square - 9 * dir] * dir < 0 or (board[dest] == 0 and square + dir == enPassant):
      if dest // 10 == 9 - 7 * (piece > 0):
        for i in range(2, 6): moveAppend(i * 1000 + dest)
      else: moveAppend(dest)
    if -7 < board[dest := square - 11 * dir] * dir < 0 or (board[dest] == 0 and square - dir == enPassant):
      if dest // 10 == 9 - 7 * (piece > 0):
        for i in range(2, 6): moveAppend(i * 1000 + dest)
      else: moveAppend(dest)
  elif pieceType == 2:
    for dest in KNIGHT_MOVES[square - 21]:
      if board[dest] * dir <= 0: moveAppend(dest)
  elif pieceType == 6:
    board[square] = 0
    for dest in KING_MOVES[square - 21]:
      if board[dest] * dir <= 0 and not isAttacked(dest, board, oppDir): moveAppend(dest)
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
    # Sliding pieces
    for offset in (9, 11, 1, 10)[2 * (pieceType == 4):2 * (pieceType > 3) + 2]:
      dest = square; pieceOn = 0
      while pieceOn == 0:
        pieceOn = board[dest := dest + offset]
        if -7 < pieceOn * dir <= 0: moveAppend(dest)
        
      dest = square; pieceOn = 0
      while pieceOn == 0:
        pieceOn = board[dest := dest - offset]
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
  
  # if square attacked is not an allied piece
  for offset in (9, 11):
    dest = square; pieceOn = 0
    while pieceOn == 0:
      pieceOn = board[dest := dest + offset]
      if pieceOn == BISHOP or pieceOn == QUEEN: return True

    dest = square; pieceOn = 0
    while pieceOn == 0:
      pieceOn = board[dest := dest - offset]
      if pieceOn == BISHOP or pieceOn == QUEEN: return True
  for offset in (1, 10):
    dest = square; pieceOn = 0
    while pieceOn == 0:
      pieceOn = board[dest := dest + offset]
      if pieceOn == ROOK or pieceOn == QUEEN: return True

    dest = square; pieceOn = 0
    while pieceOn == 0:
      pieceOn = board[dest := dest - offset]
      if pieceOn == ROOK or pieceOn == QUEEN: return True
  return False

def allMoves(turn, board, castlingRights, enPassant, kingLocation = None):
  moves = []
  moveAppend = moves.append
  dir = 2 * turn - 1
  if kingLocation is None: kingLocation = board.index(6 * dir)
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
  
  # Castling
  if pieceType == 6 and abs(distance) == 2:
    if distance < 0: movePiece(squareFrom + 3, squareFrom + 1, board)
    else: movePiece(squareFrom - 4, squareFrom - 1, board)

  # En passant
  if pieceType == 1:
    if distance % 10 and board[squareTo] == 0: board[squareTo + dir * 10] = 0
  
  board[squareFrom], board[squareTo] = 0, board[squareFrom]

def undoMove(squareFrom, squareTo, capture, board):
  promote = squareTo // 1000
  if squareTo >= 1000: squareTo %= 1000
  piece = board[squareTo]
  dir = 2 * (piece > 0) - 1
  pieceType = piece * dir
  distance = squareFrom - squareTo
  
  # Castling
  if pieceType == 6 and abs(distance) == 2:
    if distance < 0:
      board[squareFrom + 3] = board[squareFrom + 1]
      board[squareFrom + 1] = 0
    else:
      board[squareFrom - 4] = board[squareFrom - 1]
      board[squareFrom - 1] = 0

  # En passant
  if pieceType == 1 and distance % 10 and capture == 0: board[squareTo + dir * 10] = -dir
  if promote:
    board[squareFrom] = dir
    board[squareTo] = capture
  else: board[squareFrom], board[squareTo] = piece, capture

def updateNewVar(piece, captureType, squareFrom, squareTo, turn, castlingRights, WKSquare, BKSquare):
  if piece == 6 or piece == 4 or captureType == -4:
    newCR = castlingRights[:]
    sideCR = 2 * turn
    if piece == 6: newCR[sideCR:sideCR + 2] = [False, False]
    if piece == 4: newCR[sideCR + (squareFrom % 10 > 1)] = False
    if captureType == -4: newCR[2 - sideCR + (squareTo % 10 > 1)] = False
  else: newCR = castlingRights

  newEP = 0
  if piece == 1 and abs(squareFrom - squareTo) == 20: newEP = squareTo
  newWK = squareTo if (piece == 6 and turn) else WKSquare
  newBK = squareTo if (piece == 6 and not turn) else BKSquare

  return newEP, newWK, newBK, newCR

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

def newHash(board, castlingRights, enPassant, turn, zHash, squareFrom, squareTo, WKSquare = None, BKSquare = None):
  piece = board[squareFrom]
  dir = 2 * (piece > 0) - 1
  pieceType = piece * dir

  promote = (squareTo // 1000) if squareTo >= 1000 else 0
  squareTo %= 1000
  capture = board[squareTo]
  captureType = capture * dir
  distance = squareFrom - squareTo

  zHash ^= Z_SIDE

  # Remove piece & captured piece
  zHash ^= Z_PIECES[squareFrom][piece + 6]
  if capture: zHash ^= Z_PIECES[squareTo][capture + 6]
  if pieceType == 1 and distance % 10 and capture == 0:
    EPSquare = squareTo + dir * 10
    EPPawn = board[EPSquare]
    if EPPawn: zHash ^= Z_PIECES[EPSquare][EPPawn + 6]

  # Castling
  if pieceType == 6 and abs(distance) == 2:
    rook = 4 * dir + 6
    if distance < 0: zHash ^= Z_PIECES[squareFrom + 3][rook] ^ Z_PIECES[squareFrom + 1][rook]
    else: zHash ^= Z_PIECES[squareFrom - 4][rook] ^ Z_PIECES[squareFrom - 1][rook]
  
  newEP, _, _, newCR = updateNewVar(pieceType, captureType, squareFrom, squareTo, turn, castlingRights, WKSquare, BKSquare)
  if pieceType == 6 or pieceType == 4 or captureType == -4:
    for i in range(4):
      if castlingRights[i] != newCR[i]: zHash ^= Z_CASTLING[i]

  # Add piece on squareTo
  placedPiece = (promote * dir) if promote else piece
  zHash ^= Z_PIECES[squareTo][placedPiece + 6]

  # Update EP
  if enPassant: zHash ^= Z_EP[enPassant]
  if newEP: zHash ^= Z_EP[newEP]

  return zHash

def findBestMove(board, castlingRights, enPassant, turn, zHash = None, WKSquare = None, BKSquare = None, depth = DEPTH, alpha = -1e9, beta = 1e9, root = True):
  dir = 2 * turn - 1
  if depth == 0: return quiescence(board, castlingRights, enPassant, turn, zHash, WKSquare, BKSquare, alpha, beta, min(DEPTH, 4))

  if WKSquare is None: WKSquare = board.index(6)
  if BKSquare is None: BKSquare = board.index(-6)
  kingLocation = WKSquare if turn else BKSquare

  origAlpha = alpha
  transHash = computeHash(board, turn, castlingRights, enPassant) if zHash is None else zHash
  transEntry = getTT(transHash)
  transMove = None

  if transEntry is not None:
    transDepth, transScore, transFlag, transMove = transEntry
    if not root and transDepth >= depth:
      if transFlag == "E": return transScore
      if transFlag == "L" and transScore > alpha: alpha = transScore
      elif transFlag == "U" and transScore < beta: beta = transScore
      if alpha >= beta: return transScore

  best = -1e9
  bestMove = None
  oppTurn = not turn
  allMove = allMoves(turn, board, castlingRights, enPassant, kingLocation)

  if transMove in allMove:
    allMove.remove(transMove)
    allMove.insert(0, transMove)
  
  for squareFrom, squareTo in allMove:
    piece = board[squareFrom] * dir
    capture = board[squareTo % 1000]
    captureType = capture * dir

    newEP, newWK, newBK, newCR = updateNewVar(piece, captureType, squareFrom, squareTo, turn, castlingRights, WKSquare, BKSquare)
    newZHash = newHash(board, castlingRights, enPassant, turn, transHash, squareFrom, squareTo, WKSquare, BKSquare)
    
    movePiece(squareFrom, squareTo, board)
    value = -findBestMove(board, newCR, newEP, oppTurn, newZHash, newWK, newBK, depth - 1, -beta, -alpha, False)
    undoMove(squareFrom, squareTo, capture, board)
    
    if value > best: best, bestMove = value, (squareFrom, squareTo)
    if value > alpha: alpha = value
    if not root and alpha >= beta: return best

  if not allMove: return (-100000 - depth) if isAttacked(kingLocation, board, -dir) else 0

  if best <= origAlpha: flag = "U"
  elif best >= beta: flag = "L"
  else: flag = "E"
  putTT(transHash, depth, best, flag, bestMove)
  
  return bestMove if root else best

def quiescence(board, castlingRights, enPassant, turn, transHash = None, WKSquare = None, BKSquare = None, alpha = -1e9, beta = 1e9, depth = DEPTH, checkExtLeft = 2):
  dir = 2 * turn - 1
  oppDir = -dir
  origAlpha = alpha
  standPat = evaluate(board, dir, castlingRights, WKSquare, BKSquare)
  
  if WKSquare is None: WKSquare = board.index(6)
  if BKSquare is None: BKSquare = board.index(-6)
  kingLocation = WKSquare if turn else BKSquare
  inCheck = isAttacked(kingLocation, board, oppDir)

  if transHash is None: transHash = computeHash(board, turn, castlingRights, enPassant)

  qEntry = getQT(transHash)
  if qEntry is not None:
    qDepth, qScore, qFlag = qEntry
    if qDepth >= depth:
      if qFlag == "E": return qScore
      if qFlag == "L" and qScore > alpha: alpha = qScore
      elif qFlag == "U" and qScore < beta: beta = qScore
      if alpha >= beta: return qScore

  if not inCheck:
    if depth <= 0:
      putQT(transHash, depth, standPat, "E")
      return standPat
    if standPat >= beta:
      putQT(transHash, depth, beta, "L")
      return beta
    if standPat > alpha:
      alpha = standPat
  else:
    if checkExtLeft > 0:
      depth += 1
      checkExtLeft -= 1
  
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
          if capType > 0: score = 5000 + weights[capType] * 1000 - attackerVal
          elif capType == 0 and pieceType == 1 and abs(square - dest) in (9, 11): score = 5000 + weights[1] * 1000 - attackerVal
          elif inCheck: score = 100
        if score > 0: appendCapture((score, (square, dest)))

  if inCheck and not hasLegal: 
    putQT(transHash, depth, -100000, "E")
    return -100000
  if depth <= 0 and not inCheck: 
    evalScore = evaluate(board, dir, castlingRights, WKSquare, BKSquare)
    putQT(transHash, depth, evalScore, "E")
    return evalScore

  if captures: captures.sort(key=lambda x: x[0], reverse=True)
  oppTurn = not turn
  bestScore = standPat if not inCheck else -1e9

  for _, (squareFrom, squareTo) in captures:
    piece = board[squareFrom] * dir
    capture = board[squareTo % 1000]
    captureType = capture * dir
    
    newEP, newWK, newBK, newCR = updateNewVar(piece, captureType, squareFrom, squareTo, turn, castlingRights, WKSquare, BKSquare)
    newZHash = newHash(board, castlingRights, enPassant, turn, transHash, squareFrom, squareTo, WKSquare, BKSquare)

    movePiece(squareFrom, squareTo, board)
    score = -quiescence(board, newCR, newEP, oppTurn, newZHash, newWK, newBK, -beta, -alpha, depth - 1, checkExtLeft)
    undoMove(squareFrom, squareTo, capture, board)

    if score >= beta: 
      putQT(transHash, depth, score, "L")
      return beta
    if score > alpha: alpha = score

  result = alpha if not inCheck else (bestScore if captures else -1e9)
  if not inCheck or captures: putQT(transHash, depth, result, "U" if result <= origAlpha else "E")
  return result

def evaluate(board, dir, castlingRights, WKSquare = None, BKSquare = None):
  midgame, endgame = 0, 0
  whiteMG, blackMG = WHITE_MG, BLACK_MG
  whiteEG, blackEG = WHITE_EG, BLACK_EG
  phase, gamePhase = 0, PHASE
  whiteFiles, blackFiles = [[] for _ in range(10)], [[] for _ in range(10)]

  # PST + piece value
  for square in LEGAL_SQUARES:
    piece = board[square]
    if piece == 1: whiteFiles[square % 10].append(square)
    elif piece == -1: blackFiles[square % 10].append(square)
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

  # Pawn structure
  EGWeight = min(max(24 - phase, 0), 24) / 24
  MGWeight = 1 - EGWeight
  doubledMG, doubledEG = int(10 * MGWeight), int(18 * EGWeight)
  isolatedMG, isolatedEG = int(12 * MGWeight), int(18 * EGWeight)
  passedEG, passedMG = 0.4 * MGWeight, 1.4 * EGWeight
  for color in (0, 1):
    side = 2 * color - 1
    ownFiles, enemyFiles = (whiteFiles, blackFiles)[::side]
    for col in range(1, 9):
      colPawns = ownFiles[col]
      if not colPawns: continue

      # Doubled pawns
      pawnCount = len(colPawns)
      if pawnCount > 1: midgame -= side * (pawnCount - 1) * (doubledMG + doubledEG)

      # Isolated pawns
      if not (ownFiles[col - 1] or ownFiles[col + 1]): midgame -= side * (isolatedMG + isolatedEG)

      # Passed pawns
      for square in colPawns:
        passed = True
        row = square // 10
        for checkCol in (col - 1, col, col + 1):
          for enemySquare in enemyFiles[checkCol]:
            enemyRow = enemySquare // 10
            if side * enemyRow < side * row:
              passed = False
              break
          if not passed: break

        if passed:
          advancement = max(0, (8 - row) if color else (row - 3))
          midgame += int(side * (10 + advancement ** 2 * 4) * (passedMG + passedEG))

  if phase > 14:
    # Castling rights lost?
    if not (castlingRights[2] or castlingRights[3]):
      if WKSquare in WK_HOME: midgame -= 25
    if not (castlingRights[0] or castlingRights[1]):
      if BKSquare in BK_HOME: midgame += 25

    # Pawn shield?
    if board[97] == 6:
      for square in WK_SHIELD:
        if board[square] != 1: midgame -= 12
    elif board[93] == 6:
      for square in WQ_SHIELD:
        if board[square] != 1: midgame -= 12
    if board[27] == -6:
      for square in BK_SHIELD:
        if board[square] != -1: midgame += 12
    elif board[23] == -6:
      for square in BQ_SHIELD:
        if board[square] != -1: midgame += 12

  # Development?
  if phase > 16:
    for square in WM_HOME:
      if board[square] in (2, 3): midgame -= 15
    for square in BM_HOME:
      if board[square] in (-2, -3): midgame += 15

  MGPhase = 24 if phase > 24 else phase
  EGPhase = 24 - MGPhase
  score = (midgame * MGPhase + endgame * EGPhase) // 24
  return score * dir

def demo():
  global castlingRights, chessboard, enPassant
  turn = True # white to play
  WKSquare, BKSquare = chessboard.index(6), chessboard.index(-6)
  moves = " "
  while moves:
    benchmark(chessboard, castlingRights, enPassant, WKSquare, BKSquare, turn)
    printBoard(chessboard)
    moves = input().upper().split()
    for move in moves:
      squareFrom = algebraic(move[:2])
      squareTo = algebraic(move[2:])
      dir = 2 * turn - 1
      piece = chessboard[squareFrom] * dir
      capture = chessboard[squareTo] * dir
      kingLocation = WKSquare if turn else BKSquare
      legalMoves = moveGen(squareFrom, chessboard, castlingRights, enPassant, kingLocation)
      if piece > 0 and squareTo in legalMoves:
        enPassant = 0
        movePiece(squareFrom, squareTo, chessboard)
        enPassant, WKSquare, BKSquare, castlingRights = updateNewVar(piece, capture, squareFrom, squareTo, turn, castlingRights, WKSquare, BKSquare)
        turn = not turn

  saveTT()
  saveQT()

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

def benchmark(board, castlingRights, enPassant, WKSquare, BKSquare, turn=True):
  t0 = time.perf_counter()
  move = findBestMove(board[:], castlingRights[:], enPassant, turn, None, WKSquare, BKSquare)
  dt = (time.perf_counter() - t0) * 1000
  move_str = (
    f"{algebraic(move[0])}{algebraic(move[1])}" if move else "None"
  )
  print(f"move={move} ({move_str}) | time={dt:.2f} ms")

demo()