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

moveOffsets = [9, 11, 1, 10]

KNIGHT_MOVES = [[42, 33], [43, 41, 34], [44, 42, 35, 31], [45, 43, 36, 32], [46, 44, 37, 33], [47, 45, 38, 34], [48, 46, 35], [47, 36], [], [], [52, 43, 23], [53, 51, 44, 24], [54, 52, 45, 21, 41, 25], [55, 53, 46, 22, 42, 26], [56, 54, 47, 23, 43, 27], [57, 55, 48, 24, 44, 28], [58, 56, 25, 45], [57, 26, 46], [], [], [62, 22, 53, 33], [63, 21, 61, 23, 54, 34], [64, 22, 62, 24, 55, 31, 51, 35], [65, 23, 63, 25, 56, 32, 52, 36], [66, 24, 64, 26, 57, 33, 53, 37], [67, 25, 65, 27, 58, 34, 54, 38], [68, 26, 66, 28, 35, 55], [27, 67, 36, 56], [], [], [72, 32, 63, 43], [73, 31, 71, 33, 64, 44], [74, 32, 72, 34, 65, 41, 61, 45], [75, 33, 73, 35, 66, 42, 62, 46], [76, 34, 74, 36, 67, 43, 63, 47], [77, 35, 75, 37, 68, 44, 64, 48], [78, 36, 76, 38, 45, 65], [37, 77, 46, 66], [], [], [82, 42, 73, 53], [83, 41, 81, 43, 74, 54], [84, 42, 82, 44, 75, 51, 71, 55], [85, 43, 83, 45, 76, 52, 72, 56], [86, 44, 84, 46, 77, 53, 73, 57], [87, 45, 85, 47, 78, 54, 74, 58], [88, 46, 86, 48, 55, 75], [47, 87, 56, 76], [], [], [92, 52, 83, 63], [93, 51, 91, 53, 84, 64], [94, 52, 92, 54, 85, 61, 81, 65], [95, 53, 93, 55, 86, 62, 82, 66], [96, 54, 94, 56, 87, 63, 83, 67], [97, 55, 95, 57, 88, 64, 84, 68], [98, 56, 96, 58, 65, 85], [57, 97, 66, 86], [], [], [62, 93, 73], [61, 63, 94, 74], [62, 64, 95, 71, 91, 75], [63, 65, 96, 72, 92, 76], [64, 66, 97, 73, 93, 77], [65, 67, 98, 74, 94, 78], [66, 68, 75, 95], [67, 76, 96], [], [], [72, 83], [71, 73, 84], [72, 74, 81, 85], [73, 75, 82, 86], [74, 76, 83, 87], [75, 77, 84, 88], [76, 78, 85], [77, 86]]

KING_MOVES = [[32, 22, 31], [31, 33, 23, 21, 32], [32, 34, 24, 22, 33], [33, 35, 25, 23, 34], [34, 36, 26, 24, 35], [35, 37, 27, 25, 36], [36, 38, 28, 26, 37], [37, 27, 38], [], [], [22, 42, 32, 41, 21], [41, 23, 43, 21, 33, 31, 42, 22], [42, 24, 44, 22, 34, 32, 43, 23], [43, 25, 45, 23, 35, 33, 44, 24], [44, 26, 46, 24, 36, 34, 45, 25], [45, 27, 47, 25, 37, 35, 46, 26], [46, 28, 48, 26, 38, 36, 47, 27], [47, 27, 37, 48, 28], [], [], [32, 52, 42, 51, 31], [51, 33, 53, 31, 43, 41, 52, 32], [52, 34, 54, 32, 44, 42, 53, 33], [53, 35, 55, 33, 45, 43, 54, 34], [54, 36, 56, 34, 46, 44, 55, 35], [55, 37, 57, 35, 47, 45, 56, 36], [56, 38, 58, 36, 48, 46, 57, 37], [57, 37, 47, 58, 38], [], [], [42, 62, 52, 61, 41], [61, 43, 63, 41, 53, 51, 62, 42], [62, 44, 64, 42, 54, 52, 63, 43], [63, 45, 65, 43, 55, 53, 64, 44], [64, 46, 66, 44, 56, 54, 65, 45], [65, 47, 67, 45, 57, 55, 66, 46], [66, 48, 68, 46, 58, 56, 67, 47], [67, 47, 57, 68, 48], [], [], [52, 72, 62, 71, 51], [71, 53, 73, 51, 63, 61, 72, 52], [72, 54, 74, 52, 64, 62, 73, 53], [73, 55, 75, 53, 65, 63, 74, 54], [74, 56, 76, 54, 66, 64, 75, 55], [75, 57, 77, 55, 67, 65, 76, 56], [76, 58, 78, 56, 68, 66, 77, 57], [77, 57, 67, 78, 58], [], [], [62, 82, 72, 81, 61], [81, 63, 83, 61, 73, 71, 82, 62], [82, 64, 84, 62, 74, 72, 83, 63], [83, 65, 85, 63, 75, 73, 84, 64], [84, 66, 86, 64, 76, 74, 85, 65], [85, 67, 87, 65, 77, 75, 86, 66], [86, 68, 88, 66, 78, 76, 87, 67], [87, 67, 77, 88, 68], [], [], [72, 92, 82, 91, 71], [91, 73, 93, 71, 83, 81, 92, 72], [92, 74, 94, 72, 84, 82, 93, 73], [93, 75, 95, 73, 85, 83, 94, 74], [94, 76, 96, 74, 86, 84, 95, 75], [95, 77, 97, 75, 87, 85, 96, 76], [96, 78, 98, 76, 88, 86, 97, 77], [97, 77, 87, 98, 78], [], [], [82, 92, 81], [83, 81, 93, 91, 82], [84, 82, 94, 92, 83], [85, 83, 95, 93, 84], [86, 84, 96, 94, 85], [87, 85, 97, 95, 86], [88, 86, 98, 96, 87], [87, 97, 88]]

WEIGHTS = (0, 100, 320, 330, 500, 900, 0, 0)

castlingRights = [True, True, True, True] # black QS, black KS, white QS, white KS
enPassant = 0 # what square can en-passant capture

def moveGen(square, board, castlingRights, enPassant):
  moves = []
  piece = board[square]
  dir = 2 * (piece > 0) - 1
  pieceType = piece * dir

  # check if not empty
  if pieceType in [0, 7]: return []
  
  kingLocation = square if pieceType == 6 else board.index(6 * dir)
  inCheck = isAttacked(kingLocation, board, -dir)

  if pieceType == 1:
    # pawn forward
    if board[dest := square - 10 * dir] == 0:
      # promotion
      moves.extend((2, 3, 4, 5) if dest // 10 == 9 - 7 * (piece > 0) else (dest,))
      if board[dest := square - 20 * dir] == 0 and square // 10 == 3 + 5 * (piece > 0): moves.append(dest)

    # pawn captures
    if -7 < board[dest := square - 9 * dir] * dir < 0 or (board[dest] == 0 and square + dir == enPassant): moves.append(dest)
    if -7 < board[dest := square - 11 * dir] * dir < 0 or (board[dest] == 0 and square - dir == enPassant): moves.append(dest)
  elif pieceType == 2:
    for dest in KNIGHT_MOVES[square - 21]:
      if board[dest] * dir <= 0:
        moves.append(dest)
  elif pieceType == 6:
    for dest in KING_MOVES[square - 21]:
      if board[dest] * dir <= 0 and not isAttacked(dest, board, -dir):
        moves.append(dest)

    # castling
    if not inCheck:
      castlingQS, castlingKS = castlingRights[2 * (piece > 0):][:2]
      if not any(board[square - 3:square]) and castlingQS:
        if not (isAttacked(square - 1, board, -dir) or isAttacked(square - 2, board, -dir)):
          moves.append(square - 2)
      if not any(board[square + 1:square + 3]) and castlingKS:
        if not (isAttacked(square + 1, board, -dir) or isAttacked(square + 2, board, -dir)):
          moves.append(square + 2)
  else:
    for offset in moveOffsets[2 * (pieceType == 4):2 * (pieceType > 3) + 2]:
      dest = square; pieceOn = 0
      while pieceOn == 0:
        pieceOn = board[dest := dest + offset]
        # if square attacked is not an allied piece
        if -7 < pieceOn * dir <= 0: moves.append(dest)
        
      dest = square; pieceOn = 0
      while pieceOn == 0:
        pieceOn = board[dest := dest - offset]
        # if square attacked is not an allied piece
        if -7 < pieceOn * dir <= 0: moves.append(dest)

  # filter legal moves
  newBoard = board[:]; newBoard[square] = 0
  pinned = isAttacked(kingLocation, newBoard, -dir)
  canEP = pieceType == 1 and (square + dir == enPassant or square - dir == enPassant);
  if pieceType != 6 and (inCheck or pinned or canEP):
    legalMoves = []
    for dest in moves:
      movePiece(square, dest, newBoard := board[:]) 
      if not isAttacked(kingLocation, newBoard, -dir):
        legalMoves.append(dest)
    return legalMoves
  else:
    return moves

def isAttacked(square, board, dir):
  if board[square] == 7: return False
  if board[square + 9 * dir] == dir or board[square + 11 * dir] == dir: return True
  if any([board[dest] == 2 * dir for dest in KNIGHT_MOVES[square - 21]]): return True
  if any([board[dest] == 6 * dir for dest in KING_MOVES[square - 21]]): return True
  for offset in moveOffsets:
    dest = square; pieceOn = 0
    while pieceOn == 0:
      pieceOn = board[dest := dest + offset]
      # if square attacked is not an allied piece
      if offset in [9, 11] and pieceOn * dir in [3, 5]: return True
      if offset in [1, 10] and pieceOn * dir in [4, 5]: return True
      
    dest = square; pieceOn = 0
    while pieceOn == 0:
      pieceOn = board[dest := dest - offset]
      # if square attacked is not an allied piece
      if offset in [9, 11] and pieceOn * dir in [3, 5]: return True
      if offset in [1, 10] and pieceOn * dir in [4, 5]: return True
  return False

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

def allMoves(turn, board, castlingRights, enPassant):
  global WEIGHTS
  moves = []
  dir = 2 * turn - 1
  for square in range(21,99):
    pieceType = board[square] * dir
    if 7 > pieceType > 0:
      pieceVal = WEIGHTS[pieceType]
      for dest in moveGen(square, board, castlingRights, enPassant):
        moves.append((-(WEIGHTS[capture] * 1000 - pieceVal) if (capture := board[dest] * -dir) > 0 else pieceVal, (square, dest)))
  moves.sort(key = lambda x: x[0])
  return [move[-1] for move in moves]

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
  # start = time.perf_counter()
  allMove = allMoves(turn, board, castlingRights, enPassant)
  # end = time.perf_counter()
  # print(f"allMove() elapsed: {end - start:.6f} seconds")
  for squareFrom, squareTo in allMove:
    hasMove = True
    newBoard = board[:]
    newCR = castlingRights[:]
    piece = newBoard[squareFrom] * dir
    capture = newBoard[squareTo] * dir
    newEP = 0

    if piece == 6 or piece == 4 or capture == -4:
      newCR = castlingRights[:]
      if piece == 6:
        newCR[2 * turn:][:2] = False, False
      if piece == 4:
        newCR[2 * turn + (squareFrom % 10 > 1)] = False
      if capture == -4:
        newCR[2 * turn + (squareTo % 10 > 1) - 2] = False
    else:
      newCR = castlingRights

    newBoard = board[:]
    movePiece(squareFrom, squareTo, newBoard)
    if piece == 1 and abs(squareFrom - squareTo) == 20:
      newEP = squareTo
      
    value = -findBestMove(depth - 1, newBoard, newCR, newEP, not turn, -beta, -alpha, False)
    if value > best: best, bestMove = value, (squareFrom, squareTo)
    if value > alpha: alpha = value
    if not root and alpha >= beta: return best

  if not hasMove: return (-100000 - depth) * isAttacked(board.index(6 * dir), board, -dir)
  return bestMove if root else best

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
        if piece == 1 and abs(squareFrom - squareTo) == 20: enPassant = squareTo
        if piece == 6: castlingRights[2 * turn: 2 * turn + 2] = False, False
        if piece == 4: castlingRights[2 * turn + (squareFrom % 10 > 1)] = False
        if capture == -4: castlingRights[2 * turn + (squareTo % 10 > 1) - 2] = False
        benchmark(chessboard, castlingRights, enPassant, not turn)
        turn = not turn

def benchmark(board, castlingRights, enPassant, turn=True):
  t0 = time.perf_counter()
  move = findBestMove(5, board[:], castlingRights[:], enPassant, turn)
  dt = (time.perf_counter() - t0) * 1000
  move_str = (
      f"{algebraic(move[0])}{algebraic(move[1])}" if move else "None"
  )
  print(f"move={move} ({move_str}) | time={dt:.2f} ms")

# benchmark(chessboard, castlingRights, enPassant)
demo()
printBoard(highlightMove([32] + moveGen(32, chessboard, castlingRights, 0), chessboard))