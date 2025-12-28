import xarray as xr

def process_grib_files(files):
    datasets = []
    for f in files:
        try:
            ds = xr.open_dataset(f, engine="cfgrib")
            ds = ds.assign_coords(longitude=((ds.longitude + 180) % 360) - 180).sortby("longitude")
            datasets.append(ds["sdwe"])
        except Exception as e:
            print(f"Error processing file {f}: {e}")
            continue

    if not datasets:
        return None, None

    total_swe_mm = xr.concat(datasets, dim="time").sum(dim="time")
    snow_10to1_in = total_swe_mm * 10 / 25.4
    return snow_10to1_in, datasets[0].valid_time.values
