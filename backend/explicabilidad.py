"""Sensibilidad local a una sustitución por la mediana de entrenamiento."""
import numpy as np
import pandas as pd


def explain_transaction(model, variables, row, threshold):
    medians = np.asarray(model.named_steps['imputacion'].statistics_, dtype=float)
    if medians.shape != (len(variables),) or not np.isfinite(medians).all():
        raise ValueError('No hay medianas de entrenamiento compatibles.')
    original = row[variables].to_numpy(dtype=float).reshape(-1)
    if original.shape != medians.shape or not np.isfinite(original).all():
        raise ValueError('La transacción no tiene características válidas.')
    # La primera fila es la original; las demás modifican una única variable.
    scenarios = np.tile(original, (len(variables) + 1, 1))
    indices = np.arange(len(variables))
    scenarios[indices + 1, indices] = medians
    scores = model.predict_proba(pd.DataFrame(scenarios, columns=variables))[:, 1]
    if not np.isfinite(scores).all():
        raise ValueError('El modelo devolvió puntuaciones no válidas.')
    base = float(scores[0])
    effects = []
    for i, name in enumerate(variables):
        alternative = float(scores[i + 1])
        delta = base - alternative
        effects.append({'variable': name, 'original': float(original[i]),
                        'reference': float(medians[i]), 'alternative_score': alternative,
                        'delta': delta, 'changes_alert': bool((base >= threshold) != (alternative >= threshold))})
    effects.sort(key=lambda item: abs(item['delta']), reverse=True)
    return {'score': base, 'prediction': int(base >= threshold), 'threshold': float(threshold),
            'effects': effects, 'method': 'median_replacement', 'reference': 'training_median'}
