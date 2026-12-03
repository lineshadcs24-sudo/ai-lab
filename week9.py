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
        theta = theta.copy()
        theta[var] = x
        return theta

def occurs_check(var, x, theta):
    if var == x:
        return True
    elif is_variable(x) and x in theta:
        return occurs_check(var, theta[x], theta)
    elif isinstance(x, tuple):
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

def subst(theta, atom):
    """Applies substitution theta to an atomic sentence (Predicate, arg1, arg2, ...)."""
    pred = atom[0]
    new_args = []
    for arg in atom[1:]:
        while is_variable(arg) and arg in theta:
            arg = theta[arg]
        new_args.append(arg)
    return (pred,) + tuple(new_args)




var_counter = itertools.count(1)

def standardize_variables(rule):
    """Renames all variables in a rule (premises, conclusion) to fresh variables."""
    premises, conclusion = rule
    mapping = {}

    def rename_atom(atom):
        new_args = []
        for arg in atom[1:]:
            if is_variable(arg):
                if arg not in mapping:
                    mapping[arg] = f"v_{next(var_counter)}"
                new_args.append(mapping[arg])
            else:
                new_args.append(arg)
        return (atom[0],) + tuple(new_args)

    new_premises = [rename_atom(p) for p in premises]
    new_conclusion = rename_atom(conclusion)
    return new_premises, new_conclusion

def match_premises(premises, facts, theta=None):
    """Yields all substitutions theta such that SUBST(theta, premises) matches facts in KB."""
    if theta is None:
        theta = {}
    if not premises:
        yield theta
        return

    first, rest = premises[0], premises[1:]
    first_subst = subst(theta, first)

    for fact in facts:
        new_theta = unify(first_subst, fact, theta.copy())
        if new_theta is not None:
            yield from match_premises(rest, facts, new_theta)

def is_same_up_to_renaming(atom1, atom2):
    """Checks if atom1 and atom2 are identical up to variable renaming."""
    if atom1[0] != atom2[0] or len(atom1) != len(atom2):
        return False
    map1, map2 = {}, {}
    for a, b in zip(atom1[1:], atom2[1:]):
        if is_variable(a) and is_variable(b):
            if map1.setdefault(a, b) != b or map2.setdefault(b, a) != a:
                return False
        elif a != b:
            return False
    return True

def format_atom(atom):
    return f"{atom[0]}({', '.join(atom[1:])})"




def fol_fc_ask(facts, rules, alpha):
    """
    Implements FOL-FC-ASK(KB, alpha).
    Returns a substitution dictionary if alpha is entailed, or False otherwise.
    """
    kb_facts = list(facts)
    iteration = 0

    print("--- Initial Facts in KB ---")
    for f in kb_facts:
        print(f"  {format_atom(f)}")

    while True:
        iteration += 1
        new = []
        print(f"\n--- Iteration {iteration} ---")

        for rule in rules:
            premises, q = standardize_variables(rule)
            for theta in match_premises(premises, kb_facts):
                q_prime = subst(theta, q)

                # Check if q' is already in KB or new
                already_known = any(
                    is_same_up_to_renaming(q_prime, existing)
                    for existing in (kb_facts + new)
                )

                if not already_known:
                    new.append(q_prime)
                    print(f"  Inferred: {format_atom(q_prime)}")

                    phi = unify(q_prime, alpha)
                    if phi is not None:
                        print(f"\nGoal {format_atom(alpha)} PROVEN!")
                        return phi

        if not new:
            print("  No new facts inferred.")
            return False

        kb_facts.extend(new)




INITIAL_FACTS = [
    ("Owns", "A", "T1"),
    ("Missile", "T1"),
    ("American", "Robert"),
    ("Enemy", "A", "America"),
]

RULES = [
    (
        [
            ("American", "p"),
            ("Weapon", "q"),
            ("Sells", "p", "q", "r"),
            ("Hostile", "r"),
        ],
        ("Criminal", "p"),
    ),
    (
        [("Missile", "x"), ("Owns", "A", "x")],
        ("Sells", "Robert", "x", "A"),
    ),
    (
        [("Missile", "x")],
        ("Weapon", "x"),
    ),
    # Enemy(x, America) => Hostile(x)
    (
        [("Enemy", "x", "America")],
        ("Hostile", "x"),
    ),
]

QUERY = ("Criminal", "Robert")

if __name__ == "__main__":
    result = fol_fc_ask(INITIAL_FACTS, RULES, QUERY)
    print(f"Returned substitution: {result}")
