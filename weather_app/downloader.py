import os
import requests

BASE_URL = "https://nomads.ncep.noaa.gov/cgi-bin/filter_gfs_0p25.pl"
VARIABLE_LEVELS = {
    "WEASD": "surface",
    "APCP": "surface",
    "PRMSL": "surface",
    "TMP": "2_m_above_ground",
    "DPT": "2_m_above_ground",
    "UGRD": "10_m_above_ground",
    "VGRD": "10_m_above_ground",
}


def download_grib_files(date, run_hour, forecast_hours, leftlon, rightlon, toplat, bottomlat, output_dir, variables):
    os.makedirs(output_dir, exist_ok=True)
    files = []

    for hour in forecast_hours:
        fh = f"f{hour:03d}"
        filename = f"gfs_{fh}.grib2"

        params = {
            "file": f"gfs.t{run_hour}z.pgrb2.0p25.{fh}",
            "dir": f"/gfs.{date}/{run_hour}/atmos",
            "leftlon": leftlon,
            "rightlon": rightlon,
            "toplat": toplat,
            "bottomlat": bottomlat,
        }

        # FIX: Ensure every variable and its required level is explicitly added
        for v in variables:
            params[f"var_{v}"] = "on"
            if v in VARIABLE_LEVELS:
                params[f"lev_{VARIABLE_LEVELS[v]}"] = "on"

        try:
            r = requests.get(BASE_URL, params=params, timeout=60)
            r.raise_for_status()

            if not r.content:
                raise IOError(f"Downloaded file for {filename} is empty.")

            out_path = os.path.join(output_dir, filename)
            with open(out_path, "wb") as f:
                f.write(r.content)
            files.append(out_path)
            print(f"Downloaded {filename}")

        except requests.exceptions.RequestException as e:
            raise IOError(f"Error downloading {filename}: {e}") from e

    return files
