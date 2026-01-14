import os


def process_directory(Q, alternative_directory, output):
    # Create a samples file
    samples_file = open(os.path.join(output, "samples.txt"), "w", encoding="utf-8")

    # Iterate over all the txt files in directory Q
    txt_files = [filename for filename in sorted(os.listdir(Q)) if filename.endswith(".txt") and filename != "samples.txt"]
    for i, filename in enumerate(txt_files):
        filepath = os.path.join(Q, filename)
        # Read the content of the txt file
        with open(filepath, "r", encoding="utf-8") as file:
            question = file.read().strip()
            # Remove the ".txt" extension from the filename
            answer_filename = os.path.splitext(filename)[0] + ".txt"
            # Read the content of the answer text file from the alternative directory
            answer_filepath = os.path.join(alternative_directory, answer_filename)
            with open(answer_filepath, "r", encoding="utf-8") as answer_file:
                answer = answer_file.read().strip()
            # Write to the samples file without adding a newline at the end
            samples_file.write("SYSTEM: You are a helpful assistant.\n")
            samples_file.write(f"USER: {question}\n")
            samples_file.write(f"ASSISTANT: {answer}")
            if i < len(txt_files) - 1:
                samples_file.write("\n")  # Add newline if it's not the last entry

    # Close the samples file
    samples_file.close()


# Example usage:
# Provide the path to the directory Q
Q = r"C:\Users\38095\PycharmProjects\AIRNAME\TRAINING\input"
output = r"C:\Users\38095\PycharmProjects\AIRNAME\TRAINING\output"
alternative_directory = r"answers"
process_directory(Q, alternative_directory, output)
