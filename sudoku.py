import tkinter as tk
from tkinter import messagebox
import time
def find_empty(board):
    for i in range(9):
        for j in range(9):
            if board[i][j] == 0:
                return (i, j)
    return None
def is_valid(board, num, pos):
    r, c = pos
    # Row
    for j in range(9):
        if board[r][j] == num and j != c:
            return False
    # Column
    for i in range(9):
        if board[i][c] == num and i != r:
            return False
    # Box
    br, bc = (r // 3) * 3, (c // 3) * 3
    for i in range(br, br + 3):
        for j in range(bc, bc + 3):
            if board[i][j] == num and (i, j) != pos:
                return False
    return True

def solve_backtracking(board):
    find = find_empty(board)
    if not find:
        return True
    r, c = find
    for num in range(1, 10):
        if is_valid(board, num, (r, c)):
            board[r][c] = num
            if solve_backtracking(board):
                return True
            board[r][c] = 0
    return False
class SudokuGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sudoku Solver — Implementation and Analysis")
        self.resizable(False, False)
        self.cells = [[None]*9 for _ in range(9)]
        self._build_ui()
        self.example = [
            [5,3,0,0,7,0,0,0,0],
            [6,0,0,1,9,5,0,0,0],
            [0,9,8,0,0,0,0,6,0],
            [8,0,0,0,6,0,0,0,3],
            [4,0,0,8,0,3,0,0,1],
            [7,0,0,0,2,0,0,0,6],
            [0,6,0,0,0,0,2,8,0],
            [0,0,0,4,1,9,0,0,5],
            [0,0,0,0,8,0,0,7,9]
        ]

    def _build_ui(self):
        frame = tk.Frame(self, padx=10, pady=10)
        frame.grid(row=0, column=0)
        vcmd = (self.register(self._validate_entry), '%P')
        for i in range(9):
            for j in range(9):
                e = tk.Entry(frame, width=2, justify='center', font=('Arial', 16), validate='key', validatecommand=vcmd)
                e.grid(row=i, column=j, padx=(0 if j % 3 != 2 else 6), pady=(0 if i % 3 != 2 else 6))
                self.cells[i][j] = e
        btn_frame = tk.Frame(self, pady=8)
        btn_frame.grid(row=1, column=0)

        load_btn = tk.Button(btn_frame, text="Load Example", width=12, command=self.load_example)
        load_btn.grid(row=0, column=0, padx=4)

        solve_btn = tk.Button(btn_frame, text="Solve", width=12, command=self.solve_puzzle)
        solve_btn.grid(row=0, column=1, padx=4)

        step_btn = tk.Button(btn_frame, text="Solve Step-by-Step", width=16, command=self.solve_step_by_step)
        step_btn.grid(row=0, column=2, padx=4)

        clear_btn = tk.Button(btn_frame, text="Clear", width=12, command=self.clear_board)
        clear_btn.grid(row=0, column=3, padx=4)

        validate_btn = tk.Button(btn_frame, text="Validate Input", width=12, command=self.validate_input)
        validate_btn.grid(row=0, column=4, padx=4)

    def _validate_entry(self, P):
        if P == "":
            return True
        if len(P) > 1:
            return False
        return P in "123456789"

    def read_board(self):
        board = [[0]*9 for _ in range(9)]
        for i in range(9):
            for j in range(9):
                text = self.cells[i][j].get().strip()
                if text == "":
                    board[i][j] = 0
                else:
                    try:
                        val = int(text)
                        if 1 <= val <= 9:
                            board[i][j] = val
                        else:
                            return None  # invalid
                    except ValueError:
                        return None
        return board

    def write_board(self, board, highlight=None):
        for i in range(9):
            for j in range(9):
                val = board[i][j]
                e = self.cells[i][j]
                if val == 0:
                    e.delete(0, tk.END)
                else:
                    e.delete(0, tk.END)
                    e.insert(0, str(val))
                e.config(bg='white')
        if highlight:
            r,c = highlight
            self.cells[r][c].config(bg='#b7e4c7')  # pale green

        self.update_idletasks()

    def load_example(self):
        self.write_board(self.example)

    def clear_board(self):
        for i in range(9):
            for j in range(9):
                self.cells[i][j].delete(0, tk.END)
                self.cells[i][j].config(bg='white')

    def validate_input(self):
        board = self.read_board()
        if board is None:
            messagebox.showerror("Invalid Input", "Please enter digits 1-9 or leave blank.")
            return
        for i in range(9):
            seen = set()
            for j in range(9):
                v = board[i][j]
                if v != 0:
                    if v in seen:
                        messagebox.showerror("Invalid Sudoku", f"Duplicate {v} in row {i+1}")
                        return
                    seen.add(v)
        for j in range(9):
            seen = set()
            for i in range(9):
                v = board[i][j]
                if v != 0:
                    if v in seen:
                        messagebox.showerror("Invalid Sudoku", f"Duplicate {v} in column {j+1}")
                        return
                    seen.add(v)
        for br in range(3):
            for bc in range(3):
                seen = set()
                for i in range(br*3, br*3+3):
                    for j in range(bc*3, bc*3+3):
                        v = board[i][j]
                        if v != 0:
                            if v in seen:
                                messagebox.showerror("Invalid Sudoku", f"Duplicate {v} in 3x3 box starting at row {br*3+1}, col {bc*3+1}")
                                return
                            seen.add(v)
        messagebox.showinfo("Validation", "Input looks valid (basic checks passed).")

    def solve_puzzle(self):
        board = self.read_board()
        if board is None:
            messagebox.showerror("Invalid Input", "Please enter digits 1-9 or leave blank.")
            return
        # quick validation
        for i in range(9):
            for j in range(9):
                v = board[i][j]
                if v != 0 and not is_valid(board, v, (i,j)):
                    messagebox.showerror("Invalid Sudoku", f"Conflict at row {i+1}, col {j+1} with value {v}")
                    return
        board_copy = [row[:] for row in board]
        solvable = solve_backtracking(board_copy)
        if solvable:
            self.write_board(board_copy)
            messagebox.showinfo("Solved", "Sudoku solved successfully!")
        else:
            messagebox.showwarning("No solution", "No solution exists for the given puzzle.")

    def solve_step_by_step(self):
        board = self.read_board()
        if board is None:
            messagebox.showerror("Invalid Input", "Please enter digits 1-9 or leave blank.")
            return
        for i in range(9):
            for j in range(9):
                v = board[i][j]
                if v != 0 and not is_valid(board, v, (i,j)):
                    messagebox.showerror("Invalid Sudoku", f"Conflict at row {i+1}, col {j+1} with value {v}")
                    return
        def solve_visual(board):
            find = find_empty(board)
            if not find:
                return True
            r,c = find
            for num in range(1, 10):
                if is_valid(board, num, (r,c)):
                    board[r][c] = num
                    self.write_board(board, highlight=(r,c))
                    # small delay for visualization
                    self.after(80)  # 80 milliseconds
                    self.update()
                    if solve_visual(board):
                        return True
                    # backtrack
                    board[r][c] = 0
                    self.write_board(board)
                    self.after(40)
                    self.update()
            return False
        ok = solve_visual(board)
        if ok:
            messagebox.showinfo("Solved", "Sudoku solved (visualized).")
        else:
            messagebox.showwarning("No solution", "No solution exists (visualized).")
if __name__ == "__main__":
    app = SudokuGUI()
    app.mainloop()
