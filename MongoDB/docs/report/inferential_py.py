"""Tiny Python mirror of the t-based CI used in the JS scripts (for table 5.10)."""
import math
import statistics


def t_quantile_975(df):
    # Student t 0.975 quantiles for small df (exact to 4 decimals); falls back to normal.
    table = {1: 12.7062, 2: 4.3027, 3: 3.1824, 4: 2.7764, 5: 2.5706, 6: 2.4469, 7: 2.3646, 8: 2.3060, 9: 2.2622,
             10: 2.2281, 11: 2.2010, 12: 2.1788, 13: 2.1604, 14: 2.1448, 15: 2.1314, 16: 2.1199, 17: 2.1098, 18: 2.1009, 19: 2.0930, 20: 2.0860}
    return table.get(df, 1.96)


def t_half_width(values):
    n = len(values)
    return t_quantile_975(n - 1) * statistics.stdev(values) / math.sqrt(n)
