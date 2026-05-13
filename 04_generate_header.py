import os

def file_to_cpp_header(tflite_path, header_path):
    with open(tflite_path, 'rb') as f:
        data = f.read()
    
    with open(header_path, 'w') as f:
        f.write('#ifndef POTATO_MODEL_DATA_H\n')
        f.write('#define POTATO_MODEL_DATA_H\n\n')
        f.write(f'unsigned char potato_model_tflite[] = {{\n')
        
        # Write bytes in hex format
        for i, byte in enumerate(data):
            f.write(f' 0x{byte:02x},')
            if (i + 1) % 12 == 0:
                f.write('\n')
        
        f.write('\n};\n')
        f.write(f'unsigned int potato_model_tflite_len = {len(data)};\n\n')
        f.write('#endif // POTATO_MODEL_DATA_H\n')

# Run the conversion
file_to_cpp_header('potato_model.tflite', 'model_data.h')
print("✅ Successfully created model_data.h! This is your Rover's brain.")