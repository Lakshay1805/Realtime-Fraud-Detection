from ml.feature_engineering import live_feature_pipeline


def predict_transaction(model, threshold, features):

    features = live_feature_pipeline(features)

    prediction = model.predict_proba(features)[:,1]

    result = prediction >= threshold
    
    return prediction, result