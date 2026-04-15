import copy
import time

class SudokuCSP:
    def __init__(self, filename):
        self.filename = filename
        self.board = self.read_board(filename)
        # Initialize domains: 1-9 for empty cells, {value} for filled cells
        self.domains = self.init_domains(self.board)
        # Neighbors map for constraints (Row, Col, 3x3 Grid)
        self.neighbors = self.init_neighbors()
        
        # Counters for Deliverable 3
        self.backtrack_calls = 0
        self.backtrack_failures = 0

    def read_board(self, filename):
        """Reads the Sudoku board from a text file, handling spaces and varied formatting."""
        board = []
        with open(filename, 'r') as f:
            for line in f:
                # Remove whitespace and filter only numeric characters
                digits = [int(char) for char in line.strip() if char.isdigit()]
                if digits:
                    board.append(digits)
        
        # Validation Check
        if len(board) != 9 or any(len(row) != 9 for row in board):
            raise ValueError(f"Invalid Sudoku format in {filename}. Must be 9x9.")
            
        return board

    def init_domains(self, board):
        """Sets initial domains for all 81 variables (cells)."""
        domains = {}
        for i in range(9):
            for j in range(9):
                if board[i][j] == 0:
                    domains[(i, j)] = set(range(1, 10))
                else:
                    domains[(i, j)] = {board[i][j]}
        return domains

    def init_neighbors(self):
        """Finds all overlapping cells (constraints) for each cell."""
        neighbors = {}
        for i in range(9):
            for j in range(9):
                n = set()
                # Same row and column
                for k in range(9):
                    if k != j: n.add((i, k))
                    if k != i: n.add((k, j))
                # Same 3x3 subgrid
                start_i, start_j = (i // 3) * 3, (j // 3) * 3
                for r in range(start_i, start_i + 3):
                    for c in range(start_j, start_j + 3):
                        if (r, c) != (i, j): n.add((r, c))
                neighbors[(i, j)] = n
        return neighbors

    def revise(self, Xi, Xj):
        """AC-3 Helper: Removes values from Xi's domain if they don't satisfy the constraint with Xj."""
        revised = False
        to_remove = set()
        for x in self.domains[Xi]:
            # If Xj has only 1 value and it's the same as x, x is invalid for Xi
            if len(self.domains[Xj]) == 1 and x in self.domains[Xj]:
                to_remove.add(x)
        for x in to_remove:
            self.domains[Xi].remove(x)
            revised = True
        return revised

    def ac3(self):
        """Maintains Arc Consistency (AC-3) before search to reduce domains."""
        # Initialize queue with all arcs (cell, neighbor)
        queue = [(Xi, Xj) for Xi in self.domains for Xj in self.neighbors[Xi]]
        while queue:
            Xi, Xj = queue.pop(0)
            if self.revise(Xi, Xj):
                # If domain becomes empty, no solution exists
                if len(self.domains[Xi]) == 0:
                    return False
                # Add affected neighbors back to queue
                for Xk in self.neighbors[Xi]:
                    if Xk != Xj:
                        queue.append((Xk, Xi))
        return True

    def is_complete(self):
        """Checks if all cells have exactly one value."""
        for i in range(9):
            for j in range(9):
                if len(self.domains[(i, j)]) != 1:
                    return False
        return True

    def select_unassigned_variable(self):
        """Minimum Remaining Values (MRV) heuristic."""
        unassigned = [v for v in self.domains if len(self.domains[v]) > 1]
        return min(unassigned, key=lambda var: len(self.domains[var]))

    def forward_check(self, var, value):
        """Removes the assigned value from the domains of neighboring cells."""
        removed = {}
        for neighbor in self.neighbors[var]:
            if value in self.domains[neighbor]:
                self.domains[neighbor].remove(value)
                if neighbor not in removed:
                    removed[neighbor] = set()
                removed[neighbor].add(value)
        return removed

    def backtrack(self):
        """Backtracking Search Algorithm."""
        self.backtrack_calls += 1 # Increment call counter
        
        if self.is_complete():
            return True
            
        var = self.select_unassigned_variable()
        
        for value in list(self.domains[var]):
            # Check if assignment is consistent
            consistent = True
            for neighbor in self.neighbors[var]:
                if len(self.domains[neighbor]) == 1 and value in self.domains[neighbor]:
                    consistent = False
                    break
                    
            if consistent:
                # Assign the value
                original_domain = copy.deepcopy(self.domains[var])
                self.domains[var] = {value}
                
                # Perform Forward Checking
                removed = self.forward_check(var, value)
                
                # Check if forward checking resulted in an empty domain (failure)
                fc_passed = True
                for neighbor in self.neighbors[var]:
                    if len(self.domains[neighbor]) == 0:
                        fc_passed = False
                        break
                
                # Continue search if forward checking passed
                if fc_passed:
                    result = self.backtrack()
                    if result:
                        return True
                        
                # Backtrack: Restore domains if search failed
                self.domains[var] = original_domain
                for neighbor, vals in removed.items():
                    self.domains[neighbor].update(vals)
        
        self.backtrack_failures += 1 # Increment failure counter
        return False

    def solve(self):
        print(f"\n--- Solving {self.filename} ---")
        # 1. Run AC-3 to simplify the problem
        if not self.ac3():
            print("Failed at initial AC-3 stage.")
            return False
            
        # 2. Start Backtracking with Forward Checking
        if self.backtrack():
            print("Solution Found!")
            self.print_board()
            print(f"BACKTRACK Calls: {self.backtrack_calls}")
            print(f"BACKTRACK Failures: {self.backtrack_failures}")
            return True
        else:
            print("No Solution exists.")
            return False

    def print_board(self):
        for i in range(9):
            row = []
            for j in range(9):
                val = list(self.domains[(i, j)])[0] if len(self.domains[(i, j)]) == 1 else 0
                row.append(str(val))
            print(" ".join(row))

# ==========================================
# Main Execution Block
# ==========================================
if __name__ == "__main__":
    files = ["easy.txt", "medium.txt", "hard.txt", "veryhard.txt"]
    
    for file in files:
        try:
            solver = SudokuCSP(file)
            solver.solve()
        except FileNotFoundError:
            print(f"\nError: File '{file}' not found. Please create it first.")