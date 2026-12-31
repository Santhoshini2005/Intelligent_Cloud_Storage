import random

from sklearn.ensemble import RandomForestClassifier

def create_training_data():

    X = []
    y = []

    for i in range(300):

        days = random.randint(0, 90)
        access_count = random.randint(0, 50)
        size = round(random.uniform(0.1, 500), 2)

        if days <= 7:
            tier = "Hot"
        elif days <= 30:
            tier = "Warm"
        else:
            tier = "Cold"

        X.append([days, access_count, size])
        y.append(tier)

    return X, y

def train_model():

    X, y = create_training_data()

    model = RandomForestClassifier()

    model.fit(X, y)

    return model
