# GFS Snow Visualizer

A Python package to download GFS model data and visualize weather data, specifically designed for snowfall (using a 10:1 ratio), temperature, and precipitation.

## Prerequisites

- Python 3.12 or higher

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd weather_app
   ```

2. Install the package and dependencies:
   ```bash
   pip install .
   ```

## Configuration

The application is configured via the `weather_app/config.py` file. You **must** edit this file to set the target date and region before running the application.

Oopen `weather_app/config.py` and modify it.

Alternatively, you can create a copy of `weather_app/config.py`, customize it, and pass it to the script using the `--config` argument.

- **PLOT_DIR**: Directory where plots will be saved (default: `"outs"`).
- **DATE**: Set this to the current or target date in `YYYYMMDD` format (e.g., `"20251230"`). Use GFS archive or current model run dates.
- **RUN_HOUR**: The GFS model run hour (e.g., `"00"`, `"06"`, `"12"`, `"18"`).
- **Region**: Adjust `LEFTLON`, `RIGHTLON`, `BOTTOMLAT`, and `TOPLAT` to your desired bounding box.
- **DATASETS**: You can enable/disable specific plots (Snowfall, Temperature, Rain) by commenting them out in the `DATASETS` list.

## Usage

To run the application with the default configuration:

```bash
python scripts/run_weather_app.py
```

To run with a **custom configuration file**:

```bash
python scripts/run_weather_app.py --config my_custom_config.py
```

The script will:
1. Download the necessary GFS GRIB2 files for the configured date and location.
2. Process the data for each configured dataset.
3. Generate `.png` plots in the current directory (e.g., `output_snowfall.png`, `output_temperature.png`).

## Output

The script now organizes the output plots into subdirectories for each dataset:
- `outs/snowfall/output_snowfall_f006.png`
- `outs/temperature/output_temperature_f006.png`
- ...

The plots represent a **series** for each forecast hour (f-hour), allowing for animation.


The files will be named with a suffix corresponding to the forecast hour (f-hour):
- `output_snowfall_f006.png`
- `output_snowfall_f012.png`
- ...

These represent the forecast state at increasing time steps matches the `FORECAST_HOURS` in your config.
