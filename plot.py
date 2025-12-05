import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import fsolve
from typing import Callable, Union, List, Tuple
import sympy as sp
from dataclasses import dataclass
from enum import Enum


# -----------------------------------------------------
# 1. Define your functions here
# -----------------------------------------------------
def f(x):
    return (3*np.e**(x) + 1) / (np.e**(x) + 1 + np.e**(-x))


def g(x):
    return (3*np.e**(x) + 2) / (np.e**(x) + 2 + 2*np.e**(-x))


def f1(x):
    return (6*np.e**(x) + 2) / (2*np.e**(x) + 2 + np.e**(-x))


def g1(x):
    return (3*np.e**(x) + 3) / (np.e**(x) + 3 + np.e**(-x))


def q(x):
    return (f1(x)-g1(x))/(f1(x)-g1(x) + g(x)-f(x))

# -----------------------------------------------------
# 2. Choose plotting interval
# -----------------------------------------------------
a, b = -5, 5
xs = np.linspace(a, b, 2000)

# -----------------------------------------------------
# 3. Find intersections
# -----------------------------------------------------
# We solve f(x) - g(x) = 0 starting from several initial guesses


def h(x):
    return f(x) - g(x)


def h1(x):
    return f1(x) - g1(x)


# choose initial guesses across domain
guesses = np.linspace(a, b, 50)

solutions = []
for guess in guesses:
    try:
        root = fsolve(h, guess)[0]
        # keep roots within interval and avoid duplicates
        if a <= root <= b:
            if not any(abs(root - r) < 1e-4 for r in solutions):
                solutions.append(root)
    except:
        pass

solutions1 = []
for guess in guesses:
    try:
        root = fsolve(h1, guess)[0]
        # keep roots within interval and avoid duplicates
        if a <= root <= b:
            if not any(abs(root - r) < 1e-4 for r in solutions1):
                solutions1.append(root)
    except:
        pass
# Evaluate intersection points
intersection_points = [(x, f(x)) for x in solutions]
intersection_points1 = [(x, f1(x)) for x in solutions1]

print("Intersection points:")
for x, y in intersection_points:
    print(f"x = {x:.5f}, y = {y:.5f}")

print("Intersection points for f1 and g1:")
for x, y in intersection_points1:
    print(f"x = {x:.5f}, y = {y:.5f}")
# -----------------------------------------------------
# 4. Plot functions and intersection points
# -----------------------------------------------------
plt.figure(figsize=(8, 5))
plt.plot(xs, f(xs), label=r'$s_1(\gamma$) = $\frac{3e^{\gamma} + 1}{e^{\gamma} + 1 + e^{-\gamma}}$')
plt.plot(xs, g(xs), label=r'$s_2(\gamma$) = $\frac{3e^{\gamma} + 2}{e^{\gamma} + 2 + 2e^{-\gamma}}$')
for x, y in intersection_points:
    plt.scatter(x, y, s=60, color='red')
plt.legend()
plt.grid(True)
plt.xlabel(r'$\gamma$')
plt.ylabel(r'f($\gamma$)')
plt.title(r'Plot to show $G_{A}(s_1,s_2)$ the payoff for playing strategies $s_1$ and $s_2$')
plt.show()

plt.figure(figsize=(8, 5))
plt.plot(xs, f1(xs), label=r'$s_1(\gamma$) = $\frac{6e^{\gamma} + 2}{2e^{\gamma} + 2 + e^{-\gamma}}$')
plt.plot(xs, g1(xs), label=r'$s_2(\gamma$) = $\frac{3e^{\gamma} + 3}{e^{\gamma} + 3 + e^{-\gamma}}$')
for x, y in intersection_points1:
    plt.scatter(x, y, s=60, color='red')
plt.legend()
plt.grid(True)
plt.xlabel(r'$\gamma$')
plt.ylabel(r'f($\gamma$)')
plt.title(r'Plot to show $G_{A}(s_1,s_2)$ the payoff for playing strategies $s_1$ and $s_2$')
plt.show()


plt.figure(figsize=(8, 5))
plt.plot(xs, q(xs), label=r'$q(\gamma$) = $\frac{g_A(A_{\text{attack}},B_\text{defend}) - g_A(A_{\text{defend}},B_\text{defend})}{g_A(A_{\text{attack}},B_\text{defend})+g_A(A_{\text{defend}},B_\text{attack})-g_A(A_{\text{attack}},B_\text{attack})-g_A(A_{\text{defend}},B_\text{defend})}$')
plt.legend()
plt.grid(True)
plt.xlabel(r'$\gamma$')
plt.ylabel(r'q($\gamma$)')
plt.title(r'Plot to show $q(\gamma)$ the probability q of player A playing strategy $A_{\text{attack}}$')
plt.show()



class IntervalType(Enum):
    CLOSED = "[]"
    OPEN = "()"
    LEFT_OPEN = "(]"
    RIGHT_OPEN = "[)"

@dataclass
class Interval:
    """Represents a mathematical interval"""
    left: float
    right: float
    type: IntervalType = IntervalType.CLOSED
    
    def contains(self, x: float) -> bool:
        """Check if x is in the interval"""
        if self.type == IntervalType.CLOSED:
            return self.left <= x <= self.right
        elif self.type == IntervalType.OPEN:
            return self.left < x < self.right
        elif self.type == IntervalType.LEFT_OPEN:
            return self.left < x <= self.right
        elif self.type == IntervalType.RIGHT_OPEN:
            return self.left <= x < self.right
    
    def __str__(self):
        if self.type == IntervalType.CLOSED:
            return f"[{self.left}, {self.right}]"
        elif self.type == IntervalType.OPEN:
            return f"({self.left}, {self.right})"
        elif self.type == IntervalType.LEFT_OPEN:
            return f"({self.left}, {self.right}]"
        elif self.type == IntervalType.RIGHT_OPEN:
            return f"[{self.left}, {self.right})"

def find_values_in_range(
    f: Callable[[float], float],
    search_range: Tuple[float, float] = (-10, 10),
    resolution: int = 1000,
    tol: float = 1e-6
) -> Union[List[Interval], List[float]]:
    """
    Find x values where f(x) ∈ [0, 1]
    
    Args:
        f: Function of x
        search_range: Range to search for solutions
        resolution: Number of points to sample
        tol: Tolerance for detecting boundary points
    
    Returns:
        List of intervals or discrete points where f(x) ∈ [0,1]
    """
    a, b = search_range
    x_values = np.linspace(a, b, resolution)
    y_values = np.array([f(x) for x in x_values])
    
    # Find where y is in [0, 1]
    in_range = (y_values >= 0 - tol) & (y_values <= 1 + tol)
    
    # If no points found, return empty list
    if not np.any(in_range):
        return []
    
    # Get indices where range starts and ends
    changes = np.where(np.diff(in_range.astype(int)) != 0)[0]
    
    # Handle case where the whole range might be in [0,1]
    if len(changes) == 0 and in_range[0]:
        return [Interval(a, b, IntervalType.CLOSED)]
    
    intervals = []
    
    # Convert indices to intervals
    if in_range[0]:
        # First point is in range
        changes = np.concatenate([[0], changes, [len(x_values)-1]])
    
    for i in range(0, len(changes), 2):
        if i+1 >= len(changes):
            break
            
        start_idx = changes[i]
        end_idx = changes[i+1]
        
        # Refine boundaries using binary search
        left_bound = refine_boundary(f, x_values[start_idx], x_values[start_idx+1], 
                                    is_left_boundary=True, tol=tol)
        right_bound = refine_boundary(f, x_values[end_idx-1], x_values[end_idx], 
                                     is_left_boundary=False, tol=tol)
        
        # Determine interval type based on function values at boundaries
        left_type = '[' if abs(f(left_bound)) <= tol else '('
        right_type = ']' if abs(f(right_bound) - 1) <= tol or abs(f(right_bound)) <= tol else ')'
        
        interval_type = IntervalType.CLOSED
        if left_type == '(' and right_type == ')':
            interval_type = IntervalType.OPEN
        elif left_type == '(' and right_type == ']':
            interval_type = IntervalType.LEFT_OPEN
        elif left_type == '[' and right_type == ')':
            interval_type = IntervalType.RIGHT_OPEN
        
        intervals.append(Interval(left_bound, right_bound, interval_type))
    
    # Check if intervals are actually discrete points
    # (very small intervals might represent single points)
    discrete_points = []
    final_result = []
    
    for interval in intervals:
        width = interval.right - interval.left
        if width < tol * 10:  # Very small interval, treat as discrete point
            # Check if it's truly a single point solution
            midpoint = (interval.left + interval.right) / 2
            if 0 <= f(midpoint) <= 1:
                discrete_points.append(midpoint)
        else:
            final_result.append(interval)
    
    # If we found only discrete points, return those
    if discrete_points and not final_result:
        return sorted(set(round(p, 10) for p in discrete_points))
    
    # Otherwise return intervals (and discrete points if any)
    if discrete_points:
        return final_result + discrete_points
    
    return final_result

def refine_boundary(f, x1, x2, is_left_boundary=True, tol=1e-6, max_iter=50):
    """Refine boundary using binary search"""
    for _ in range(max_iter):
        mid = (x1 + x2) / 2
        f_mid = f(mid)
        
        # For left boundary, we're finding where f crosses into [0,1]
        if is_left_boundary:
            if 0 <= f_mid <= 1:
                x2 = mid
            else:
                x1 = mid
        else:  # Right boundary
            if 0 <= f_mid <= 1:
                x1 = mid
            else:
                x2 = mid
        
        if abs(x2 - x1) < tol:
            break
    
    return (x1 + x2) / 2

def find_values_in_range_symbolic(
    f_expr: str,
    variable: str = 'x'
) -> Union[List[Interval], List[float]]:
    """
    Symbolic version using sympy for exact solutions
    
    Args:
        f_expr: Function expression as string
        variable: Variable name
    
    Returns:
        List of intervals or discrete points
    """
    x = sp.symbols(variable)
    f = sp.sympify(f_expr)
    
    # Solve f(x) = 0 and f(x) = 1
    solutions_0 = sp.solve(sp.Eq(f, 0), x)
    solutions_1 = sp.solve(sp.Eq(f, 1), x)
    
    critical_points = sorted(set(solutions_0 + solutions_1))
    
    # Also consider points where derivative is 0 (potential extrema)
    f_prime = sp.diff(f, x)
    stationary_points = sp.solve(sp.Eq(f_prime, 0), x)
    critical_points.extend(stationary_points)
    
    # Convert to numeric and remove duplicates
    critical_points = sorted(set([complex(cp) for cp in critical_points if cp.is_real]))
    critical_points = [float(cp.real) for cp in critical_points if abs(cp.imag) < 1e-10]
    
    if not critical_points:
        # Test a sample point to see if function is always in range
        test_val = float(f.subs(x, 0))
        if 0 <= test_val <= 1:
            return [Interval(-np.inf, np.inf, IntervalType.CLOSED)]
        return []
    
    # Sort and add some padding
    critical_points.sort()
    extended_points = [-np.inf] + critical_points + [np.inf]
    
    intervals = []
    
    for i in range(len(extended_points) - 1):
        left = extended_points[i]
        right = extended_points[i + 1]
        
        if left == -np.inf and right == np.inf:
            # Check if entire real line works
            test_point = 0
        elif left == -np.inf:
            test_point = right - 1
        elif right == np.inf:
            test_point = left + 1
        else:
            test_point = (left + right) / 2
        
        test_val = float(f.subs(x, test_point))
        
        if 0 <= test_val <= 1:
            interval_type = IntervalType.OPEN
            if left != -np.inf:
                left_val = float(f.subs(x, left))
                if abs(left_val) < 1e-10 or abs(left_val - 1) < 1e-10:
                    interval_type = IntervalType.LEFT_OPEN if interval_type == IntervalType.OPEN else IntervalType.CLOSED
            
            if right != np.inf:
                right_val = float(f.subs(x, right))
                if abs(right_val) < 1e-10 or abs(right_val - 1) < 1e-10:
                    if interval_type == IntervalType.OPEN:
                        interval_type = IntervalType.RIGHT_OPEN
                    elif interval_type == IntervalType.LEFT_OPEN:
                        interval_type = IntervalType.CLOSED
            
            intervals.append(Interval(
                left if left != -np.inf else -np.inf,
                right if right != np.inf else np.inf,
                interval_type
            ))
    
    return intervals

print("Example 1: q(x) = (f1(x)-g1(x))/(f1(x)-g1(x) + g(x)-f(x))")
result1 = find_values_in_range(q, (-5, 5))
print(f"x where q(x) ∈ [0,1]: {result1}")
    
