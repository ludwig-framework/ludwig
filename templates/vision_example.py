"""
Computer Vision Example
Requires: python -m pip install "ludwig-framework[vision] @ git+https://github.com/ludwig-framework/ludwig.git@main"
"""

from ludwig.ai import Vision

vision = Vision(camera=0, model="yolo")


@vision.on_detect("person")
def person_detected(detection):
    print(f"👤 Person at {detection.center} ({detection.confidence:.2%})")


@vision.on_detect("cat")
def cat_spotted(detection):
    print(f"🐱 Cat spotted!")


if __name__ == "__main__":
    print("👁️ Computer Vision")
    vision.run(display=True)
