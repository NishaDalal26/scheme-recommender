from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
from deep_translator import GoogleTranslator

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

df = pd.read_csv("Book1.csv")

def translate_to_marathi(text):
    try:
        return GoogleTranslator(source='auto', target='mr').translate(text)
    except Exception as e:
        print(f"Translation error: {e}")
        return text 

@app.route('/language', methods=['GET'])
def get_language():
    return jsonify({
        'message': 'Please choose a language: en (English), mr (Marathi)',
        'languages': ['en', 'mr']
    })

@app.route('/categories', methods=['GET'])
def get_categories():
    lang = request.args.get('lang', 'en')
    unique_categories = df['Category'].dropna().unique().tolist()

    if lang == 'mr':
        unique_categories = [translate_to_marathi(cat) for cat in unique_categories]

    return jsonify(unique_categories if unique_categories else [])

@app.route('/recommend', methods=['POST'])
def recommend():
    data = request.json
    lang = data.get('lang', 'en')
    land = float(data['land'])
    category = data['category']

    print(f"Lang: {lang}, Category: {category}, Land: {land}")  # Debug log

    if lang == 'mr':
        for original in df['Category'].unique():
            translated_category = translate_to_marathi(original).strip()
            if translated_category == category.strip():
                category = original
                break

    df_copy = df.copy()

    filtered = df_copy[df_copy['Category'] == category]

    filtered = filtered[(
        filtered['Land Owned'].str.lower() == 'any') | 
        (pd.to_numeric(filtered['Land Owned'], errors='coerce').fillna(0).astype(float) <= land)
    ]

    print(f"Filtered results: {len(filtered)}")  # Debug log

    result = []
    for _, row in filtered.head(4).iterrows():
        scheme = {'Scheme': row['Scheme']}

        if pd.notna(row['Benefits']):
            scheme['Benefits'] = translate_to_marathi(row['Benefits']) if lang == 'mr' else row['Benefits']

        if isinstance(row['Conditions'], str) and row['Conditions'].strip().lower() not in ["no", ""]:
            scheme['Conditions'] = translate_to_marathi(row['Conditions']) if lang == 'mr' else row['Conditions']
        else:
            scheme['Conditions'] = None  # If condition is 'no' or empty, set it to None

        result.append(scheme)

    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True)