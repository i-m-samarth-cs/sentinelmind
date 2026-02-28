import random

SIMULATED_CLASSES = {
    0:"person", 1:"hardhat", 2:"no_hardhat", 3:"vest",
    4:"no_vest", 5:"phone",  6:"tool",       7:"vehicle", 8:"fire_ext"
}

class ObjectDetector:
    """
    YOLO v8 wrapper. Falls back to rich simulation when
    ultralytics is not installed (for demo/development).
    """
    def __init__(self, model_path="models/yolov8n.pt"):
        self._real = False
        try:
            from ultralytics import YOLO
            self.model = YOLO(model_path)
            self._real = True
        except Exception:
            pass

    def detect(self, frame=None):
        if self._real and frame is not None:
            results = self.model(frame)
            out = []
            for r in results:
                boxes   = r.boxes.xyxy.cpu().numpy()
                classes = r.boxes.cls.cpu().numpy()
                confs   = r.boxes.conf.cpu().numpy()
                for box, cls, conf in zip(boxes, classes, confs):
                    out.append({"box": box.tolist(), "class": int(cls),
                                "label": self.model.names[int(cls)], "conf": float(conf)})
            return out
        n = random.randint(1, 5)
        return [
            {"box":   [random.randint(10,600), random.randint(10,400),
                       random.randint(100,700), random.randint(100,500)],
             "class": c,
             "label": SIMULATED_CLASSES[c],
             "conf":  round(random.uniform(0.55, 0.99), 2)}
            for c in random.choices(list(SIMULATED_CLASSES.keys()), k=n)
        ]
