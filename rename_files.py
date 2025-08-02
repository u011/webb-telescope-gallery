
import os

output_dir = "image_data"

for filename in os.listdir(output_dir):
    if filename.endswith(".json"):
        try:
            number = int(filename.split('.')[0])
            new_filename = f"{number:03d}.json"
            if filename != new_filename:
                os.rename(
                    os.path.join(output_dir, filename),
                    os.path.join(output_dir, new_filename)
                )
        except ValueError:
            # Ignore files that do not start with a number
            pass
