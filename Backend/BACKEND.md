# Our backend is built using Flask

The directory structure is as follows 

```
Backend
| config.py - configuration information for Flask 
| Dockerfile - the dockerfile for containerizing the app 
| requirements.txt - the list of Python libraries required for the project
| run.py - the main entry point for running the backend locally in development mode 
| app
    | \_\_init\_\_.py - contains the factory for the application 
    | routes - this contains blueprint code for API endpoints 
        | \_\_init.py\_\_ - factory code for the routes module
        | routes.py - the API routes 
        |
    | services - this contains the actual functional logic (i.e. article and podcast gen, etc)
        | podcast_service.py 
    | utils - this folder contains any general purpose functions/constants we might need 
```

To run the backend locally, navigate to the Backend directory and run 
```
python run.py
```
Note that when for production, the application is dockerized and run in the production config