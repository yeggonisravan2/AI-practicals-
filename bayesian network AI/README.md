# MedPredict — Clinical Disease Risk Assessment

**MedPredict** is a Flask-based web application that estimates a patient's disease risk using a **Discrete Bayesian Network** (`pgmpy`) and validates historical risk-factor associations with a **Chi-Square ($\chi^2$) test of independence** (`scipy`).

---

## What is a Bayesian Network?

A **Bayesian Network** (also known as a Belief Network) is a probabilistic graphical model that represents a set of variables and their conditional dependencies using a **Directed Acyclic Graph (DAG)**.

* **Nodes** represent random variables (e.g., *Age*, *Blood Pressure*, *Exercise*, *Smoking*, *Disease*).
* **Directed Edges (Arrows)** represent causal or probabilistic relationships between variables (e.g., `Smoking → Disease`).
* **Conditional Probability Tables (CPTs / CPDs)** quantify the probability of each node given the states of its parent nodes.

When new evidence is observed (such as a patient's age and blood pressure), the network applies **Bayes' Theorem** via an inference algorithm (**Variable Elimination**) to compute the updated (posterior) probability of the target outcome:

$$P(\text{Disease} \mid \text{Evidence}) = \frac{P(\text{Evidence} \mid \text{Disease}) \cdot P(\text{Disease})}{P(\text{Evidence})}$$

### Model Graph Structure

```text
   [ Age ]        [ BloodPressure ]        [ Exercise ]        [ Smoking ]
      \                   |                     |                  /
       \                  |                     |                 /
        +-----------------+----------+----------+----------------+
                                     v
                                [ Disease ]
```

---

## Features

* **Exact Bayesian Inference:** Computes posterior probabilities for `Disease` (`Positive` vs. `Negative`) using `pgmpy`'s `VariableElimination`.
* **Statistical Validation:** Runs a Chi-Square ($\chi^2$) test on a sample *Smoking vs. Disease* dataset to report the $\chi^2$ statistic, $p$-value, significance ($\alpha = 0.05$), and contingency table.
* **Clinical UI/UX:** Clean, responsive interface with selectable radio cards, a live evidence summary sidebar, an animated SVG risk gauge, and a print-ready diagnostic report.

---

## Input Parameters

| Parameter | States |
| :--- | :--- |
| **Age** | `Young`, `Adult`, `Senior` |
| **Blood Pressure** | `Normal`, `High`, `Very High` |
| **Regular Exercise** | `Yes`, `No` |
| **Smoking Habit** | `No`, `Yes` |

---

## Project Structure

```text
medpredict/
├── app.py                  # Flask server, Bayesian Network model, & Chi-Square analysis
├── requirements.txt        # Python dependencies
├── README.md               # Project documentation
└── templates/
    ├── base.html           # Base layout & shared styles
    ├── index.html          # Patient assessment intake form
    └── result.html         # Diagnostic risk report & statistical validation
```

---

## Getting Started

### 1. Prerequisites
* Python 3.9 or higher
* `pip`

### 2. Installation

Clone the repository and install the required dependencies:

```bash
git clone <your-repo-url>
cd medpredict
pip install flask numpy pandas scipy pgmpy
```

### 3. Run the Application

```bash
python app.py
```

Open your browser and navigate to:

```text
[http://127.0.0.1:5000](http://127.0.0.1:5000)
```

---

## Disclaimer

This application is an educational and analytical prototype using synthetic Conditional Probability Distributions (CPDs) and a mock dataset. It is **not** intended for actual medical diagnosis or clinical decision-making.