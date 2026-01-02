# Test configuration for verification
OUTPUT_DIR = "test_output_tz"
PLOT_DIR = "test_outs_tz"
FORECAST_HOURS = [3] 
LEFTLON, RIGHTLON = -74, -70
BOTTOMLAT, TOPLAT = 41, 43
DATE = "20251230"
RUN_HOUR = "06"
DATASETS = [
    {
        "name": "test_snow_tz",
        "variables": ["WEASD"],
        "processor": "accumulate_snow",
        "plot": {
            "title": "Test Snowfall TZ",
            "cmap": "Blues",
            "levels": [0.1, 1],
            "label": "Snowfall",
        },
    }
]
