"""Tết (Vietnamese Lunar New Year) dates and year names, shared by the Tết banner and the banner switcher."""
import datetime as dt

TET = {
    2027: (dt.date(2027, 2, 6), 'Đinh Mùi'),
    2028: (dt.date(2028, 1, 26), 'Mậu Thân'),
    2029: (dt.date(2029, 2, 13), 'Kỷ Dậu'),
    2030: (dt.date(2030, 2, 3), 'Canh Tuất'),
    2031: (dt.date(2031, 1, 23), 'Tân Hợi'),
}
BEFORE, AFTER = 21, 15  # banner window: three weeks before Tết through Rằm tháng Giêng


def upcoming_tet(today=None):
    """The Tết that is coming up (or just happened, within the AFTER window)."""
    today = today or dt.date.today()
    for year in sorted(TET):
        day, name = TET[year]
        if today <= day + dt.timedelta(days=AFTER):
            return year, day, name
    year = max(TET)
    return year, *TET[year]


def in_tet_season(today=None):
    today = today or dt.date.today()
    _, day, _ = upcoming_tet(today)
    return day - dt.timedelta(days=BEFORE) <= today <= day + dt.timedelta(days=AFTER)
