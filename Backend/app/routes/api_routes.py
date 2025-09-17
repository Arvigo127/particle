import os
import traceback
from app.models import get_user_history
from app.routes import bp
from app.routes.auth_routes import check_token
from wtforms import Form, SelectField, StringField, BooleanField
from wtforms.validators import DataRequired, Length
from flask import request, current_app, session
from werkzeug.utils import secure_filename
from rq.job import Job
from app.jobs import job_queue, conn
from app.models import get_user_content, check_main_article_id_exists
from app.cloud_storage import CloudStorage
from app.utils.helpers import model_name_conversion
import uuid


class MainArticleRequestForm(Form):
    model = SelectField(u"model", choices=["ChatGPT", "WatsonX", "DeepSeek"])
    user_prompt = StringField(u"user_prompt", validators=[DataRequired(), Length(min=1, max=255, message="At least 1 character, maximum 255")])
    fact_check = BooleanField(u"fact_check")
    web_search = BooleanField(u"web_search")
    green_mode = BooleanField(u"green_mode")

class UserContentRequestForm(Form):
    type = SelectField(u"type", choices=["article", "podcast"])
    model = SelectField(u"model", choices=["ChatGPT", "WatsonX", "DeepSeek"])
    format = SelectField(u"format", choices=["twitter", "blog", "one-speaker", "two-speaker"])
    green_mode = BooleanField(u"green_mode")


@bp.route('/')
def index():
    return 'This is The Main Blueprint'

@bp.route('/test')
def test():
    return "BOSHHHH", 200

@bp.route('/generate', methods=['POST'])
@check_token
def generate():
    form = MainArticleRequestForm(request.form)

    if not form.validate():
        current_app.logger.info("Failed API request because: ")
        current_app.logger.info(form.errors)
        return {"success":False,
                "message":form.errors}, 400
    
    signed_urls = []

    upload_files = request.files.getlist('files')
    cs = CloudStorage()
    for file in upload_files:
        secure_f_name = secure_filename(file.filename)
        if secure_f_name != "":
            extension = secure_f_name.rsplit('.', 1)[1].lower()
            f_name = str(uuid.uuid4()) + "." + extension
            temp_path = str(os.getcwd()) + "/app/temp_files/" + f_name
            file.save(temp_path)

            try:
                signed_url = cs.upload_file(temp_path, f_name)
                signed_urls.append(f_name)
            finally:
                os.remove(temp_path)

    try:
        print("enqueuing main article gen")
        model_name = model_name_conversion(form.model.data, form.green_mode.data)
        job = job_queue.enqueue(
                "app.jobs.generate_main_article", args=(model_name,form.user_prompt.data, request.uid, form.fact_check.data, form.web_search.data, signed_urls, form.green_mode.data), result_ttl=5000
            ) 

        session['jobId'] = job.get_id()
    except:
        current_app.logger.info("Error enqueuing job to RQ:")
        current_app.logger.info(traceback.format_exc())
        print(traceback.format_exc())

        return {'success':False,
            'message': "Internal server error, check logs for details."}, 500

    return {'success':True,
            'message': "began generation"}, 200

@bp.route('/get_status', methods=['GET'])
@check_token
def get_status():
    if 'jobId' not in session:
        return {'success': False,
                'message': 'Nothing in progress'}, 400

    jobId = session['jobId']

    if not Job.exists(jobId, connection=conn):
        return {'success': False,
                'message': 'Job not found'}, 400

    job = Job.fetch(jobId, connection=conn)

    if job.is_queued:
        return {'success': False,
                'message': "Request enqueued..."}

    if job.is_finished:
        print("Job done.")
        print(job.latest_result().return_value)
        return {'success': True,
                'message': job.latest_result().return_value}, 200
    
    if job.is_failed:
        return {'success': False,
                'message': 'Job failed. See server logs for details'}, 500

    job.refresh()
    status = job.meta.get('status')

    return {'success': False,
            'message': "In progress",
            'status': status}, 200


@bp.route('/get_history', methods=["GET"])
@check_token
def get_history():
    user_id = session['localId']
    try:
        results = get_user_history(user_id)
        return {'success':True,
                'message':results}
    except:
        current_app.logger.info("Problem accessing user history")
        current_app.logger.info(traceback.format_exc())
        print(traceback.format_exc())
        return {'success':False,
                'message':'error accessing user history, check logs for details'}, 500
    

@bp.route('/get_content', methods=['GET'])
@check_token
def get_content():
    if "main_article_id" not in session:
        return {'success': False,
                'message': "No knowledge base currently loaded"}, 400
    
    main_article_id = session['main_article_id']
    
    form = UserContentRequestForm(request.args)

    if not form.validate():
        current_app.logger.info("Failed API request because: ")
        current_app.logger.info(form.errors)
        return {"success":False,
                "message":form.errors}, 400
    

    #returns a (filename, emissions) tuple if it exists
    user_content = get_user_content(request.uid, main_article_id, form.type.data)

    if user_content is not None:
        filename = user_content[0]
        emissions = user_content[1]
        cs = current_app.cloud_storage
        url = cs.retrieve_file(filename)

        return {
            "success":True,
            "message":"Resource already generated.",
            "url":url,
            "emissions":emissions
        }, 200
        
    else:
        try:
            model_name = model_name_conversion(form.model.data, form.green_mode.data)

            match form.format.data:
                case "twitter":
                    job = job_queue.enqueue(
                        "app.jobs.transform_twitter_article", args=(main_article_id, model_name, request.uid, form.green_mode.data), result_ttl=5000
                    ) 
                case "blog":
                    job = job_queue.enqueue(
                        "app.jobs.transform_blog_article", args=(main_article_id, model_name, request.uid, form.green_mode.data), result_ttl=5000
                    ) 
                case "one-speaker":
                    job = job_queue.enqueue(
                        "app.jobs.transform_one_speaker_podcast", args=(main_article_id, model_name, request.uid, form.green_mode.data), result_ttl=5000
                    ) 
                case "two-speaker":
                    job = job_queue.enqueue(
                        "app.jobs.transform_two_speaker_podcast", args=(main_article_id, model_name, request.uid, form.green_mode.data), result_ttl=5000
                    ) 
                case _:
                    return {'success':False, 'message':'invalid format'}, 400

            session['jobId'] = job.get_id()
        except:
            current_app.logger.info("Error enqueuing job to RQ:")
            current_app.logger.info(traceback.format_exc())
            print(traceback.format_exc())

            return {'success':False,
                'message': "Internal server error, check logs for details."}, 500

        return {'success':True,
                'message': "began generation"}, 200

@bp.route('/load_kb', methods=['GET'])
@check_token
def load_kb():
    print(request.full_path)
    print(request.args)
    main_article_id = request.args.get('main_article_id', default=None, type=int)
    user_id = request.uid

    main_article = check_main_article_id_exists(user_id, main_article_id)

    print("Request to load main article: " + str(main_article_id) + " from user: " + str(request.uid))

    if main_article is None:
        return {"success":False,
                "message":"KB not found"}, 400
    
    session['main_article_id'] = main_article_id
    prompt = main_article[0]
    emissions = main_article[1]

    return {"success":True,
                "message":"KB loaded",
                "prompt": prompt,
                "emissions": emissions}, 200
     