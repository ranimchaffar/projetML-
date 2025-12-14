import glob
import os
from web_app.medical_api import medical_api
import pandas as pd

# Cherche un CSV dans web_app/uploads
uploads_dir = os.path.join('web_app', 'uploads')
if not os.path.isdir(uploads_dir):
    print('Aucun dossier uploads trouvé:', uploads_dir)
    raise SystemExit(1)

csvs = glob.glob(os.path.join(uploads_dir, '*.csv'))
if not csvs:
    print('Aucun fichier CSV trouvé dans', uploads_dir)
    raise SystemExit(1)

csv_path = csvs[0]
print('Using CSV:', csv_path)

df = pd.read_csv(csv_path)
print('CSV shape:', df.shape)
print('Columns (first 30):', df.columns.tolist()[:30])

# Take first row and first 30 values
row = df.iloc[0, :30].astype(float).tolist()
print('First row (first 10):', row[:10])

res = medical_api.predict_single(row)
print('Prediction result:')
print(res)
