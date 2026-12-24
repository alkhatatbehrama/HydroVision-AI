# HydroVision-AI
### Machine Learning Water Level Prediction and Rule-Based Chatbot

This repository contains the AI and Machine Learning components developed for the HydroVision graduation project.

## My Contributions

- Prepared and processed water-level datasets.
- Developed a Linear Regression model for water-level prediction.
- Generated predictions for the next three days.
- Stored predictions in PostgreSQL.
- Developed a rule-based chatbot connected to system data.
- Evaluated and compared machine learning models.
- Tested prediction and chatbot functionality.

## Main Files

- `data_loader.py`: Loads water-level readings.
- `data_preparation.py`: Prepares data for training.
- `train_model.py`: Trains the ML model.
- `predict.py`: Generates future predictions.
- `chatbot.py`: Handles user questions about dam information.
- `evaluate_model.py`: Compares prediction models.
- `generate_sample_data.py`: Generates simulated readings.
- `visualize_data.py`: Visualizes water-level data.

## Model Evaluation

| Model | MAE |
|---|---:|
| Linear Regression | 1.0952 m |
| Random Forest | 2.2615 m |
| Baseline | 2.1175 m |

Linear Regression achieved the lowest prediction error in the preliminary evaluation using simulated data.

## Technologies

Python, Pandas, NumPy, Scikit-learn, Matplotlib, SQLAlchemy, PostgreSQL, and FastAPI.

**Note:** Evaluation results are based on simulated data and do not represent real-world accuracy.
