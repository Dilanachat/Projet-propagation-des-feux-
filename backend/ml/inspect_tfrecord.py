"""
Inspection des fichiers TFRecord
"""
import tensorflow as tf

def inspect_tfrecord(file_path: str):
    """Inspecte un fichier TFRecord"""
    try:
        dataset = tf.data.TFRecordDataset(file_path)
        for raw_record in dataset.take(1):
            example = tf.train.Example()
            example.ParseFromString(raw_record.numpy())
            print(example)
    except Exception as e:
        print(f"Erreur lors de l'inspection: {e}")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        inspect_tfrecord(sys.argv[1])
    else:
        print("Usage: python inspect_tfrecord.py <path_to_tfrecord>")


