# Sample script to zip the submission package for Stage-1
import shutil
import os

def zip_submission():
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    output_zip = os.path.join(base_dir, 'emitter_location_stage1_submission.zip')
    include = ['src', 'data', 'outputs', 'config.ini', 'requirements.txt', 'README.md', 'PROJECT_STRUCTURE.md', 'SUBMISSION_CHECKLIST.md']
    for item in include:
        if not os.path.exists(os.path.join(base_dir, item)):
            print(f"Warning: {item} not found.")
    shutil.make_archive(output_zip.replace('.zip', ''), 'zip', base_dir)
    print(f"Submission package created: {output_zip}")

if __name__ == "__main__":
    zip_submission()
