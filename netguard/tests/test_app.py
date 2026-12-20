import unittest
import app as netguard

class NetGuardTests(unittest.TestCase):
    def setUp(self):
        netguard.app.config['TESTING'] = True
        self.client = netguard.app.test_client()
    def test_dashboard_loads(self):
        self.assertEqual(self.client.get('/').status_code, 200)
    def test_devices_endpoint(self):
        response = self.client.get('/api/devices')
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.get_json(), list)
    def test_invalid_device_rejected(self):
        response = self.client.post('/api/devices', json={'name':'','host':''})
        self.assertEqual(response.status_code, 400)

if __name__ == '__main__': unittest.main()
