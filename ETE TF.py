# tensorflow==2.16+ recommended
import tensorflow as tf
import pandas as pd
import numpy as np
from sklearn.model_selection import GroupShuffleSplit

# ---------------------------
# A) Load your dataframe
# ---------------------------
# df columns (example):
# ['order_id','product_id','customer_id','brand','category','channel','shipping_method',
#  'price','discount_pct','weight_kg','delivery_days','purchase_ts','customer_signup_ts',
#  'num_prev_returns','returned', 'reason_code_text']

df = ...  # load your data as a Pandas DataFrame

# Basic feature engineering (light, leakage-safe)
df['purchase_hour'] = pd.to_datetime(df['purchase_ts']).dt.hour
df['customer_tenure_days'] = (
    pd.to_datetime(df['purchase_ts']) - pd.to_datetime(df['customer_signup_ts'])
).dt.days.clip(lower=0).fillna(0)

numeric_features = [
    'price','discount_pct','weight_kg','delivery_days',
    'purchase_hour','customer_tenure_days','num_prev_returns'
]
cat_onehot = ['brand','category','channel','shipping_method']
cat_embed  = ['product_id','customer_id']
text_feat  = 'reason_code_text'   # OPTIONAL; drop if predicting pre-RMA

target_col = 'returned'

# ---------------------------
# B) Train/valid/test split
# ---------------------------
# Split by time or by groups to avoid leakage. Example: group by order_id.
gss = GroupShuffleSplit(train_size=0.8, random_state=42, n_splits=1)
train_idx, temp_idx = next(gss.split(df, groups=df['order_id']))

df_train = df.iloc[train_idx].reset_index(drop=True)
df_temp  = df.iloc[temp_idx].reset_index(drop=True)

gss2 = GroupShuffleSplit(train_size=0.5, random_state=43, n_splits=1)
val_idx, test_idx = next(gss2.split(df_temp, groups=df_temp['order_id']))

df_val  = df_temp.iloc[val_idx].reset_index(drop=True)
df_test = df_temp.iloc[test_idx].reset_index(drop=True)

# ---------------------------
# C) Build Keras preprocessing layers
# ---------------------------
# Normalization for numerics
normalizers = {}
for col in numeric_features:
    norm = tf.keras.layers.Normalization(axis=None, name=f'norm_{col}')
    norm.adapt(df_train[col].astype('float32').values)
    normalizers[col] = norm

# One-hot for small/medium cardinality categoricals
onehots = {}
for col in cat_onehot:
    lookup = tf.keras.layers.StringLookup(output_mode='one_hot', name=f'oh_{col}')
    lookup.adapt(df_train[col].astype(str).fillna('NA'))
    onehots[col] = lookup

# Embeddings for high-cardinality categoricals
emb_lookups = {}
for col in cat_embed:
    lookup = tf.keras.layers.StringLookup(output_mode='int', name=f'idx_{col}')
    lookup.adapt(df_train[col].astype(str).fillna('NA'))
    emb_lookups[col] = lookup

def embedding_block(x_int, vocab_size, dim, name):
    emb = tf.keras.layers.Embedding(
        input_dim=vocab_size + 1,  # +1 for OOV/0
        output_dim=dim,
        embeddings_initializer='he_normal',
        name=f'emb_{name}'
    )(x_int)
    return tf.keras.layers.Flatten(name=f'flat_{name}')(emb)

# Optional: text vectorization (short text fields)
use_text = text_feat in df.columns
if use_text:
    text_vec = tf.keras.layers.TextVectorization(
        max_tokens=20000, output_mode='tf_idf', name='tv_reason'
    )
    text_vec.adapt(df_train[text_feat].fillna(''))

# ---------------------------
# D) tf.data pipelines
# ---------------------------
feature_cols = numeric_features + cat_onehot + cat_embed + ([text_feat] if use_text else [])

def to_dataset(frame, shuffle=False, batch_size=1024):
    y = frame[target_col].astype('int32').values
    X = {c: frame[c].values for c in feature_cols}
    ds = tf.data.Dataset.from_tensor_slices((X, y))
    if shuffle:
        ds = ds.shuffle(min(len(frame), 100_000), seed=123)
    ds = ds.batch(batch_size).prefetch(tf.data.AUTOTUNE)
    return ds

train_ds = to_dataset(df_train, shuffle=True)
val_ds   = to_dataset(df_val, shuffle=False)
test_ds  = to_dataset(df_test, shuffle=False)

# ---------------------------
# E) Build the model
# ---------------------------
inputs = {}

# Numeric inputs
for col in numeric_features:
    inputs[col] = tf.keras.Input(shape=(), dtype=tf.float32, name=col)

# One-hot categorical inputs
for col in cat_onehot:
    inputs[col] = tf.keras.Input(shape=(), dtype=tf.string, name=col)

# Embedding categorical inputs (string → int index)
for col in cat_embed:
    inputs[col] = tf.keras.Input(shape=(), dtype=tf.string, name=col)

# Optional text
if use_text:
    inputs[text_feat] = tf.keras.Input(shape=(), dtype=tf.string, name=text_feat)

# Apply preprocessing
proc_numeric = [normalizers[c](inputs[c]) for c in numeric_features]
proc_onehot  = [onehots[c](inputs[c]) for c in cat_onehot]

proc_embeds = []
for c in cat_embed:
    idx = emb_lookups[c](inputs[c])
    # embedding dimension rule of thumb:  min(50, round(vocab_size**0.25 * 8)) or similar
    vocab_size = emb_lookups[c].vocabulary_size()
    emb_dim = int(min(50, max(8, round(vocab_size**0.25 * 8))))
    proc_embeds.append(embedding_block(idx, vocab_size, emb_dim, c))

proc_text = []
if use_text:
    proc_text.append(text_vec(inputs[text_feat]))

# Concatenate all feature blocks
all_feats = tf.keras.layers.Concatenate(name='concat')(
    proc_numeric + proc_onehot + proc_embeds + proc_text
)

# Backbone MLP
x = tf.keras.layers.Dense(256, activation='relu', kernel_initializer='he_normal')(all_feats)
x = tf.keras.layers.BatchNormalization()(x)
x = tf.keras.layers.Dropout(0.25)(x)

x = tf.keras.layers.Dense(128, activation='relu', kernel_initializer='he_normal')(x)
x = tf.keras.layers.BatchNormalization()(x)
x = tf.keras.layers.Dropout(0.25)(x)

x = tf.keras.layers.Dense(64, activation='relu', kernel_initializer='he_normal')(x)

# Output: probability of return
out = tf.keras.layers.Dense(1, activation='sigmoid', name='p_return')(x)

model = tf.keras.Model(inputs=inputs, outputs=out)
model.summary()

# ---------------------------
# F) Handle class imbalance
# ---------------------------
pos = df_train[target_col].sum()
neg = len(df_train) - pos
# class_weight for binary cross-entropy
class_weight = {
    0: 1.0,
    1: float(neg / max(pos, 1))  # upweight positives
}

# ---------------------------
# G) Compile & train
# ---------------------------
model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
    loss='binary_crossentropy',
    metrics=[
        tf.keras.metrics.AUC(name='auc_roc'),
        tf.keras.metrics.AUC(name='auc_pr', curve='PR'),
        tf.keras.metrics.Precision(name='precision', thresholds=0.5),
        tf.keras.metrics.Recall(name='recall', thresholds=0.5),
        tf.keras.metrics.BinaryAccuracy(name='accuracy', threshold=0.5),
    ],
)

callbacks = [
    tf.keras.callbacks.EarlyStopping(
        monitor='val_auc_pr', mode='max', patience=5, restore_best_weights=True
    ),
    tf.keras.callbacks.ReduceLROnPlateau(
        monitor='val_auc_pr', mode='max', factor=0.5, patience=2, min_lr=1e-5
    ),
]

history = model.fit(
    train_ds,
    validation_data=val_ds,
    epochs=50,
    class_weight=class_weight,
    callbacks=callbacks,
    verbose=1
)

# ---------------------------
# H) Evaluate & calibrate threshold
# ---------------------------
test_metrics = model.evaluate(test_ds, verbose=0)
print(dict(zip(model.metrics_names, test_metrics)))

# Get predicted probs to choose an operating threshold
y_true = df_test[target_col].values
y_prob = model.predict(test_ds).ravel()

# Example: choose threshold that maximizes F1 on validation set in practice
# (Here we just show how you'd compute it quickly)
from sklearn.metrics import precision_recall_curve, f1_score
prec, rec, thr = precision_recall_curve(y_true, y_prob)
f1 = 2*prec*rec/(prec+rec+1e-9)
best_thr = thr[np.argmax(f1[:-1])]
print("Suggested decision threshold:", float(best_thr))

# ---------------------------
# I) Inference helper
# ---------------------------
def predict_return_probability(model, df_new: pd.DataFrame) -> np.ndarray:
    # Expect df_new to contain same feature_cols; apply same transforms (light)
    df_new = df_new.copy()
    if 'purchase_ts' in df_new:
        df_new['purchase_hour'] = pd.to_datetime(df_new['purchase_ts']).dt.hour
    if {'purchase_ts','customer_signup_ts'}.issubset(df_new.columns):
        df_new['customer_tenure_days'] = (
            pd.to_datetime(df_new['purchase_ts']) - pd.to_datetime(df_new['customer_signup_ts'])
        ).dt.days.clip(lower=0).fillna(0)

    X = {c: df_new[c].values for c in feature_cols if c in df_new.columns}
    ds = tf.data.Dataset.from_tensor_slices(X).batch(1024)
    return model.predict(ds).ravel()

# ---------------------------
# J) SKU-level rollups (expected return rate per product)
# ---------------------------
df_test['p_return'] = y_prob
sku_return_rate = (
    df_test.groupby('product_id', as_index=False)['p_return']
           .mean()
           .rename(columns={'p_return':'expected_return_rate'})
)
print(sku_return_rate.head())

# Save model (SavedModel format)
model.save('returns_model_tf')

# ---------------------------
# K) Reverse logistics activities to complete
# ---------------------------
# 1. Returns Forecasting — Predictive AI to forecast return volumes by product,
#    season, region, or customer profile (Prophet, XGBoost, TensorFlow)
# 2. Returns Authorization (RMA) — AI-driven decisioning to auto-approve or flag
#    returns using customer history, fraud likelihood, and product data (NLP + rules)
# 3. Product Inspection / Grading — Computer Vision to identify item type, condition,
#    damage, or missing parts (OpenCV, AWS Rekognition, Google AutoML Vision)
# 4. Disposition Decisions (Reuse/Repair/Resell/Recycle) — Optimisation/RL to choose
#    the next best action based on condition, resale value, repair cost, sustainability
#    (OR-Tools, Pyomo, Decision AI)
# 5. Routing & Re-stocking — Route optimisation to minimise mileage and carbon footprint;
#    dynamic clustering and hub selection (Locus, Transmetrics, OptaPlanner)
# 6. Refurbishment Scheduling — Scheduling algorithms/RL to balance throughput, urgency,
#    and expected resale margin
# 7. Secondary Market / Resale — Dynamic pricing for refurbish/resale using market demand
#    and product condition (Recommerce APIs, GBDT/LSTM pricing models)
# 8. Sustainability & ESG Tracking — Automated impact calculators for carbon saved, waste
#    diverted, circularity score (GHG calculators, lifecycle models)
# 9. Customer Insights / Root Cause Analysis — NLP to cluster/classify free-text return
#    reasons to uncover process issues or product design faults (GPT/Transformers)