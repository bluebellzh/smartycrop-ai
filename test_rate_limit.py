import requests
import time

print('Testing rate limiting on extraction endpoint...')

# Make rapid requests to extraction endpoint
for i in range(15):
    with open('test_grid_image.png', 'rb') as f:
        response = requests.post(
            'http://localhost:8000/api/v1/extractions',
            files={'file': ('test.png', f, 'image/png')},
            data={'mode': 'icon', 'grid_rows': 1, 'grid_cols': 1}
        )
    
    if response.status_code == 429:
        error = response.json()
        print(f'\n✅ Rate limit triggered after {i} requests')
        print(f'Message: {error.get("message")}')
        print(f'Headers: X-RateLimit-Remaining={response.headers.get("X-RateLimit-Remaining")}')
        break
    else:
        print(f'Request {i+1}: {response.status_code}', end=' ')
        if response.status_code != 200:
            print(f'({response.json()})')
        else:
            print()