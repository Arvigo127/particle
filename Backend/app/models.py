import uuid
from datetime import datetime, timezone

from app.database import db
from dataclasses import dataclass
from sqlalchemy.orm import Mapped, mapped_column, relationship 
from sqlalchemy import ForeignKey, exists
from typing import List 

def generate_unique_filename():
    """These are the filenames that will be used in blob storage for user content"""
    return str(uuid.uuid4())  # Example: '550e8400-e29b-41d4-a716-446655440000'

def row2dict(row):
    return {
        col.name: col.type.python_type(getattr(row, col.name))
        for col in row.__table__.columns
    }

@dataclass 
class MainArticleRecord(db.Model):
    __tablename__ = "main_article_record"
    id : int = db.Column(db.Integer, primary_key=True, autoincrement=True)
    userId : str = db.Column(db.String(80), nullable=False)
    nickname : str = db.Column(db.String(80), nullable=False)
    time_created : datetime = db.Column(db.DateTime, default=datetime.now(timezone.utc))
    prompt : str = db.Column(db.String(255), nullable=False)
    text : str = db.Column(db.Text, nullable=False)
    emissions : float = db.Column(db.Float, nullable=False)

    def __repr__(self):
        return f"Main Content Record {self.nickname} ({self.id}), created by {self.userId} at {self.time_created}. Emissions: {self.emissions}"

@dataclass
class ContentRecord(db.Model):
    __tablename__ = "content_record"

    id : int = db.Column(db.Integer, primary_key=True, autoincrement=True)
    main_article_id : int = db.Column(db.Integer, ForeignKey("main_article_record.id"), nullable=False)
    filename = db.Column(db.String(255), unique=True, default=generate_unique_filename)
    userId : str = db.Column(db.String(80), nullable=False)
    type : str = db.Column(db.String(80), nullable=False)
    emissions : float = db.Column(db.Float, nullable=False)

    def __repr__(self):
        return f"<UserFile {self.id}, {self.userId}, {self.filename}, {self.type}>"
    
    
def insert_main_article_record(user_id, nickname, prompt, text, emissions):
    new_record = MainArticleRecord(userId=user_id, nickname=nickname, prompt=prompt, text=text, emissions=emissions) 
    db.session.add(new_record)
    db.session.commit()
    return new_record 


def insert_content_record(user_id, main_article_id, type, emissions):
    new_file=ContentRecord(userId=user_id, main_article_id=main_article_id, type=type, emissions=emissions)
    db.session.add(new_file)
    db.session.commit()
    return new_file


def get_user_history(user_id):
    """
    Queries main article records to see history. Returns a list of dictionaries, with nickname, time_created (in iso format), and the id of the record (for generating later content)
    """
    results = db.session.query(
        MainArticleRecord.nickname,
        MainArticleRecord.time_created,
        MainArticleRecord.id,
        MainArticleRecord.emissions
    ).filter(MainArticleRecord.userId == user_id).all()
    
    # Convert each result tuple to a dictionary.
    content_list = []
    for nickname, time_created, id, emissions in results:
        content_list.append({
            "nickname": nickname,
            "time_created": time_created.isoformat() if time_created else None,
            "id": id,
            "emissions":emissions
        })
    return content_list

def get_user_content(user_id, main_article_id, type): 
    """
    Checks db to see if user content record already exists, and if so returns the filename and emissions, as a tuple. If it does not exist, returns None. 
    """
    result = db.session.query(
        ContentRecord.filename,
        ContentRecord.emissions
    ).filter(ContentRecord.userId == user_id, 
             ContentRecord.main_article_id == main_article_id, 
             ContentRecord.type == type).first()
    
    return result

    
    
def check_main_article_id_exists(user_id, main_article_id):
    """
    Returns the prompt, if the main article id exists for that user. Otherwise returns none
    """
    record = MainArticleRecord.query.filter(
        MainArticleRecord.id == main_article_id,
        MainArticleRecord.userId == user_id
    ).first()

    if not record:
        return None 
    else:
        return (record.prompt, record.emissions)

def get_main_article_text(user_id, main_article_id):
    article = MainArticleRecord.query.get(main_article_id)
    if article:
        return article.text
    return None