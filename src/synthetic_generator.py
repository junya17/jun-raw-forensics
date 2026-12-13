from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent

rng = np.random.default_rng(42)

synthetic = rng.integers(
    0, 256,
    size=(4168, 6240),
    dtype=np.uint16
)

output = ROOT / "samples/synthetic/synthetic_8bit.npy"

np.save(output, synthetic)

print("=== SYNTHETIC TEST DATA ===")
print("Source: Artificial")
print("Resolution:", synthetic.shape)
print("Data type:", synthetic.dtype)
print("Minimum:", np.min(synthetic))
print("Maximum:", np.max(synthetic))
print("Unique values:", len(np.unique(synthetic)))
print("Saved:", output)
print("Generation: PASS")
