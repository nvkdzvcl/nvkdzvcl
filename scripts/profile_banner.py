"""Copy the top banner to assets/banner.svg (the image the README shows).

The ninja banner is shown all year. The seasonal Christmas (assets/xmas.svg) and
Tết (assets/tet.svg) banners are still generated daily but no longer take the top spot.
Set BANNER_DATE=YYYY-MM-DD to test a specific day.
"""
import datetime as dt
import os
import shutil

today = dt.date.fromisoformat(os.environ['BANNER_DATE']) if os.environ.get('BANNER_DATE') else dt.date.today()
source = 'assets/ninja.svg'
if os.environ.get('DRY_RUN'):
    print(f'{today}: {source}')
else:
    shutil.copyfile(source, 'assets/banner.svg')
    print(f'{today}: assets/banner.svg <- {source}')
