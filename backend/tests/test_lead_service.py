import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from fastapi import HTTPException
from requests.exceptions import RequestException, Timeout as RequestTimeout

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from database import db
from models.lead import Lead
from pydantic import ValidationError
from routers.leads import UpdateLeadBody
from routers.search import SearchRequest, search as search_endpoint
from services import lead_service, overpass


class LeadServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_db_path = db.DB_PATH
        db.DB_PATH = Path(self.temp_dir.name) / "test.db"
        db.initialize_db()
        self.lead_id = lead_service.insert_lead(
            Lead(
                name="Exemplo",
                category="Restaurante",
                city="São Paulo",
                phone="11999990000",
                website="https://example.test",
                email="contato@example.test",
                observations="Manter estes dados",
            )
        )

    def tearDown(self):
        db.DB_PATH = self.original_db_path
        self.temp_dir.cleanup()

    def test_partial_update_preserves_fields_not_in_request(self):
        self.assertTrue(lead_service.update_lead(self.lead_id, {"status": "Cliente"}))

        lead = lead_service.get_lead_by_id(self.lead_id)
        self.assertEqual(lead.status, "Cliente")
        self.assertEqual(lead.phone, "11999990000")
        self.assertEqual(lead.website, "https://example.test")
        self.assertEqual(lead.email, "contato@example.test")
        self.assertEqual(lead.observations, "Manter estes dados")

    def test_empty_update_does_not_clear_existing_fields(self):
        self.assertTrue(lead_service.update_lead(self.lead_id, {}))

        lead = lead_service.get_lead_by_id(self.lead_id)
        self.assertEqual(lead.phone, "11999990000")
        self.assertEqual(lead.observations, "Manter estes dados")

    def test_delete_returns_false_for_missing_lead(self):
        self.assertFalse(lead_service.delete_lead(self.lead_id + 1))

    def test_connection_is_closed_after_context_exit(self):
        with db.get_connection() as conn:
            conn.execute("SELECT 1")

        with self.assertRaises(sqlite3.ProgrammingError):
            conn.execute("SELECT 1")


class SearchValidationTests(unittest.TestCase):
    @patch("services.overpass.geocode")
    def test_rejects_unregistered_business_type_before_geocoding(self, geocode):
        with self.assertRaises(ValueError):
            overpass.search_businesses("tipo inválido", "São Paulo")

        geocode.assert_not_called()

    def test_keeps_distinct_businesses_with_the_same_name(self):
        response = Mock()
        response.json.return_value = {
            "elements": [
                {"type": "node", "id": 1, "lat": 1.0, "lon": 2.0, "tags": {"name": "Café Central"}},
                {"type": "node", "id": 1, "lat": 1.0, "lon": 2.0, "tags": {"name": "Café Central"}},
                {"type": "node", "id": 2, "lat": 3.0, "lon": 4.0, "tags": {"name": "Café Central"}},
            ]
        }
        with patch("services.overpass.geocode", return_value=(1.0, 2.0)):
            with patch("services.overpass.requests.post", return_value=response):
                results = overpass.search_businesses("Restaurante", "São Paulo")

        self.assertEqual([result["osm_id"] for result in results], ["1", "2"])

    @patch("services.overpass.geocode")
    def test_rejects_invalid_radius_and_result_limits_before_geocoding(self, geocode):
        invalid_requests = (
            {"city": "  "},
            {"radius_km": 0},
            {"radius_km": 101},
            {"radius_km": float("nan")},
            {"max_results": 0},
            {"max_results": 501},
        )
        for values in invalid_requests:
            with self.subTest(values=values), self.assertRaises(ValueError):
                request = {"business_type": "Restaurante", "city": "São Paulo"}
                request.update(values)
                overpass.search_businesses(**request)

        geocode.assert_not_called()


class RequestValidationTests(unittest.TestCase):
    def test_search_request_rejects_out_of_range_limits(self):
        for values in ({"radius_km": 0}, {"radius_km": 101}, {"max_results": 0}, {"max_results": 501}):
            with self.subTest(values=values), self.assertRaises(ValidationError):
                SearchRequest(business_type="Restaurante", city="São Paulo", **values)

    def test_update_request_rejects_unknown_status(self):
        with self.assertRaises(ValidationError):
            UpdateLeadBody(status="Status desconhecido")

    @patch("routers.search.overpass.search_businesses", side_effect=RequestTimeout("upstream timeout"))
    def test_upstream_timeout_returns_gateway_timeout(self, _search):
        request = SearchRequest(business_type="Restaurante", city="São Paulo")

        with self.assertRaises(HTTPException) as raised:
            search_endpoint(request)

        self.assertEqual(raised.exception.status_code, 504)

    @patch("routers.search.overpass.search_businesses", side_effect=RequestException("upstream failure"))
    def test_upstream_failure_returns_bad_gateway(self, _search):
        request = SearchRequest(business_type="Restaurante", city="São Paulo")

        with self.assertRaises(HTTPException) as raised:
            search_endpoint(request)

        self.assertEqual(raised.exception.status_code, 502)
        self.assertNotIn("upstream failure", raised.exception.detail)

    @patch("routers.search.overpass.search_businesses", side_effect=RuntimeError("internal detail"))
    def test_unexpected_error_does_not_expose_exception_details(self, _search):
        request = SearchRequest(business_type="Restaurante", city="São Paulo")

        with self.assertLogs(level="ERROR"):
            with self.assertRaises(HTTPException) as raised:
                search_endpoint(request)

        self.assertEqual(raised.exception.status_code, 500)
        self.assertNotIn("internal detail", raised.exception.detail)


if __name__ == "__main__":
    unittest.main()
