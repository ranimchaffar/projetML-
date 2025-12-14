import requests
import json
import os

# Test direct de l'API
url = "http://localhost:5000/api/analyze"

# Créer un fichier CSV de test
csv_content = """radius_mean,texture_mean,perimeter_mean,area_mean,smoothness_mean,compactness_mean,concavity_mean,concave_points_mean,symmetry_mean,fractal_dimension_mean,radius_se,texture_se,perimeter_se,area_se,smoothness_se,compactness_se,concavity_se,concave_points_se,symmetry_se,fractal_dimension_se,radius_worst,texture_worst,perimeter_worst,area_worst,smoothness_worst,compactness_worst,concavity_worst,concave_points_worst,symmetry_worst,fractal_dimension_worst
17.99,10.38,122.8,1001,0.1184,0.2776,0.3001,0.1471,0.2419,0.07871,1.095,0.9053,8.589,153.4,0.006399,0.04904,0.05373,0.01587,0.03003,0.006193,25.38,17.33,184.6,2019,0.1622,0.6656,0.7119,0.2654,0.4601,0.1189
12.46,24.04,83.97,475.9,0.1186,0.2396,0.2273,0.08543,0.203,0.08243,0.2976,1.599,2.039,23.94,0.007149,0.07217,0.07743,0.01432,0.01789,0.01008,15.09,40.68,95.29,577.3,0.1461,0.6399,0.8799,0.185,0.2834,0.1567"""

# Sauvegarder dans un fichier temporaire
with open('test_upload.csv', 'w') as f:
    f.write(csv_content)

print(f"Fichier créé, taille: {os.path.getsize('test_upload.csv')} bytes")

# Tester l'upload
with open('test_upload.csv', 'rb') as f:
    files = {'file': ('test_upload.csv', f, 'text/csv')}
    response = requests.post(url, files=files)

print(f"Status: {response.status_code}")
print(f"Réponse: {response.json()}")

# Nettoyer
os.remove('test_upload.csv')