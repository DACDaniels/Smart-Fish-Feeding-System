import numpy as np

# Feeding decision labels
CONTINUE = "CONTINUE_FEEDING"
REDUCE = "REDUCE_FEEDING"
STOP = "STOP_FEEDING"

def feeding_decision(rbp_history, tcs, min_history=10):
    """
    Baseline feeding decision logic.

    Parameters:
    - rbp_history: list of recent RBP values
    - tcs: current Temporal Consistency Score
    - min_history: minimum values needed before decisions

    Returns:
    - feeding decision (string)
    """

    if len(rbp_history) < min_history:
        return CONTINUE  # early phase, observe more

    # Split history into two halves
    mid = len(rbp_history) // 2
    prev_avg = np.mean(rbp_history[:mid])
    curr_avg = np.mean(rbp_history[mid:])

    delta_rbp = curr_avg - prev_avg

    # --- Decision rules ---
    if tcs < 0.4:
        return STOP

    if delta_rbp >= 0:
        return CONTINUE

    if -0.2 <= delta_rbp < 0:
        return REDUCE

    return STOP
