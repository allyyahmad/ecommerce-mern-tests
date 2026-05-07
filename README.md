# Forever Ecommerce — Selenium Test Suite

Automated UI tests for the Forever MERN ecommerce app, executed in headless Chrome.
Used as the test stage of the Jenkins pipeline that lives in the application repo.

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
  -e BASE_URL=http://frontend_jenkins:5175 \
  -e ADMIN_URL=http://admin_jenkins:5176 \
  -e API_URL=http://backend_jenkins:4000 \
  --network ecommerce-mern_default \
  selenium-tests
```

## CI
Triggered by the application repo's Jenkins pipeline. The HTML report is
emailed back to the GitHub user whose push fired the build.
