"""Basic load-testing scaffold for API throughput checks."""
from locust import HttpUser, between, task


class CourseAutomationUser(HttpUser):
    wait_time = between(1, 3)

    @task(3)
    def health(self):
        self.client.get("/health")

    @task(2)
    def list_courses(self):
        self.client.get("/api/courses")

    @task(1)
    def analytics_probe(self):
        self.client.get("/api/analytics/course/1")
