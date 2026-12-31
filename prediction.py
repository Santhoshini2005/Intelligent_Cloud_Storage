from access_monitor import days_since
from model import train_model

model = train_model()

def predict_tier(days, access_count, size):

    result = model.predict([[days, access_count, size]])

    return result[0]

def predict_for_files(files):

    predictions = []

    for file in files:

        filename = file[2]
        size = file[3]
        tier = file[4]
        last_access = file[6]
        access_count = file[7]

        days = days_since(last_access)

        predicted_tier = predict_tier(days, access_count, size)

        predictions.append({
            "filename": filename,
            "current_tier": tier,
            "predicted_tier": predicted_tier,
            "days": days,
            "access_count": access_count
        })

    return predictions
