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

def allMoves(turn, board, castlingRights, enPassant, WKSquare = None, BKSquare = None, ply = 0):
  moves = []
  moveAppend = moves.append
  dir = 2 * turn - 1
  if WKSquare is None: WKSquare = board.index(6)
  if BKSquare is None: BKSquare = board.index(-6)
  kingLocation = WKSquare if turn else BKSquare
  oppKing = BKSquare if turn else WKSquare
  inCheck = isAttacked(kingLocation, board, -dir)
  killer1, killer2 = killerMoves[ply] if ply < MAX_PLY else (None, None)
  
  for square in LEGAL_SQUARES:
    pieceType = board[square] * dir
    if 7 > pieceType > 0:
      pieceVal = WEIGHTS[pieceType]
      for dest in moveGen(square, board, castlingRights, enPassant, kingLocation, inCheck):
        rawCapture = board[dest % 1000]
        capture = -rawCapture * dir
        score = pieceVal
        move = (square, dest)
        if capture > 0: score = 5000 + WEIGHTS[capture] * 1000 - pieceVal
        elif move == killer1: score = 2000
        elif move == killer2: score = 1900

        # Boost checks
        movePiece(square, dest, board)
        if isAttacked(oppKing, board, dir): score += 3000
        undoMove(square, dest, rawCapture, board)

        moveAppend((score, move))
        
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

def updateKing(turn, board, WKSquare, BKSquare):
  if WKSquare is None: WKSquare = board.index(6)
  if BKSquare is None: BKSquare = board.index(-6)
  kingLocation = WKSquare if turn else BKSquare
  return WKSquare, BKSquare, kingLocation  

def computeHash(board, turn, castlingRights, enPassant):
  hash = 0
  for square in LEGAL_SQUARES:
    piece = board[square]
    if 0 < abs(piece) < 7: hash ^= Z_PIECES[square][piece + 6]
  if turn: hash ^= Z_SIDE
  for i in range(4):
    if castlingRights[i]: hash ^= Z_CASTLING[i]
  if enPassant: hash ^= Z_EP[enPassant]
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

def findBestMove(board, castlingRights, enPassant, turn, zHash = None, WKSquare = None, BKSquare = None, depth = DEPTH, alpha = -1e9, beta = 1e9, root = True, halfMoveClock = 0, repetition = None, ply = 0):
  global killerMoves
  dir = 2 * turn - 1
  oppTurn = not turn
  if depth == 0: return quiescence(board, castlingRights, enPassant, turn, zHash, WKSquare, BKSquare, alpha, beta, min(DEPTH, 4))

  origAlpha = alpha
  WKSquare, BKSquare, kingLocation = updateKing(turn, board, WKSquare, BKSquare)
  inCheck = isAttacked(kingLocation, board, -dir)
  oppKing = BKSquare if turn else WKSquare
  transHash = computeHash(board, turn, castlingRights, enPassant) if zHash is None else zHash
  transEntry = getTT(transHash)
  transMove = None
  staticEval = None

  if repetition is None: repetition = [transHash]
  if not root and (halfMoveClock >= 100 or repetition.count(transHash) >= 2): return 0

  if transEntry is not None:
    transDepth, transScore, transFlag, transMove = transEntry
    if not root and transDepth >= depth:
      if transFlag == "E": return transScore
      if transFlag == "L" and transScore > alpha: alpha = transScore
      elif transFlag == "U" and transScore < beta: beta = transScore
      if alpha >= beta: return transScore

  if not root and depth >= 3 and not inCheck and abs(beta) < 90000 and abs(alpha) < 90000:
    # Reverse Futility Pruning
    if depth <= 3:
      staticEval = evaluate(board, dir, castlingRights, WKSquare, BKSquare)
      if staticEval - 120 * depth >= beta: return staticEval
    
    # Null Move Pruning
    if halfMoveClock < 100 and repetition.count(transHash) < 2 and any(1 < board[sq] * dir < 6 for sq in LEGAL_SQUARES):
      reduction = 2 if depth < 6 else 3
      nullHash = transHash ^ Z_SIDE
      if enPassant: nullHash ^= Z_EP[enPassant]
  
      nullScore = -findBestMove(board, castlingRights[:], 0, oppTurn, nullHash, WKSquare, BKSquare, max(0, depth - 1 - reduction), -beta, -beta + 1, False, halfMoveClock + 1, repetition + [nullHash], ply + 1)
      if nullScore >= beta: return beta

  best = -1e9
  bestMove = None
  allMove = allMoves(turn, board, castlingRights, enPassant, WKSquare, BKSquare, ply)

  if transMove in allMove:
    allMove.remove(transMove)
    allMove.insert(0, transMove)

  canPrune = not root and not inCheck and depth <= 2 and abs(alpha) < 90000 and staticEval is not None and staticEval + 150 * depth <= alpha
  
  for moveIdx, (squareFrom, squareTo) in enumerate(allMove):
    piece = board[squareFrom] * dir
    capture = board[squareTo % 1000]
    captureType = capture * dir
    promote = squareTo >= 1000
    isCapture = capture != 0 or (piece == 1 and (squareFrom - squareTo) % 10)
    newHalfMove = 0 if (piece == 1 or capture) else halfMoveClock + 1

    newEP, newWK, newBK, newCR = updateNewVar(piece, captureType, squareFrom, squareTo, turn, castlingRights, WKSquare, BKSquare)
    newZHash = newHash(board, castlingRights, enPassant, turn, transHash, squareFrom, squareTo, WKSquare, BKSquare)
    
    movePiece(squareFrom, squareTo, board)
    givesCheck = isAttacked(oppKing, board, dir)

    # LMP
    LMPLimit = (6 + 4 * depth) if not root and not inCheck and depth <= 3 and abs(alpha) < 90000 else 10**9
    if moveIdx >= LMPLimit and not isCapture and not promote and not givesCheck:
      undoMove(squareFrom, squareTo, capture, board)
      continue

    # Futility Prune
    if canPrune and moveIdx > 0 and not isCapture and not promote and not givesCheck:
      undoMove(squareFrom, squareTo, capture, board)
      continue
    if moveIdx == 0: value = -findBestMove(board, newCR, newEP, oppTurn, newZHash, newWK, newBK, depth - 1, -beta, -alpha, False, newHalfMove, repetition + [newZHash], ply + 1)
    else:
      reduction = 0
      if depth >= 3 and moveIdx >= 4 and not inCheck and not isCapture and not promote and not givesCheck: reduction = 2 - (moveIdx < 10 or depth < 5)
      value = -findBestMove(board, newCR, newEP, oppTurn, newZHash, newWK, newBK, depth - 1 - reduction, -alpha - 1, -alpha, False, newHalfMove, repetition + [newZHash], ply + 1)
      if value > alpha and (reduction > 0 or value < beta): value = -findBestMove(board, newCR, newEP, oppTurn, newZHash, newWK, newBK, depth - 1, -beta, -alpha, False, newHalfMove, repetition + [newZHash], ply + 1)
    undoMove(squareFrom, squareTo, capture, board)
    
    if value > best: best, bestMove = value, (squareFrom, squareTo)
    if value > alpha: alpha = value
    if not root and alpha >= beta: 
      # Update killerMoves
      if not isCapture and ply < MAX_PLY:
        move = (squareFrom, squareTo)
        if killerMoves[ply][0] != move: killerMoves[ply][:2] = [move, killerMoves[ply][0]]
      return best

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
  
  WKSquare, BKSquare, kingLocation = updateKing(turn, board, WKSquare, BKSquare)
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
    if standPat > alpha: alpha = standPat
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
          captureVal = weights[capType] if capType > 0 else 0
          score = 8000 + captureVal * 1000 + (weights[dest // 1000] - weights[1])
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

    # Delta Pruning
    if not inCheck and squareTo < 1000:
      captureVal = WEIGHTS[-captureType] if -captureType > 0 else WEIGHTS[1]
      if captureVal <= WEIGHTS[1] and standPat + captureVal + 250 < alpha: continue
    
    newEP, newWK, newBK, newCR = updateNewVar(piece, captureType, squareFrom, squareTo, turn, castlingRights, WKSquare, BKSquare)
    newZHash = newHash(board, castlingRights, enPassant, turn, transHash, squareFrom, squareTo, WKSquare, BKSquare)

    movePiece(squareFrom, squareTo, board)
    score = -quiescence(board, newCR, newEP, oppTurn, newZHash, newWK, newBK, -beta, -alpha, depth - 1, checkExtLeft)
    undoMove(squareFrom, squareTo, capture, board)

    if score > bestScore: bestScore = score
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
  # Count in each file
  whiteFiles, blackFiles = [0] * 10, [0] * 10
  whitePawns, blackPawns = [], []
  oppDir = -dir

  # PST + piece value
  for square in LEGAL_SQUARES:
    piece = board[square]
    pieceType = piece * dir
    # Penalize pawn-attacked pieces
    if 1 < pieceType < 6:
      if board[square + 9 * oppDir] == oppDir or board[square + 11 * oppDir] == oppDir: midgame -= WEIGHTS[pieceType] // 3 * dir
    if piece == 1:
      whiteFiles[square % 10] += 1
      whitePawns.append(square)
    elif piece == -1:
      blackFiles[square % 10] += 1
      blackPawns.append(square)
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
  passedBase = int(10 * (passedMG + passedEG))
  passedScale = int(4 * (passedMG + passedEG))
  
  for col in range(1, 9):
    whiteCount = whiteFiles[col]
    if whiteCount > 1:
      midgame -= (whiteCount - 1) * (doubledMG + doubledEG)
    if whiteCount > 0 and not (whiteFiles[col - 1] or whiteFiles[col + 1]):
      midgame -= isolatedMG + isolatedEG

    blackCount = blackFiles[col]
    if blackCount > 1:
      midgame += (blackCount - 1) * (doubledMG + doubledEG)
    if blackCount > 0 and not (blackFiles[col - 1] or blackFiles[col + 1]):
      midgame += isolatedMG + isolatedEG

  # Passed pawns
  for ownPawns, enemyPawns, side, stepSign, isWhite in ((whitePawns, blackPawns, 1, -1, True), (blackPawns, whitePawns, -1, 1, False)):
    for square in ownPawns:
      row, col = square // 10, square % 10
      isPassed = True
      for enemySquare in enemyPawns:
        if abs((enemySquare % 10) - col) <= 1 and ((enemySquare // 10) - row) * stepSign > 0:
          isPassed = False
          break
      if isPassed:
        advancement = max(0, (8 - row) if isWhite else (row - 3))
        midgame += side * (passedBase + advancement ** 2 * passedScale)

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

    # Central pawn bonus
    centerSquares = (64, 65, 54, 55)
    for square in centerSquares:
      if board[square] == 1: midgame += 15
      elif board[square] == -1: midgame -= 15

    # Developed minor-piece bonus 
    for square in LEGAL_SQUARES:
      piece = board[square]
      if piece in (2, 3) and square not in WM_HOME: midgame += 12
      elif piece in (-2, -3) and square not in BM_HOME: midgame -= 12

    # Penalize blocking central pawns
    if (board[84] == 1 and board[74] != 0) or (board[85] == 1 and board[75] != 0): midgame -= 30
    if (board[34] == -1 and board[44] != 0) or (board[35] == -1 and board[45] != 0): midgame += 30
    

  MGPhase = 24 if phase > 24 else phase
  EGPhase = 24 - MGPhase
  score = (midgame * MGPhase + endgame * EGPhase) // 24
  return score * dir

def demo():
  global castlingRights, chessboard, enPassant
  turn = True # white to play
  WKSquare, BKSquare = chessboard.index(6), chessboard.index(-6)
  halfMoveClock = 0
  repetition = [computeHash(chessboard, turn, castlingRights, enPassant)]
  moves = " "
  while moves:
    zHash = computeHash(chessboard, turn, castlingRights, enPassant)
    t0 = time.perf_counter()
    killerMoves = [[None, None] for _ in range(MAX_PLY)]
    move = findBestMove(chessboard[:], castlingRights[:], enPassant, turn, zHash, WKSquare, BKSquare, DEPTH, -1e9, 1e9, True, halfMoveClock, repetition[:])
    dt = (time.perf_counter() - t0) * 1000
    move_str = f"{algebraic(move[0])}{algebraic(move[1])}" if move else "None"
    print(f"move={move} ({move_str}) | time={dt:.2f} ms")
    
    printBoard(chessboard)
    if halfMoveClock >= 100:
      print("Draw by 50-move rule.")
      break
    if repetition.count(zHash) >= 3:
      print("Draw by threefold repetition.")
      break
    moves = input().upper().split()
    for move in moves:
      squareFrom = algebraic(move[:2])
      squareTo = algebraic(move[2:])
      dir = 2 * turn - 1
      piece = chessboard[squareFrom] * dir
      capture = chessboard[squareTo % 1000] * dir
      isCapture = capture != 0 or (piece == 1 and (squareFrom - squareTo) % 10)
      kingLocation = WKSquare if turn else BKSquare
      legalMoves = moveGen(squareFrom, chessboard, castlingRights, enPassant, kingLocation)
      if piece > 0 and squareTo in legalMoves:
        halfMoveClock = 0 if (piece == 1 or isCapture) else halfMoveClock + 1
        enPassant = 0
        movePiece(squareFrom, squareTo, chessboard)
        enPassant, WKSquare, BKSquare, castlingRights = updateNewVar(piece, capture, squareFrom, squareTo, turn, castlingRights, WKSquare, BKSquare)
        turn = not turn
        repetition.append(computeHash(chessboard, turn, castlingRights, enPassant))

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

def warmUpTables(games=10, maxPlies=40, depth=4, saveEveryGame=True):
  global castlingRights, chessboard, enPassant, killerMoves
  startBoard = chessboard[:]
  startCR = castlingRights[:]
  startEP = enPassant

  for gameIdx in range(games):
    board = startBoard[:]
    CR = startCR[:]
    EP = startEP
    turn = True
    WKSquare, BKSquare = board.index(6), board.index(-6)
    zHash = computeHash(board, turn, CR, EP)
    halfMoveClock = 0
    repetition = [zHash]

    for _ in range(maxPlies):
      dir = 2 * turn - 1
      kingLocation = WKSquare if turn else BKSquare
      inCheck = isAttacked(kingLocation, board, -dir)

      # Stop early on checkmate or stalemate
      hasAnyMove = False
      for square in LEGAL_SQUARES:
        if board[square] * dir > 0 and moveGen(square, board, CR, EP, kingLocation, inCheck):
          hasAnyMove = True
          break
      if not hasAnyMove: break

      if halfMoveClock >= 100 or repetition.count(zHash) >= 3: break

      killerMoves = [[None, None] for _ in range(MAX_PLY)]
      move = findBestMove(board[:], CR[:], EP, turn, zHash, WKSquare, BKSquare, depth, -1e9, 1e9, True, halfMoveClock, repetition)
      if move is None: break

      squareFrom, squareTo = move
      piece = board[squareFrom] * dir
      capture = board[squareTo % 1000]
      captureType = capture * dir
      isCapture = capture != 0 or (piece == 1 and (squareFrom - squareTo) % 10)

      halfMoveClock = 0 if (piece == 1 or isCapture) else halfMoveClock + 1

      zHash = newHash(board, CR, EP, turn, zHash, squareFrom, squareTo, WKSquare, BKSquare)
      movePiece(squareFrom, squareTo, board)
      EP, WKSquare, BKSquare, CR = updateNewVar(piece, captureType, squareFrom, squareTo, turn, CR, WKSquare, BKSquare)
      turn = not turn
      repetition.append(computeHash(board, turn, CR, EP))

    if saveEveryGame:
      saveTT()
      saveQT()
    
    print(f"Game {gameIdx + 1}/{games} | TT={len(TRANS_TABLE)} QT={len(Q_TABLE)}")
    printBoard(board)

  if not saveEveryGame:
    saveTT()
    saveQT()

# warmUpTables(10, 80, DEPTH)
demo()