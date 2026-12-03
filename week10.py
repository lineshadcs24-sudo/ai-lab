import math



GAME_TREE = {
    "Left": {  # MIN node (Depth 1)
        "L1": {"A": 10, "B": 9},    # MAX node (Depth 2) -> evaluates to 10
        "L2": {"C": 14, "D": 18},   # MAX node (Depth 2) -> evaluates to 14 (18 is pruned!)
    },
    "Right": {  # MIN node (Depth 1)
        "R1": {"E": 5, "F": 4},     # MAX node (Depth 2) -> evaluates to 5
        "R2": {"G": 50, "H": 3},    # MAX node (Depth 2) -> pruned completely!
    },
}



def terminal_test(state):
    """Returns True if the state is a leaf (terminal utility value)."""
    return isinstance(state, (int, float))

def utility(state):
    """Returns the utility value of a terminal state."""
    return state

def actions(state):
    """Returns the list of available actions from a non-terminal state."""
    return list(state.keys())

def result(state, action):
    """Returns the resulting state after taking an action."""
    return state[action]



def alpha_beta_search(state):
    """Returns the optimal action for MAX at the root state."""
    best_value = -math.inf
    best_action = None
    alpha = -math.inf
    beta = math.inf

    print("--- Starting Alpha-Beta Search ---")
    for a in actions(state):
        print(f"\n[ROOT MAX] Exploring action '{a}' (alpha={alpha}, beta={beta})")
        v = min_value(result(state, a), alpha, beta, path=a)
        if v > best_value:
            best_value = v
            best_action = a
        alpha = max(alpha, best_value)
        print(f"[ROOT MAX] Action '{a}' returned {v} -> updated alpha={alpha}")

    return best_action, best_value

def max_value(state, alpha, beta, path=""):
    if terminal_test(state):
        return utility(state)

    v = -math.inf
    for idx, a in enumerate(actions(state)):
        child_path = f"{path} -> {a}"
        v = max(v, min_value(result(state, a), alpha, beta, path=child_path))
        if v >= beta:
            remaining = actions(state)[idx + 1:]
            if remaining:
                print(f"  [MAX at {path}] v={v} >= beta={beta} -> PRUNED remaining actions: {remaining}")
            return v
        alpha = max(alpha, v)

    print(f"  [MAX at {path}] returns {v}")
    return v

def min_value(state, alpha, beta, path=""):
    if terminal_test(state):
        return utility(state)

    v = math.inf
    for idx, a in enumerate(actions(state)):
        child_path = f"{path} -> {a}"
        v = min(v, max_value(result(state, a), alpha, beta, path=child_path))
        if v <= alpha:
            remaining = actions(state)[idx + 1:]
            if remaining:
                print(f"  [MIN at {path}] v={v} <= alpha={alpha} -> PRUNED remaining actions: {remaining}")
            return v
        beta = min(beta, v)

    print(f"  [MIN at {path}] returns {v}")
    return v



if __name__ == "__main__":
    optimal_action, root_value = alpha_beta_search(GAME_TREE)
    print("\n--- Final Result ---")
    print(f"Optimal Root Action: {optimal_action}")
    print(f"Root MAX Value:      {root_value}")
