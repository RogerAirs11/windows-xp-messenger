"""Master the current animated Music Room SVG and all four matching GIFs."""
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).resolve().parent/'polish'/'master_cards.py'),run_name='__main__')
