import os
from pathlib import Path as SysPath

from .OSType import OSType


class Path:
    PROJECT_ROOT = SysPath(__file__).resolve().parents[2]

    if OSType.get_os_type() == OSType.WIN:
        PATHS = ["runs/detect/predict/crops/dob/",
                 "runs/detect/predict/crops/name/",
                 "runs/detect/predict/crops/father name/",
                 "runs/detect/predict/crops/pan number/"]

        LABEL_PATH = "runs/detect/predict/labels/image0.txt"

        MODEL = str(PROJECT_ROOT / "best.pt")

        STATES_JSON = str(PROJECT_ROOT / "states.json")

    elif OSType.get_os_type() == OSType.LINUX:
        PATHS = ["/app/runs/detect/predict/crops/dob/",
                 "/app/runs/detect/predict/crops/name/",
                 "/app/runs/detect/predict/crops/father name/",
                 "/app/runs/detect/predict/crops/pan number/"]

        LABEL_PATH = "/app/runs/detect/predict/labels/image0.txt"

        MODEL = "/app/best.pt"

        STATES_JSON = "/app/states.json"

    @classmethod
    def resolve_model_path(cls):
        env_path = os.getenv("PAN_MODEL_PATH", "").strip()
        candidates = [
            env_path,
            cls.MODEL,
            str(cls.PROJECT_ROOT / "best.pt"),
            str(cls.PROJECT_ROOT / "weights" / "best.pt"),
            str(cls.PROJECT_ROOT / "weights" / "pan_best.pt"),
        ]

        checked = []
        for candidate in candidates:
            if not candidate:
                continue
            normalized = str(SysPath(candidate).expanduser().resolve())
            if normalized in checked:
                continue
            checked.append(normalized)
            if SysPath(normalized).is_file():
                return normalized

        raise FileNotFoundError(
            "PAN model file (.pt) not found. Set PAN_MODEL_PATH or place the file at one of: "
            + ", ".join(checked)
        )
