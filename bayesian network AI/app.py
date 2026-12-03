# app.py
from flask import Flask, render_template, request
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency
from pgmpy.models import DiscreteBayesianNetwork
from pgmpy.factors.discrete import TabularCPD
from pgmpy.inference import VariableElimination

app = Flask(__name__)

# ==========================================
# BUILD MODEL (Run once on startup)
# ==========================================
def build_disease_model():
    model = DiscreteBayesianNetwork([
        ("Age", "Disease"),
        ("BloodPressure", "Disease"),
        ("Exercise", "Disease"),
        ("Smoking", "Disease")
    ])

    cpd_age = TabularCPD(variable="Age", variable_card=3, values=[[0.3], [0.5], [0.2]], state_names={"Age": ["Young", "Adult", "Senior"]})
    cpd_bp = TabularCPD(variable="BloodPressure", variable_card=3, values=[[0.5], [0.3], [0.2]], state_names={"BloodPressure": ["Normal", "High", "Very High"]})
    cpd_exercise = TabularCPD(variable="Exercise", variable_card=2, values=[[0.4], [0.6]], state_names={"Exercise": ["No", "Yes"]})
    cpd_smoking = TabularCPD(variable="Smoking", variable_card=2, values=[[0.7], [0.3]], state_names={"Smoking": ["No", "Yes"]})

    positive_prob = []
    for age in range(3):
        for bp in range(3):
            for exercise in range(2):
                for smoking in range(2):
                    p = 0.05
                    if age == 1: p += 0.10
                    elif age == 2: p += 0.25
                    if bp == 1: p += 0.15
                    elif bp == 2: p += 0.30
                    if exercise == 0: p += 0.10
                    if smoking == 1: p += 0.20
                    positive_prob.append(min(p, 0.95))

    positive_prob = np.array(positive_prob)
    negative_prob = 1 - positive_prob

    cpd_disease = TabularCPD(
        variable="Disease", variable_card=2,
        values=np.vstack([negative_prob, positive_prob]),
        evidence=["Age", "BloodPressure", "Exercise", "Smoking"],
        evidence_card=[3, 3, 2, 2],
        state_names={
            "Disease": ["Negative", "Positive"],
            "Age": ["Young", "Adult", "Senior"],
            "BloodPressure": ["Normal", "High", "Very High"],
            "Exercise": ["No", "Yes"],
            "Smoking": ["No", "Yes"]
        }
    )

    model.add_cpds(cpd_age, cpd_bp, cpd_exercise, cpd_smoking, cpd_disease)
    return model

# Initialize model and inference engine globally
disease_model = build_disease_model()
inference = VariableElimination(disease_model)

def get_p_value_analysis():
    # Mock dataset for analysis
    data = {
        "Smoking": ["No", "No", "Yes", "Yes", "No", "Yes", "No", "No", "Yes", "Yes", "No", "Yes", "Yes", "No", "Yes"],
        "Disease": ["Negative", "Negative", "Positive", "Positive", "Negative", "Positive", "Negative", "Negative", "Positive", "Positive", "Negative", "Positive", "Positive", "Negative", "Positive"]
    }
    df = pd.DataFrame(data)
    table = pd.crosstab(df["Smoking"], df["Disease"])
    chi2, p_value, dof, expected = chi2_contingency(table)
    return round(chi2, 4), round(p_value, 4), p_value < 0.05, table.to_html(classes="table table-bordered table-sm text-center")


# ==========================================
# FLASK ROUTES
# ==========================================
@app.route('/', methods=['GET'])
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        # Get data from form
        age = request.form.get('age')
        blood_pressure = request.form.get('blood_pressure')
        exercise = request.form.get('exercise')
        smoking = request.form.get('smoking')

        # Run inference
        prediction = inference.query(
            variables=["Disease"],
            evidence={"Age": age, "BloodPressure": blood_pressure, "Exercise": exercise, "Smoking": smoking}
        )

        negative_prob = round(prediction.values[0] * 100, 1)
        positive_prob = round(prediction.values[1] * 100, 1)
        
        status = "HIGH RISK" if positive_prob > negative_prob else "LOW RISK"
        alert_class = "alert-danger" if status == "HIGH RISK" else "alert-success"

        # Run Chi-Square Analysis
        chi2, p_value, is_significant, html_table = get_p_value_analysis()

        return render_template('result.html', 
                               age=age, bp=blood_pressure, exercise=exercise, smoking=smoking,
                               neg_prob=negative_prob, pos_prob=positive_prob, 
                               status=status, alert_class=alert_class,
                               chi2=chi2, p_value=p_value, is_significant=is_significant, table=html_table)
    except Exception as e:
        return f"An error occurred: {str(e)}"

if __name__ == '__main__':
    app.run(debug=True)