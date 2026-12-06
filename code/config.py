"""Where the scripts read and write files.

Small inputs and results are kept in the repo: data/ for the monthly totals
and charts/ for the published PDFs. The raw trip files are several GB, so
they go in raw/, which git ignores. Set CABI_RAW_DIR to keep them somewhere
else.
"""
import os
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parent.parent

# Small CSVs the analysis builds and reads
DATA_DIR = REPO_DIR / 'data'

# Raw downloads: trip data zips and CSVs, and the hourly station snapshots
RAW_DIR = Path(os.environ.get('CABI_RAW_DIR', REPO_DIR / 'raw'))
GBFS_DIR = RAW_DIR / 'gbfs'

# New charts go here (ignored by git). charts/ keeps the Nov. 2023 set.
OUTPUT_DIR = Path(os.environ.get('CABI_OUTPUT_DIR', REPO_DIR / 'output'))

# TeX Gyre Heros, the typeface of the PDF exhibits
FONT_DIR = Path(os.environ.get('CABI_FONT_DIR', REPO_DIR / 'fonts' / 'texgyreheros'))
FONTS = {
    'normal_font': str(FONT_DIR / 'texgyreheros-regular.otf'),
    'bold_font': str(FONT_DIR / 'texgyreheros-bold.otf'),
    'italic_font': str(FONT_DIR / 'texgyreheros-italic.otf'),
    'bold_italic_font': str(FONT_DIR / 'texgyreheros-bolditalic.otf'),
}

for folder in (DATA_DIR, RAW_DIR, GBFS_DIR, OUTPUT_DIR):
    folder.mkdir(parents=True, exist_ok=True)
