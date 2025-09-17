# Particle

An open source AI-Powered Content Generation Pipeline: From Articles to Podcasts 

#### Prerequisites:
- To Install **Docker Desktop**, download from [Docker Desktop Downloads](https://www.docker.com/products/docker-desktop/)
- Note that you must have the .env file which contains our API keys, and the service key json files for accessing GoogleCloud. These are not distributed on GitLab for security reasons.
#### Steps:
1. Navigate to the root directory (where `docker-compose.yml` is located).
2. Run the following command:
    ```bash
    docker-compose up --build

At this point the backend will be running on localhost:5000, and the frontend at localhost:5173