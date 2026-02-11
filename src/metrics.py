import numpy as np
import cv2

def compute_mei(current_gray, previous_gray):
    """
    Motion Energy Index (MEI)

    Measures overall motion between two frames.
    Returns a single scalar value.
    """

    diff = cv2.absdiff(current_gray, previous_gray)

    # Sum of pixel changes
    mei = np.sum(diff)

    # Normalise by number of pixels
    mei_normalised = mei / diff.size

    return mei_normalised

def compute_sad(motion_mask, grid_size=8):
    """
    Spatial Activity Density (SAD)

    Measures how widely motion is distributed across the frame.
    Returns a value between 0 and 1.
    """

    h, w = motion_mask.shape
    cell_h = h // grid_size
    cell_w = w // grid_size

    active_cells = 0
    total_cells = grid_size * grid_size

    for i in range(grid_size):
        for j in range(grid_size):
            cell = motion_mask[
                i * cell_h:(i + 1) * cell_h,
                j * cell_w:(j + 1) * cell_w
            ]

            # If any motion exists in this cell
            if cv2.countNonZero(cell) > 0:
                active_cells += 1

    sad = active_cells / total_cells
    return sad

def compute_tcs(mei_history, epsilon=1e-6):
    """
    Temporal Consistency Score (TCS)

    Measures how stable MEI is over a short time window.
    Returns a value between 0 and 1.
    """

    if len(mei_history) < 2:
        return 0.0

    mean_mei = np.mean(mei_history)
    std_mei = np.std(mei_history)

    # Avoid division by zero
    consistency = 1.0 - (std_mei / (mean_mei + epsilon))

    # Clamp to [0, 1]
    consistency = max(0.0, min(1.0, consistency))

    return consistency

def compute_rbp(mei, sad, tcs):
    """
    Relative Biomass Proxy (RBP)

    Combines motion intensity, spatial spread,
    and temporal consistency into a single signal.
    """

    rbp = mei * sad * tcs
    return rbp
