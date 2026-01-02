# weather_app/plotter.py
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import numpy as np
import pandas as pd

def plot_single_frame(data, valid_time, leftlon, rightlon, toplat, bottomlat, plot_config, output_filename):
    """Helper to plot a single frame"""
    fig = plt.figure(figsize=(8, 6))
    ax = plt.axes(projection=ccrs.PlateCarree())

    # Map extent
    ax.set_extent([leftlon, rightlon, bottomlat, toplat])

    # Map features
    ax.add_feature(cfeature.LAND, facecolor="lightgray")
    ax.add_feature(cfeature.COASTLINE)
    ax.add_feature(cfeature.STATES, linewidth=0.5)

    # Gridlines
    gl = ax.gridlines(draw_labels=True, linewidth=0.5, color='gray', alpha=0.5)
    gl.top_labels = False
    gl.right_labels = False

    # Contour plot
    try:
        # Ensure data is 2D (lat, lon)
        if hasattr(data, "squeeze"):
            data_2d = data.squeeze()
        else:
            data_2d = data
            
        data_plot = ax.contourf(
            data_2d.longitude,
            data_2d.latitude,
            data_2d,
            levels=plot_config["levels"],
            cmap=plot_config["cmap"],
            transform=ccrs.PlateCarree(),
            extend='max'
        )
        
        # Colorbar
        cbar = plt.colorbar(data_plot, ax=ax, orientation="vertical", pad=0.02)
        cbar.set_label(plot_config.get("label", ""))
    except Exception as e:
        print(f"Warning: Could not plot frame data: {e}")
        # Continue to save even if empty/error, or handle gracefully

    # Title with Timezone Conversion
    try:
        from zoneinfo import ZoneInfo
        ts = pd.to_datetime(valid_time)
        # Assuming model output is UTC (standard)
        if ts.tz is None:
            ts = ts.tz_localize('UTC')
        
        # Use ZoneInfo backed by tzdata
        ts_et = ts.tz_convert(ZoneInfo('US/Eastern'))
        time_str = ts_et.strftime('%Y-%m-%d %H:%M %Z')
    except Exception as e:
        print(f"Warning: Time conversion failed: {e}")
        time_str = str(valid_time)

    title = f"{plot_config['title']}\nValid: {time_str}"
    plt.title(title)

    plt.savefig(output_filename, bbox_inches="tight")
    plt.close(fig)
    print(f"Plot saved to {output_filename}")


def plot_data(data, valid_time, leftlon, rightlon, toplat, bottomlat, plot_config, output_filename, run_time=None):
    """
    Generates and saves plots for the given weather data.
    If data has a valid_time dimension with multiple steps, saves multiple files.
    """
    # Check if data corresponds to multiple time steps
    # xarray DataArray usually has dimensions.
    
    times = np.atleast_1d(valid_time)
    
    if len(times) > 1:
        # It's a series
        base_name = output_filename.rsplit('.', 1)[0]
        ext = output_filename.rsplit('.', 1)[1] if '.' in output_filename else 'png'
        
        # Iterate over time using the index
        for i, t in enumerate(times):
            # Select the slice for this time
            frame_data = data.isel(valid_time=i)
            
            # Determine suffix
            suffix = f"_{i:03d}" # Default to index
            if run_time is not None:
                try:
                    # Calculate forecast hour
                    # t is numpy datetime64, run_time is pandas Timestamp or datetime
                    t_pd = pd.to_datetime(t)
                    if t_pd.tz is None:
                        t_pd = t_pd.tz_localize("UTC")
                        
                    if run_time.tz is None:
                         run_time = run_time.tz_localize("UTC")
                         
                    # Calculate difference in hours
                    diff_hours = (t_pd - run_time).total_seconds() / 3600
                    suffix = f"_f{int(diff_hours):03d}"
                except Exception as e:
                    print(f"Warning: Could not calculate forecast hour: {e}")

            fname = f"{base_name}{suffix}.{ext}"
            
            plot_single_frame(
                frame_data, 
                t, 
                leftlon, 
                rightlon, 
                toplat, 
                bottomlat, 
                plot_config, 
                fname
            )
    else:
        # Single frame
        # If run_time is provided, we can also apply the suffix logic if desired,
        # but usually single frame means single output file. 
        # However, to maintain consistency, let's keep original filename if single.
        plot_single_frame(
            data, 
            times[0], 
            leftlon, 
            rightlon, 
            toplat, 
            bottomlat, 
            plot_config, 
            output_filename
        )