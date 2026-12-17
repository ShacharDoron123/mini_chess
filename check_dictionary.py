import json
from constants import *
from board import Board

# בדיקות נכונות למילון (data.json). הקובץ רק קורא את המילון ולא משנה אותו.
# המפתח במילון הוא הלוח כמחרוזת של 25 תווים (שורה אחרי שורה, "." היא משבצת ריקה),
# והערך הוא [ניקוד ממוצע, כמה פעמים הלוח הופיע].
# הניקוד במילון הוא מנקודת המבט של הלבן: ניקוד גבוה טוב ללבן וניקוד נמוך טוב לשחור.

GAMMA = 0.9
WIN_SCORE = 1
LOOSE_SCORE = -1
ONE_BEFORE_WIN = GAMMA * WIN_SCORE  # לוח אחד לפני ניצחון הלבן: 0.9
ONE_BEFORE_LOOSE = GAMMA * LOOSE_SCORE  # לוח אחד לפני ניצחון השחור: -0.9
TOLERANCE = 0.000000001  # הניקוד הוא ממוצע של מספרים עשרוניים, לכן משווים עם סטייה קטנה מאוד
EMPTY_IN_KEY = "."
SAMPLE_SIZE = 1000  # בבדיקה 2 בודקים רק את הלוחות הראשונים, כי בדיקת מהלכים לוקחת זמן
DEMO_BOARDS = 2  # כמה לוחות להדפיס כדוגמה

print("טוען את המילון (לוקח בערך דקה)...")
with open("data.json", 'r') as file:
    data = json.load(file)
print(f"מספר הלוחות במילון: {len(data)}")


def print_board(board_str):
    # מדפיס לוח מהמחרוזת שלו: שורה אחרי שורה
    for row in range(BOARD_ROWS):
        row_str = board_str[row * BOARD_COLS:(row + 1) * BOARD_COLS]
        print(" ".join(row_str))


# ---------------------------------------------------------------------------
# בדיקה 1: הלוח האחרון במשחק. כשמלך נאכל המשחק נגמר, ולכן הלוח הזה מקבל בדיוק 1 או -1.
# אם אין מלך שחור על הלוח - הלבן ניצח (ניקוד 1). אם אין מלך לבן - השחור ניצח (ניקוד -1).
# ---------------------------------------------------------------------------
print("\n=== בדיקה 1: הלוח האחרון במשחק (ניקוד 1 או -1) ===")
white_won_boards = 0
white_won_ok = 0
black_won_boards = 0
black_won_ok = 0
white_won_examples = []
black_won_examples = []
wrong_examples = []

for board, value in data.items():
    score = float(value[0])
    if BLACK_KING not in board:
        white_won_boards = white_won_boards + 1
        if abs(score - WIN_SCORE) < TOLERANCE:
            white_won_ok = white_won_ok + 1
            if len(white_won_examples) < DEMO_BOARDS:
                white_won_examples.append(board)
        elif len(wrong_examples) < DEMO_BOARDS:
            wrong_examples.append((board, score))
    elif WHITE_KING not in board:
        black_won_boards = black_won_boards + 1
        if abs(score - LOOSE_SCORE) < TOLERANCE:
            black_won_ok = black_won_ok + 1
            if len(black_won_examples) < DEMO_BOARDS:
                black_won_examples.append(board)
        elif len(wrong_examples) < DEMO_BOARDS:
            wrong_examples.append((board, score))

print(f"לוחות בלי מלך שחור (הלבן ניצח): {white_won_boards}, מהם עם ניקוד 1: {white_won_ok}")
print(f"לוחות בלי מלך לבן (השחור ניצח): {black_won_boards}, מהם עם ניקוד -1: {black_won_ok}")

if white_won_ok == white_won_boards and black_won_ok == black_won_boards:
    print("תוצאה: כל הלוחות האחרונים קיבלו בדיוק 1 או -1")
else:
    print("תוצאה: נמצאו לוחות אחרונים עם ניקוד שגוי, למשל:")
    for board, score in wrong_examples:
        print("מחרוזת:", board, "| ניקוד:", score)
        print_board(board)

print("--- דוגמה: לוחות שהלבן ניצח בהם ---")
for board in white_won_examples:
    print("מחרוזת:", board, "| ניקוד:", float(data[board][0]))
    print_board(board)
    print()

print("--- דוגמה: לוחות שהשחור ניצח בהם ---")
for board in black_won_examples:
    print("מחרוזת:", board, "| ניקוד:", float(data[board][0]))
    print_board(board)
    print()


# ---------------------------------------------------------------------------
# בדיקה 2: הלוח שלפני האחרון. לוח שתמיד מוביל לניצחון בעוד מהלך אחד מקבל 1 * 0.9 = 0.9
# (או -0.9 לשחור). לכן לוח עם ניקוד 0.9 צריך להיות לוח שהלבן יכול בו לאכול את המלך השחור,
# ולוח עם ניקוד -0.9 צריך להיות לוח שהשחור יכול בו לאכול את המלך הלבן.
# ---------------------------------------------------------------------------
def can_capture_king(board_str, color):
    # האם השחקן בצבע color יכול לאכול את המלך של היריב במהלך אחד
    board = Board()
    for row in range(BOARD_ROWS):
        for col in range(BOARD_COLS):
            letter = board_str[row * BOARD_COLS + col]
            if letter == EMPTY_IN_KEY:
                letter = EMPTY
            board.game_board[row, col] = letter

    if color == WHITE:
        enemy_king = BLACK_KING
    else:
        enemy_king = WHITE_KING

    for from_pos, to_pos in board.get_legal_moves(color):
        if board.game_board[to_pos[0], to_pos[1]] == enemy_king:
            return True
    return False


print(f"\n=== בדיקה 2: הלוח שלפני האחרון (ניקוד {ONE_BEFORE_WIN} או {ONE_BEFORE_LOOSE}) ===")
white_candidates = []
black_candidates = []
for board, value in data.items():
    score = float(value[0])
    if abs(score - ONE_BEFORE_WIN) < TOLERANCE and len(white_candidates) < SAMPLE_SIZE:
        white_candidates.append(board)
    elif abs(score - ONE_BEFORE_LOOSE) < TOLERANCE and len(black_candidates) < SAMPLE_SIZE:
        black_candidates.append(board)
    if len(white_candidates) == SAMPLE_SIZE and len(black_candidates) == SAMPLE_SIZE:
        break

white_ok = 0
for board in white_candidates:
    if can_capture_king(board, WHITE):
        white_ok = white_ok + 1
black_ok = 0
for board in black_candidates:
    if can_capture_king(board, BLACK):
        black_ok = black_ok + 1

print(f"לוחות עם ניקוד {ONE_BEFORE_WIN} שנבדקו: {len(white_candidates)}, מהם שהלבן יכול בהם לאכול את המלך: {white_ok}")
print(f"לוחות עם ניקוד {ONE_BEFORE_LOOSE} שנבדקו: {len(black_candidates)}, מהם שהשחור יכול בהם לאכול את המלך: {black_ok}")

if white_ok == len(white_candidates) and black_ok == len(black_candidates):
    print("תוצאה: כל הלוחות שנבדקו הם באמת לוחות שלפני הסוף")
else:
    print("תוצאה: יש לוחות עם ניקוד כזה שאי אפשר בהם לאכול מלך")

print("--- דוגמה: לוחות עם ניקוד 0.9 ---")
for board in white_candidates[:DEMO_BOARDS]:
    print("מחרוזת:", board, "| ניקוד:", float(data[board][0]))
    print_board(board)
    print()

print("--- דוגמה: לוחות עם ניקוד -0.9 ---")
for board in black_candidates[:DEMO_BOARDS]:
    print("מחרוזת:", board, "| ניקוד:", float(data[board][0]))
    print_board(board)
    print()


# ---------------------------------------------------------------------------
# בדיקה 3: לוחות סימטריים. אם משקפים לוח ימין-שמאל מקבלים לוח שהערך שלו בתיאוריה זהה
# (אין הצרחה, ולכן המשחק לא משתנה). לכן שני לוחות משוקפים צריכים לקבל ניקוד דומה.
# ההפרש ביניהם הוא רעש של דגימה אקראית, וככל שיש יותר משחקים ההפרש קטן.
# ---------------------------------------------------------------------------
def mirror(board_str):
    # הופך כל שורה בלוח: העמודה השמאלית הופכת לימנית
    result = ""
    for row in range(BOARD_ROWS):
        row_str = board_str[row * BOARD_COLS:(row + 1) * BOARD_COLS]
        result = result + row_str[::-1]
    return result


print("\n=== בדיקה 3: לוחות סימטריים (לוקח בערך דקה) ===")
pairs = 0
total_difference = 0
examples = []
for board, value in data.items():
    flipped = mirror(board)
    if board < flipped and flipped in data:
        difference = abs(float(value[0]) - float(data[flipped][0]))
        total_difference = total_difference + difference
        pairs = pairs + 1
        if len(examples) < DEMO_BOARDS:
            examples.append((board, flipped))

for board, flipped in examples:
    print("לוח מקורי:", board, "| ניקוד:", float(data[board][0]))
    print_board(board)
    print("לוח משוקף:", flipped, "| ניקוד:", float(data[flipped][0]))
    print_board(flipped)
    print("-----------------------------------")

if pairs == 0:
    print("לא נמצאו זוגות של לוחות משוקפים במילון")
else:
    print(f"מספר זוגות לוחות משוקפים: {pairs}, ההפרש הממוצע בניקוד בין שני לוחות משוקפים: {total_difference / pairs:.3f}")
