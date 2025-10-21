from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculator

class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculator = Calculator.objects.create()
    
    def test_model_creation(self):
        self.assertIsInstance(self.calculator, Calculator)
        self.assertEqual(self.calculator.result, 0.0)
        
    def test_model_validation(self):
        pass
        
    def test_model_methods(self):
        self.assertEqual(self.calculator.add(5.0, 3.0), 8.0)
        self.assertEqual(self.calculator.subtract(5.0, 3.0), 2.0)
        self.assertEqual(self.calculator.multiply(5.0, 3.0), 15.0)
        self.assertEqual(self.calculator.divide(6.0, 3.0), 2.0)
        with self.assertRaises(ValueError):
            self.calculator.divide(5.0, 0.0)

        self.calculator.result = 10.0
        self.assertEqual(self.calculator.get_result(), 10.0)

        self.calculator.clear()
        self.assertEqual(self.calculator.result, 0.0)