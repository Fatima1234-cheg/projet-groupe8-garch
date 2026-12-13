"""LSTM de prevision de la volatilite du lendemain (Keras)."""


def construire_lstm(longueur=30, n_feat=2, unites=32, dropout=0.1, lr=1e-3,
                    seed=42):
    """Construit et compile le modele LSTM de prevision a 1 jour."""
    from tensorflow import keras
    keras.utils.set_random_seed(seed)
    m = keras.Sequential([
        keras.layers.Input(shape=(longueur, n_feat)),
        keras.layers.LSTM(unites),
        keras.layers.Dropout(dropout),
        keras.layers.Dense(16, activation='relu'),
        keras.layers.Dense(1),
    ])
    m.compile(optimizer=keras.optimizers.Adam(lr), loss='mse')
    return m


def entrainer(m, X_tr, y_tr, X_va, y_va, epochs=100, patience=10, batch=32):
    """Arret anticipe sur la validation (chronologique, jamais le test)."""
    from tensorflow import keras
    arret = keras.callbacks.EarlyStopping(monitor='val_loss',
                                          patience=patience,
                                          restore_best_weights=True)
    return m.fit(X_tr, y_tr, validation_data=(X_va, y_va), epochs=epochs,
                 batch_size=batch, callbacks=[arret], verbose=0)
