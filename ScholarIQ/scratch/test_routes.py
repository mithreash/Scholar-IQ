import urllib.request
import urllib.parse
import http.cookiejar

BASE_URL = 'http://127.0.0.1:5000'

cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

def test_login(email, password, role_name):
    print(f"\n--- Testing Authentication for {role_name} ({email}) ---")
    login_data = urllib.parse.urlencode({'email': email, 'password': password}).encode('utf-8')
    
    # POST login
    req = urllib.request.Request(f"{BASE_URL}/login", data=login_data, method='POST')
    res = opener.open(req)
    print(f"Login Response Status: {res.status}, Final URL: {res.url}")
    
    # Check dashboard content
    body = res.read().decode('utf-8')
    if "Student Success" in body or "Academic Health Score" in body or "Good morning" in body or "Institution Analytics" in body:
        print(f" SUCCESS: {role_name} dashboard loaded clean!")
    else:
        print(f" WARNING: Unexpected body snippet for {role_name}")

if __name__ == '__main__':
    # Test Admin
    test_login('admin@studentsuccess.ai', 'AdminPass2026!', 'ADMIN')
    
    # Test Educator
    test_login('educator@studentsuccess.ai', 'EducatorPass2026!', 'EDUCATOR')
    
    # Test Student
    test_login('alex@student.edu', 'StudentPass2026!', 'STUDENT')
