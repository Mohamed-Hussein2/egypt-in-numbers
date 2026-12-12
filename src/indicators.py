"""The indicators and countries used across the project.

Kept in one place so the fetch script, the dashboard and the tests
all agree on what we are looking at.
"""

COUNTRIES = {
    "EGY": "Egypt",
    "SAU": "Saudi Arabia",
    "TUR": "Turkey",
    "MAR": "Morocco",
    "JOR": "Jordan",
}

# World Bank indicator code -> (short label, unit, how to format a value)
INDICATORS = {
    "NY.GDP.PCAP.CD": ("GDP per capita", "current US$", "money"),
    "NY.GDP.MKTP.KD.ZG": ("GDP growth", "annual %", "percent"),
    "FP.CPI.TOTL.ZG": ("Inflation", "annual %", "percent"),
    "SL.UEM.TOTL.ZS": ("Unemployment", "% of labour force", "percent"),
    "SP.POP.TOTL": ("Population", "people", "population"),
    "IT.NET.USER.ZS": ("Internet users", "% of population", "percent"),
    "SP.DYN.LE00.IN": ("Life expectancy", "years", "years"),
}

START_YEAR = 2000
END_YEAR = 2024
