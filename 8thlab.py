import copy
import itertools


def is_variable(term):
    return isinstance(term, str) and term[0].islower()

def unify_var(var, x, theta):
    if var in theta:
        return unify(theta[var], x, theta)
    elif is_variable(x) and x in theta:
        return unify(var, theta[x], theta)
    elif occurs_check(var, x, theta):
        return None
    else:
        theta[var] = x
        return theta

def occurs_check(var, x, theta):
    if var == x:
        return True
    elif is_variable(x) and x in theta:
        return occurs_check(var, theta[x], theta)
    elif isinstance(x, tuple):  # Function or predicate
        return any(occurs_check(var, arg, theta) for arg in x[1:])
    return False

def unify(x, y, theta=None):
    if theta is None:
        theta = {}
    if theta is None:
        return None
    elif x == y:
        return theta
    elif is_variable(x):
        return unify_var(x, y, theta)
    elif is_variable(y):
        return unify_var(y, x, theta)
    elif isinstance(x, tuple) and isinstance(y, tuple) and len(x) == len(y):
        if x[0] != y[0]:
            return None
        for a, b in zip(x[1:], y[1:]):
            theta = unify(a, b, theta)
            if theta is None:
                return None
        return theta
    return None

def substitute(literal, theta):
    neg, pred, args = literal
    new_args = []
    for arg in args:
        while is_variable(arg) and arg in theta:
            arg = theta[arg]
        new_args.append(arg)
    return (neg, pred, tuple(new_args))



var_counter = itertools.count(1)

def standardize_apart(clause):
    """Renames variables in a clause so no two clauses share variable names."""
    mapping = {}
    new_clause = []
    for neg, pred, args in clause:
        new_args = []
        for arg in args:
            if is_variable(arg):
                if arg not in mapping:
                    mapping[arg] = f"v{next(var_counter)}"
                new_args.append(mapping[arg])
            else:
                new_args.append(arg)
        new_clause.append((neg, pred, tuple(new_args)))
    return new_clause

def resolve(ci, cj):
    """Resolves two clauses and returns a list of possible resolvents."""
    ci = standardize_apart(ci)
    cj = standardize_apart(cj)
    resolvents = []

    for lit_i in ci:
        for lit_j in cj:
            # Check for complementary literals: one negated, one positive, same predicate
            if lit_i[0] != lit_j[0] and lit_i[1] == lit_j[1]:
                pred_i = (lit_i[1],) + lit_i[2]
                pred_j = (lit_j[1],) + lit_j[2]
                theta = unify(pred_i, pred_j, {})
                
                if theta is not None:
                    new_ci = [substitute(l, theta) for l in ci if l != lit_i]
                    new_cj = [substitute(l, theta) for l in cj if l != lit_j]
                    # Remove duplicate literals in the resolvent
                    resolvent = list(dict.fromkeys(new_ci + new_cj))
                    resolvents.append(resolvent)
    return resolvents

def format_literal(lit):
    neg, pred, args = lit
    prefix = "~" if neg else ""
    return f"{prefix}{pred}({', '.join(args)})"

def format_clause(clause):
    if not clause:
        return "EMPTY CLAUSE (Contradiction!)"
    return " v ".join(format_literal(l) for l in clause)

def resolution_prove(kb_cnf, goal):
    """Runs resolution refutation by negating the goal and deriving the empty clause."""
    # Step 2 & 3: Negate conclusion and add to premise clauses
    negated_goal = [(not goal[0], goal[1], goal[2])]
    clauses = copy.deepcopy(kb_cnf) + [negated_goal]

    print("--- Initial Clauses (KB + Negated Goal) ---")
    for idx, c in enumerate(clauses, 1):
        print(f"{idx}. {format_clause(c)}")
    print("\n--- Resolution Steps ---")

    new_clauses = []
    seen = {frozenset(c) for c in clauses}

    while True:
        pairs = list(itertools.combinations(range(len(clauses)), 2))
        for i, j in pairs:
            resolvents = resolve(clauses[i], clauses[j])
            for res in resolvents:
                res_set = frozenset(res)
                if not res:
                    print(f"Resolved [{i+1}] and [{j+1}] -> {format_clause(res)}")
                    return True
                if res_set not in seen:
                    seen.add(res_set)
                    new_clauses.append(res)
                    print(f"Resolved [{i+1}] and [{j+1}] -> [{len(clauses) + len(new_clauses)}] {format_clause(res)}")

        if not new_clauses:
            return False
        clauses.extend(new_clauses)
        new_clauses = []



KB_CNF = [
    [(True, "Food", ("x",)), (False, "Likes", ("John", "x"))],
    [(False, "Food", ("Apple",))],
    [(False, "Food", ("Vegetables",))],
    [(True, "Eats", ("y", "x")), (False, "Killed", ("y",)), (False, "Food", ("x",))],
    [(False, "Eats", ("Anil", "Peanuts"))],
    [(False, "Alive", ("Anil",))],
    [(True, "Eats", ("Anil", "x")), (False, "Eats", ("Harry", "x"))],
    [(True, "Alive", ("x",)), (True, "Killed", ("x",))],
    [(False, "Killed", ("x",)), (False, "Alive", ("x",))]
]


GOAL = (False, "Likes", ("John", "Peanuts"))

if __name__ == "__main__":
    result = resolution_prove(KB_CNF, GOAL)
    print(f"\nConclusion 'John likes peanuts' is PROVEN: {result}")



