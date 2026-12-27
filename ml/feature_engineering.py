import numpy as np

def feature_creation(df):

    df['destType'] = df['nameDest'].str[0]
    df['orig_balance_zero'] = (df['oldbalanceOrg'] == 0).astype(int)
    df['log_amount'] = np.log1p(df['amount'])
    df['amount_to_orig_balance'] = (df['amount'] / (df['oldbalanceOrg'] + 1))
    return df

def feature_selection(df):
    cols = ["step", "type", "amount", "oldbalanceOrg", "destType", "oldbalanceDest", "log_amount", "amount_to_orig_balance", "orig_balance_zero", "isFraud"]
    df = df[cols]
    return df


def full_feature_pipeline(df):

    df = feature_creation(df)
    df = feature_selection(df)

    return df

def live_feature_pipeline(df):

    df = feature_creation(df)
    df["isFraud"] = 0 #creating temporary fraud column
    df = feature_selection(df)
    df = df.drop(columns=["isFraud"])

    return df