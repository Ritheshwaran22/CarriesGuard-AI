"""
CariesGuard AI - Prediction Test Suite

Covers:
- Model loading from current project (models/best_caries_model.joblib)
- Valid prediction requests (NHANES 8-feature schema & frontend schema)
- Missing input handling (pipeline imputation)
- Structural missing values (OHQ030 == 7 skip logic)
- Invalid parameter validation (HTTP 400 Bad Request)
- Probability bounds (0.0 <= prob <= 1.0)
- Response JSON structure & scientific disclaimer verification
"""

import os
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from prediction.services import get_model, resolve_model_path, extract_model_features, predict_caries


class CariesGuardModelTests(TestCase):
    def test_model_artifact_resolution(self):
        """Verify model path resolves to E:\\Projects\\CarriesGuard\\models\\best_caries_model.joblib."""
        model_path = resolve_model_path()
        self.assertIsNotNone(model_path, "Model path could not be resolved.")
        self.assertTrue(os.path.exists(model_path), f"Model file not found at {model_path}")
        self.assertTrue(str(model_path).endswith("best_caries_model.joblib"))

    def test_model_loading_and_singleton_caching(self):
        """Verify model loads with joblib and is cached in memory."""
        model1 = get_model()
        self.assertIsNotNone(model1, "Failed to load model from disk.")
        model2 = get_model()
        # Verify singleton caching (same memory reference)
        self.assertIs(model1, model2, "Model is not cached as an in-memory singleton.")

    def test_model_pipeline_steps(self):
        """Verify pipeline contains preprocessor and LogisticRegression classifier."""
        model = get_model()
        self.assertIn('preprocessor', model.named_steps)
        self.assertIn('classifier', model.named_steps)


class CariesGuardAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_health_check(self):
        """Verify health check endpoint."""
        res = self.client.get('/health/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.json().get('status'), 'healthy')

    def test_model_status_endpoint(self):
        """Verify GET /api/model-status/."""
        res = self.client.get('/api/model-status/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        data = res.json()
        self.assertTrue(data.get('model_available'))
        self.assertEqual(len(data.get('expected_features')), 8)

    def test_valid_prediction_nhanes_schema(self):
        """Test POST /api/predict/ with direct 8 NHANES features."""
        payload = {
            "RIDAGEYR": 45.0,
            "RIAGENDR": 1.0,
            "DMDHHSIZ": 3.0,
            "INDFMPIR": 2.5,
            "OHQ030": 1.0,
            "OHQ033": 1.0,
            "OHQ770": 2.0,
            "OHQ845": 3.0
        }
        res = self.client.post('/api/predict/', payload, format='json')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        data = res.json()

        # Check classification and probability fields
        self.assertIn('predicted_class', data)
        self.assertIn(data['predicted_class'], [0, 1])
        self.assertIn('caries_probability', data)
        self.assertIn('no_caries_probability', data)
        self.assertIn('prediction_label', data)
        self.assertIn(data['prediction_label'], [
            "Existing untreated coronal caries identified",
            "No untreated coronal caries identified"
        ])

        # Verify probability range [0, 1]
        self.assertGreaterEqual(data['caries_probability'], 0.0)
        self.assertLessEqual(data['caries_probability'], 1.0)
        self.assertGreaterEqual(data['no_caries_probability'], 0.0)
        self.assertLessEqual(data['no_caries_probability'], 1.0)

        # Check disclaimer
        self.assertIn('disclaimer', data)
        disclaimer = data['disclaimer']
        self.assertIn('dataset_source', disclaimer)
        self.assertIn('scope_of_model', disclaimer)
        self.assertIn('nature_of_estimate', disclaimer)
        self.assertIn('professional_exam_notice', disclaimer)

    def test_valid_prediction_react_frontend_schema(self):
        """Test POST /api/predict/ with React assessment form data structure."""
        payload = {
            "fullName": "Jane Doe",
            "age": "32",
            "gender": "female",
            "dentalVisitFrequency": "every_6m",
            "conditions": ["none"],
            "previousExtraction": "no",
            "fluorideHistory": "recent",
            "brushingFrequency": "twice_plus",
            "flossingFrequency": "daily",
            "mouthwashUsage": "daily",
            "sugarIntake": "low",
            "waterSource": "fluoridated_tap",
            "smokingStatus": "never"
        }
        res = self.client.post('/api/predict/', payload, format='json')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        data = res.json()
        self.assertIn('predicted_class', data)
        self.assertIn('caries_probability', data)
        self.assertEqual(data['features_used']['RIDAGEYR'], 32.0)
        self.assertEqual(data['features_used']['RIAGENDR'], 2.0)

    def test_structural_missing_values_skip_logic(self):
        """
        Verify that when OHQ030 indicates the participant has never visited a dentist (code 7),
        OHQ033 and OHQ770 are handled as structural skips (None/NaN) and passed through the pipeline.
        """
        payload = {
            "RIDAGEYR": 22.0,
            "RIAGENDR": 1.0,
            "DMDHHSIZ": 2.0,
            "INDFMPIR": 1.0,
            "OHQ030": 7.0,  # Never visited a dentist
            "OHQ033": None, # Structural skip
            "OHQ770": None, # Structural skip
            "OHQ845": 4.0
        }
        res = self.client.post('/api/predict/', payload, format='json')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        data = res.json()
        # Verify OHQ033 and OHQ770 passed through as None in sanitized features
        self.assertIsNone(data['features_used']['OHQ033'])
        self.assertIsNone(data['features_used']['OHQ770'])
        self.assertEqual(data['features_used']['OHQ030'], 7.0)
        # Verify valid probability generated
        self.assertGreaterEqual(data['caries_probability'], 0.0)
        self.assertLessEqual(data['caries_probability'], 1.0)

    def test_missing_input_fields_safe_handling(self):
        """Verify that omitting optional demographic or oral health fields falls back gracefully."""
        payload = {
            "age": "28",
            "gender": "male"
        }
        res = self.client.post('/api/predict/', payload, format='json')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        data = res.json()
        self.assertIn('predicted_class', data)
        self.assertIn('caries_probability', data)

    def test_age_1_accepted(self):
        """Verify age 1 is accepted (minimum boundary) for both RIDAGEYR and age."""
        # Test direct RIDAGEYR
        res1 = self.client.post('/api/predict/', {"RIDAGEYR": 1.0}, format='json')
        self.assertEqual(res1.status_code, status.HTTP_200_OK)
        self.assertEqual(res1.json()['features_used']['RIDAGEYR'], 1.0)

        # Test frontend age string
        res2 = self.client.post('/api/predict/', {"age": "1"}, format='json')
        self.assertEqual(res2.status_code, status.HTTP_200_OK)
        self.assertEqual(res2.json()['features_used']['RIDAGEYR'], 1.0)

    def test_age_24_accepted(self):
        """Verify age 24 is accepted for both RIDAGEYR and age."""
        res1 = self.client.post('/api/predict/', {"RIDAGEYR": 24.0}, format='json')
        self.assertEqual(res1.status_code, status.HTTP_200_OK)
        self.assertEqual(res1.json()['features_used']['RIDAGEYR'], 24.0)

        res2 = self.client.post('/api/predict/', {"age": "24"}, format='json')
        self.assertEqual(res2.status_code, status.HTTP_200_OK)
        self.assertEqual(res2.json()['features_used']['RIDAGEYR'], 24.0)

    def test_age_80_accepted(self):
        """Verify age 80 is accepted (maximum boundary) for both RIDAGEYR and age."""
        res1 = self.client.post('/api/predict/', {"RIDAGEYR": 80.0}, format='json')
        self.assertEqual(res1.status_code, status.HTTP_200_OK)
        self.assertEqual(res1.json()['features_used']['RIDAGEYR'], 80.0)

        res2 = self.client.post('/api/predict/', {"age": "80"}, format='json')
        self.assertEqual(res2.status_code, status.HTTP_200_OK)
        self.assertEqual(res2.json()['features_used']['RIDAGEYR'], 80.0)

    def test_age_0_rejected(self):
        """Verify age 0 is rejected with HTTP 400."""
        # Test RIDAGEYR 0
        res1 = self.client.post('/api/predict/', {"RIDAGEYR": 0.0}, format='json')
        self.assertEqual(res1.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('RIDAGEYR', res1.json()['details'])

        # Test frontend age 0
        res2 = self.client.post('/api/predict/', {"age": "0"}, format='json')
        self.assertEqual(res2.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('age', res2.json()['details'])

    def test_age_81_rejected(self):
        """Verify age 81 is rejected with HTTP 400 (model ceiling is 80)."""
        # Test RIDAGEYR 81
        res1 = self.client.post('/api/predict/', {"RIDAGEYR": 81.0}, format='json')
        self.assertEqual(res1.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('RIDAGEYR', res1.json()['details'])

        # Test frontend age 81
        res2 = self.client.post('/api/predict/', {"age": "81"}, format='json')
        self.assertEqual(res2.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('age', res2.json()['details'])

    def test_negative_age_rejected(self):
        """Verify negative age is rejected with HTTP 400."""
        # Test negative RIDAGEYR
        res1 = self.client.post('/api/predict/', {"RIDAGEYR": -5.0}, format='json')
        self.assertEqual(res1.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('RIDAGEYR', res1.json()['details'])

        # Test negative frontend age
        res2 = self.client.post('/api/predict/', {"age": "-1"}, format='json')
        self.assertEqual(res2.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('age', res2.json()['details'])

    def test_missing_age_rejected(self):
        """Verify omitting age entirely is rejected with HTTP 400."""
        res = self.client.post('/api/predict/', {"gender": "female"}, format='json')
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('RIDAGEYR', res.json()['details'])

    def test_invalid_negative_age(self):
        """Verify HTTP 400 Bad Request on invalid negative age."""
        payload = {
            "age": "-5"
        }
        res = self.client.post('/api/predict/', payload, format='json')
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        data = res.json()
        self.assertIn('details', data)
        self.assertIn('age', data['details'])

    def test_invalid_excessive_age(self):
        """Verify HTTP 400 Bad Request on age > 80."""
        payload = {
            "RIDAGEYR": 180.0
        }
        res = self.client.post('/api/predict/', payload, format='json')
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        data = res.json()
        self.assertIn('details', data)
        self.assertIn('RIDAGEYR', data['details'])

    def test_invalid_gender_value(self):
        """Verify HTTP 400 Bad Request on unrecognized gender string."""
        payload = {
            "age": "30",
            "gender": "invalid_gender_string"
        }
        res = self.client.post('/api/predict/', payload, format='json')
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        data = res.json()
        self.assertIn('details', data)
        self.assertIn('gender', data['details'])

    def test_invalid_ohq030_code(self):
        """Verify HTTP 400 Bad Request on out-of-range OHQ030 code."""
        payload = {
            "age": "30",
            "OHQ030": 999  # Invalid code
        }
        res = self.client.post('/api/predict/', payload, format='json')
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        data = res.json()
        self.assertIn('details', data)
        self.assertIn('OHQ030', data['details'])
