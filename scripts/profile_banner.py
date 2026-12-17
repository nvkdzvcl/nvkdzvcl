"""Copy the seasonal banner to assets/banner.svg (the image the README shows).

Tết window (3 weeks before to Rằm tháng Giêng) -> Tết, otherwise the ninja banner.
assets/xmas.svg is still generated daily but no longer takes the top spot.
Set BANNER_DATE=YYYY-MM-DD to test a specific day.
"""
import datetime as dt
import os
import shutil
from pathlib import Path

from lunar import in_tet_season

today = dt.date.fromisoformat(os.environ['BANNER_DATE']) if os.environ.get('BANNER_DATE') else dt.date.today()
if in_tet_season(today):
    source = 'assets/tet.svg'
else:
    source = 'assets/ninja.svg'
if os.environ.get('DRY_RUN'):
    print(f'{today}: {source}')
else:
    shutil.copyfile(source, 'assets/banner.svg')
    print(f'{today}: assets/banner.svg <- {source}')
