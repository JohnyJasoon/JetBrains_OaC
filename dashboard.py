from sqlite3 import Time
from grafana_foundation_sdk.builders.dashboard import Dashboard, Row, ThresholdsConfig
from grafana_foundation_sdk.builders.prometheus import Dataquery as PrometheusQuery
from grafana_foundation_sdk.builders.timeseries import Panel as Timeseries
from grafana_foundation_sdk.builders.gauge import Panel as Gauge
from grafana_foundation_sdk.builders.table import Panel as Table
from grafana_foundation_sdk.cog.encoder import JSONEncoder
from grafana_foundation_sdk.models.common import TimeZoneBrowser, VizLegendOptions
import requests
import argparse
import json
from pathlib import Path
import datetime
import logging
import os
import time

title = "CPU Usage"

def build_dashboard() -> Dashboard:

    builder = (
        Dashboard("CPU Usage Dashboard")
        .uid("cpu-usage-dashboard")
        .tags(["generated", "cpu_usage", "timeseries", "test"])
        .refresh("5s")
        .timezone(TimeZoneBrowser)
        .time("now-15m", "now")

        .with_row(Row("CPU Metrics"))
        .with_panel(
            Timeseries()
            .title("CPU Usage By Time")
            .datasource("DS_PROMETHEUS_UID")
            .unit("none")

            .draw_style("bars")
            .line_interpolation("linear")
            .bar_alignment(0)
            .bar_width_factor(0.6)
            .line_width(9)
            .fill_opacity(0)
            .gradient_mode("hue")
            .span_nulls(False)
            .insert_nulls(False)
            .show_points("auto")
            .point_size(6)
            .axis_placement("auto")
            .axis_label("")
            .axis_color_mode("text")
            .axis_grid_show(True)
            .axis_centered_zero(False)

            .axis_soft_max(102)
            .axis_soft_min(78)

            .thresholds(
                ThresholdsConfig()
                .mode("absolute")
                .steps([
                    {"color": "green", "value": None},
                    {"color": "red", "value": 80},
                ])
            )

            .with_target(
                PrometheusQuery()
                .expr("cpu_usage")
                .legend_format("{{instance}} -- {{job}}")
            )
        )

        .with_row(Row("Last CPU Usage"))
        .with_panel(
            Gauge()
            .title("Last CPU Usage")
            .datasource("DS_PROMETHEUS_UID")
            .unit("percent")
            .min(1)
            .max(100)

            .thresholds(
                ThresholdsConfig()
                .mode("absolute")
                .steps([
                    {"color": "green", "value": None},
                    {"color": "red", "value": 80},
                ])
            )

            .orientation("auto")
            .show_threshold_labels(False)
            .show_threshold_markers(True)

            .with_target(
                PrometheusQuery()
                .expr("cpu_usage")
                .legend_format("__auto")
            )
        )


        .with_panel(
            Table()
            .title("CPU Usage Timetable")
            .datasource("DS_PROMETHEUS_UID")

            .thresholds(
                ThresholdsConfig()
                .mode("absolute")
                .steps([
                    {"color": "green", "value": None},
                    {"color": "red", "value": 80},
                ])
            )




            .show_header(True)
            .cell_height("sm")

            .with_target(
                PrometheusQuery()
                .expr("cpu_usage")
                .legend_format("{{instance}} -- {{job}}")
            )
        )


    )
    return builder


def write_dashboard_json(dashboard_obj, output_path: str = "sample-dashboard.json"):

  
    dashboard_wrapper = {
        "title": title,
        "apiVersion": "dashboard.grafana.app/v1beta1",
        "kind": "Dashboard",
        "metadata": {
            "name": "my-dashboard",
            "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat() + "Z"
        },
        "spec": dashboard_obj
    }


    try:
        dashboard_json = json.loads(JSONEncoder(indent=2, sort_keys=True).encode(dashboard_wrapper))
    except Exception as e:
        logging.fatal(f"Failed to marshal dashboard: {e}")
        raise


    try:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(dashboard_json, f, indent=2)
    except Exception as e:
        logging.fatal(f"Failed to write dashboard to file: {e}")
        raise

    logging.info("Dashboard JSON:\n%s", json.dumps(dashboard_json, indent=2))
    print(f"Dashboard zapisany do {output_path}")

    return output_path


if __name__ == '__main__':
    dashboard = build_dashboard().build()
    encoder = JSONEncoder(sort_keys=True, indent=2)

    os.makedirs("dashboards", exist_ok=True)
    with open("dashboards/sample-dashboard.json", "w") as f:
        f.write(encoder.encode(dashboard))

    grafana_host = os.getenv("GRAFANA_HOST", "grafana")
    grafana_port = os.getenv("GRAFANA_PORT", "3000")
    grafana_user = os.getenv("GRAFANA_USER", "admin")
    grafana_password = os.getenv("GRAFANA_PASSWORD", "admin")

    grafana_api = f"http://{grafana_host}:{grafana_port}/api"


    for i in range(20):
        try:
            r = requests.get(f"{grafana_api}/health", timeout=5)
            if r.status_code == 200:
                print("Grafana is up!")
                break
        except Exception:
            print("Waiting for Grafana...")
            time.sleep(5)
    else:
        raise RuntimeError("Grafana did not start in time")


    folder_uid = "provisioned-folder"
    folder_name = "Provisioned"
    folder_resp = requests.get(
        f"{grafana_api}/folders/{folder_uid}",
        auth=(grafana_user, grafana_password)
    )

    if folder_resp.status_code == 404:
        print("Folder not found, creating a new one...")
        create_folder_payload = {"uid": folder_uid, "title": folder_name}
        folder_create = requests.post(
            f"{grafana_api}/folders",
            auth=(grafana_user, grafana_password),
            json=create_folder_payload
        )
        if folder_create.status_code not in (200, 409):
            raise RuntimeError(f"Error creating folder: {folder_create.text}")


    with open("dashboards/sample-dashboard.json") as f:
        dashboard = json.load(f)

    payload = {
        "dashboard": dashboard,
        "folderUid": folder_uid,
        "overwrite": True
    }

    post_resp = requests.post(
        f"{grafana_api}/dashboards/db",
        auth=(grafana_user, grafana_password),
        headers={"Content-Type": "application/json"},
        data=json.dumps(payload)
    )

    print(f"Upload dashboard: {post_resp.status_code} {post_resp.text}")