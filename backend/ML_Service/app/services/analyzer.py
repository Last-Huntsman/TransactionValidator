import pandas as pd
import numpy as np

# TODO PLACE TO PICKLE IMMEDIATELY
replace_nan = pd.Series([0.844275], index=["time_since_last_transaction"])

categorial_conversion_stat = {'transaction_type': ['transaction_type_deposit',
  'transaction_type_payment',
  'transaction_type_transfer',
  'transaction_type_withdrawal'],
 'merchant_category': ['merchant_category_entertainment',
  'merchant_category_grocery',
  'merchant_category_online',
  'merchant_category_other',
  'merchant_category_restaurant',
  'merchant_category_retail',
  'merchant_category_travel',
  'merchant_category_utilities'],
 'location': ['location_Berlin',
  'location_Dubai',
  'location_London',
  'location_New York',
  'location_Singapore',
  'location_Sydney',
  'location_Tokyo',
  'location_Toronto'],
 'device_used': ['device_used_atm',
  'device_used_mobile',
  'device_used_pos',
  'device_used_web'],
 'payment_channel': ['payment_channel_ACH',
  'payment_channel_UPI',
  'payment_channel_card',
  'payment_channel_wire_transfer'],
 'fraud_type': ['fraud_type_card_not_present', 'fraud_type_nan']}

mean = pd.Series([ 4.61128103e+00,  1.40359984e+00, -3.88116000e-04,  1.05013196e+01,
        5.00029256e-01,  2.50118600e-01,  2.50087600e-01,  2.50066800e-01,
        2.49727000e-01,  1.25066400e-01,  1.24990800e-01,  1.24716200e-01,
        1.24917800e-01,  1.25096600e-01,  1.25263800e-01,  1.25131200e-01,
        1.24817200e-01,  1.25057800e-01,  1.24864000e-01,  1.24851200e-01,
        1.25070800e-01,  1.25062600e-01,  1.25025000e-01,  1.25198800e-01,
        1.24869800e-01,  2.49928000e-01,  2.50226200e-01,  2.49831600e-01,
        2.50014200e-01,  2.50048200e-01,  2.49769400e-01,  2.49938600e-01,
        2.50243800e-01,  3.59106000e-02,  9.64089400e-01], index=['amount', 'time_since_last_transaction', 'spending_deviation_score',
       'velocity_score', 'geo_anomaly_score', 'transaction_type_deposit',
       'transaction_type_payment', 'transaction_type_transfer',
       'transaction_type_withdrawal', 'merchant_category_entertainment',
       'merchant_category_grocery', 'merchant_category_online',
       'merchant_category_other', 'merchant_category_restaurant',
       'merchant_category_retail', 'merchant_category_travel',
       'merchant_category_utilities', 'location_Berlin', 'location_Dubai',
       'location_London', 'location_New York', 'location_Singapore',
       'location_Sydney', 'location_Tokyo', 'location_Toronto',
       'device_used_atm', 'device_used_mobile', 'device_used_pos',
       'device_used_web', 'payment_channel_ACH', 'payment_channel_UPI',
       'payment_channel_card', 'payment_channel_wire_transfer',
       'fraud_type_card_not_present', 'fraud_type_nan'])

std = pd.Series([2.18968091e+00, 3.24009760e+03, 1.00080698e+00, 5.76684244e+00,
       2.88634935e-01, 4.33081197e-01, 4.33063309e-01, 4.33051305e-01,
       4.32855014e-01, 3.30794222e-01, 3.30708515e-01, 3.30396869e-01,
       3.30625718e-01, 3.30828449e-01, 3.31017828e-01, 3.30867654e-01,
       3.30511556e-01, 3.30784474e-01, 3.30564673e-01, 3.30550147e-01,
       3.30799209e-01, 3.30789915e-01, 3.30747292e-01, 3.30944228e-01,
       3.30571255e-01, 4.32971168e-01, 4.33143263e-01, 4.32915476e-01,
       4.33020943e-01, 4.33040570e-01, 4.32879526e-01, 4.32977290e-01,
       4.33153412e-01, 1.86067288e-01, 1.86067288e-01], index=['amount', 'time_since_last_transaction', 'spending_deviation_score',
       'velocity_score', 'geo_anomaly_score', 'transaction_type_deposit',
       'transaction_type_payment', 'transaction_type_transfer',
       'transaction_type_withdrawal', 'merchant_category_entertainment',
       'merchant_category_grocery', 'merchant_category_online',
       'merchant_category_other', 'merchant_category_restaurant',
       'merchant_category_retail', 'merchant_category_travel',
       'merchant_category_utilities', 'location_Berlin', 'location_Dubai',
       'location_London', 'location_New York', 'location_Singapore',
       'location_Sydney', 'location_Tokyo', 'location_Toronto',
       'device_used_atm', 'device_used_mobile', 'device_used_pos',
       'device_used_web', 'payment_channel_ACH', 'payment_channel_UPI',
       'payment_channel_card', 'payment_channel_wire_transfer',
       'fraud_type_card_not_present', 'fraud_type_nan'],)

def cook_inference(raw: pd.DataFrame, replace_nan, categorial_conversion_stat, mean, std, target=False) -> pd.DataFrame:
    """Sorry for the mess..."""
    # CARDINAL NUMBERS
    # drop columns with high cardinal number | useless values for classification
    to_drop = ["transaction_id", "timestamp", "sender_account", "receiver_account", "ip_address", "device_hash"]
    raw = raw.drop(to_drop, axis=1)

    # NANS
    # forget about fraud_type, we'll turn it into categorical
    # we need to calculate statistics for time_since_last_transaction
    # we will replace nans with median value

    replace_nan_cols = ["time_since_last_transaction"]
    raw[replace_nan_cols] = raw[replace_nan_cols].fillna(replace_nan)

    # CATEGORIALS
    categorial = [
        "transaction_type",
        "merchant_category",
        "location",
        "device_used",
        "payment_channel",
    ]

    categorial_na = [
        "fraud_type",
    ]

    for c in categorial:
        # dummies = pd.get_dummies(raw[c], prefix=c, dtype=float)
        # raw = raw.join(dummies)
        # categorial_conversion_stat[c] = set([c for c in dummies.columns])
        total_categories = len(categorial_conversion_stat[c])
        rows = raw.shape[0]
        dummies = pd.DataFrame(np.zeros((rows, total_categories)), index=raw.index, columns=categorial_conversion_stat[c])

        category_col = raw[c]
        for i in raw.index:
            name = c + "_" + str(category_col.loc[i])
            if name in categorial_conversion_stat[c]:
                dummies.loc[i, name] = 1
        raw = raw.join(dummies)
    raw = raw.drop(categorial, axis=1)

    for c in categorial_na:
        # dummies = pd.get_dummies(raw[c], prefix=c, dummy_na=True)
        # raw = raw.join(dummies)
        # categorial_conversion_stat[c] = [c for c in dummies.columns]
        total_categories = len(categorial_conversion_stat[c])
        rows = raw.shape[0]
        dummies = pd.DataFrame(np.zeros((rows, total_categories)), index=raw.index, columns=categorial_conversion_stat[c])

        category_col = raw[c]
        for i in raw.index:
            name = c + "_" + str(category_col.loc[i])
            if name in categorial_conversion_stat[c]:
                dummies.loc[i, name] = 1
        raw = raw.join(dummies, )
    raw = raw.drop(categorial_na, axis=1)

    # convert all to appropriate types
    columns = [c for c in raw.columns if c != "is_fraud"]
    if target:
        target = ["is_fraud"]

    raw[columns] = raw[columns].astype(float)
    if target:
        raw[target] = raw[target].astype(int)

    raw["amount"] = np.log(raw["amount"])

    # Normalize data so we can select most important features
    raw[columns] = (raw[columns] - mean) / std

    return raw
    # return np.array(raw)
