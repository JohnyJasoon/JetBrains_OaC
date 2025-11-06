# Grafana Automated Dashboard Generator

This project uses demo environment [**Demo Alerting in Prometheus and Grafana**](https://github.com/grafana/demo-prometheus-and-grafana-alerts).

This project provides an automated system for generating, deploying, and managing Grafana dashboards using Python and Docker. It integrates with Prometheus as the data source and leverages the Grafana Foundation SDK to build dashboards as code (OaC). Additionally, it incorporates [Grafana k6](https://grafana.com/docs/k6) to generate synthetic test data for Prometheus, which is then visualized in Grafana dashboards. The goal is to ensure reproducibility, maintainability, and fully automated provisioning of monitoring dashboards within a containerized environment.

**JSON file with the Grafana dashboard is generated and stored [here](./dashboards/sample-dashboard.json)**


## Features
- **Dashboard as Code (OaC):** Dashboards are defined programmatically in Python using the [Grafana Foundation SDK](https://github.com/grafana/grafana-foundation-sdk).
- **Automated Dashboard Deployment:** Dashboards are built and automatically loaded into Grafana at container startup.
- **Docker compose:** Everything is contenerized, so it works everywhere.



## Installation and Usage

### 1. Prerequisities
Ensure you have following installed:
- [Docker](https://www.docker.com/get-started/)
- [Docker Compose](https://docs.docker.com/compose/install/)

### 2. Clone the Repository
```bash
git clone https://github.com/JohnyJasoon/JetBrains_OaC
cd JetBrains_OaC
```
### 3. Build and Start the Environment
Run all services:
```bash
docker compose up --build
```

The dashboard-generator container will automatically:

- Execute the [Python generator](./dashboard.py)
- Produce the dashboard JSON file and placed it in [shared folder](./dashboards/)
- Push new dashboard via Grafana api

The k6 container will send [test data](./testdata/1.cpu-usage.js), based on the original test file from demo project.

You can then access:
- Grafana: [http://localhost:3000](http://localhost:3000/)
- Prometheus web UI: [http://localhost:9090](http://localhost:9090/)
- Alertmanager web UI: [http://localhost:9093](http://localhost:9093/)


### 4. Generate New Dashboards
If you want to generate new Dashboard when whole environment is working, simply make some changes in [dashboard generator](./dashboard.py) and run the container:
```bash
docker compose up dashboard-generator
```

### 5. Run more k6 tests
For test data, run the container with Grafana k6 test and new data will appear in your dashboard:
```bash
docker compose up k6
```

## Future upgrades
Project includes some GitHub Actions workflow as well as Kubernetes wrapper for the dashboard in the dashboard generator, inpired by [Grafana Labs](https://grafana.com/docs/grafana/latest/observability-as-code/foundation-sdk/dashboard-automation/), for automated dashboard provisioning with CI/CD. This may make conflicts so ***do not use that***, unless you wish to push this further. This feature will be added in the future.




