"""UTC and TDB with the leap seconds of the date. Good to 2 ms: the periodic part of TDB - TT (at most 1.7 ms) is left out"""
LEAP = (56109, 35), (57204, 36), (57754, 37)          # from this MJD (UTC) on: TAI - UTC in seconds. 1 Jul 2012, 1 Jul 2015, 1 Jan 2017; none announced after that


def tdb_minus_utc(mjd_utc):
    if mjd_utc < LEAP[0][0]:
        raise ValueError('no leap second table before July 2012')
    return 32.184 + next(s for m, s in reversed(LEAP) if mjd_utc >= m)


def tdb(mjd_utc):
    return mjd_utc + tdb_minus_utc(mjd_utc) / 86400


def utc(mjd_tdb):
    """the difference is looked up at the TDB value first and once more at the result, which only matters within 70 s of a leap second"""
    u = mjd_tdb - tdb_minus_utc(mjd_tdb - 1e-3) / 86400
    return mjd_tdb - tdb_minus_utc(u) / 86400
