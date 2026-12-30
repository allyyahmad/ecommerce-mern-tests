# Forever Ecommerce — Selenium Test Suite

Automated UI tests for the Forever MERN ecommerce app, executed in headless Chrome.
Used as the test stage of the Jenkins pipeline in the application repo,
[allyyahmad/ecommerce-mern](https://github.com/allyyahmad/ecommerce-mern).

## Layout
- `tests/` — pytest test modules (17 cases)
- `conftest.py` — headless Chrome fixture
- `Dockerfile` — image with Chrome + Python + Selenium
- `pytest.ini` — produces `report.html` (self-contained, attached to email)

## Run locally
```bash
pip install -r requirements.txt
BASE_URL=http://localhost:5175 \
ADMIN_URL=http://localhost:5176 \
API_URL=http://localhost:4000 \
pytest
```

## Run in Docker
```bash
docker build -t selenium-tests .
docker run --rm \
  -e BASE_URL=http://jenkins_frontend:5175 \
  -e ADMIN_URL=http://jenkins_admin:5176 \
  -e API_URL=http://jenkins_backend:4000 \
  --network forever_default \
  selenium-tests
```

## CI
Triggered by the [application repo's Jenkins pipeline](https://github.com/allyyahmad/ecommerce-mern#cicd-pipeline),
which runs this image on the CI stack's Docker network (`forever_default`). The HTML report is
emailed back to the GitHub user whose push fired the build.
