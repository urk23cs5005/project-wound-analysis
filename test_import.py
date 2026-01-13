import sys

try:
    from tensorflow.keras.models import load_model
    print('TensorFlow import successful')
except Exception as e:
    print(f'TensorFlow import error: {e}')