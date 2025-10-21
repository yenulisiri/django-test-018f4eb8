import json
import time
from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculator

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.url = reverse('calculate')

    def test_get_endpoint(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)

    def test_post_endpoint_add_positive_floats(self):
        data = {'operation': 'add', 'num1': 12.34, 'num2': 56.78}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 69.12)

    def test_post_endpoint_add_negative_floats(self):
        data = {'operation': 'add', 'num1': -12.34, 'num2': -56.78}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], -69.12)

    def test_post_endpoint_add_invalid_input_type(self):
        data = {'operation': 'add', 'num1': 'abc', 'num2': 12.34}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)

    def test_post_endpoint_add_missing_operand(self):
        data = {'operation': 'add', 'num1': 12.34}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num2', response.data)

    def test_post_endpoint_subtract_positive_floats(self):
        data = {'operation': 'subtract', 'num1': 10.5, 'num2': 5.2}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.3)

    def test_post_endpoint_subtract_negative_from_positive(self):
        data = {'operation': 'subtract', 'num1': 7.8, 'num2': -2.1}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 9.9)

    def test_post_endpoint_subtract_invalid_operand_type(self):
        data = {'operation': 'subtract', 'num1': 'abc', 'num2': 5.0}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)

    def test_post_endpoint_multiply_positive_floats(self):
        data = {'operation': 'multiply', 'num1': 2.5, 'num2': 4.0}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 10.0)

    def test_post_endpoint_multiply_positive_negative_floats(self):
        data = {'operation': 'multiply', 'num1': 3.2, 'num2': -2.0}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], -6.4)

    def test_post_endpoint_multiply_invalid_operand_type(self):
        data = {'operation': 'multiply', 'num1': 'abc', 'num2': 5.0}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)

    def test_post_endpoint_divide_positive_floats(self):
        data = {'operation': 'divide', 'num1': 10.0, 'num2': 2.0}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.0)

    def test_post_endpoint_divide_negative_floats(self):
        data = {'operation': 'divide', 'num1': -10.0, 'num2': -2.0}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.0)

    def test_post_endpoint_divide_by_zero(self):
        data = {'operation': 'divide', 'num1': 10.0, 'num2': 0.0}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], 'Cannot divide by zero.')

    def test_post_endpoint_divide_invalid_dividend_type(self):
         data = {'operation': 'divide', 'num1': 'abc', 'num2': 2.0}
         response = self.client.post(self.url, data, format='json')
         self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
         self.assertIn('num1', response.data)

    def test_get_endpoint_stores_and_retrieves_result(self):
        data = {'operation': 'add', 'num1': 5, 'num2': 3}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 8.0)

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 8.0)

    def test_get_endpoint_updates_and_retrieves_subsequent_result(self):
        data = {'operation': 'multiply', 'num1': 10, 'num2': 2}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 20.0)

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 20.0)

    def test_invalid_calculation_request_does_not_update_stored_result(self):
        data = {'operation': 'multiply', 'num1': 10, 'num2': 2}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 20.0)

        invalid_data = {'num1': 10, 'num2': 2}
        response = self.client.post(self.url, invalid_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 20.0)

    def test_delete_endpoint_resets_calculator_state(self):
        calculator = Calculator.objects.first()
        calculator.result = 5.0
        calculator.save()

        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        calculator = Calculator.objects.first()
        self.assertEqual(calculator.result, 0.0)
    
    def test_delete_endpoint_calculator_already_clear(self):
        Calculator.objects.all().delete()
        
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data['message'], "Calculator already clear")

    def test_addition_with_precision_preservation(self):
        data = {'operation': 'add', 'num1': 1.00000001, 'num2': 2.00000002}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 3.00000003)

    def test_multiplication_with_precision_preservation(self):
        data = {'operation': 'multiply', 'num1': 1.12345678, 'num2': 2.0}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 2.24691356)

    def test_addition_with_large_number_and_precision_loss_handling(self):
        data = {'operation': 'add', 'num1': 1e+20, 'num2': 0.00000001}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 1e+20)

    def test_division_by_zero_error_handling(self):
        data = {'operation': 'divide', 'num1': 1.0, 'num2': 0.0}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], 'Cannot divide by zero.')

    def test_operations_complete_within_1_second(self):
        data = {'operation': 'add', 'num1': 10, 'num2': 20}
        start_time = time.time()
        response = self.client.post(self.url, data, format='json')
        end_time = time.time()
        response_time = end_time - start_time
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 30.0)
        self.assertLess(response_time, 1)

    def test_reject_invalid_input_non_numeric(self):
        data = {'operation': 'add', 'num1': 'abc', 'num2': 20}
        start_time = time.time()
        response = self.client.post(self.url, data, format='json')
        end_time = time.time()
        response_time = end_time - start_time
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)
        self.assertLess(response_time, 1)

    def test_reject_division_by_zero_within_1_second(self):
        data = {'operation': 'divide', 'num1': 10, 'num2': 0}
        start_time = time.time()
        response = self.client.post(self.url, data, format='json')
        end_time = time.time()
        response_time = end_time - start_time
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], "Cannot divide by zero.")
        self.assertLess(response_time, 1)