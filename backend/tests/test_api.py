"""
KaushalSetu Backend Tests
Tests for authentication, RBAC, and core endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app, on_startup


@pytest.fixture(scope="session", autouse=True)
def initialize_database():
    on_startup()


client = TestClient(app)


class TestHealthCheck:
    def test_health_check(self):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["service"] == "kaushalsetu"


class TestAuthentication:
    def test_login_valid_credentials(self):
        response = client.post("/api/auth/login", json={
            "email": "superadmin@kaushalsetu.demo",
            "password": "demo123",
        })
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert data["user"]["email"] == "superadmin@kaushalsetu.demo"
        assert data["user"]["role"] == "SUPER_ADMIN"

    def test_login_invalid_credentials(self):
        response = client.post("/api/auth/login", json={
            "email": "wrong@email.com",
            "password": "wrongpassword",
        })
        assert response.status_code == 401

    def test_get_me_with_valid_token(self):
        login_response = client.post("/api/auth/login", json={
            "email": "superadmin@kaushalsetu.demo",
            "password": "demo123",
        })
        token = login_response.json()["access_token"]
        response = client.get("/api/auth/me", headers={
            "Authorization": f"Bearer {token}"
        })
        assert response.status_code == 200
        assert response.json()["email"] == "superadmin@kaushalsetu.demo"

    def test_get_me_without_token(self):
        response = client.get("/api/auth/me")
        assert response.status_code in [401, 403]


class TestRBAC:
    def _get_token(self, email):
        response = client.post("/api/auth/login", json={
            "email": email,
            "password": "demo123",
        })
        return response.json()["access_token"]

    def test_super_admin_can_list_users(self):
        token = self._get_token("superadmin@kaushalsetu.demo")
        response = client.get("/api/auth/users", headers={
            "Authorization": f"Bearer {token}"
        })
        assert response.status_code == 200

    def test_trainer_cannot_list_users(self):
        token = self._get_token("trainer@kaushalsetu.demo")
        response = client.get("/api/auth/users", headers={
            "Authorization": f"Bearer {token}"
        })
        assert response.status_code == 403

    def test_state_admin_can_access_state_dashboard(self):
        token = self._get_token("state.admin@kaushalsetu.demo")
        response = client.get("/api/dashboard/state", headers={
            "Authorization": f"Bearer {token}"
        })
        assert response.status_code == 200

    def test_trainer_cannot_access_state_dashboard(self):
        token = self._get_token("trainer@kaushalsetu.demo")
        response = client.get("/api/dashboard/state", headers={
            "Authorization": f"Bearer {token}"
        })
        assert response.status_code == 403

    def test_trainer_can_access_trainer_dashboard(self):
        token = self._get_token("trainer@kaushalsetu.demo")
        response = client.get("/api/dashboard/trainer", headers={
            "Authorization": f"Bearer {token}"
        })
        assert response.status_code == 200

    def test_employer_can_access_employer_dashboard(self):
        token = self._get_token("employer@kaushalsetu.demo")
        response = client.get("/api/dashboard/employer", headers={
            "Authorization": f"Bearer {token}"
        })
        assert response.status_code == 200


class TestTrainees:
    def _get_token(self, email):
        response = client.post("/api/auth/login", json={
            "email": email,
            "password": "demo123",
        })
        return response.json()["access_token"]

    def test_list_trainees(self):
        token = self._get_token("superadmin@kaushalsetu.demo")
        response = client.get("/api/trainees", headers={
            "Authorization": f"Bearer {token}"
        })
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert data["total"] > 0

    def test_get_trainee_detail(self):
        token = self._get_token("superadmin@kaushalsetu.demo")
        list_response = client.get("/api/trainees?limit=1", headers={
            "Authorization": f"Bearer {token}"
        })
        trainees = list_response.json()["items"]
        if trainees:
            trainee_id = trainees[0]["id"]
            response = client.get(f"/api/trainees/{trainee_id}", headers={
                "Authorization": f"Bearer {token}"
            })
            assert response.status_code == 200
            data = response.json()
            assert "trainee_code" in data
            assert "timeline" not in data  # timeline is separate endpoint

    def test_get_trainee_timeline(self):
        token = self._get_token("superadmin@kaushalsetu.demo")
        list_response = client.get("/api/trainees?limit=1", headers={
            "Authorization": f"Bearer {token}"
        })
        trainees = list_response.json()["items"]
        if trainees:
            trainee_id = trainees[0]["id"]
            response = client.get(f"/api/trainees/{trainee_id}/timeline", headers={
                "Authorization": f"Bearer {token}"
            })
            assert response.status_code == 200
            data = response.json()
            assert "timeline" in data
            assert len(data["timeline"]) > 0


class TestProgrammes:
    def _get_token(self, email):
        response = client.post("/api/auth/login", json={
            "email": email,
            "password": "demo123",
        })
        return response.json()["access_token"]

    def test_list_programmes(self):
        token = self._get_token("superadmin@kaushalsetu.demo")
        response = client.get("/api/programmes", headers={
            "Authorization": f"Bearer {token}"
        })
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert data["total"] > 0

    def test_programme_analytics(self):
        token = self._get_token("superadmin@kaushalsetu.demo")
        list_response = client.get("/api/programmes?limit=1", headers={
            "Authorization": f"Bearer {token}"
        })
        programmes = list_response.json()["items"]
        if programmes:
            prog_id = programmes[0]["id"]
            response = client.get(f"/api/programmes/{prog_id}/analytics", headers={
                "Authorization": f"Bearer {token}"
            })
            assert response.status_code == 200
            data = response.json()
            assert "total_trainees" in data
            assert "placement_rate" in data


class TestSkills:
    def _get_token(self, email):
        response = client.post("/api/auth/login", json={
            "email": email,
            "password": "demo123",
        })
        return response.json()["access_token"]

    def test_list_skills(self):
        token = self._get_token("superadmin@kaushalsetu.demo")
        response = client.get("/api/skills", headers={
            "Authorization": f"Bearer {token}"
        })
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert data["total"] > 0

    def test_skill_gaps(self):
        token = self._get_token("superadmin@kaushalsetu.demo")
        response = client.get("/api/skills/gaps", headers={
            "Authorization": f"Bearer {token}"
        })
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "summary" in data

    def test_skill_matching(self):
        token = self._get_token("superadmin@kaushalsetu.demo")
        list_response = client.get("/api/programmes?limit=1", headers={
            "Authorization": f"Bearer {token}"
        })
        programmes = list_response.json()["items"]
        if programmes:
            prog_id = programmes[0]["id"]
            response = client.get(f"/api/skills/match?programme_id={prog_id}", headers={
                "Authorization": f"Bearer {token}"
            })
            assert response.status_code == 200
            data = response.json()
            assert "alignment_score" in data
            assert "matched_skills" in data
            assert "missing_skills" in data


class TestAlertsAndRecommendations:
    def _get_token(self, email):
        response = client.post("/api/auth/login", json={
            "email": email,
            "password": "demo123",
        })
        return response.json()["access_token"]

    def test_list_alerts(self):
        token = self._get_token("superadmin@kaushalsetu.demo")
        response = client.get("/api/alerts", headers={
            "Authorization": f"Bearer {token}"
        })
        assert response.status_code == 200
        data = response.json()
        assert "items" in data

    def test_list_recommendations(self):
        token = self._get_token("superadmin@kaushalsetu.demo")
        response = client.get("/api/alerts/recommendations", headers={
            "Authorization": f"Bearer {token}"
        })
        assert response.status_code == 200
        data = response.json()
        assert "items" in data


class TestMLPredictions:
    def _get_token(self, email):
        response = client.post("/api/auth/login", json={
            "email": email,
            "password": "demo123",
        })
        return response.json()["access_token"]

    def test_employment_prediction(self):
        token = self._get_token("superadmin@kaushalsetu.demo")
        # Get a trainee first
        list_response = client.get("/api/trainees?limit=1", headers={
            "Authorization": f"Bearer {token}"
        })
        trainees = list_response.json()["items"]
        if trainees:
            response = client.post("/api/ml/predict/employment", json={
                "trainee_id": trainees[0]["id"]
            }, headers={"Authorization": f"Bearer {token}"})
            assert response.status_code == 200
            data = response.json()
            assert "prediction" in data
            assert "probability" in data
            assert data["is_prediction"] is True
