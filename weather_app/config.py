import matplotlib.colors as mcolors

# Common settings
OUTPUT_DIR = "test"
PLOT_DIR = "outs" # Directory to save generated plots
FORECAST_HOURS = list(range(0, 385, 6))

# To match the Tropical Tidbits photo (Northeast US view):
LEFTLON, RIGHTLON = -74, -70
BOTTOMLAT, TOPLAT = 41, 43

# Using current date based on your system time
DATE = "20251230" 
RUN_HOUR = "06"

# Define Custom Snow Colormap
# Light Blue -> Dark Blue -> Pink -> Purple
# Approximation colors
SNOW_COLORS = ["#ADD8E6", "#0000FF", "#00008B", "#FFC0CB", "#FF69B4", "#800080"]
snow_cmap = mcolors.LinearSegmentedColormap.from_list("snow_custom", SNOW_COLORS)

# Datasets to process
DATASETS = [
    {
        "name": "snowfall",
        "variables": ["WEASD"],
        "processor": "accumulate_snow",
        "plot": {
            "title": "GFS 24-Hour Snowfall (10:1 Ratio)",
            "cmap": snow_cmap, 
            "levels": [0.1, 1, 2, 3, 4, 6, 8, 10, 12, 16, 20, 24, 32, 48],
            "label": "Snowfall (inches)",
        },
    },
    {
        "name": "temperature",
        "variables": ["TMP"],
        "processor": "temperature_fahrenheit",
        "plot": {
            "title": "24-Hour Average Surface Temperature",
            "cmap": "coolwarm",
            # Fahrenheit range approx -20F to 100F
            "levels": list(range(-20, 105, 5)), 
            "label": "Temperature (°F)",
        },
    },
    {
        "name": "rain",
        "variables": ["APCP"],
        "processor": "accumulate_precip",
        "plot": {
            "title": "TOTAL PRECIPITATION",
            # Fix precipitation scale -> less teal -> maybe use 'nipy_spectral_r' or just 'Blues'/'PuBu' 
            # Request: "fix the precipitation scale it seems it favors the teal" -> favoring teal usually means YlGnBu.
            # Let's try 'gist_ncar' (standard precip) or just standard 'jet' clipped? 
            # Or distinct levels. Let's use 'Spectral_r' or similar? 
            # Actually, standard precip maps often use a specific table. 
            # I will switch to "nipy_spectral" or "gist_stern" which offer more variety, or "turbo".
            # Let's try a custom one or just "turbo" for better distinction than "YlGnBu".
            "cmap": "turbo", 
            # Cap at 50
            "levels": [0.1, 0.25, 0.5, 1, 2, 5, 10, 15, 20, 25, 35, 50],
            "label": "Liquid Equivalent (iso)",
        },
    },
]