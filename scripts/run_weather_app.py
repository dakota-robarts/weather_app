import os
import argparse
import sys
import importlib.util
import pandas as pd
from weather_app import config as default_config
from weather_app.downloader import download_grib_files
from weather_app.processor import process_data
from weather_app.plotter import plot_data

def load_config(config_path):
    """Dynamically load a config module from a file path."""
    if not os.path.exists(config_path):
        print(f"Error: Config file not found at {config_path}")
        sys.exit(1)
        
    spec = importlib.util.spec_from_file_location("custom_config", config_path)
    if spec is None or spec.loader is None:
        print(f"Error: Could not load config from {config_path}")
        sys.exit(1)
        
    module = importlib.util.module_from_spec(spec)
    sys.modules["custom_config"] = module
    try:
        spec.loader.exec_module(module)
    except Exception as e:
        print(f"Error executing config module: {e}")
        sys.exit(1)
        
    return module

def main():
    parser = argparse.ArgumentParser(description="GFS Weather App Downloader and Visualizer")
    parser.add_argument("-c", "--config", help="Path to a custom configuration Python file. Defaults to weather_app/config.py if not specified.")
    args = parser.parse_args()

    # Determine which config to use
    if args.config:
        print(f"Loading custom configuration from: {args.config}")
        config = load_config(args.config)
    else:
        print("Using default configuration (weather_app/config.py)")
        config = default_config

    # 1. Master Download: Gather all unique variables needed for all datasets
    # This pulls from every entry in your config.DATASETS
    all_vars = set()
    for dataset in config.DATASETS:
        all_vars.update(dataset["variables"])
    
    print(f"Starting master download for variables: {list(all_vars)}")
    
    try:
        # Download once for the entire run
        # These files will now contain TMP, WEASD, and APCP combined
        grib_files = download_grib_files(
            date=config.DATE,
            run_hour=config.RUN_HOUR,
            forecast_hours=config.FORECAST_HOURS,
            leftlon=config.LEFTLON,
            rightlon=config.RIGHTLON,
            toplat=config.TOPLAT,
            bottomlat=config.BOTTOMLAT,
            output_dir=config.OUTPUT_DIR,
            variables=list(all_vars),
        )
    except IOError as e:
        print(f"Critical Error: Master download failed: {e}")
        return

    if not grib_files:
        print("No files were downloaded. Exiting.")
        return

    # 2. Process and Plot each dataset using the shared files
    for dataset in config.DATASETS:
        print(f"\n--- Processing dataset: {dataset['name']} ---")
        
        # Process the data using the master grib_files
        data, valid_time = process_data(grib_files, dataset["processor"])
        
        if data is None:
            print(f"Skipping {dataset['name']}: No data returned by processor.")
            continue

        # 3. Generate Plot
        # Get plot directory from config, default to "outs" if not set
        plot_dir = getattr(config, "PLOT_DIR", "outs")
        
        # Create a subdirectory for this dataset
        dataset_dir = os.path.join(plot_dir, dataset['name'])
        os.makedirs(dataset_dir, exist_ok=True)
        
        output_filename = os.path.join(dataset_dir, f"output_{dataset['name']}.png")
        print(f"Generating plot: {output_filename}")
        
        plot_data(
            data=data,
            valid_time=valid_time,
            leftlon=config.LEFTLON,
            rightlon=config.RIGHTLON,
            toplat=config.TOPLAT,
            bottomlat=config.BOTTOMLAT,
            plot_config=dataset["plot"],
            output_filename=output_filename,
            run_time=pd.to_datetime(f"{config.DATE} {config.RUN_HOUR}:00").tz_localize("UTC")
        )

if __name__ == "__main__":
    main()