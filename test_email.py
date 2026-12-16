import sys
sys.path.insert(0, '.')
from app import create_app
app = create_app()
with app.app_context():
    from app.services.auth_service import AuthService
    for email in ['ua7088807748@gmail.com', 'umeransari8880@gmail.com']:
        result = AuthService.request_password_reset(email, host_url='http://localhost:5000/', ip='127.0.0.1')
        print('email: ' + email + ', user_found=' + str(result['user_found']) + ', delivered=' + str(result['delivered']))
