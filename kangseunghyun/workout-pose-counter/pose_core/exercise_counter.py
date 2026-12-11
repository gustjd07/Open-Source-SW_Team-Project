class ExerciseCounter:
    def __init__(self, exercise_type: str = "pushup"):
        self.exercise_type = exercise_type.lower()
        self.count = 0
        self.stage = "UP"
        self.feedback = "READY"
        self.progress = 0

    def reset(self):
        self.count = 0
        self.stage = "UP"
        self.feedback = "RESET"
        self.progress = 0

    def update(self, primary_angle: float, posture_angle: float | None = None) -> dict:
        if self.exercise_type == "pushup":
            down_thresh, up_thresh = 90.0, 155.0
        elif self.exercise_type == "squat":
            down_thresh, up_thresh = 95.0, 160.0
        else:
            raise ValueError(f"Unsupported exercise type: {self.exercise_type}")

        clipped = max(down_thresh, min(up_thresh, primary_angle))
        self.progress = int(((up_thresh - clipped) / (up_thresh - down_thresh)) * 100)

        if posture_angle is not None and posture_angle < 145.0:
            self.feedback = "FIX BODY ALIGNMENT!"
            return self._state()

        if primary_angle <= down_thresh:
            if self.stage == "UP":
                self.stage = "DOWN"
                self.feedback = "GOOD DEPTH! PUSH UP"
        elif primary_angle >= up_thresh:
            if self.stage == "DOWN":
                self.stage = "UP"
                self.count += 1
                self.feedback = f"REP {self.count} COMPLETE!"
            else:
                self.feedback = "GO LOWER"

        return self._state()

    def _state(self) -> dict:
        return {
            "exercise": self.exercise_type.upper(),
            "count": self.count,
            "stage": self.stage,
            "feedback": self.feedback,
            "progress": self.progress,
        }
