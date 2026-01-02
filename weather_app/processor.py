# weather_app/processor.py
import xarray as xr
import numpy as np

def _accumulate_snow(files):
    files.sort()
    datasets = []
    try:
        # Explicitly filter for surface snow depth water equivalent
        filter_keys = {'shortName': 'sdwe', 'typeOfLevel': 'surface'}
        
        for f in files:
            try:
                ds = xr.open_dataset(f, engine="cfgrib", backend_kwargs={'indexpath': '', 'filter_by_keys': filter_keys})
                ds.coords['longitude'] = (ds.longitude + 180) % 360 - 180
                datasets.append(ds)
            except Exception as e:
                print(f"Warning: Could not process snow file {f}: {e}")

        if not datasets:
            return None, None

        # Concatenate along valid_time to create a time series
        combined = xr.concat([ds["sdwe"].sortby("longitude") for ds in datasets], dim="valid_time")
        
        # Calculate accumulation relative to the first time step
        # combined[0] is the start state. 
        # result[i] = combined[i] - combined[0]
        swe_delta_mm = (combined - combined.isel(valid_time=0)).clip(min=0)
        
        snow_10to1_in = (swe_delta_mm * 10) / 25.4
        
        # Return the Series. valid_time is now a coordinate of the DataArray
        return snow_10to1_in.where(snow_10to1_in >= 0.1), combined.valid_time.values
        
    except Exception as e:
        print(f"Error in snow processing: {e}")
        return None, None

def _temperature_fahrenheit(files):
    datasets = []
    files.sort()
    for f in files:
        try:
            ds = xr.open_dataset(
                f, 
                engine="cfgrib", 
                backend_kwargs={
                    'indexpath': '', 
                    'filter_by_keys': {
                        'shortName': '2t',  # CHANGED from t2m
                        'typeOfLevel': 'heightAboveGround'
                    }
                }
            )
            temp_da = ds["t2m"].copy() # Use the matching key
            # Standardize longitude
            temp_da = temp_da.assign_coords(longitude=((temp_da.longitude + 180) % 360) - 180).sortby("longitude")
            datasets.append(temp_da)
            ds.close()
        except Exception as e:
            print(f"Error processing temp file {f}: {e}")
            continue
    
    if not datasets: return None, None
    
    # Concatenate to keep time dimension
    temp_k = xr.concat(datasets, dim="valid_time")
    
    # K to F: (K - 273.15) * 9/5 + 32
    return (temp_k - 273.15) * 1.8 + 32, temp_k.valid_time.values

def _accumulate_precip(files):
    datasets = []
    files.sort()
    for f in files:
        try:
            ds = xr.open_dataset(
                f, 
                engine="cfgrib", 
                backend_kwargs={
                    'indexpath': '', 
                    'filter_by_keys': {
                        'shortName': 'tp', # CHANGED from apcp
                        'typeOfLevel': 'surface'
                    }
                }
            )
            precip_da = ds["tp"] # Use the matching key
            precip_da = precip_da.assign_coords(longitude=((precip_da.longitude + 180) % 360) - 180).sortby("longitude")
            datasets.append(precip_da)
            ds.close()
        except Exception as e:
            print(f"Error processing precip file {f}: {e}")
            continue

    if not datasets: return None, None
    
    # Concatenate along valid_time
    combined = xr.concat(datasets, dim="valid_time")
    
    # Calculate running total (cumulative sum) along time axis
    # Assuming the input files represent intervals that need summing?
    # Original logic was .sum(dim="time"), implying inputs were intervals.
    # To get cumulative series: .cumsum(dim="valid_time")
    total_precip_mm = combined.cumsum(dim="valid_time")
    
    return total_precip_mm, total_precip_mm.valid_time.values

_PROCESSORS = {
    "accumulate_snow": _accumulate_snow,
    "temperature_fahrenheit": _temperature_fahrenheit,
    "accumulate_precip": _accumulate_precip,
}

def process_data(files, processor_name):
    """
    Processes GRIB files using the specified processor.
    """
    if processor_name not in _PROCESSORS:
        raise ValueError(f"Unknown processor: {processor_name}")
    
    return _PROCESSORS[processor_name](files)
