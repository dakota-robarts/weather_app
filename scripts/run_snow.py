from weather_app import config
from weather_app.downloader import download_grib_files
from weather_app.processor import process_grib_files
from weather_app.plotter import plot_snowfall

def main():
    files = download_grib_files(
        config.DATE, config.RUN_HOUR, config.FORECAST_HOURS,
        config.LEFTLON, config.RIGHTLON, config.TOPLAT, config.BOTTOMLAT,
        config.OUTPUT_DIR
    )
    if files:
        snow_data, valid_time = process_grib_files(files)
        if snow_data is not None:
            plot_snowfall(snow_data, valid_time,
                          config.LEFTLON, config.RIGHTLON, config.TOPLAT, config.BOTTOMLAT)

if __name__ == "__main__":
    main()
