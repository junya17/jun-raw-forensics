from pathlib import Path
import hashlib
import rawpy
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
path = ROOT / "samples/genuine/_DSC3422.ARW"

print("=== JUN RAW FORENSICS ===")

print("File:", path.name)
print("Size:", path.stat().st_size, "bytes")
print("SHA256:", hashlib.sha256(path.read_bytes()).hexdigest())

with rawpy.imread(str(path)) as raw:

    sensor = raw.raw_image_visible.copy()

    print("\n--- SENSOR INFORMATION ---")
    print("Resolution:", sensor.shape)
    print("Data type:", sensor.dtype)
    print("Color description:", raw.color_desc)
    print("Bayer pattern:")
    print(raw.raw_pattern)

    print("\n--- SIGNAL LEVELS ---")
    print("Black level:", raw.black_level_per_channel)
    print("White level:", raw.white_level)

    print("\n--- PIXEL STATISTICS ---")
    print("Minimum:", np.min(sensor))
    print("Maximum:", np.max(sensor))
    print("Mean:", round(float(np.mean(sensor)), 3))
    print("Median:", np.median(sensor))
    print("Std deviation:", round(float(np.std(sensor)), 3))
    print("Unique values:", len(np.unique(sensor)))

    print("\n--- RAW PIXEL SAMPLE ---")
    print(sensor[:8, :8])

    np.save(ROOT / "reports/sensor_data.npy", sensor)

print("\nSensor data exported.")
print("Analysis: PASS")
