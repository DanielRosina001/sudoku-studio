import copy
import random



# =========================== #
#          UTILITIES          #
# =========================== #

def get_state(filepath): 
    grid = []
    ext = filepath.lower().split(".")[-1]
    if ext != "txt": 
        raise ValueError(f"Wrong file type; expected .txt, got .{ext}")
    try: 
        with open(filepath, "r") as f: 
            data = f.read()
            lines = data.split()
            if len(lines) != 9: 
                raise ValueError(f"Wrong input format; expected 9 rows and 9 columns of integers")
            for line in lines: 
                if len(line) != 9: 
                    raise ValueError(f"Wrong input format; expected 9 rows and 9 columns of integers")
                else: 
                    try: 
                        grid.append([int(i) for i in list(line)])
                    except ValueError: 
                        raise ValueError(f"Wrong input format; expected 9 rows and 9 columns of integers")
            return grid
    except FileNotFoundError: 
        raise ValueError(f"File not found at filepath '{filepath}'")


def input_board():
    board = []

    for row_idx in range(1, 10):
        line = input(f"Row {row_idx}: ").strip()
        parts = line.split()

        if len(parts) != 9:
            raise ValueError(f"Row {row_idx} must have exactly 9 numbers")

        try:
            row = [int(x) for x in parts]
        except ValueError:
            raise ValueError(f"Row {row_idx} contains non-integer values")

        for val in row:
            if not (0 <= val <= 9):
                raise ValueError(f"Values must be between 0 and 9 (row {row_idx})")

        board.append(row)

    return board


def is_valid(grid): 
    if len(grid) != 9:
        return False

    for row in grid:
        if len(row) != 9:
            return False
        for val in row:
            if not isinstance(val, int) or not (0 <= val <= 9):
                return False

    return True


def save_puzzle(grid, filepath): 
    ext = filepath.lower().split(".")[-1]
    if ext != "txt": 
        raise ValueError(f"Wrong file type; expected .txt, got .{ext}")
    if not is_valid(grid): 
        raise ValueError("Grid is invalid")
    with open(filepath, "w") as f: 
        for i, row in enumerate(grid): 
            f.write("".join([str(i) for i in row]))
            if i < 8: 
                f.write("\n")
    print(f"Successfully saved grid to {filepath}")


def print_grid(grid):
    for i in range(9):
        if i % 3 == 0 and i != 0:
            print("-" * 21)

        for j in range(9):
            if j % 3 == 0 and j != 0:
                print("|", end=" ")

            if grid[i][j] == 0:
                print(" ", end=" ")
            else:
                print(grid[i][j], end=" ")

        print()



# =========================== #
#           SOLVER            #
# =========================== #

def box_num(r, c): 
    if not isinstance(r, int) or not isinstance(c, int): 
        raise ValueError("r and c must be positive integers between 0 and 8")
    if r < 0 or r > 8 or c < 0 or c > 8: 
        raise ValueError("r and c must be positive integers between 0 and 8")
    return (r // 3) * 3 + (c // 3)


def is_valid_addition(num, r, c, rows, cols, boxes):
    box = box_num(r, c)

    if num in rows[r]:
        return False
    if num in cols[c]:
        return False
    if num in boxes[box]:
        return False

    return True


def find_constraints(grid):
    rows = [set() for _ in range(9)]
    cols = [set() for _ in range(9)]
    boxes = [set() for _ in range(9)]

    for r in range(9):
        for c in range(9):
            num = grid[r][c]
            if num == 0:
                continue

            box = box_num(r, c)

            if (
                num in rows[r] or
                num in cols[c] or
                num in boxes[box]
            ):
                return None, None, None

            rows[r].add(num)
            cols[c].add(num)
            boxes[box].add(num)

    return rows, cols, boxes


def is_valid_addition_grid(num, r, c, grid):
    rows, cols, boxes = find_constraints(grid)
    if rows is None: 
        return False
    return is_valid_addition(num, r, c, rows, cols, boxes)


def find_empty(grid):
    for r in range(9):
        for c in range(9):
            if grid[r][c] == 0:
                return r, c
    return None


def solve(grid, rows=None, cols=None, boxes=None):
    if rows is None or cols is None or boxes is None:
        rows, cols, boxes = find_constraints(grid)
        if rows is None:
            return []

    empty = find_empty(grid)
    if not empty:
        return [copy.deepcopy(grid)]

    r, c = empty
    box = box_num(r, c)

    sols = []

    for num in range(1, 10):
        if is_valid_addition(num, r, c, rows, cols, boxes):
            grid[r][c] = num
            rows[r].add(num)
            cols[c].add(num)
            boxes[box].add(num)

            sols.extend(solve(grid, rows, cols, boxes))

            grid[r][c] = 0
            rows[r].remove(num)
            cols[c].remove(num)
            boxes[box].remove(num)

    return sols



# =========================== #
#          GENERATOR          #
# =========================== #

DIFFICULTY_CLUES = {
    "easy": 40,
    "medium": 32,
    "hard": 0, 
}

def generate_complete_grid():
    grid = [[0 for _ in range(9)] for _ in range(9)]
    solve_randomized(grid)
    return grid


def solve_randomized(grid):
    empty = find_empty(grid)
    if not empty:
        return True

    r, c = empty
    nums = list(range(1, 10))
    random.shuffle(nums)

    for num in nums:
        if is_valid_addition_grid(num, r, c, grid):
            grid[r][c] = num
            if solve_randomized(grid):
                return True
            grid[r][c] = 0

    return False


def count_solutions(grid, limit=2):
    return _count_solutions_backtrack(grid, limit)


def _count_solutions_backtrack(grid, limit, count=0):
    if count >= limit:
        return count 

    empty = find_empty(grid)
    if not empty:
        return count + 1 

    r, c = empty
    for num in range(1, 10):
        if is_valid_addition_grid(num, r, c, grid):
            grid[r][c] = num
            count = _count_solutions_backtrack(grid, limit, count)
            grid[r][c] = 0
            if count >= limit:
                break

    return count


def clue_count(grid):
    return sum(1 for r in range(9) for c in range(9) if grid[r][c] != 0)


def add_clues(puzzle, solution, target_clues):
    current_clues = clue_count(puzzle)

    empty_cells = [(r, c) for r in range(9) for c in range(9)
                   if puzzle[r][c] == 0]

    random.shuffle(empty_cells)

    for r, c in empty_cells:
        if current_clues >= target_clues:
            break
        puzzle[r][c] = solution[r][c]
        current_clues += 1

    return puzzle


def generate_puzzle(difficulty="medium"):
    solution = generate_complete_grid()

    puzzle = copy.deepcopy(solution)

    cells = [(r, c) for r in range(9) for c in range(9)]
    random.shuffle(cells)

    for r, c in cells:
        if puzzle[r][c] == 0:
            continue

        backup = puzzle[r][c]
        puzzle[r][c] = 0

        sol_count = len(solve(puzzle))
        if sol_count != 1:
            puzzle[r][c] = backup
    
    try: 
        target_clues = DIFFICULTY_CLUES[difficulty]
    except KeyError: 
        raise ValueError("Invalid difficulty; must be 'easy', 'medium', or 'hard'")
    else: 
        if target_clues > 0:
            puzzle = add_clues(puzzle, solution, target_clues)

    return puzzle, solution



# =========================== #
#          INTERFACE          #
# =========================== #

def main():
    while True:
        print("\n===== Sudoku Studio =====")
        print("1. Solve imported puzzle")
        print("2. Solve manually inputted puzzle")
        print("3. Generate random puzzle")
        print("4. Quit")

        choice = input("Choose an option: ").strip()[0]
        print()

        if choice == "1":
            filepath = input("Enter filepath: ").strip()
            try: 
                grid = get_state(filepath)
            except ValueError as e: 
                print(f"Error in getting state: {e}")
            else: 
                print("======== Grid ========")
                print_grid(grid)
                print()
                print()
                solutions = solve(grid)
                print("====== Solution ======")
                if len(solutions) == 0: 
                    print("This grid has no solution! ")
                elif len(solutions) > 1: 
                    print("This grid has more than one solution! ")
                else: 
                    print_grid(solutions[0])
                print()
                print()
        
        elif choice == "2":
            try: 
                board = input_board()
                print()
                print()
            except ValueError as e: 
                print(f"Error in inputting board: {e}")
                print("Usage: 'Row 1: 0 0 0 0 4 0 0 7 0'")
                print()
                print()
            else: 
                solutions = solve(board)
                print("====== Solution ======")
                if len(solutions) == 0: 
                    print("This grid has no solution! ")
                elif len(solutions) > 1: 
                    print("This grid has more than one solution! ")
                else: 
                    print_grid(solutions[0])
                print()
                print()
        
        elif choice == "3":
            difficulty = input("What difficulty do you want the puzzle to be ('easy', 'medium', or 'hard): ").strip().lower()
            try: 
                grid, _ = generate_puzzle(difficulty)
            except ValueError as e: 
                print(f"Failure generating puzzle: {e}")
            else: 
                print("===== Generated Grid =====")
                print_grid(grid)
                print()
                print()
                save = input("Would you like to save this puzzle to a txt file (y/n): ").strip().lower()[0]
                if save == "y": 
                    filepath = input("Input the filepath to be saved to (must end with .txt): ")
                    save_puzzle(grid, filepath)

        elif choice == "4":
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__": 
    main()