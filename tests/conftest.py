# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 mrzephyrzero
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))
