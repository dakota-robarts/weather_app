# weather_app/plotter.py
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature

def plot_snowfall(snow_data, valid_time, leftlon, rightlon, toplat, bottomlat):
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
    levels = [0.5, 1, 2, 3, 4, 6, 8, 10, 15, 20]
    snow_plot = ax.contourf(
        snow_data.longitude,
        snow_data.latitude,
        snow_data,
        levels=levels,
        cmap="Blues",
        transform=ccrs.PlateCarree()
    )

    # Colorbar
    cbar = plt.colorbar(snow_plot, ax=ax, orientation="vertical", pad=0.02)
    cbar.set_label("24-hr Snowfall (inches, 10:1)")

    # Title
    plt.title(f"GFS 24-Hour 10:1 Snowfall\nValid: {str(valid_time)}")

    plt.show()
    plt.savefig("output_snow.png", bbox_inches="tight")

