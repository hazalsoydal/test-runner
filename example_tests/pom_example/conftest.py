# conftest.py — pytest bunu otomatik bulur ve sys.path'e ekler
# POM klasörlerinin import edilebilmesi için gerekli
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
