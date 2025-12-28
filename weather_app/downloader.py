import os
import requests

def download_grib_files(date, run_hour, forecast_hours, leftlon, rightlon, toplat, bottomlat, output_dir):
    """Downloads GFS GRIB files for specified time and region."""
    os.makedirs(output_dir, exist_ok=True)
    files = []

    for hour in forecast_hours:
        fh = f"f{hour:03d}"
        filename = f"asnow_{fh}.grib2"
        url = (
            "https://nomads.ncep.noaa.gov/cgi-bin/filter_gfs_0p25.pl?"
            f"file=gfs.t{run_hour}z.pgrb2.0p25.{fh}"
            "&var_WEASD=on"
            "&lev_surface=on"
            f"&leftlon={leftlon}&rightlon={rightlon}&toplat={toplat}&bottomlat={bottomlat}"
            f"&dir=%2Fgfs.{date}%2F{run_hour}%2Fatmos"
        )

        try:
            r = requests.get(url, timeout=60)
            if r.status_code == 200:
                out_path = os.path.join(output_dir, filename)
                with open(out_path, "wb") as f:
                    f.write(r.content)
                files.append(out_path)
                print(f"Downloaded {filename}")
            else:
                print(f"Skipping {filename}: HTTP {r.status_code} - file may not exist yet")
        except requests.RequestException as e:
            print(f"Error downloading {filename}: {e}")

    return files
