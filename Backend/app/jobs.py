import random
import tempfile
import redis
import os
from fpdf import FPDF
import uuid
import traceback
import requests
from rq import Queue
from rq.job import get_current_job, Job
from app.models import insert_content_record, insert_main_article_record, get_main_article_text
from app.cloud_storage import CloudStorage
from app import create_app
from app.services.article_service import generate_main_article_with_web_data, master_text_to_twitter_thread, master_text_to_newspaper_article
from app.services.lightweight_rag import extract_relevant_quotes
from app.services.master_to_podcast import PodcastGenerator
from app.services.podcast_tts import PodcastTTS
from app.services.converter import extractText
from app.services.get_latest_news import get_latest_news
from app.services.fact_checker import check_facts_in_article
from app.services.image_services import generate_images
from flask import current_app
from codecarbon import EmissionsTracker

app= None 

listen = ['default']
total_emisions = 0
redis_url = os.getenv('REDISTOGO_URL', 'redis://localhost:6379')
conn = redis.from_url(redis_url)
job_queue = Queue(connection=conn)

def generate_main_article(model, user_prompt, user_id, fact_check, web_search, user_documents, green_mode):
    global app 
    if not app:
        app = create_app()
    with app.app_context():
        job : Job= get_current_job()

        cs = CloudStorage()

        rag_data = [] 
        
        tracker = EmissionsTracker(project_name="ArticleGeneration") if green_mode else None
        if tracker:
            tracker.start()


        if len(user_documents) != 0:
            try:
                #Pipeline step : RAG on uploaded documents
                job.meta['status'] = "Using RAG on uploaded documents..."
                job.save_meta()
                
                for doc in user_documents:
                    #files are stored in gcs for simplest inter-container file sharing
                    signed_url = cs.retrieve_file(doc)
                    response = requests.get(signed_url)
                    
                    if response.status_code == 200:
                        _, ext = os.path.splitext(doc)
                        if not ext:
                            ext = '.tmp'

                        with tempfile.NamedTemporaryFile(delete=False, suffix=ext, mode="wb") as tmp_file:
                            tmp_file.write(response.content)
                            local_file_path = tmp_file.name

                        try:
                            doc_text = extractText(local_file_path)
                            rag_data.append(extract_relevant_quotes(doc_text, user_prompt))
                        finally:
                            # Ensure the temporary file is removed after processing
                            if os.path.exists(local_file_path):
                                os.remove(local_file_path)
            except:
                print(traceback.format_exc())
                print("Problem RAG-ing article. Check server logs for details")

            

        if web_search:
            #Pipeline step : RAG on uploaded documents
            job.meta['status'] = "Using RAG on uploaded documents..."
            job.save_meta()
            try:
                articles = get_latest_news(user_prompt)
                for article in articles:
                    rag_data.append(extract_relevant_quotes(article, user_prompt))
            except:
                print("failed to find news articles")


        #Pipeline step : Using LLM to generate main article
        job.meta['status'] = "fetching LLM response..."
        job.save_meta()

        
        try:
            article_title, article_text = generate_main_article_with_web_data(user_prompt, model=model, rag_data=rag_data)
        except:
            print(traceback.format_exc())
            if tracker is not None:
                emissions = tracker.stop()
            raise

        print("Main article generated succesfully: " + article_title + "\n" + article_text)


        #Pipeline step : Using LLM to generate main article
        job.meta['status'] = "Fact checking article..."
        job.save_meta()

        if fact_check:
            try:
                article_text = check_facts_in_article(article_text=article_text, model=model)
            except:
                print(traceback.format_exc())
      
        
        if tracker is not None:
            emissions = tracker.stop()
            print(f"Estimated CO₂ emissions for Article Generation: {emissions:.6f} kg CO₂")
        else:
            emissions = 0.00
        
        
        #Pipeline step : saving main article record to sql db 
        job.meta['status'] = "saving file..."
        job.save_meta()

        try:
            new_file = insert_main_article_record(user_id, article_title, user_prompt, article_text, emissions=emissions)
        except:
            print(traceback.format_exc())
            if tracker is not None:
                emissions = tracker.stop()
            raise
        
        print("Main article generation succesful! id: " + new_file.nickname)

        return {"nickname": article_title,
                "time_created": new_file.time_created.isoformat() if new_file.time_created else None,
                "id": new_file.id,
                "emissions": new_file.emissions}

        


def transform_twitter_article(main_article_id, model, user_id, green_mode):
    global app 
    if not app:
        app = create_app()
    with app.app_context():
        job : Job = get_current_job()
        cs = current_app.cloud_storage


        tracker = EmissionsTracker(project_name="twitter_article") if green_mode else None
        if tracker:
            tracker.start()


        #Pipeline step: getting knowledge base text from main article
        job.meta['status'] = "fetching knowledge base text..."
        job.save_meta()

        main_article_text = get_main_article_text(user_id, main_article_id)


        #Pipeline step: getting images 
        job.meta['status'] = "finding images..."
        job.save_meta()

        try:
            image_folder = generate_images(main_article_text, green_mode)
        except:
            image_folder = 'app/temp_files'
            print(traceback.format_exc())
            raise


        #Pipeline step : transforming main article text to twitter style 
        job.meta['status'] = "Transforming main article..."
        job.save_meta()

        print("making twitter thread with master article " + main_article_text)
        twitter_file = master_text_to_twitter_thread(main_article_text, model, image_folder)

                
        
        if tracker is not None:
            emissions = tracker.stop()
            print(f"Estimated CO₂ emissions for Article Generation: {emissions:.6f} kg CO₂")
        else:
            emissions = 0.00

        #Pipeline step : inserting content record for twitter article and uploading to cloud storage
        job.meta['status'] = "Saving record..."
        job.save_meta()
        try:
            new_file = insert_content_record(user_id, main_article_id, "twitter", emissions=emissions)
            filename = new_file.filename
            path = os.getcwd() + "/app/temp_files/" + twitter_file
            signed_url = cs.upload_file(path, filename)
            os.remove(path)
        except:
            print(traceback.format_exc())
            raise
        
        print("Job done. " + signed_url)

        return {"url" : signed_url,
                "emissions" : emissions}



def transform_blog_article(main_article_id, model, user_id, green_mode):
    global app 
    if not app:
        app = create_app()
    with app.app_context():
        job : Job = get_current_job()

        job.meta['status'] = "fetching LLM response..."
        job.save_meta()
        
        
        tracker = EmissionsTracker(project_name="ArticleGeneration") if green_mode else None
        if tracker:
            tracker.start()


        cs = current_app.cloud_storage

        main_article_text = get_main_article_text(user_id, main_article_id)

        print("blog article with " + main_article_text)
        #Pipeline step: getting images 
        job.meta['status'] = "finding images..."
        job.save_meta()

        try:
            image_folder = generate_images(main_article_text, green_mode)
        except:
            image_folder = 'app/temp_files'
            print(traceback.format_exc())
            raise
        
        
        #Pipeline step : transforming main article text to twitter style 
        job.meta['status'] = "Transforming main article..."
        job.save_meta()

        blog_file = master_text_to_newspaper_article(main_article_text, model, image_folder)

        if tracker is not None:
            emissions = tracker.stop()
            print(f"Estimated CO₂ emissions for Article Generation: {emissions:.6f} kg CO₂")
        else:
            emissions = 0.0


        try:
            new_file = insert_content_record(user_id, main_article_id, "blog", emissions=emissions)
            filename = new_file.filename
            path = os.getcwd() + "/app/temp_files/" + blog_file
            signed_url = cs.upload_file(path, filename)
            os.remove(path)
        except:
            print(traceback.format_exc())
            raise
        
        print("Job done. " + signed_url)
        
        return {"url" : signed_url,
                "emissions" : emissions}

def transform_one_speaker_podcast(main_article_id, model, user_id, green_mode):
    global app 
    if not app:
        app = create_app()
    with app.app_context():
        job : Job = get_current_job()

        job.meta['status'] = "fetching knowledge base..."
        job.save_meta()
        
        tracker = EmissionsTracker(project_name="ArticleGeneration") if green_mode else None
        if tracker:
            tracker.start()


        cs = current_app.cloud_storage
        main_article_text = get_main_article_text(user_id, main_article_id)
        


        #Pipeline step: generating script
        job.meta['status'] = "transforming to script..."
        job.save_meta()

        ps = PodcastGenerator()
        one_speaker_script = ps.generate_one_person_script(model, main_article_text)




        #Pipeline step: text to speech 
        job.meta['status'] = "converting text to speech..."
        job.save_meta()

        f_name = str(uuid.uuid4()) + ".mp3"
        speaker_num = random.randint(0,5)

        tts = PodcastTTS()
        tts.one_speaker_tts(f_name, one_speaker_script, speaker_num)

        if tracker is not None:
            emissions = tracker.stop()
            print(f"Estimated CO₂ emissions for Article Generation: {emissions:.6f} kg CO₂")
        else:
            emissions = 0.0

        try:
            new_file = insert_content_record(user_id, main_article_id, "one-speaker", emissions=emissions)
            filename = new_file.filename
            path = os.getcwd() + "/app/temp_files/" + f_name
            signed_url = cs.upload_file(path, filename)
            os.remove(path)
        except:
            print(traceback.format_exc())
            raise
        
        print("Job done. " + signed_url)
        

        return {"url" : signed_url,
                "emissions" : emissions}

def transform_two_speaker_podcast(main_article_id, model, user_id, green_mode):
    global app 
    if not app:
        app = create_app()
    with app.app_context():
        job : Job = get_current_job()

        job.meta['status'] = "fetching LLM response..."
        job.save_meta()
        
    
        tracker = EmissionsTracker(project_name="ArticleGeneration") if green_mode else None
        if tracker:
            tracker.start()


        cs = current_app.cloud_storage
        main_article_text = get_main_article_text(user_id, main_article_id)

        #Pipeline step: generating script
        job.meta['status'] = "transforming to script..."
        job.save_meta()

        ps = PodcastGenerator()
        two_speaker_script = ps.generate_two_person_script(model, main_article_text)
       

        #Pipeline step: text to speech 
        job.meta['status'] = "converting text to speech..."
        job.save_meta()

        f_name = str(uuid.uuid4()) + ".mp3"
        path = os.getcwd() + "/app/temp_files/" + f_name
        speaker_num1 = int(random.randint(0,2))
        speaker_num2 = int(random.randint(3,5))

        print(f_name + " " + str(speaker_num1) + " " + str(speaker_num2))
        tts = PodcastTTS()
        tts.two_speaker_tts(output_filename=path, script=two_speaker_script, voice1=speaker_num1, voice2=speaker_num2)

        if tracker is not None:
            emissions = tracker.stop()
            print(f"Estimated CO₂ emissions for Article Generation: {emissions:.6f} kg CO₂")
        else:
            emissions = 0.0

        try:
            new_file = insert_content_record(user_id, main_article_id, "two-speaker", emissions=emissions)
            filename = new_file.filename
            signed_url = cs.upload_file(path, filename)
            os.remove(path)
        except:
            print(traceback.format_exc())
        
        print("Job done. " + signed_url)
         
        return {"url" : signed_url,
                "emissions" : emissions}