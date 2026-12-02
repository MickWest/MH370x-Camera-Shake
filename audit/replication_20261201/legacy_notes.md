# Step 2: independently reconstructed legacy noise

`legacy_wiggle.py` is new NumPy code implementing the documented Perlin lattice,
deterministic table generator and the statically read property/seed/time mapping.
It imports no upstream numerical implementation. This is an independent
implementation, not a blind experiment: the agent had read the claims and their
settings. It did not read `docs/EXPECTED.md`.

The official Adobe CC 12.2.1 update was downloaded afresh from
<https://download.adobe.com/pub/adobe/aftereffects/mac/12.x/AfterEffects_CC_12_2_1_ftr.dmg>.
The full download's size and SHA-256, and the extracted `BEE.dylib` size and
SHA-256, matched the documented originals. `results/legacy_verification.json`
records the actual hashes, environment, source revision and code fingerprints.
The image, nested payload and library are private local files under ignored
`.venv/private-adobe`; none is part of this contribution. The installer was
extracted with official 7-Zip 26.06 without installation or launching Adobe.

`verify_legacy.py` adapts only the Mach-O mapping and calling mechanics from
upstream `audit/LegacyNoiseCheck.py`, attributed in its docstring. It executes
Adobe's original x86-64 `BEEp_Noise3` routine in Unicorn 2.1.4, including Adobe's
own table initialization, and compares it with this contribution's implementation.
The random-point seed (20261201) differs from upstream's. At all 4096 random
points and all 960 points on the two documented motion paths at both frame
clocks, the largest absolute error was **0.0**. The newer noise table used as a
wrong-version control had RMS error **0.7489931981593856**. The acceptance
tolerance was fixed in the script at 1e-12 before its first run. Six unit tests
check integer-lattice zero, periodicity, broadcasting, deterministic output,
distinct versions and invalid inputs.

Seven short instruction checks and the seven stored wrapper constants were also
read directly from the downloaded library. The original noise routine is thus
verified on this Windows host. The **whole 2014 expression wrapper was not
executed**. Property-number and seed mappings follow the documented static
reading. Exact times are used; the old layer time-scale rounding is unverified.
Only amplitude-one, one-octave contributions are implemented, without a property's
baseline. The noise function rejects coordinates outside the verified signed
32-bit, nonnegative shifted-coordinate domain. These limits cover the replication
inputs and are not a claim to emulate every After Effects expression.

To repeat from the repository root, after privately extracting the library:

```powershell
.\.venv\Scripts\python.exe -m pytest audit/replication_20261201/tests/test_legacy.py -q
.\.venv\Scripts\python.exe -B audit/replication_20261201/verify_legacy.py .venv/private-adobe/BEE.dylib --dmg .venv/private-adobe/AfterEffects_CC_12_2_1_ftr.dmg
```

No Adobe application was run. This validates a numerical noise variant and the
implemented mapping, with the limits above; it does not identify the person who
made the video, the host application that rendered it, or what happened to MH370.
