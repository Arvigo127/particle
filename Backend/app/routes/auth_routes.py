from functools import wraps
import traceback
import ast
from requests import HTTPError
from app.routes import bp, pyauth
from flask import session, request, redirect, logging, current_app
from wtforms import Form, StringField, PasswordField, validators
from firebase_admin import auth




#Form class for user input validation
class RegistrationForm(Form):
    email = StringField('Email', [validators.Length(min=6, max=35), validators.Email()])
    password = PasswordField('Password', [validators.Length(min=6)])


@bp.route('/register', methods=["POST"])
def register():
    #first validating if usernames/passwords are valid. This check should happen in the front
    #end to avoid needless requests, but it's happening here for security 
    form = RegistrationForm(request.form)
    if not form.validate():
        #this will return the reason for the failure, for instance
        #{'password': ['Field must be at least 6 characters long.']}
        current_app.logger.info("Registration failed because of: ")
        current_app.logger.info(form.errors)
        return {'success': False, 
                'message': form.errors}, 400
    
    email = form.email.data
    password = form.password.data
    
    try:
        #create account
        user : auth.UserRecord = auth.create_user(
               email=email,
               password=password
        )

        #sign user in to get jwt
        u = pyauth.sign_in_with_email_and_password(email, password)
        session['idToken'] = u['idToken']
        session['localId'] = u['localId']
        
        
        return {'success': True,
                'message': f'Successfully created user {user.uid}'}, 200
    
    except auth.EmailAlreadyExistsError:     
        current_app.logger.info(traceback.format_exc())
        return {'success': False, 
                'message': 'Email already exists.'}, 400
                
    except Exception as e:
        current_app.logger.info("Unable to parse error message." + traceback.format_exc())
        return {'success': False, 
                'message': "Server error, check logs for details"}, 500



@bp.route('/login', methods=["POST"])
def login():
    #validating if usernames/passwords are valid. Same requirements as registration form
    form = RegistrationForm(request.form)
    if not form.validate():
        #this will return the reason for the failure, for instance
        #{'password': ['Field must be at least 6 characters long.']}
        current_app.logger.info("Login failed because of: ")
        current_app.logger.info(form.errors)
        return {'success': False, 
                'message': form.errors}, 400
    
    email = form.email.data
    password = form.password.data

    try:
        user = pyauth.sign_in_with_email_and_password(email, password)
    except HTTPError as err: 
        #firebase does not return specific error codes to prevent email enumeration attacks
        #we can enable this setting if we would like. instead it returns a generic invalid credentials
        current_app.logger.info('HTTP Error returned, attempting to parse...')
        try:
            err_dict = ast.literal_eval(err.strerror)
            print(err.strerror)
            create_account_error = err_dict['error']['message']
            current_app.logger.info("Error is: " + str(create_account_error))
            if create_account_error == "INVALID_LOGIN_CREDENTIALS":
                return {'success': False, 
                        'message': "Invalid credentials"}, 400
            else:
                current_app.logger.info(traceback.format_exc())
                return {'success': False, 
                        'message': "Error with account details, check logs for details"}, 400
            
        except Exception as e:
            current_app.logger.info("Unable to parse error message." + traceback.format_exc())
            return {'success': False, 
                    'message': "Server error parsing logs, check logs for details"}, 500
    
    try:
        #once user has been succesfully logged in, add token to session for future validation 
        session['idToken'] = user['idToken']
        session['localId'] = user['localId']
        print(user)
        return {'success': True, 
                'message': 'User signed in'}, 200 
    except:
        current_app.logger.info("Server session improperly configured. Did you set SECRET_KEY as an env variable?")
        current_app.logger.info(traceback.format_exc())
        return {'success': False, 
                'message': "Internal server error. Check logs for details"}, 500


def check_token(f):
    @wraps(f)
    def wrap(*args,**kwargs):
        if 'idToken' not in session:
            return {'success': False,
                    'message': 'No token provided'},400
        if 'localId' not in session:
            return {'success': False,
                    'message': 'session not complete'}, 400
        try:
            user = auth.verify_id_token(session['idToken'], clock_skew_seconds=30)
            request.user = user
            request.uid = session['localId']
        except:
            print("Error validating user" + traceback.format_exc())
            return {'success': False,
                    'message':'Invalid token provided.'},400
        return f(*args, **kwargs)
    return wrap


@bp.route('/logout', methods=["POST"])
def logout():
    pass