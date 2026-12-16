import re
import sys
sys.path.insert(0, '.')
from app import create_app

app = create_app()
with app.test_client() as client:
    # Get CSRF token
    resp = client.get('/auth/login')
    print('GET /auth/login:', resp.status_code)
    
    # Parse CSRF token
    csrf_match = re.search(r'name="csrf_token" value="([^"]+)"', resp.get_data(as_text=True))
    if csrf_match:
        csrf = csrf_match.group(1)
        print('CSRF:', csrf[:20] + '...')
        
        # Try login
        resp = client.post('/auth/login', data={
            'username': 'admin',
            'password': 'Admin@123',
            'csrf_token': csrf
        }, follow_redirects=True)
        print('POST /auth/login:', resp.status_code)
        print('Location:', resp.headers.get('Location'))
        print('Has dashboard:', 'dashboard' in resp.get_data(as_text=True))
    else:
        print('No CSRF token found')
