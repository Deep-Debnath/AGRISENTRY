import os
import sys
import time
import urllib.request
import urllib.parse

import cv2
import numpy as np
import torch

# =====================================================
# AGRISENTRY
# SEGMENTATION + CROP ROW NAVIGATION + MOTOR CONTROL
# =====================================================

ROOT = os.path.dirname(os.path.abspath(__file__))

sys.path.insert(
    0,
    os.path.join(ROOT, "segmentation")
)

from mmseg.apis import init_segmentor, inference_segmentor

from agronav_mobilenetv3 import cfg

# =====================================================
# SETTINGS
# =====================================================

CAMERA_URL = "http://192.168.4.1:81/stream"

MOTOR_URL = "http://192.168.4.1"

CHECKPOINT = "/home/voyager/Downloads/agronav/segmentation/checkpoint/mobilenetv3.pth"

INFERENCE_INTERVAL = 1.5

FRAME_WIDTH = 320
FRAME_HEIGHT = 240

BASE_SPEED = 60

MAX_STEERING = 40

MIN_CONFIDENCE = 0.45

# =====================================================
# MODEL
# =====================================================

torch.set_num_threads(2)

cfg.device = "cpu"
cfg.gpu_ids = []

print("Loading segmentation model...")

model = init_segmentor(
    cfg,
    checkpoint=CHECKPOINT,
    device="cpu"
)

print("Model loaded.")

# =====================================================
# CLASSES
# =====================================================

SOIL = 0
VEGETATION = 2

# =====================================================
# CAMERA STREAM
# =====================================================

def mjpeg_frames(url):

    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Agrisentry"
        }
    )

    response = urllib.request.urlopen(
        req,
        timeout=10
    )

    buffer = bytearray()

    while True:

        chunk = response.read(4096)

        if not chunk:

            raise RuntimeError(
                "Camera stream disconnected"
            )

        buffer.extend(chunk)

        while True:

            start = buffer.find(b"\xff\xd8")
            end = buffer.find(b"\xff\xd9")

            if (
                start >= 0
                and end >= 0
                and end > start
            ):

                jpeg = bytes(
                    buffer[start:end + 2]
                )

                del buffer[:end + 2]

                frame = cv2.imdecode(
                    np.frombuffer(
                        jpeg,
                        dtype=np.uint8
                    ),
                    cv2.IMREAD_COLOR
                )

                if frame is not None:

                    yield frame

            else:

                if len(buffer) > 2_000_000:

                    buffer.clear()

                break

# =====================================================
# MOTOR HTTP COMMANDS
# =====================================================

def send_motor_command(left, right):

    left = int(
        max(-255, min(255, left))
    )

    right = int(
        max(-255, min(255, right))
    )

    query = urllib.parse.urlencode({
        "left": left,
        "right": right
    })

    url = f"{MOTOR_URL}/drive?{query}"

    try:

        req = urllib.request.Request(
            url,
            method="GET"
        )

        with urllib.request.urlopen(
            req,
            timeout=1.0
        ) as response:

            return response.read().decode()

    except Exception as e:

        print(
            "MOTOR COMMAND FAILED:",
            e
        )

        return None


def send_stop():

    try:

        req = urllib.request.Request(
            f"{MOTOR_URL}/stop",
            method="GET"
        )

        with urllib.request.urlopen(
            req,
            timeout=1.0
        ) as response:

            return response.read().decode()

    except Exception as e:

        print(
            "STOP REQUEST FAILED:",
            e
        )

        return None

# =====================================================
# SEGMENTATION
# =====================================================

def get_mask(frame):

    result = inference_segmentor(
        model,
        frame
    )

    mask = result[0]

    mask = cv2.resize(
        mask.astype(np.uint8),
        (FRAME_WIDTH, FRAME_HEIGHT),
        interpolation=cv2.INTER_NEAREST
    )

    return mask

# =====================================================
# RUN EXTRACTION
# =====================================================

def extract_runs(binary):

    runs = []

    start = None

    for i, value in enumerate(binary):

        if value and start is None:

            start = i

        elif not value and start is not None:

            runs.append(
                (start, i - 1)
            )

            start = None

    if start is not None:

        runs.append(
            (start, len(binary) - 1)
        )

    return runs

# =====================================================
# CORRIDOR DETECTION
# =====================================================

def detect_corridor(mask):

    width = mask.shape[1]

    midpoint = width // 2

    bands = [
        0.92,
        0.84,
        0.76,
        0.68,
        0.60
    ]

    centers = []

    visual_points = []

    paired_count = 0

    previous_center = midpoint

    for fraction in bands:

        y = int(
            mask.shape[0] * fraction
        )

        y0 = max(0, y - 3)
        y1 = min(mask.shape[0], y + 3)

        band_mask = mask[y0:y1, :]

        vegetation_pixels = np.mean(
            band_mask == VEGETATION,
            axis=0
        )

        soil_pixels = np.mean(
            band_mask == SOIL,
            axis=0
        )

        vegetation_binary = (
            vegetation_pixels > 0.30
        )

        soil_binary = (
            soil_pixels > 0.30
        )

        vegetation_runs = extract_runs(
            vegetation_binary
        )

        left_candidates = [
            r for r in vegetation_runs
            if r[1] < midpoint
        ]

        right_candidates = [
            r for r in vegetation_runs
            if r[0] > midpoint
        ]

        center = None

        # ---------------------------------------------
        # PAIRED VEGETATION BOUNDARIES
        # ---------------------------------------------

        if left_candidates and right_candidates:

            left = max(
                left_candidates,
                key=lambda r: r[1]
            )

            right = min(
                right_candidates,
                key=lambda r: r[0]
            )

            corridor_left = left[1]
            corridor_right = right[0]

            corridor_width = (
                corridor_right - corridor_left
            )

            if (
                corridor_width > width * 0.15
                and corridor_width < width * 0.95
            ):

                center = (
                    corridor_left
                    + corridor_right
                ) / 2

                paired_count += 1

                visual_points.append(
                    (
                        int(corridor_left),
                        y
                    )
                )

                visual_points.append(
                    (
                        int(corridor_right),
                        y
                    )
                )

        # ---------------------------------------------
        # SOIL FALLBACK
        # ---------------------------------------------

        if center is None:

            soil_runs = extract_runs(
                soil_binary
            )

            valid_soil_runs = [
                r for r in soil_runs
                if (
                    r[1] - r[0]
                    > width * 0.05
                )
            ]

            if valid_soil_runs:

                best = min(
                    valid_soil_runs,
                    key=lambda r: abs(
                        (
                            r[0] + r[1]
                        ) / 2
                        - previous_center
                    )
                )

                center = (
                    best[0] + best[1]
                ) / 2

        # ---------------------------------------------

        if center is not None:

            centers.append(
                (center, y)
            )

            previous_center = center

            visual_points.append(
                (
                    int(center),
                    y
                )
            )

    # =================================================
    # RESULT
    # =================================================

    if len(centers) < 3:

        return (
            None,
            0.0,
            visual_points,
            centers
        )

    # Weight closer rows more heavily
    weights = np.array([
        1.0,
        0.85,
        0.70,
        0.55,
        0.40
    ])[:len(centers)]

    values = np.array([
        c[0] for c in centers
    ])

    center_estimate = np.average(
        values,
        weights=weights
    )

    offset_px = (
        center_estimate - midpoint
    )

    # Confidence heuristic
    coverage = len(centers) / len(bands)

    pairing_ratio = (
        paired_count / len(bands)
    )

    confidence = (
        coverage
        * (
            0.65
            + 0.35 * pairing_ratio
        )
    )

    confidence = float(
        max(0.0, min(1.0, confidence))
    )

    # Ensure the nearest sample is available
    nearest_valid = any(
        y >= mask.shape[0] * 0.85
        for _, y in centers
    )

    if not nearest_valid:

        confidence = 0.0

    return (
        offset_px,
        confidence,
        visual_points,
        centers
    )

# =====================================================
# MOTOR SPEED CALCULATION
# =====================================================

def calculate_motor_speeds(
    normalized_offset,
    confidence
):

    if confidence < MIN_CONFIDENCE:

        return 0, 0

    normalized_offset = max(
        -1.0,
        min(1.0, normalized_offset)
    )

    steering = int(
        normalized_offset
        * MAX_STEERING
    )

    steering = max(
        -MAX_STEERING,
        min(MAX_STEERING, steering)
    )

    left = BASE_SPEED + steering
    right = BASE_SPEED - steering

    left = max(
        0,
        min(255, left)
    )

    right = max(
        0,
        min(255, right)
    )

    return left, right

# =====================================================
# VISUALIZATION
# =====================================================

def draw_navigation(
    frame,
    offset_px,
    confidence,
    visual_points,
    centers,
    left,
    right
):

    display = frame.copy()

    height, width = display.shape[:2]

    midpoint = width // 2

    cv2.line(
        display,
        (midpoint, 0),
        (midpoint, height),
        (255, 255, 255),
        1
    )

    for point in visual_points:

        cv2.circle(
            display,
            point,
            4,
            (0, 255, 255),
            -1
        )

    for i in range(
        1,
        len(centers)
    ):

        cv2.line(
            display,
            (
                int(centers[i - 1][0]),
                int(centers[i - 1][1])
            ),
            (
                int(centers[i][0]),
                int(centers[i][1])
            ),
            (0, 255, 0),
            2
        )

    if offset_px is not None:

        target = int(
            midpoint + offset_px
        )

        cv2.circle(
            display,
            (target, height // 2),
            8,
            (0, 0, 255),
            -1
        )

    if confidence < MIN_CONFIDENCE:

        status = "STOP"

        color = (0, 0, 255)

    else:

        status = "NAVIGATING"

        color = (0, 255, 0)

    cv2.putText(
        display,
        f"STATUS: {status}",
        (10, 20),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        color,
        2
    )

    cv2.putText(
        display,
        f"CONF: {confidence:.2f}",
        (10, 45),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        color,
        1
    )

    cv2.putText(
        display,
        f"LEFT: {left} RIGHT: {right}",
        (10, 70),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        color,
        1
    )

    if offset_px is not None:

        cv2.putText(
            display,
            f"OFFSET: {offset_px:+.1f}px",
            (10, 95),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            color,
            1
        )

    return display

# =====================================================
# MAIN
# =====================================================

def main():

    print("AGRISENTRY NAVIGATION STARTING")

    print(
        "Camera:",
        CAMERA_URL
    )

    print(
        "Motor:",
        MOTOR_URL
    )

    print(
        "WARNING: Initial test must be with "
        "rover lifted off the ground."
    )

    send_stop()

    frames = mjpeg_frames(
        CAMERA_URL
    )

    last_inference = 0

    last_left = 0
    last_right = 0

    try:

        for frame in frames:

            frame = cv2.resize(
                frame,
                (
                    FRAME_WIDTH,
                    FRAME_HEIGHT
                )
            )

            now = time.time()

            if (
                now - last_inference
                >= INFERENCE_INTERVAL
            ):

                last_inference = now

                mask = get_mask(frame)

                (
                    offset_px,
                    confidence,
                    visual_points,
                    centers
                ) = detect_corridor(mask)

                # -------------------------------------
                # MOTOR COMMAND
                # -------------------------------------

                if offset_px is None:

                    confidence = 0.0

                if confidence >= MIN_CONFIDENCE:

                    normalized_offset = (
                        offset_px
                        / (
                            FRAME_WIDTH / 2
                        )
                    )

                    left, right = (
                        calculate_motor_speeds(
                            normalized_offset,
                            confidence
                        )
                    )

                    response = (
                        send_motor_command(
                            left,
                            right
                        )
                    )

                    if response is None:

                        send_stop()

                        left = 0
                        right = 0

                    else:

                        last_left = left
                        last_right = right

                else:

                    send_stop()

                    left = 0
                    right = 0

                    last_left = 0
                    last_right = 0

                # -------------------------------------

                print(
                    f"OFFSET: "
                    f"{offset_px if offset_px is not None else 'NONE'} | "
                    f"CONF: {confidence:.2f} | "
                    f"LEFT: {left} | "
                    f"RIGHT: {right}"
                )

                display = draw_navigation(
                    frame,
                    offset_px,
                    confidence,
                    visual_points,
                    centers,
                    left,
                    right
                )

            else:

                display = frame

            cv2.imshow(
                "AGRISENTRY NAVIGATION",
                display
            )

            key = cv2.waitKey(1) & 0xFF

            # Q = quit and stop
            if key == ord("q"):

                break

            # SPACE = manual emergency stop
            if key == ord(" "):

                send_stop()

                last_left = 0
                last_right = 0

                print("MANUAL STOP")

    except KeyboardInterrupt:

        print("Keyboard interrupt")

    except Exception as e:

        print(
            "ERROR:",
            e
        )

    finally:

        send_stop()

        cv2.destroyAllWindows()

        print(
            "STOP COMMAND SENT"
        )

# =====================================================

if __name__ == "__main__":

    main()