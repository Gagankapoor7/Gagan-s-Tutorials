# Gagan's Tutorials
A small video tutorial library, built to practise cloud deployment. Code written with the help of AI.

## Run it
    python -m venv .venv
    .venv\Scripts\activate          (Windows)   |   source .venv/bin/activate   (Linux/macOS)
    pip install -r requirements.txt
    python app.py

Open http://127.0.0.1:5000

The sample posters and clips are included. To rebuild them, install ffmpeg and run `python make_samples.py`.

## How it works
Browser -> Flask app -> SQLite database. Video files are served from `static/videos` for now.

- `/` lists and searches tutorials
- `/watch/<slug>` plays one
- `/health` checks that the app can read the database

## Next
AWS: VPC, load balancer, EC2, RDS, S3 with CloudFront, Terraform and GitHub Actions.
