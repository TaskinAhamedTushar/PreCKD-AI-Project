# AI-Driven Personalized Dietary Recommendation System for Pre-Chronic Kidney Disease (Pre-CKD)

**Research Prototype | Version 1.0**

## 1. Project Overview

This project presents an AI-assisted research prototype designed to explore albuminuria screening and provide general dietary guidance using patient information, laboratory markers, and nutritional reference data.

The system uses machine learning with data from the **NHANES 2017–2018** survey and provides a Streamlit-based interface for patient assessment, AI screening output, dietary recommendations, patient records, and report generation.

**Important:** This is a research prototype. It is not a medical diagnostic system and must not be used to diagnose or treat kidney disease.

## 2. Research Objectives

- Explore machine-learning-based albuminuria screening.
- Evaluate selected clinical and demographic features.
- Estimate general daily calorie and protein references.
- Provide illustrative dietary guidance.
- Store patient assessment information.
- Generate PDF reports and CSV exports.

## 3. Dataset

**Source:** National Health and Nutrition Examination Survey (NHANES), 2017–2018.

The research dataset uses relevant demographic, laboratory, and nutritional information.

The model target is defined as:

- UACR below 30 mg/g: target class 0.
- UACR at or above 30 mg/g: target class 1.

This is an albuminuria screening target, not a CKD diagnosis.

## 4. Machine Learning Methodology

The model development pipeline includes:

1. Dataset loading and preprocessing.
2. Target construction using UACR.
3. Removal of UACR from model predictor features to prevent target leakage.
4. Missing-value handling using median imputation.
5. Stratified train, validation, and test splitting.
6. Five-fold stratified cross-validation.
7. Model comparison.
8. Probability calibration.
9. Validation-based threshold selection.
10. Final test-set evaluation.
11. Bootstrap confidence interval estimation.

### Models evaluated

- Logistic Regression
- Random Forest
- Gradient Boosting

### Selected model

Gradient Boosting was selected based on the training cross-validation comparison.

## 5. Model Performance

The reported final test-set results are:

| Metric | Result |
|---|---:|
| Accuracy | 78.45% |
| Precision | 27.44% |
| Recall / Sensitivity | 37.25% |
| Specificity | 84.81% |
| F1-score | 31.60% |
| ROC-AUC | 0.6933 |
| PR-AUC | 0.3191 |
| Brier Score | 0.1059 |

The selected classification threshold was approximately 0.17.

These results indicate modest discrimination and limited sensitivity. They do not establish clinical validity or clinical usefulness.

## 6. Application Features

The Streamlit application includes:

- Overview Dashboard
- Patient Registration and Assessment
- AI-assisted screening output
- Clinical marker display
- BMI and calorie estimation
- General protein reference estimation
- Illustrative meal planning
- Nutrient calculation and validation
- Patient Records
- SQLite database integration
- PDF report generation
- CSV export

## 7. Dietary Recommendation Module

The dietary module uses patient information to estimate general calorie and protein references and provides an illustrative meal plan.

Nutritional calculations include:

- Calories
- Protein
- Sodium
- Potassium
- Phosphorus

Food nutrient values are reference estimates and require verification against authoritative nutritional sources.

The current meal plan uses fixed illustrative portions. It should not be interpreted as a fully individualized clinical diet prescription.

## 8. Technology Stack

- **Programming Language:** Python
- **Frontend / Dashboard:** Streamlit
- **Machine Learning:** Scikit-learn
- **Data Processing:** Pandas, NumPy
- **Database:** SQLite
- **PDF Generation:** ReportLab
- **Data Source:** NHANES 2017–2018

## 9. Project Execution

### Step 1: Open the project directory

```powershell
cd C:\Users\taski\OneDrive\Desktop\PreCKD_Ai_Project
```

### Step 2: Activate the virtual environment

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

If a `requirements.txt` file is available:

```powershell
pip install -r requirements.txt
```

### Step 4: Run the application

```powershell
streamlit run app.py
```

### Model training or evaluation

If the dataset and required files are available, the model pipeline can be run using:

```powershell
python src/prediction.py
```

## 10. Database and Reports

The application uses SQLite to store patient information and retrieve saved records.

Additional functionality includes:

- Patient record retrieval
- PDF assessment report generation
- CSV patient record export

The database file should be preserved when restarting or updating the application.

## 11. Research Limitations

1. The model uses NHANES 2017–2018 data.
2. External validation has not been established.
3. NHANES survey-weighted analysis has not been implemented in the reported model evaluation.
4. Model sensitivity is limited.
5. The model output is not a clinically validated individual risk probability.
6. The dietary module uses illustrative fixed meal portions.
7. Food nutrient estimates require further verification.
8. The application is not intended for clinical diagnosis or treatment.

## 12. Future Improvements

- External validation using an independent dataset.
- Survey-weighted statistical analysis.
- Improved sensitivity and model calibration assessment.
- More comprehensive food nutrient references.
- Adaptive meal portions and dietary personalization.
- Improved patient assessment history.
- Clinical expert review and usability evaluation.

## 13. Conclusion

This project demonstrates an AI-assisted research prototype combining machine-learning-based albuminuria screening, nutritional estimation, dietary guidance, patient record management, and report generation.

The prototype provides a foundation for further research and development. Its outputs require independent validation and professional review before any clinical application.

---

**Project:** AI-Driven Personalized Dietary Recommendation System for Pre-Chronic Kidney Disease (Pre-CKD)  
**Dataset:** NHANES 2017–2018  
**Application:** Streamlit Research Prototype  
**Version:** 1.0  
**Disclaimer:** Not for clinical diagnosis or treatment.