# Load Testing

## Prerequisite
Install locust in your environment:

```bash
pip install locust
```

## Run
From backend folder:

```bash
locust -f loadtest/locustfile.py --host http://localhost:8000
```

Open Locust UI at `http://localhost:8089`.

## Suggested baseline scenario
- 20 users
- spawn rate: 5 users/sec
- duration: 5 minutes
- monitor p95 latency for `/health`, `/api/courses`, `/api/analytics/course/1`
