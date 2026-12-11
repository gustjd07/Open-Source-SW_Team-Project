import cv2
import numpy as np


def draw_hud(
    image: np.ndarray,
    state: dict,
    angle: float,
    joint_pixel: tuple[int, int] | None = None,
) -> np.ndarray:
    h, w, _ = image.shape
    cv2.rectangle(image, (0, 0), (w, 85), (30, 30, 30), -1)

    cv2.putText(
        image,
        f"MODE: {state['exercise']}",
        (15, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (200, 200, 200),
        2,
    )
    cv2.putText(
        image,
        f"REPS: {state['count']} ({state['stage']})",
        (15, 68),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.95,
        (0, 255, 127),
        2,
    )

    is_warning = "FIX" in state["feedback"]
    fb_color = (0, 80, 255) if is_warning else (0, 230, 255)
    cv2.putText(
        image,
        state["feedback"],
        (280, 52),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        fb_color,
        2,
    )

    bar_x1, bar_x2 = w - 45, w - 20
    bar_y1, bar_y2 = 110, h - 50
    cv2.rectangle(image, (bar_x1, bar_y1), (bar_x2, bar_y2), (180, 180, 180), 2)

    fill_height = int((bar_y2 - bar_y1) * (state["progress"] / 100.0))
    fill_color = (0, 255, 127) if state["progress"] >= 90 else (255, 180, 0)
    cv2.rectangle(
        image, (bar_x1 + 2, bar_y2 - fill_height), (bar_x2 - 2, bar_y2), fill_color, -1
    )

    if joint_pixel is not None:
        cv2.putText(
            image,
            f"{angle} deg",
            (joint_pixel[0] + 10, joint_pixel[1] - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (255, 255, 255),
            2,
        )

    return image
